"""Score fitted development models on completed jobs reserved from fitting."""

from pathlib import Path
from datetime import datetime, timezone
import json

import joblib
import numpy as np
import pandas as pd

from experiments.ml_dataset import (
    ALL_TARGETS, BRAKET_TRAINING_TABLE, IONQ_TRAINING_TABLE, DatasetBundle, add_chip_indicators,
    headline_mask, load_ml_dataset,
)
from experiments.qaqs_models import evaluate_predictions, _clean_json


def score_development_holdouts(tables: Path, training: DatasetBundle, snapshots: dict, report_dir: Path):
    primary = load_ml_dataset(tables, include_validation=True)
    frames = [primary.frame.loc[primary.frame["meta.campaign_role"].eq("validation")]]
    inputs = dict(primary.inputs)
    if BRAKET_TRAINING_TABLE in training.inputs:
        braket = load_ml_dataset((tables / BRAKET_TRAINING_TABLE).parent, include_validation=True)
        inputs[BRAKET_TRAINING_TABLE] = braket.inputs["dataset.csv"]
        if IONQ_TRAINING_TABLE in training.inputs:
            ionq = load_ml_dataset((tables / IONQ_TRAINING_TABLE).parent, include_validation=True)
            inputs[IONQ_TRAINING_TABLE] = ionq.inputs["dataset.csv"]
            # Rigetti held-out splits + all archived Forte-1 tasks (unseen chip) + Enterprise validation.
            frames.append(
                braket.frame.loc[
                    braket.frame["meta.backend_name"].eq("Forte-1")
                    | braket.frame["meta.split"].isin(["test", "validation"])
                ]
            )
            frames.append(ionq.frame.loc[ionq.frame["meta.split"].eq("validation")])
        else:
            frames.append(braket.frame.loc[braket.frame["meta.split"].isin(["test", "validation"])])
    if inputs != training.inputs:
        raise ValueError("The measurement export changed after training")
    held = pd.concat(frames, ignore_index=True)
    job_key = ["meta.backend_name", "meta.job_id"]
    if held.duplicated(job_key).any() or not held[job_key].merge(training.frame[job_key]).empty:
        raise ValueError("Held-out jobs must be unique and disjoint from training jobs")

    payload = {
        "schemaVersion": 1, "backend": "current", "manifestHash": training.manifest_hash,
        "inputs": inputs, "groups": ["new", "anchor", "extrapolation"],
        "chips": [], "scores": [], "points": [],
        "evaluatedAt": datetime.now(timezone.utc).isoformat(),
    }
    for chip, jobs in held.groupby("meta.backend_name"):
        payload["chips"].append({
            "backend": chip, "qpu": "seen" if chip in training.frame["meta.backend_name"].values else "unseen",
            "campaignId": ", ".join(sorted(jobs["meta.campaign_id"].unique())),
            "configs": jobs["meta.config_id"].nunique(), "jobs": len(jobs),
            "executedFrom": str(jobs["g.finished_at"].min()), "executedTo": str(jobs["g.finished_at"].max()),
            "trainingChips": sorted(training.frame["meta.backend_name"].unique()),
        })
    trained_chips = set(training.frame["meta.backend_name"].unique())
    provider_chip_counts = training.frame.groupby("meta.provider")["meta.backend_name"].nunique().to_dict()
    for scope, snapshot in snapshots.items():
        if snapshot["inputs"] != inputs:
            raise ValueError(f"Training snapshot and evaluation inputs differ for {scope}")
        eligible = held
        if scope.startswith("provider_"):
            eligible = held[held["meta.provider"].isin(snapshot["providersIncluded"])]
        elif scope != "pooled":
            # A one-chip provider acts as its provider scope, so it also evaluates unseen chips from that provider.
            provs = snapshot.get("providersIncluded", [])
            sole_chip_provider = len(provs) == 1 and provider_chip_counts.get(provs[0], 0) == 1
            if sole_chip_provider:
                eligible = held[
                    held["meta.backend_name"].eq(scope)
                    | (held["meta.provider"].isin(provs) & ~held["meta.backend_name"].isin(trained_chips))
                ]
            else:
                eligible = held[held["meta.backend_name"].eq(scope)]
        trained = training.frame[training.frame["meta.backend_name"].isin(snapshot["backendsIncluded"])]
        seen = set(trained["meta.config_id"])
        for key, target in snapshot["targets"].items():
            scores = target["developmentValidation"] = {}
            column = ALL_TARGETS[key][0]
            if column not in eligible or eligible.empty:
                continue
            rows = eligible.loc[headline_mask(eligible, key) & np.isfinite(eligible[column])]
            for regime, info in target["savedModels"].items():
                if rows.empty:
                    continue
                artifact = joblib.load(report_dir / info["path"])
                features = artifact["features"]
                if artifact["scope"] != scope or artifact["target"] != key or artifact["regime"] != regime or features != info["features"]:
                    raise ValueError(f"Saved model does not match {scope}/{key}/{regime}")
                x = add_chip_indicators(rows.copy(), features).reindex(columns=features)
                predictions = np.clip(artifact["pipeline"].predict(x), 0.0, 1.0)
                scored = rows[["meta.backend_name", "period", "meta.config_id", "meta.algorithm", "a.num_qubits", column]].assign(
                    prediction=predictions, coverage=x.notna().mean(axis=1),
                )
                # Group membership is relative to this fitted model's training configurations.
                maximum_width = trained.groupby("meta.algorithm")["a.num_qubits"].max()
                scored["group"] = "new"
                scored.loc[scored["a.num_qubits"] > scored["meta.algorithm"].map(maximum_width), "group"] = "extrapolation"
                scored.loc[scored["meta.config_id"].isin(seen), "group"] = "anchor"
                for chip, chip_rows in scored.groupby("meta.backend_name"):
                    base = {
                        "backend": chip, "scope": scope, "target": key, "regime": regime,
                        "qpu": "seen" if chip in snapshot["backendsIncluded"] else "unseen",
                        "model": info["model"],
                        "transfer": "same_chip" if chip == scope else ("same_provider" if scope != "pooled" else "pooled"),
                        "trainingR2": info.get("cvR2"), "trainingMae": info.get("cvMae"),
                    }
                    for name in ("all", "new", "anchor", "extrapolation"):
                        group = chip_rows if name == "all" else chip_rows[chip_rows["group"] == name]
                        if group.empty:
                            continue
                        metrics = evaluate_predictions(group[column].to_numpy(), group["prediction"].to_numpy(), group["meta.config_id"])
                        if group["meta.config_id"].nunique() < 3:
                            metrics.update(r2=None, r2CiLow=None, r2CiHigh=None, h1Verdict="inconclusive")
                        payload["scores"].append({
                            **base, **metrics, "group": name, "jobs": len(group),
                            "configs": group["meta.config_id"].nunique(),
                            "mae": float(np.abs(group[column] - group["prediction"]).mean()),
                            "inputCoverage": float(group["coverage"].mean()),
                        })
                    for config, group in chip_rows.groupby("meta.config_id"):
                        payload["points"].append({
                            **base, "config": config, "group": group["group"].iloc[0],
                            "observed": group[column].mean(), "predicted": group["prediction"].mean(),
                            "jobs": len(group), "algorithm": group["meta.algorithm"].iloc[0],
                            "qubits": group["a.num_qubits"].iloc[0], "twoQubitGates": None,
                        })
                result = scores[regime] = []
                for (chip, period), group in scored.groupby(["meta.backend_name", "period"]):
                    y, pred = group[column].to_numpy(), group["prediction"].to_numpy()
                    configs = group["meta.config_id"]
                    metrics = evaluate_predictions(y, pred)
                    result.append({
                        "backend": chip, "period": period, "jobs": len(group),
                        "configs": int(configs.nunique()), "seenConfigs": len(set(configs) & seen),
                        "r2": metrics["r2"] if configs.nunique() >= 3 and np.ptp(y) > 0 else None,
                        "mae": float(np.mean(np.abs(y - pred))), "inputCoverage": float(group["coverage"].mean()),
                    })
    return _clean_json(payload)


def write_development_validation(payload: dict, folder: Path):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "current.json").write_text(
        json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False),
        encoding="utf-8",
    )
