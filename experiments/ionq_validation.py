"""Fit QAQS on Enterprise alone. Separate prospective and retrospective predictions."""

from datetime import datetime
import math
import subprocess
import warnings

import joblib
import numpy as np
import pandas as pd

from experiments import aws_campaign as aws, braket_study as study, ionq_circuits as circuits
from experiments.ml_dataset import TARGETS, load_ml_dataset, _align_submitted_circuit_features
from experiments.qaqs_kfold import MIN_TRAIN_ROWS, assign_config_folds, _nested_fold
from experiments.qaqs_models import _save_regime_model, _usable_columns, build_models

SCOPE = aws.IONQ_ENTERPRISE_ARN.rsplit("/", 1)[1]


def training_data(root, entries):
    train = [e for e in entries if e[0]["split"] == "train"]
    if len(train) != 25 or any(j["status"] != "completed" for _, _, _, j in train):
        raise ValueError("Finish training recovery. All 25 Enterprise results are required")
    frame = pd.DataFrame([study.dataset_row(*e) for e in train])
    if (
        not frame["meta.job_id"].is_unique
        or not frame["meta.config_id"].is_unique
        or not frame["g.device_arn"].eq(aws.IONQ_ENTERPRISE_ARN).all()
        or not frame["meta.split"].eq("train").all()
    ):
        raise ValueError("Expected unique training tasks from Forte-Enterprise-1 only")
    seen = set(frame["meta.config_id"])
    held = {row["config"] for row, *_ in entries if row["split"] == "validation"}
    if seen & (held | set(circuits.UNSEEN)) or not circuits.ANCHORS.keys() <= seen:
        raise ValueError("Only the five archived anchors may overlap Enterprise training")
    folder = root / "training"
    folder.mkdir(exist_ok=True)
    frame.to_csv(folder / "dataset.csv", index=False)
    bundle = load_ml_dataset(folder)
    if len(bundle.frame) != len(frame):
        raise ValueError("Training file contains a non-training campaign")
    folds = assign_config_folds(bundle.frame, balance=True)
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
        print(f"Fitting {SCOPE} circuit-only model for {target}", flush=True)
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
            SCOPE,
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
        raise ValueError("Enterprise validation must still be unsubmitted")
    bundle = training_data(root, entries)
    history = circuits.archive()
    # Use current QWARD features for both chips. Anchors already have an
    # identical Enterprise input. Recompute the other three from saved QPY.
    inputs = {r["config"]: p for r, _, p, _ in entries}
    for config in circuits.UNSEEN:
        row, _, p, _ = history[config]
        inputs[config] = circuits.replay_program(
            history[config], row["algorithm"], config, p["shots"]
        )[-1]
    held.extend(history.values())
    features = pd.DataFrame.from_dict(
        {r["config"]: study.circuit_columns(inputs[r["config"]]) for r, *_ in held}, orient="index"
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
            "scope": SCOPE,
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
    print(f"Commit the predictions before submitting Enterprise validation: {path}")


def verify_predictions(root, entries, *, require_commit=False):
    path = root / "predictions.json"
    if not path.exists():
        raise ValueError("Freeze predictions before Enterprise validation")
    frozen = aws.read_json(path)
    held = {r["key"]: j for r, _, _, j in entries if r["split"] == "validation"}
    archived = circuits.archive_identity(circuits.archive())
    if (
        aws.read_json(root / "prediction_hash.json") != aws.file_hash(path)
        or frozen["manifest_sha256"] != aws.file_hash(root / "manifest.json")
        or frozen["training_sha256"] != aws.file_hash(root / "training" / "dataset.csv")
        or frozen["scope"] != SCOPE
        or archived != aws.read_json(root / "manifest.json")["archive"]
        or set(frozen["predictions"]) != held.keys() | archived.keys()
    ):
        raise ValueError("Changed predictions, manifest or training data")
    for key, values in frozen["predictions"].items():
        if set(values) != set(TARGETS) or not all(
            math.isfinite(v) and 0 <= v <= 1 for v in values.values()
        ):
            raise ValueError(f"Invalid prediction for {key}")
        started = held.get(key, {}).get("submission_started_at")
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
    history = circuits.archive()
    training = {r["config"]: (r, d, p, j) for r, d, p, j in entries if r["split"] == "train"}
    prospective = [e for e in entries if e[0]["split"] == "validation"]
    rows, pairs = [], []
    for row, path, p, j in [*prospective, *history.values()]:
        if j["status"] != "completed":
            print(f"Excluded {row['key']}: {j['status']}")
            continue
        config = row["config"]
        historical = p["device_arn"] == aws.IONQ_ARN
        observed = study.dataset_row(row, path, p, j)
        qubits = p["logical_features"]["num_qubits"]
        group = row["group"]
        paired = None
        if historical:
            group = "unseen_config"
            if config in circuits.ANCHORS:
                group = "seen_config"
                paired = study.dataset_row(*training[config])
        for target, (column, _, _) in TARGETS.items():
            prediction = predictions[row["key"]][target]
            actual = observed[column]
            rows.append(
                dict(
                    device=observed["meta.backend_name"],
                    evaluation="retrospective" if historical else "prospective",
                    config=config,
                    qubits=qubits,
                    group=group,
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
            if paired is not None:
                # Enterprise is in-sample, so compare measurements only.
                pairs.append(
                    dict(
                        config=config,
                        qubits=qubits,
                        target=target,
                        forte_task_arn=j["task_arn"],
                        enterprise_task_arn=paired["meta.job_id"],
                        forte_observed=actual,
                        enterprise_training_observed=paired[column],
                        enterprise_minus_forte_observed=paired[column] - actual,
                    )
                )
    scores = pd.DataFrame(rows).sort_values(["device", "qubits", "target"])
    scores.to_csv(root / "scores.csv", index=False)
    pd.DataFrame(pairs).sort_values(["qubits", "target"]).to_csv(
        root / "matched_pairs.csv", index=False
    )
    print(
        scores.groupby(["evaluation", "group", "target"])["absolute_error"].agg(["count", "mean"])
    )
    print(root / "matched_pairs.csv")
    print(root / "scores.csv")
    return scores
