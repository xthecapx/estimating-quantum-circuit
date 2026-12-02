#!/usr/bin/env python3
"""Export the frozen QAQS models to a pickle-free JSON format for ``qward.qaqs``.

    python scripts/export_qaqs_models.py --qward ../qiskit-qward

Reads the frozen multi-provider joblib bundles in ``report/ml_estimation/multi_provider/models``
(the 5 circuit-footprint scopes: ``ibm_fez``, ``ibm_kingston``, ``Cepheus-1-108Q``,
``provider_ibm``, and ``pooled``, across all 5 targets) plus the IBM execution-cost model in
``report/ml_estimation/cost/cost_model.joblib`` and AWS Braket tariffs from
``experiments.aws_campaign``. Writes inside the QWARD checkout:

* ``qward/qaqs/data/models/<id>.json``  pure-JSON estimator parameters and model cards
  (validation scores, training range, provenance). No pickles: installing QWARD never loads
  executable model code.
* ``tests/data/qaqs/golden_models.json``  feature rows and the predictions of the *original*
  scikit-learn / XGBoost / LightGBM models, so QWARD's NumPy inference can be tested for exact
  parity.
* ``tests/data/qaqs/validation_fixtures.json``  real IBM and Rigetti validation circuits (logical
  + compiled QPY), stored features, and frozen-model predictions for end-to-end parity tests.

This script needs the thesis environment (scikit-learn, XGBoost, LightGBM); QWARD itself does not.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from lightgbm import LGBMRegressor
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor, StackingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge, RidgeCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR
from sklearn.tree import DecisionTreeRegressor
from xgboost import XGBRegressor

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import experiments.qaqs_cost as cost  # noqa: E402,F401  (registers the model classes for joblib)
from experiments.aws_campaign import DEVICE_ARN as RIGETTI_ARN, IONQ_ARN, SHOT_PRICES  # noqa: E402
from experiments.ml_dataset import (  # noqa: E402
    ALL_TARGETS,
    BRAKET_TRAINING_TABLE,
    add_chip_indicators,
    chip_indicator_columns,
    load_ml_dataset,
)

REPORT = ROOT / "report" / "ml_estimation"
MULTI_PROVIDER = REPORT / "multi_provider"
MODELS = MULTI_PROVIDER / "models"
COST = REPORT / "cost"
VALIDATION_SNAPSHOT = ROOT / "dashboard" / "experiments" / "validation" / "current.json"
COST_SNAPSHOT = ROOT / "dashboard" / "experiments" / "cost" / "cost-v1.json"
SCHEMA = 2

# Circuit-footprint scopes exported to QWARD (no calibration mixed_submit models).
EXPORT_SCOPES: tuple[tuple[str, str, str, str], ...] = (
    # (scope, regime, provider, compilation)
    ("ibm_fez", "circuit_only", "ibm", "ibm_isa"),
    ("ibm_kingston", "circuit_only", "ibm", "ibm_isa"),
    ("Cepheus-1-108Q", "circuit_only", "rigetti", "portable_basis"),
    ("provider_ibm", "circuit_only", "ibm", "ibm_isa"),
    ("pooled", "circuit_chip", "multi", "per_backend"),
)

TARGETS: tuple[str, ...] = tuple(ALL_TARGETS.keys())
GOLDEN_ROWS = 40
# Circuit-size columns reported in every model card so users can tell when a circuit is
# larger than anything the model was trained on (not all of them are model inputs).
EXTRA_RANGE = ["b.two_qubit_gates", "b.depth", "a.num_qubits"]
# Real validation circuits kept as test fixtures: small enough to bundle, spanning algorithms,
# the three groups, a dynamic circuit, and a twirled one.
IBM_FIXTURE_CONFIGS = (
    "GHZ3",
    "GHZ16",
    "BV9-SINGLE",
    "SR2",
    "PE-S5",
    "IV5-10011",
    "RV4-D8-S7",
    "M3-4",
    "VTP-V5-TRIPLE",
    "GHZ18",
)
RIGETTI_FIXTURE_CONFIGS = (
    "GHZ3",
    "GHZ4",
    "BV5-PAIR",
    "H3-2",
    "IV3-011",
    "RV2-D2",
)

AWS_BRAKET_PRICING = {
    "pricingUrl": "https://aws.amazon.com/braket/pricing/",
    "priceCheckedOn": "2026-11-18",
    "taskUsd": 0.30,
    "devices": [
        {
            "id": "Cepheus-1-108Q",
            "arn": RIGETTI_ARN,
            "name": "Rigetti Cepheus-1-108Q",
            "provider": "Rigetti",
            "region": "us-west-1",
            "taskUsd": 0.30,
            "shotUsd": float(SHOT_PRICES[RIGETTI_ARN]),
            "defaultShots": 1024,
        },
        {
            "id": "Forte-1",
            "arn": IONQ_ARN,
            "name": "IonQ Forte-1",
            "provider": "IonQ",
            "region": "us-east-1",
            "taskUsd": 0.30,
            "shotUsd": float(SHOT_PRICES[IONQ_ARN]),
            "defaultShots": 100,
        },
    ],
}


def _tree_sklearn(tree: DecisionTreeRegressor) -> dict[str, Any]:
    t = tree.tree_
    return {
        "left": [int(x) for x in t.children_left.tolist()],
        "right": [int(x) for x in t.children_right.tolist()],
        "feature": [int(x) for x in t.feature.tolist()],
        "threshold": [float(x) for x in t.threshold.tolist()],
        "value": [float(x) for x in t.value[:, 0, 0].tolist()],
    }


def _tree_lgbm(node: dict[str, Any]) -> dict[str, Any]:
    feature: list[int] = []
    threshold: list[float] = []
    left: list[int] = []
    right: list[int] = []
    default_left: list[int] = []
    value: list[float] = []

    def walk(cur: dict[str, Any]) -> int:
        idx = len(feature)
        if "leaf_value" in cur:
            feature.append(-1)
            threshold.append(0.0)
            left.append(-1)
            right.append(-1)
            default_left.append(1)
            value.append(float(cur["leaf_value"]))
            return idx
        feature.append(int(cur["split_feature"]))
        threshold.append(float(cur["threshold"]))
        left.append(-1)
        right.append(-1)
        default_left.append(1 if cur.get("default_left", True) else 0)
        value.append(0.0)
        left[idx] = walk(cur["left_child"])
        right[idx] = walk(cur["right_child"])
        return idx

    walk(node)
    return {
        "feature": feature,
        "threshold": threshold,
        "left": left,
        "right": right,
        "defaultLeft": default_left,
        "value": value,
    }


def _tree_xgb(node: dict[str, Any], feat_map: dict[str, int]) -> dict[str, Any]:
    feature: list[int] = []
    threshold: list[float] = []
    yes: list[int] = []
    no: list[int] = []
    missing: list[int] = []
    value: list[float] = []

    def walk(cur: dict[str, Any]) -> int:
        idx = len(feature)
        if "leaf" in cur:
            feature.append(-1)
            threshold.append(0.0)
            yes.append(-1)
            no.append(-1)
            missing.append(-1)
            value.append(float(cur["leaf"]))
            return idx
        split = str(cur["split"])
        fidx = feat_map[split] if split in feat_map else int(split[1:])
        feature.append(fidx)
        threshold.append(float(cur["split_condition"]))
        yes.append(-1)
        no.append(-1)
        missing.append(-1)
        value.append(0.0)
        child_by_id = {int(c["nodeid"]): c for c in cur["children"]}
        yes_idx = walk(child_by_id[int(cur["yes"])])
        no_idx = walk(child_by_id[int(cur["no"])])
        yes[idx] = yes_idx
        no[idx] = no_idx
        missing[idx] = yes_idx if int(cur["missing"]) == int(cur["yes"]) else no_idx
        return idx

    walk(node)
    return {
        "feature": feature,
        "threshold": threshold,
        "yes": yes,
        "no": no,
        "missing": missing,
        "value": value,
    }


def serialize_estimator(est: Any, features: list[str] | None = None) -> dict[str, Any]:
    """Recursively serialize a fitted sklearn / XGBoost / LightGBM estimator to plain JSON."""
    if isinstance(est, Pipeline):
        return {
            "kind": "pipeline",
            "steps": [serialize_estimator(step, features) for _, step in est.steps],
        }
    if isinstance(est, SimpleImputer):
        return {
            "kind": "imputer",
            "medians": [float(x) for x in est.statistics_.tolist()],
        }
    if isinstance(est, StandardScaler):
        return {
            "kind": "scaler",
            "mean": [float(x) for x in est.mean_.tolist()],
            "scale": [float(x) for x in est.scale_.tolist()],
        }
    if isinstance(est, (Ridge, RidgeCV)):
        return {
            "kind": "ridge",
            "intercept": float(est.intercept_),
            "coef": [float(x) for x in np.asarray(est.coef_, dtype=float).ravel().tolist()],
        }
    if isinstance(est, SVR):
        if est.kernel != "rbf":
            raise NotImplementedError(f"SVR kernel {est.kernel}")
        return {
            "kind": "svr",
            "gamma": float(est._gamma),  # noqa: SLF001
            "sv": [[float(v) for v in row] for row in est.support_vectors_.tolist()],
            "dualCoef": [float(v) for v in est.dual_coef_[0].tolist()],
            "intercept": float(est.intercept_[0]),
        }
    if isinstance(est, DecisionTreeRegressor):
        return {"kind": "tree", **_tree_sklearn(est)}
    if isinstance(est, RandomForestRegressor):
        return {
            "kind": "rf",
            "trees": [_tree_sklearn(e) for e in est.estimators_],
        }
    if isinstance(est, GradientBoostingRegressor):
        init_val = float(np.asarray(est.init_.constant_, dtype=float).ravel()[0])
        return {
            "kind": "gbr",
            "init": init_val,
            "lr": float(est.learning_rate),
            "trees": [_tree_sklearn(e[0]) for e in est.estimators_],
        }
    if isinstance(est, LGBMRegressor):
        dump = est.booster_.dump_model()
        return {
            "kind": "lgbm",
            "trees": [_tree_lgbm(ti["tree_structure"]) for ti in dump["tree_info"]],
        }
    if isinstance(est, XGBRegressor):
        booster = est.get_booster()
        cfg = json.loads(booster.save_config())
        base = float(str(cfg["learner"]["learner_model_param"]["base_score"]).strip("[] "))
        feat_map = {name: idx for idx, name in enumerate(features or [])}
        dumps = booster.get_dump(dump_format="json")
        return {
            "kind": "xgb",
            "baseScore": base,
            "trees": [_tree_xgb(json.loads(d), feat_map) for d in dumps],
        }
    if isinstance(est, StackingRegressor):
        return {
            "kind": "stacking",
            "estimators": [serialize_estimator(sub, features) for sub in est.estimators_],
            "final": serialize_estimator(est.final_estimator_),
        }
    raise NotImplementedError(f"Unsupported estimator type: {type(est).__name__}")


def _num(x: Any) -> Any:
    if x is None:
        return None
    if isinstance(x, (float, np.floating)):
        f = float(x)
        return None if not math.isfinite(f) else f
    if isinstance(x, (int, np.integer)):
        return int(x)
    return x


def _scope_frame(frame: pd.DataFrame, scope: str) -> pd.DataFrame:
    if scope == "pooled":
        return frame
    if scope == "provider_ibm":
        return frame[frame["meta.provider"] == "ibm"]
    return frame[frame["meta.backend_name"] == scope]


def _rows(frame: pd.DataFrame, features: list[str], n: int, seed: int) -> pd.DataFrame:
    sample = frame.sample(n=min(n, len(frame)), random_state=seed).copy()
    for f in features:
        if f not in sample.columns:
            sample[f] = np.nan
    return sample[features].apply(pd.to_numeric, errors="coerce")


def _training_range(frame: pd.DataFrame, features: list[str]) -> dict[str, dict[str, float | None]]:
    out: dict[str, dict[str, float | None]] = {}
    for f in features:
        if f.startswith("chip.") or f not in frame.columns:
            continue
        v = pd.to_numeric(frame[f], errors="coerce").dropna()
        out[f] = {"min": float(v.min()), "max": float(v.max())} if len(v) else {"min": None, "max": None}
    return out


def _git(*args: str) -> str | None:
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def _qpy_b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode()


def _prospective_cards(
    scores: list[dict[str, Any]], scope: str, regime: str, target: str
) -> dict[str, Any]:
    """Build prospective validation summaries for a model card from validation/current.json."""
    rows = [
        r
        for r in scores
        if r.get("scope") == scope
        and r.get("regime") == regime
        and r.get("target") == target
        and r.get("group") == "new"
    ]

    def fmt(r: dict[str, Any]) -> dict[str, Any]:
        return {
            "r2": _num(r.get("r2")),
            "r2CiLow": _num(r.get("r2CiLow")),
            "r2CiHigh": _num(r.get("r2CiHigh")),
            "mae": _num(r.get("mae")),
            "h1Verdict": r.get("h1Verdict"),
            "configs": int(r["configs"]),
            "jobs": int(r["jobs"]),
        }

    by_backend = {str(r["backend"]): fmt(r) for r in rows}
    same_chip = by_backend.get(scope)
    unseen_rows = [r for r in rows if r.get("qpu") == "unseen"]
    unseen_chip = fmt(unseen_rows[0]) if unseen_rows else None
    return {
        "sameChip": same_chip,
        "unseenChip": unseen_chip,
        "byBackend": by_backend,
    }


def _find_braket_record(config_id: str, run_id: str) -> Path | None:
    """Locate the Braket record directory matching a config_id and run_id."""
    for prepared_path in sorted(ROOT.glob(f"experiments/*/data/qpu/aws/braket-repetitions-v1/*{config_id}*/prepared.json")):
        if json.loads(prepared_path.read_text(encoding="utf-8")).get("run_id") == run_id:
            return prepared_path.parent
    return None


def _write_fixtures(
    args: argparse.Namespace,
    *,
    ibm_all: pd.DataFrame,
    braket_all: pd.DataFrame,
    out: Path,
    cost_model: Any,
    cost_saved: dict[str, Any],
    quality_bundles: dict[str, dict[str, Any]],
) -> None:
    """Real IBM and Rigetti validation circuits, stored features, and frozen-model predictions."""
    fixtures: list[dict[str, Any]] = []
    all_needed = sorted(
        {
            f
            for b in quality_bundles.values()
            for f in b["features"]
            if not f.startswith("chip.")
        }
    )
    cost_sample = cost.cost_frame(args.tables)
    chip_cols = sorted(
        {f for b in quality_bundles.values() for f in b["features"] if f.startswith("chip.")}
    )

    def predict_for_row(row_df: pd.DataFrame, chip: str, scopes: tuple[str, ...]) -> dict[str, float]:
        row_df = row_df.copy()
        for col in chip_cols:
            row_df[col] = 1.0 if col == f"chip.{chip}" else 0.0
        out_preds: dict[str, float] = {}
        for scope in scopes:
            for target in TARGETS:
                mid = f"{scope}/{target}"
                bundle = quality_bundles[mid]
                feats = list(bundle["features"])
                for f in feats:
                    if f not in row_df.columns:
                        row_df[f] = np.nan
                X = row_df[feats].apply(pd.to_numeric, errors="coerce")
                raw = float(bundle["pipeline"].predict(X)[0])
                lo, hi = bundle["clip_bounds"]
                out_preds[mid] = float(np.clip(raw, lo, hi))
        return out_preds

    # IBM validation fixtures: Fez, Kingston, and unseen Marrakesh.
    ibm_scopes = ("ibm_fez", "ibm_kingston", "provider_ibm", "pooled")
    for chip in ("ibm_fez", "ibm_kingston", "ibm_marrakesh"):
        for config in IBM_FIXTURE_CONFIGS:
            rows = ibm_all[
                (ibm_all["meta.backend_name"] == chip)
                & (ibm_all["meta.config_id"] == config)
                & ibm_all["meta.campaign_id"].str.contains("validation-v")
            ]
            if rows.empty:
                continue
            row = rows.iloc[0]
            rec = Path(row["meta.record_path"])
            journal = json.loads(rec.read_text(encoding="utf-8"))
            art = rec.parent / journal["artifact_directory"]
            prepared = json.loads((art / "prepared.json").read_text(encoding="utf-8"))
            feats = {
                f: _num(float(row[f])) if f in row and pd.notna(row[f]) else None
                for f in all_needed
            }
            cj = cost_sample[cost_sample.job_id == row["meta.job_id"]]
            expected_cost = float(cost_model.predict(cj)[0]) if len(cj) else None
            cj_4096 = cj.copy()
            if len(cj_4096):
                cj_4096["shots"] = 4096
            expected_cost_4096 = float(cost_model.predict(cj_4096)[0]) if len(cj_4096) else None
            fixtures.append(
                {
                    "provider": "ibm",
                    "compilation": "ibm_isa",
                    "chip": chip,
                    "config": config,
                    "group": (
                        "anchor"
                        if config in {"GHZ3", "GHZ16", "BV9-SINGLE", "SR2", "PE-S5", "M3-4", "VTP-V5-TRIPLE"}
                        else "new"
                        if config in {"IV5-10011", "RV4-D8-S7"}
                        else "extrapolation"
                    ),
                    "dynamic": bool(prepared["dynamic_circuit"]),
                    "twirling": bool(prepared["runtime_options"]["twirling"]["enable_gates"]),
                    "dynamicalDecoupling": bool(prepared["runtime_options"]["dynamical_decoupling"]["enable"]),
                    "logicalQpy": _qpy_b64(art / "logical.qpy"),
                    "isaQpy": _qpy_b64(art / "isa.qpy"),
                    "storedFeatures": feats,
                    "storedDuration": _num(float(row["c.duration_s"])) if pd.notna(row["c.duration_s"]) else None,
                    "expectedQuality": predict_for_row(rows.iloc[[0]], chip, ibm_scopes),
                    "observedBilledSeconds": float(cj["billed_seconds"].iloc[0]) if len(cj) else None,
                    "expectedCostSeconds": expected_cost,
                    "expectedCostSeconds4096": expected_cost_4096,
                }
            )

    # Rigetti Cepheus-1-108Q validation fixtures (portable-basis compilation).
    rigetti_scopes = ("Cepheus-1-108Q", "pooled")
    rig_val = braket_all[
        (braket_all["meta.backend_name"] == "Cepheus-1-108Q")
        & (braket_all["meta.split"] == "validation")
    ]
    for config in RIGETTI_FIXTURE_CONFIGS:
        rows = rig_val[rig_val["meta.config_id"] == config]
        if rows.empty:
            continue
        row = rows.iloc[0]
        rec = _find_braket_record(config, str(row["meta.run_id"]))
        if rec is None:
            continue
        feats = {
            f: _num(float(row[f])) if f in row and pd.notna(row[f]) else None
            for f in all_needed
        }
        fixtures.append(
            {
                "provider": "rigetti",
                "compilation": "portable_basis",
                "chip": "Cepheus-1-108Q",
                "config": config,
                "group": str(row.get("meta.validation_group") or "new"),
                "dynamic": False,
                "twirling": False,
                "dynamicalDecoupling": False,
                "logicalQpy": _qpy_b64(rec / "logical.qpy"),
                "isaQpy": _qpy_b64(rec / "submitted.qpy"),
                "storedFeatures": feats,
                "storedDuration": None,
                "expectedQuality": predict_for_row(rows.iloc[[0]], "Cepheus-1-108Q", rigetti_scopes),
                "observedBilledSeconds": None,
                "expectedCostSeconds": None,
                "expectedCostSeconds4096": None,
            }
        )

    (out / "validation_fixtures.json").write_text(
        json.dumps({"schemaVersion": SCHEMA, "fixtures": fixtures}, separators=(",", ":"), allow_nan=False),
        encoding="utf-8",
    )
    print(f"wrote {len(fixtures)} validation fixtures to {out / 'validation_fixtures.json'}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--qward", type=Path, required=True, help="Path to the qiskit-qward checkout")
    parser.add_argument("--tables", type=Path, default=ROOT / "experiments" / "dataset_out")
    args = parser.parse_args()

    out_models = args.qward / "qward" / "qaqs" / "data" / "models"
    out_golden = args.qward / "tests" / "data" / "qaqs"
    out_models.mkdir(parents=True, exist_ok=True)
    out_golden.mkdir(parents=True, exist_ok=True)
    for stale in out_models.glob("*.json"):
        stale.unlink()

    bundle = load_ml_dataset(args.tables, include_braket_training=True)
    frame = add_chip_indicators(bundle.frame, chip_indicator_columns(bundle.frame))
    manifest_raw = json.loads((MODELS / "models_manifest.json").read_text(encoding="utf-8"))
    manifest = {(m["scope"], m["target"], m["regime"]): m for m in manifest_raw["models"]}
    h1_df = pd.read_csv(MULTI_PROVIDER / "h1_summary.csv")
    h1_lookup = {(str(r["scope"]), str(r["target"])): r for _, r in h1_df.iterrows()}
    val_scores = json.loads(VALIDATION_SNAPSHOT.read_text(encoding="utf-8"))["scores"]

    provenance = {
        "thesisCommit": _git("rev-parse", "HEAD"),
        "modelsManifestSha256": hashlib.sha256((MODELS / "models_manifest.json").read_bytes()).hexdigest(),
        "datasetManifestSha256": hashlib.sha256((args.tables / "dataset_manifest.json").read_bytes()).hexdigest(),
        "braketDatasetSha256": hashlib.sha256((args.tables / BRAKET_TRAINING_TABLE).read_bytes()).hexdigest(),
        "trainingJobs": int(len(frame)),
    }
    golden: dict[str, Any] = {"schemaVersion": SCHEMA, "models": {}}
    quality_bundles: dict[str, dict[str, Any]] = {}

    for scope, regime, provider, compilation in EXPORT_SCOPES:
        sub = _scope_frame(frame, scope)
        for target in TARGETS:
            model_path = MODELS / f"{scope}_{target}_{regime}.joblib"
            artifact = joblib.load(model_path)
            features = list(artifact["features"])
            estimator_json = serialize_estimator(artifact["pipeline"], features)
            mrow = manifest[(scope, target, regime)]
            h1 = h1_lookup.get((scope, target))
            cv_meta = artifact.get("cv_metrics") or {}
            model_id = f"{scope}/{target}"
            quality_bundles[model_id] = artifact

            unseen_cv = {
                "r2": _num(mrow.get("cvR2")),
                "r2CiLow": _num(cv_meta.get("r2CiLow", h1["r2_ci_low"] if h1 is not None else None)),
                "r2CiHigh": _num(cv_meta.get("r2CiHigh", h1["r2_ci_high"] if h1 is not None else None)),
                "mae": _num(mrow.get("cvMae")),
                "h1Verdict": cv_meta.get("h1Verdict", str(h1["h1_verdict"]) if h1 is not None else None),
            }

            payload = {
                "schemaVersion": SCHEMA,
                "id": model_id,
                "scope": scope,
                "regime": regime,
                "chip": scope,
                "provider": provider,
                "compilation": compilation,
                "target": target,
                "targetColumn": artifact["target_column"],
                "modelName": artifact["model_name"],
                "modelLabel": artifact.get("model_label", artifact["model_name"]),
                "features": features,
                "chipIndicators": [f for f in features if f.startswith("chip.")],
                "clip": [float(b) for b in artifact["clip_bounds"]],
                "estimator": estimator_json,
                "card": {
                    "trainedOnJobs": int(artifact.get("total_rows", len(sub))),
                    "unseenCircuitValidation": unseen_cv,
                    "prospectiveValidation": _prospective_cards(val_scores, scope, regime, target),
                    "trainingRange": _training_range(sub, features + EXTRA_RANGE),
                    "provenance": provenance,
                },
            }
            (out_models / f"{scope}_{target}.json").write_text(
                json.dumps(payload, separators=(",", ":"), allow_nan=False),
                encoding="utf-8",
            )

            X = _rows(sub, features, GOLDEN_ROWS, seed=11)
            raw = np.asarray(artifact["pipeline"].predict(X), dtype=float)
            golden["models"][model_id] = {
                "features": features,
                "rows": [[_num(float(v)) for v in r] for r in X.to_numpy()],
                "raw": raw.tolist(),
                "clipped": np.clip(raw, *artifact["clip_bounds"]).tolist(),
            }

    # ---- IBM execution-cost model + AWS Braket fixed tariff
    saved = joblib.load(COST / "cost_model.joblib")
    cost_model = saved["pipeline"]
    phys = cost_model.physical_
    snapshot = json.loads(COST_SNAPSHOT.read_text(encoding="utf-8"))
    data = cost.cost_frame(args.tables)
    train = data[~data["validation"]]
    shots_seen = [int(s) for s in np.asarray(cost_model.shots_seen_).tolist()]
    cost_features = list(saved["features"])

    cost_payload = {
        "schemaVersion": SCHEMA,
        "id": "cost/billed_seconds",
        "kind": "cost_hybrid",
        "chip": "all",
        "target": "billed_seconds",
        "features": cost_features,
        "shotsSeen": shots_seen,
        "secondsPerRu": float(cost.SECONDS_PER_RU),
        "ibmRule": {
            "overheadSeconds": float(cost.IBM_OVERHEAD_S),
            "perExecutionSeconds": float(cost.IBM_PER_EXECUTION_S),
        },
        "physical": {
            "overheadSeconds": float(phys.overhead_),
            "twirlingOverheadSeconds": float(phys.overhead_twirling_),
            "durationFillSeconds": float(phys.duration_fill_),
            "perShotFallback": float(phys.shot_coef_[0]),
            "durationSlope": float(phys.shot_coef_[1]),
            "twirlingDurationSlope": float(phys.shot_coef_[2]),
            "twirlingPerShotSeconds": float(phys.shot_coef_[3]),
            "perShotByChip": {str(k): float(v) for k, v in phys.chip_per_shot_.items()},
        },
        "preprocessing": {"imputer": [float(x) for x in cost_model.imputer_.statistics_.tolist()]},
        "estimator": serialize_estimator(cost_model.residual_, cost_features),
        "braket": AWS_BRAKET_PRICING,
        "card": {
            "trainedOnJobs": int(saved["trained_jobs"]),
            "unseenCircuitValidation": snapshot["unseenCircuit"]["metrics"][snapshot["primaryModel"]],
            "newRunValidation": snapshot["newRun"][snapshot["primaryModel"]],
            "ibmRuleOfThumbNewRun": snapshot["newRun"]["IBM rule of thumb"]["all"],
            "trainingRange": _training_range(train, [f for f in cost_features if f in train.columns]),
            "physicalTerms": saved["physical_terms"],
            "provenance": provenance,
        },
    }
    (out_models / "cost_billed_seconds.json").write_text(
        json.dumps(cost_payload, separators=(",", ":"), allow_nan=False),
        encoding="utf-8",
    )

    # Golden rows across all chips (Fez, Kingston, Marrakesh) + unseen chip + 4096-shot extrapolation.
    sample = data.sample(n=min(GOLDEN_ROWS, len(data)), random_state=11).copy()
    sample_4096 = sample.copy()
    sample_4096["shots"] = 4096
    sample_unseen = sample.head(5).copy()
    sample_unseen[cost.CHIP] = "ibm_unseen_test"
    X_cost = sample[cost_features]
    golden["models"]["cost/billed_seconds"] = {
        "features": cost_features,
        "chips": sample[cost.CHIP].astype(str).tolist(),
        "rows": [[_num(float(v)) for v in r] for r in X_cost.to_numpy(dtype=float)],
        "raw": cost_model.predict(sample).tolist(),
        "physical": cost_model.physical_.predict(sample).tolist(),
        "circuitSeconds": cost_model.physical_.predict_circuit_seconds(sample).tolist(),
        "raw4096": cost_model.predict(sample_4096).tolist(),
        "physical4096": cost_model.physical_.predict(sample_4096).tolist(),
        "unseenRows": [[_num(float(v)) for v in r] for r in sample_unseen[cost_features].to_numpy(dtype=float)],
        "unseenRaw": cost_model.predict(sample_unseen).tolist(),
    }
    (out_golden / "golden_models.json").write_text(
        json.dumps(golden, separators=(",", ":"), allow_nan=False),
        encoding="utf-8",
    )

    ibm_all = load_ml_dataset(args.tables, include_validation=True).frame
    braket_raw = pd.read_csv(args.tables / BRAKET_TRAINING_TABLE, low_memory=False)
    from experiments.ml_dataset import _align_submitted_circuit_features  # noqa: E402

    braket_all = _align_submitted_circuit_features(braket_raw)
    _write_fixtures(
        args,
        ibm_all=ibm_all,
        braket_all=braket_all,
        out=out_golden,
        cost_model=cost_model,
        cost_saved=saved,
        quality_bundles=quality_bundles,
    )

    sizes = sum(p.stat().st_size for p in out_models.glob("*.json"))
    print(f"wrote {len(list(out_models.glob('*.json')))} models ({sizes / 1e6:.2f} MB) to {out_models}")
    print(f"wrote golden parity data to {out_golden / 'golden_models.json'}")


if __name__ == "__main__":
    main()
