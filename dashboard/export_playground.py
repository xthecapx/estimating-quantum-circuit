"""Export fitted QAQS quality & cost models as compact JSON for pure-JS browser inference.

Reads the fitted scikit-learn / XGBoost / LightGBM / SVR / Stacking / HybridCostModel
``.joblib`` artifacts under ``report/ml_estimation/`` and writes browser-ready JSON under
``dashboard/experiments/playground/`` plus a unit-test parity fixture verifying that the
serialized representation reproduces Python predictions to ``< 1e-5``.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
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

from experiments.aws_campaign import DEVICE_ARN as RIGETTI_ARN, IONQ_ENTERPRISE_ARN, SHOT_PRICES
from experiments.footprint_analysis import feature_category, feature_label
from experiments.ml_dataset import ALL_TARGETS, add_chip_indicators, chip_indicator_columns, load_ml_dataset
from experiments.qaqs_cost import (
    CHIP,
    FEATURES as COST_FEATURES,
    IBM_OVERHEAD_S,
    IBM_PER_EXECUTION_S,
    SECONDS_PER_RU,
    TARGET as COST_TARGET,
    cost_frame,
)

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TABLES = ROOT / "experiments" / "dataset_out"
DEFAULT_MODELS_DIR = ROOT / "report" / "ml_estimation" / "multi_provider" / "models"
DEFAULT_COST_MODEL = ROOT / "report" / "ml_estimation" / "cost" / "cost_model.joblib"
DEFAULT_OUT = ROOT / "dashboard" / "experiments" / "playground"
PARITY_FIXTURE = ROOT / "dashboard" / "tests" / "unit" / "playground_parity.json"

SCHEMA_VERSION = 1

# Scopes exposed in the Playground: per-chip models + IBM shared pool + multi-provider pooled.
PLAYGROUND_SCOPES: list[tuple[str, str, str]] = [
    ("ibm_fez", "circuit_only", "IBM Fez"),
    ("ibm_kingston", "circuit_only", "IBM Kingston"),
    ("Cepheus-1-108Q", "circuit_only", "Rigetti Cepheus-1-108Q"),
    ("Forte-Enterprise-1", "circuit_only", "IonQ Forte-Enterprise-1"),
    ("provider_ibm", "circuit_only", "IBM shared model (unseen IBM chips)"),
    ("pooled", "circuit_chip", "All QPUs pooled (cross-chip)"),
]

AWS_BRAKET_PRICING = {
    "pricingUrl": "https://aws.amazon.com/braket/pricing/",
    "taskUsd": 0.30,
    "devices": [
        {
            "id": "Cepheus-1-108Q",
            "name": "Rigetti Cepheus-1-108Q",
            "provider": "Rigetti",
            "region": "us-west-1",
            "taskUsd": 0.30,
            "shotUsd": float(SHOT_PRICES[RIGETTI_ARN]),
            "defaultShots": 1024,
        },
        {
            "id": "Forte-Enterprise-1",
            "name": "IonQ Forte-Enterprise-1",
            "provider": "IonQ",
            "region": "us-east-1",
            "taskUsd": 0.30,
            "shotUsd": float(SHOT_PRICES[IONQ_ENTERPRISE_ARN]),
            "defaultShots": 100,
        },
    ],
}


def _round(v: float, digits: int = 7) -> float:
    f = float(v)
    if not math.isfinite(f):
        return 0.0
    if f == 0.0:
        return 0.0
    return float(f"{f:.{digits}g}")


def _round_list(arr: Any, digits: int = 7) -> list[float]:
    return [_round(x, digits) for x in arr]


def _serialize_sklearn_tree(tree_est: DecisionTreeRegressor) -> dict[str, Any]:
    t = tree_est.tree_
    return {
        "feature": [int(x) for x in t.feature.tolist()],
        "threshold": _round_list(t.threshold.tolist(), 8),
        "left": [int(x) for x in t.children_left.tolist()],
        "right": [int(x) for x in t.children_right.tolist()],
        "value": _round_list(t.value[:, 0, 0].tolist(), 8),
    }


def _serialize_lgbm_tree(node: dict[str, Any]) -> dict[str, Any]:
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
            value.append(_round(cur["leaf_value"], 8))
            return idx
        feature.append(int(cur["split_feature"]))
        threshold.append(_round(cur["threshold"], 8))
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


def _serialize_xgb_tree(node: dict[str, Any], feat_map: dict[str, int]) -> dict[str, Any]:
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
            value.append(_round(cur["leaf"], 8))
            return idx
        split = str(cur["split"])
        fidx = feat_map[split] if split in feat_map else int(split[1:])
        feature.append(fidx)
        threshold.append(_round(float(np.float32(cur["split_condition"])), 9))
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
    if isinstance(est, Pipeline):
        return {
            "kind": "pipeline",
            "steps": [serialize_estimator(step, features) for _, step in est.steps],
        }
    if isinstance(est, SimpleImputer):
        return {
            "kind": "imputer",
            "medians": _round_list(est.statistics_.tolist(), 8),
        }
    if isinstance(est, StandardScaler):
        return {
            "kind": "scaler",
            "mean": _round_list(est.mean_.tolist(), 8),
            "scale": _round_list(est.scale_.tolist(), 8),
        }
    if isinstance(est, (Ridge, RidgeCV)):
        return {
            "kind": "ridge",
            "intercept": _round(float(est.intercept_), 8),
            "coef": _round_list(np.asarray(est.coef_, dtype=float).ravel().tolist(), 8),
        }
    if isinstance(est, SVR):
        if est.kernel != "rbf":
            raise ValueError(f"Unsupported SVR kernel: {est.kernel}")
        return {
            "kind": "svr",
            "intercept": _round(float(est.intercept_[0]), 8),
            "gamma": _round(float(est._gamma), 10),
            "dualCoef": _round_list(est.dual_coef_[0].tolist(), 8),
            "sv": [_round_list(row, 8) for row in est.support_vectors_.tolist()],
        }
    if isinstance(est, DecisionTreeRegressor):
        return {"kind": "tree", **_serialize_sklearn_tree(est)}
    if isinstance(est, RandomForestRegressor):
        return {
            "kind": "rf",
            "trees": [_serialize_sklearn_tree(t) for t in est.estimators_],
        }
    if isinstance(est, GradientBoostingRegressor):
        init_val = float(np.asarray(est.init_.constant_, dtype=float).ravel()[0])
        return {
            "kind": "gbr",
            "init": _round(init_val, 8),
            "lr": _round(float(est.learning_rate), 8),
            "trees": [_serialize_sklearn_tree(t[0]) for t in est.estimators_],
        }
    if isinstance(est, LGBMRegressor):
        model_dump = est.booster_.dump_model()
        return {
            "kind": "lgbm",
            "trees": [_serialize_lgbm_tree(ti["tree_structure"]) for ti in model_dump["tree_info"]],
        }
    if isinstance(est, XGBRegressor):
        booster = est.get_booster()
        cfg = json.loads(booster.save_config())
        raw_base = str(cfg["learner"]["learner_model_param"]["base_score"]).strip("[] ")
        base_score = float(raw_base)
        feat_map = {name: idx for idx, name in enumerate(features or [])}
        dumps = booster.get_dump(dump_format="json")
        return {
            "kind": "xgb",
            "baseScore": _round(base_score, 8),
            "trees": [_serialize_xgb_tree(json.loads(d), feat_map) for d in dumps],
        }
    if isinstance(est, StackingRegressor):
        return {
            "kind": "stacking",
            "estimators": [serialize_estimator(sub, features) for sub in est.estimators_],
            "final": serialize_estimator(est.final_estimator_),
        }
    raise TypeError(f"Unsupported estimator for JS export: {type(est).__name__}")


# ------------------------------------------------------------------ reference evaluator (matches TS)


def _eval_sklearn_tree(tree: dict[str, Any], x: list[float]) -> float:
    node = 0
    feat = tree["feature"]
    thr = tree["threshold"]
    left = tree["left"]
    right = tree["right"]
    val = tree["value"]
    while feat[node] >= 0:
        v = float(np.float32(x[feat[node]]))
        node = left[node] if v <= thr[node] else right[node]
    return float(val[node])


def _eval_lgbm_tree(tree: dict[str, Any], x: list[float]) -> float:
    node = 0
    feat = tree["feature"]
    thr = tree["threshold"]
    left = tree["left"]
    right = tree["right"]
    dleft = tree["defaultLeft"]
    val = tree["value"]
    while feat[node] >= 0:
        v = x[feat[node]]
        if v is None or math.isnan(v):
            node = left[node] if dleft[node] else right[node]
        else:
            node = left[node] if v <= thr[node] else right[node]
    return float(val[node])


def _eval_xgb_tree(tree: dict[str, Any], x: list[float]) -> float:
    node = 0
    feat = tree["feature"]
    thr = tree["threshold"]
    yes = tree["yes"]
    no = tree["no"]
    missing = tree["missing"]
    val = tree["value"]
    while feat[node] >= 0:
        v = x[feat[node]]
        if v is None or math.isnan(v):
            node = missing[node]
        else:
            v32 = float(np.float32(v))
            t32 = float(np.float32(thr[node]))
            node = yes[node] if v32 < t32 else no[node]
    return float(val[node])


def eval_serialized(node: dict[str, Any], x: list[float]) -> float:
    kind = node["kind"]
    if kind == "pipeline":
        cur = list(x)
        for step in node["steps"]:
            sk = step["kind"]
            if sk == "imputer":
                med = step["medians"]
                cur = [med[i] if (v is None or math.isnan(v)) else float(v) for i, v in enumerate(cur)]
            elif sk == "scaler":
                mean, scale = step["mean"], step["scale"]
                cur = [(v - mean[i]) / scale[i] if scale[i] != 0 else 0.0 for i, v in enumerate(cur)]
            else:
                return eval_serialized(step, cur)
        raise ValueError("Pipeline ended without estimator")
    if kind == "ridge":
        return float(node["intercept"] + sum(c * v for c, v in zip(node["coef"], x)))
    if kind == "svr":
        gamma = node["gamma"]
        total = float(node["intercept"])
        for dc, sv in zip(node["dualCoef"], node["sv"]):
            dist2 = sum((a - b) * (a - b) for a, b in zip(x, sv))
            total += dc * math.exp(-gamma * dist2)
        return total
    if kind == "tree":
        return _eval_sklearn_tree(node, x)
    if kind == "rf":
        trees = node["trees"]
        return sum(_eval_sklearn_tree(t, x) for t in trees) / len(trees)
    if kind == "gbr":
        return float(node["init"] + node["lr"] * sum(_eval_sklearn_tree(t, x) for t in node["trees"]))
    if kind == "lgbm":
        return float(sum(_eval_lgbm_tree(t, x) for t in node["trees"]))
    if kind == "xgb":
        return float(node["baseScore"] + sum(_eval_xgb_tree(t, x) for t in node["trees"]))
    if kind == "stacking":
        meta_x = [eval_serialized(sub, x) for sub in node["estimators"]]
        return eval_serialized(node["final"], meta_x)
    raise ValueError(f"Unknown serialized kind: {kind}")


def _feature_stats(frame: pd.DataFrame, col: str) -> dict[str, Any]:
    vals = pd.to_numeric(frame[col], errors="coerce").dropna().to_numpy(dtype=float) if col in frame.columns else np.array([0.0])
    if len(vals) == 0:
        vals = np.array([0.0])
    is_int = bool(np.all(np.abs(vals - np.round(vals)) < 1e-6)) and not col.startswith("chip.")
    return {
        "feature": col,
        "label": feature_label(col),
        "category": feature_category(col),
        "isChipIndicator": col.startswith("chip."),
        "integer": is_int,
        "min": _round(float(np.min(vals)), 5),
        "p10": _round(float(np.percentile(vals, 10)), 5),
        "median": _round(float(np.median(vals)), 5),
        "p90": _round(float(np.percentile(vals, 90)), 5),
        "max": _round(float(np.max(vals)), 5),
    }


def _scope_frame(full: pd.DataFrame, scope: str) -> pd.DataFrame:
    if scope == "pooled":
        return full
    if scope == "provider_ibm":
        return full[full["meta.provider"] == "ibm"]
    return full[full["meta.backend_name"] == scope]


ALGO_HUMAN_NAMES: dict[str, str] = {
    "BERNSTEIN-VAZIRANI": "Bernstein–Vazirani",
    "PHASE-ESTIMATION": "Phase estimation",
    "RANDOM-VOLUMETRIC": "Random volumetric",
    "VTP": "vTP",
    "GROVER": "Grover",
    "GHZ": "GHZ state",
    "QFT": "QFT",
    "SHOR": "Shor",
}


def _human_preset_label(algo: str, width: int, desc: str | None) -> str:
    name = ALGO_HUMAN_NAMES.get(algo, algo)
    clean_desc = (desc or "").strip()
    if clean_desc and clean_desc.lower() != "nan":
        return f"{name} · {clean_desc}"
    return f"{name} · {width} qubits"


def _pick_presets(frame: pd.DataFrame, needed_features: list[str], limit: int = 8) -> list[dict[str, Any]]:
    """Pick representative real benchmark configurations (one per algorithm) as clickable presets."""
    target_cols = {k: col for k, (col, _label, _higher) in ALL_TARGETS.items()}
    grouped = frame.groupby(["meta.algorithm", "meta.config_id"], dropna=True)
    candidates: list[dict[str, Any]] = []
    for (algo, cfg), grp in grouped:
        width = float(pd.to_numeric(grp["a.num_qubits"], errors="coerce").median()) if "a.num_qubits" in grp else 0.0
        gates = float(pd.to_numeric(grp["b.two_qubit_gates"], errors="coerce").median()) if "b.two_qubit_gates" in grp else 0.0
        backend = str(grp["meta.backend_name"].mode().iloc[0])
        desc = str(grp["config.description"].dropna().iloc[0]) if "config.description" in grp and grp["config.description"].notna().any() else ""
        values: dict[str, float | None] = {}
        for feat in needed_features:
            if feat.startswith("chip."):
                continue
            if feat in grp.columns:
                s = pd.to_numeric(grp[feat], errors="coerce").dropna()
                values[feat] = _round(float(s.median()), 6) if len(s) else None
            else:
                values[feat] = None
        observed: dict[str, float | None] = {}
        for tkey, tcol in target_cols.items():
            if tcol in grp.columns:
                s = pd.to_numeric(grp[tcol], errors="coerce").dropna()
                observed[tkey] = _round(float(s.mean()), 4) if len(s) else None
        candidates.append({
            "id": f"{algo}:{cfg}",
            "algorithm": str(algo),
            "config": str(cfg),
            "label": _human_preset_label(str(algo), int(round(width)), desc),
            "backend": backend,
            "width": int(round(width)),
            "twoQubitGates": int(round(gates)),
            "values": values,
            "observed": observed,
        })
    # Pick a mid-size preset from each algorithm so presets span the benchmark suite cleanly.
    by_algo: dict[str, list[dict[str, Any]]] = {}
    for c in candidates:
        by_algo.setdefault(c["algorithm"], []).append(c)
    order = ["BERNSTEIN-VAZIRANI", "QFT", "GHZ", "GROVER", "VTP", "PHASE-ESTIMATION", "RANDOM-VOLUMETRIC", "SHOR"]
    presets: list[dict[str, Any]] = []
    for algo in order:
        items = sorted(by_algo.get(algo, []), key=lambda r: (r["width"], r["twoQubitGates"], r["config"]))
        if not items:
            continue
        presets.append(items[len(items) // 2])
        if len(presets) >= limit:
            break
    return presets


def export_playground(
    tables: Path = DEFAULT_TABLES,
    models_dir: Path = DEFAULT_MODELS_DIR,
    cost_model_path: Path = DEFAULT_COST_MODEL,
    out_dir: Path = DEFAULT_OUT,
    parity_fixture_path: Path = PARITY_FIXTURE,
) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    for stale in out_dir.glob("*.json"):
        stale.unlink()

    bundle = load_ml_dataset(tables, include_braket_training=True)
    full = add_chip_indicators(bundle.frame, chip_indicator_columns(bundle.frame))
    manifest_path = tables / "dataset_manifest.json"
    manifest_hash = hashlib.sha256(manifest_path.read_bytes()).hexdigest()

    parity_cases: list[dict[str, Any]] = []
    seen_kinds: set[str] = set()
    scopes_meta: list[dict[str, Any]] = []

    for scope, regime, scope_label in PLAYGROUND_SCOPES:
        sub = _scope_frame(full, scope)
        needed_features: list[str] = []
        target_entries: dict[str, dict[str, Any]] = {}

        for target_key in ALL_TARGETS:
            joblib_path = models_dir / f"{scope}_{target_key}_{regime}.joblib"
            if not joblib_path.is_file():
                continue
            artifact = joblib.load(joblib_path)
            features = list(artifact["features"])
            for f in features:
                if f not in needed_features:
                    needed_features.append(f)
            pipe: Pipeline = artifact["pipeline"]
            clip_bounds = [float(b) for b in artifact.get("clip_bounds", (0.0, 1.0))]
            js_model = serialize_estimator(pipe, features)

            # Verify exact numerical parity on up to 15 real rows from this scope.
            sample_df = sub.head(15).copy()
            for f in features:
                if f not in sample_df.columns:
                    sample_df[f] = np.nan
            X_df = sample_df[features].apply(pd.to_numeric, errors="coerce")
            py_preds = np.clip(pipe.predict(X_df), clip_bounds[0], clip_bounds[1])
            max_diff = 0.0
            for idx in range(len(X_df)):
                row_vals = [float(v) if pd.notna(v) else float("nan") for v in X_df.iloc[idx].tolist()]
                js_pred = max(clip_bounds[0], min(clip_bounds[1], eval_serialized(js_model, row_vals)))
                diff = abs(js_pred - float(py_preds[idx]))
                max_diff = max(max_diff, diff)
            if max_diff > 1e-4:
                raise RuntimeError(f"Parity mismatch for {joblib_path.name}: max_diff={max_diff:.6g}")

            final_kind = js_model["steps"][-1]["kind"]
            if final_kind not in seen_kinds:
                seen_kinds.add(final_kind)
                row0 = [None if pd.isna(v) else float(v) for v in X_df.iloc[0].tolist()]
                parity_cases.append({
                    "name": f"{scope}_{target_key}_{regime}",
                    "estimatorKind": final_kind,
                    "features": features,
                    "clipBounds": clip_bounds,
                    "model": js_model,
                    "input": row0,
                    "expected": float(py_preds[0]),
                })

            model_filename = f"model_{scope}_{target_key}_{regime}.json"
            model_payload = {
                "schemaVersion": SCHEMA_VERSION,
                "scope": scope,
                "target": target_key,
                "regime": regime,
                "modelName": artifact.get("model_name", ""),
                "modelLabel": artifact.get("model_label", ""),
                "features": features,
                "chipIndicators": [f for f in features if f.startswith("chip.")],
                "clipBounds": clip_bounds,
                "cv": artifact.get("cv_metrics") or {},
                "trainRows": int(artifact.get("train_rows", len(sub))),
                "model": js_model,
                "parityMaxDiff": _round(max_diff, 4),
            }
            (out_dir / model_filename).write_text(
                json.dumps(model_payload, separators=(",", ":"), allow_nan=False),
                encoding="utf-8",
            )
            cv = artifact.get("cv_metrics") or {}
            target_entries[target_key] = {
                "file": model_filename,
                "modelName": artifact.get("model_name", ""),
                "modelLabel": artifact.get("model_label", ""),
                "featureCount": len([f for f in features if not f.startswith("chip.")]),
                "cvR2": cv.get("r2"),
                "cvMae": cv.get("mae"),
                "h1Verdict": cv.get("h1Verdict"),
            }

        scopes_meta.append({
            "scope": scope,
            "regime": regime,
            "label": scope_label,
            "trainJobs": int(len(sub)),
            "hasChipSelector": regime == "circuit_chip",
            "chips": ["ibm_fez", "ibm_kingston", "Cepheus-1-108Q", "Forte-Enterprise-1"] if regime == "circuit_chip" else [],
            "features": [_feature_stats(sub, f) for f in needed_features if not f.startswith("chip.")],
            "presets": _pick_presets(sub, needed_features),
            "targets": target_entries,
        })

    # Export IBM HybridCostModel + verify parity.
    cost_artifact = joblib.load(cost_model_path)
    cost_pipe = cost_artifact["pipeline"]
    phys = cost_pipe.physical_
    cost_features = list(cost_artifact["features"])
    residual_js = serialize_estimator(cost_pipe.residual_, cost_features)
    imputer_medians = _round_list(cost_pipe.imputer_.statistics_.tolist(), 8)
    shots_seen = [int(s) for s in np.asarray(cost_pipe.shots_seen_).tolist()]

    # Verify cost model parity on real IBM rows (both at 1024 shots and extrapolated 4096 shots).
    ibm_df = cost_frame(tables)
    sample_cost = ibm_df.dropna(subset=["duration_s"]).head(15).copy()
    py_cost_1024 = cost_pipe.predict(sample_cost)
    sample_4096 = sample_cost.copy()
    sample_4096["shots"] = 4096
    py_cost_4096 = cost_pipe.predict(sample_4096)

    def eval_cost_row(row: pd.Series) -> float:
        chip = str(row[CHIP])
        dur = float(row["duration_s"]) if pd.notna(row["duration_s"]) else float(phys.duration_fill_)
        tw = float(row["twirling"])
        shots = float(row["shots"])
        a_chip = float(phys.chip_per_shot_.get(chip, phys.shot_coef_[0]))
        b, c, d = [float(v) for v in phys.shot_coef_[1:]]
        per_shot = a_chip + b * dur + c * dur * tw + d * tw
        physical_s = float(phys.overhead_) + float(phys.overhead_twirling_) * tw + shots * per_shot
        if int(round(shots)) in shots_seen:
            raw_x = [
                imputer_medians[i] if pd.isna(row[f]) else float(row[f])
                for i, f in enumerate(cost_features)
            ]
            resid = eval_serialized(residual_js, raw_x)
        else:
            resid = 0.0
        return physical_s + resid

    max_cost_diff = 0.0
    for idx in range(len(sample_cost)):
        max_cost_diff = max(max_cost_diff, abs(eval_cost_row(sample_cost.iloc[idx]) - float(py_cost_1024[idx])))
        max_cost_diff = max(max_cost_diff, abs(eval_cost_row(sample_4096.iloc[idx]) - float(py_cost_4096[idx])))
    if max_cost_diff > 1e-4:
        raise RuntimeError(f"Cost model parity mismatch: max_diff={max_cost_diff:.6g}")

    # Pick 6 realistic IBM circuit presets for the cost calculator.
    cost_presets: list[dict[str, Any]] = []
    seen_algos: set[str] = set()
    for _, grp in ibm_df.dropna(subset=["duration_s"]).groupby(["algorithm", "config_id"]):
        algo = str(grp["algorithm"].iloc[0])
        if algo in seen_algos:
            continue
        seen_algos.add(algo)
        r = grp.iloc[0]
        n_q = int(round(float(r["b.QiskitMetrics.basic_metrics.num_qubits"])))
        cost_presets.append({
            "id": str(r["config_id"]),
            "label": f"{ALGO_HUMAN_NAMES.get(algo, algo)} · {n_q} qubits ({int(round(float(r['b.two_qubit_gates'])))} two-qubit gates)",
            "chip": str(r[CHIP]),
            "shots": int(r["shots"]),
            "durationUs": _round(float(r["duration_s"]) * 1e6, 4),
            "twirling": int(r["twirling"]),
            "dynamic": int(r["dynamic"]),
            "dynamicalDecoupling": int(r["dynamical_decoupling"]),
            "depth": int(round(float(r["b.depth"]))),
            "twoQubitGates": int(round(float(r["b.two_qubit_gates"]))),
            "twoQubitDepth": int(round(float(r["b.two_qubit_depth"]))),
            "size": int(round(float(r["b.size"]))),
            "numQubits": int(round(float(r["b.QiskitMetrics.basic_metrics.num_qubits"]))),
            "measures": int(round(float(r["b.count_ops.measure"]))),
            "observedSeconds": _round(float(r[COST_TARGET]), 3) if pd.notna(r.get(COST_TARGET)) else None,
        })
        if len(cost_presets) >= 6:
            break

    cost_payload = {
        "schemaVersion": SCHEMA_VERSION,
        "features": cost_features,
        "shotsSeen": shots_seen,
        "secondsPerRu": SECONDS_PER_RU,
        "ibmRule": {
            "overheadSeconds": IBM_OVERHEAD_S,
            "perExecutionSeconds": IBM_PER_EXECUTION_S,
        },
        "physical": {
            "overheadSeconds": _round(float(phys.overhead_), 8),
            "twirlingOverheadSeconds": _round(float(phys.overhead_twirling_), 8),
            "durationFillSeconds": _round(float(phys.duration_fill_), 10),
            "perShotFallback": _round(float(phys.shot_coef_[0]), 10),
            "durationSlope": _round(float(phys.shot_coef_[1]), 8),
            "twirlingDurationSlope": _round(float(phys.shot_coef_[2]), 8),
            "twirlingPerShotSeconds": _round(float(phys.shot_coef_[3]), 10),
            "perShotByChip": {k: _round(float(v), 10) for k, v in phys.chip_per_shot_.items()},
        },
        "imputerMedians": imputer_medians,
        "residual": residual_js,
        "presets": cost_presets,
        "braket": AWS_BRAKET_PRICING,
        "parityMaxDiff": _round(max_cost_diff, 4),
    }
    (out_dir / "cost_model.json").write_text(
        json.dumps(cost_payload, separators=(",", ":"), allow_nan=False),
        encoding="utf-8",
    )

    # Save parity fixture for Vitest (one real fitted model per estimator kind + cost model).
    row_c = sample_cost.iloc[0]
    cost_parity_input = {
        "chip": str(row_c[CHIP]),
        "shots": int(row_c["shots"]),
        "durationUs": float(row_c["duration_s"]) * 1e6,
        "twirling": int(row_c["twirling"]),
        "dynamic": int(row_c["dynamic"]),
        "dynamicalDecoupling": int(row_c["dynamical_decoupling"]),
        "depth": float(row_c["b.depth"]),
        "twoQubitGates": float(row_c["b.two_qubit_gates"]),
        "twoQubitDepth": float(row_c["b.two_qubit_depth"]),
        "size": float(row_c["b.size"]),
        "numQubits": float(row_c["b.QiskitMetrics.basic_metrics.num_qubits"]),
        "measures": float(row_c["b.count_ops.measure"]),
    }
    parity_fixture = {
        "qualityCases": parity_cases,
        "costCase": {
            "model": cost_payload,
            "input1024": cost_parity_input,
            "expected1024": float(py_cost_1024[0]),
            "input4096": {**cost_parity_input, "shots": 4096},
            "expected4096": float(py_cost_4096[0]),
        },
    }
    parity_fixture_path.write_text(
        json.dumps(parity_fixture, separators=(",", ":"), allow_nan=False),
        encoding="utf-8",
    )

    manifest = {
        "schemaVersion": SCHEMA_VERSION,
        "manifestHash": manifest_hash,
        "scopes": scopes_meta,
        "costModelFile": "cost_model.json",
    }
    (out_dir / "manifest.json").write_text(
        json.dumps(manifest, separators=(",", ":"), allow_nan=False),
        encoding="utf-8",
    )
    print(
        f"Exported {sum(len(s['targets']) for s in scopes_meta)} quality models + IBM HybridCostModel "
        f"(max cost parity diff={max_cost_diff:.2e}) to {out_dir}"
    )
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tables", type=Path, default=DEFAULT_TABLES)
    parser.add_argument("--models-dir", type=Path, default=DEFAULT_MODELS_DIR)
    parser.add_argument("--cost-model", type=Path, default=DEFAULT_COST_MODEL)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    export_playground(args.tables, args.models_dir, args.cost_model, args.out_dir)
