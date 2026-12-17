"""Fit QAQS on Forte-1 alone and freeze predictions for both validation stages."""

from datetime import datetime
import math
import subprocess
import warnings

import joblib
import numpy as np
import pandas as pd

from experiments import aws_campaign as aws, braket_study as study
from experiments.ml_dataset import TARGETS, load_ml_dataset, _align_submitted_circuit_features
from experiments.qaqs_kfold import MIN_TRAIN_ROWS, assign_config_folds, _nested_fold
from experiments.qaqs_models import _save_regime_model, _usable_columns, build_models


def training_data(root, entries):
    train = [e for e in entries if e[0]["split"] == "train"]
    if any(j["status"] not in {"completed", "failed", "cancelled"} for _, _, _, j in train):
        raise ValueError("Finish training recovery before freezing predictions")
    prior = pd.read_csv(study.dataset_path(study.CAMPAIGN_DIR), low_memory=False)
    prior = prior.loc[prior["meta.split"].eq("train") & prior["meta.backend_name"].eq("Forte-1")]
    expected = {
        r["config"] for r in study.plan() if r["vendor"] == "ionq" and r["split"] == "train"
    }
    if set(prior["meta.config_id"]) != expected:
        raise ValueError("Unexpected historical Forte-1 training set")
    current = [
        study.dataset_row(r, path, p, j) for r, path, p, j in train if j["status"] == "completed"
    ]
    frame = pd.concat([prior, pd.DataFrame(current)], ignore_index=True)
    if (
        not frame["meta.job_id"].is_unique
        or not frame["meta.config_id"].is_unique
        or not frame["g.device_arn"].eq(aws.IONQ_ARN).all()
        or not frame["meta.split"].eq("train").all()
    ):
        raise ValueError("Expected unique training tasks from Forte-1 only")
    seen = set(frame["meta.config_id"])
    for row, *_ in entries:
        if row["split"] == "validation" and (row["config"] in seen) != (row["group"] == "anchor"):
            raise ValueError("Only the Enterprise anchor must have been seen in training")
    folder = root / "training"
    folder.mkdir(exist_ok=True)
    frame.to_csv(folder / "dataset.csv", index=False)
    bundle = load_ml_dataset(folder)
    if len(bundle.frame) != len(frame):
        raise ValueError("Training file contains a non-training campaign")
    folds = assign_config_folds(bundle.frame)
    folds.to_csv(folder / "folds.csv")
    for target, (column, _, _) in TARGETS.items():
        usable = bundle.frame.loc[np.isfinite(bundle.frame[column]), "meta.config_id"]
        sizes = folds.loc[usable].apply(lambda s: s.value_counts()).fillna(0)
        if (
            len(sizes) != 5
            or sizes.min().min() < 3
            or len(usable) - sizes.max().max() < MIN_TRAIN_ROWS
        ):
            raise ValueError(f"Insufficient usable rows for {target} in one or more training folds")
        print(
            f"{target}: {len(usable)} usable, minimum {int(len(usable) - sizes.max().max())} per training fold"
        )
    return bundle


def fit_predict(folder, bundle, features):
    """Run the QAQS deployment procedure on training data. No outer CV score is claimed."""
    models, predictions = {}, {}
    for target, (column, _, _) in TARGETS.items():
        print(f"Fitting Forte-1 circuit-only model for {target}", flush=True)
        train = bundle.frame.loc[np.isfinite(bundle.frame[column])].copy()
        pool = _usable_columns(train, bundle.circuit_features, min_non_null=0.60)
        # Limit the fold routine's warning filter to this fit.
        with warnings.catch_warnings():
            fit = _nested_fold(train, train.iloc[:0], column, pool, [], random_state=11)
        if not fit["footprint"]:
            raise ValueError(f"No usable circuit footprint for {target}")
        cols = fit["footprint"]
        selected = fit["regimes"]["circuit_only"]
        name = selected["selected"]
        choice = selected["perModel"][name]
        if choice["innerR2"] is None or not math.isfinite(choice["innerR2"]):
            raise ValueError(f"No valid training model for {target}")
        pipeline = build_models(random_state=11)[name].set_params(**choice["params"])
        info = _save_regime_model(
            folder / "models",
            "Forte-1",
            target,
            column,
            "circuit_only",
            {"model": name, "label": name, "cv": {}},
            pipeline,
            train,
            cols,
            len(train),
        )
        path = folder / info["path"]
        model = joblib.load(path)["pipeline"]
        x = features.reindex(columns=cols).apply(pd.to_numeric, errors="coerce")
        if x.isna().all(axis=1).any():
            raise ValueError(f"No usable validation features for {target}")
        predictions[target] = np.clip(model.predict(x), 0, 1)
        models[target] = dict(
            name=name,
            features=cols,
            sha256=aws.file_hash(path),
            path=info["path"],
            train_rows=len(train),
            params=choice["params"],
        )
    return models, pd.DataFrame(predictions, index=features.index)


def freeze(root, entries):
    path = root / "predictions.json"
    if path.exists():
        raise ValueError("Predictions already frozen. Keep the existing file.")
    held = [e for e in entries if e[0]["split"] == "validation"]
    if any(j["status"] != "prepared" for _, _, _, j in held):
        raise ValueError("Both validation stages must still be unsubmitted")
    bundle = training_data(root, entries)
    # Evaluate each distinct program once. Circuit-only predictions must be identical on both chips.
    features = pd.DataFrame.from_dict(
        {r["config"]: study.circuit_columns(p) for r, _, p, _ in held}, orient="index"
    )
    features = _align_submitted_circuit_features(features)
    features["a.quantum_specific_present"] = features["a.quantum_specific.available"].astype(float)
    models, estimates = fit_predict(root / "training", bundle, features)
    predictions = {r["key"]: estimates.loc[r["config"]].to_dict() for r, *_ in held}
    aws.write_json(
        path,
        {
            "frozen_at": aws.now(),
            "manifest_sha256": aws.file_hash(root / "manifest.json"),
            "training_sha256": bundle.manifest_hash,
            "scope": "Forte-1",
            "regime": "circuit_only",
            "package_versions": aws.package_versions(
                ("scikit-learn", "xgboost", "lightgbm", "shap", "joblib", "pandas", "numpy")
            ),
            "models": models,
            "predictions": predictions,
        },
    )
    aws.write_json(root / "prediction_hash.json", aws.file_hash(path))
    verify_predictions(root, entries)
    print(f"Commit the predictions before submitting either validation stage: {path}")


def verify_predictions(root, entries, *, require_commit=False):
    path = root / "predictions.json"
    if not path.exists():
        raise ValueError("Freeze predictions before either validation stage")
    frozen = aws.read_json(path)
    held = {r["key"]: j for r, _, _, j in entries if r["split"] == "validation"}
    if (
        aws.read_json(root / "prediction_hash.json") != aws.file_hash(path)
        or frozen["manifest_sha256"] != aws.file_hash(root / "manifest.json")
        or frozen["training_sha256"] != aws.file_hash(root / "training" / "dataset.csv")
        or set(frozen["predictions"]) != set(held)
    ):
        raise ValueError("Changed predictions, manifest or training data")
    for key, values in frozen["predictions"].items():
        if set(values) != set(TARGETS) or not all(
            math.isfinite(v) and 0 <= v <= 1 for v in values.values()
        ):
            raise ValueError(f"Invalid prediction for {key}")
        started = held[key].get("submission_started_at")
        if started and datetime.fromisoformat(started) <= datetime.fromisoformat(
            frozen["frozen_at"]
        ):
            raise ValueError("Validation submission predates the frozen predictions")
    if require_commit:
        committed = subprocess.run(
            ["git", "show", "HEAD:./predictions.json"], cwd=root, capture_output=True
        )
        if committed.returncode or committed.stdout != path.read_bytes():
            raise ValueError("Commit the frozen predictions.json before validation submission")
    return frozen["predictions"]


def score(root, entries):
    predictions = verify_predictions(root, entries)
    rows = []
    for row, path, p, j in entries:
        if row["split"] != "validation":
            continue
        if j["status"] != "completed":
            print(f"Excluded {row['key']}: {j['status']}")
            continue
        observed = study.dataset_row(row, path, p, j)
        for target, (column, _, _) in TARGETS.items():
            prediction = predictions[row["key"]][target]
            actual = observed[column]
            rows.append(
                dict(
                    device=observed["meta.backend_name"],
                    config=row["config"],
                    qubits=len(p["local_check"]["active_qubits"]),
                    group=row["group"],
                    key=row["key"],
                    task_arn=j["task_arn"],
                    target=target,
                    predicted=prediction,
                    observed=actual,
                    absolute_error=abs(actual - prediction),
                    success_interval_95_wilson=(
                        observed["f.success_interval_95_wilson"] if target == "success" else None
                    ),
                )
            )
    if not rows:
        raise ValueError("No recovered validation tasks")
    scores = pd.DataFrame(rows).sort_values(["device", "qubits", "target"])
    scores.to_csv(root / "scores.csv", index=False)
    # Compare the same four programs, excluding the Enterprise-only anchor.
    keys = ["config", "qubits", "target", "predicted"]
    columns = [*keys, "observed", "absolute_error"]
    paired = scores.loc[scores.device == "Forte-1", columns].merge(
        scores.loc[scores.device == "Forte-Enterprise-1", columns],
        on=keys,
        suffixes=("_forte", "_enterprise"),
        validate="one_to_one",
    )
    paired["enterprise_minus_forte_error"] = (
        paired["absolute_error_enterprise"] - paired["absolute_error_forte"]
    )
    paired.to_csv(root / "matched_pairs.csv", index=False)
    if not paired.empty:
        print(
            paired.groupby("target")[["absolute_error_forte", "absolute_error_enterprise"]].mean()
        )
        print(root / "matched_pairs.csv")
    print(root / "scores.csv")
    return scores
