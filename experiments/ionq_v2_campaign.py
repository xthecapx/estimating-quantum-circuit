"""IonQ Forte-Enterprise-1 verbatim scaling campaign (ionq-scaling-v2).

25 verbatim training circuits + 8 prospective validation circuits (33 total,
100 shots each, USD 273.90 at AWS on-demand Forte rates). Every circuit runs
inside ``#pragma braket verbatim`` using IonQ native ``gpi``, ``gpi2``, and
fixed ``zz(pi/2)`` gates so submitted metrics equal physically executed gates.
"""

from __future__ import annotations

import argparse
from datetime import datetime
from decimal import Decimal
import json
import math
from pathlib import Path
import random
import subprocess
from tempfile import TemporaryDirectory
import time
import warnings

import joblib
import numpy as np
import pandas as pd

from experiments import (
    aws_campaign as aws,
    braket_study as study,
    ionq_verbatim_circuits as circuits,
)
from experiments.campaign_matrix import PAPERS
from experiments.ml_dataset import TARGETS, _align_submitted_circuit_features, load_ml_dataset
from experiments.qaqs_kfold import MIN_TRAIN_ROWS, _nested_fold, assign_config_folds
from experiments.qaqs_models import _save_regime_model, _usable_columns, build_models, evaluate_predictions

CAMPAIGN = "ionq-scaling-v2"
ROOT = PAPERS / "data" / CAMPAIGN
STAGES = ("training", "validation")
SHOTS = 100
SCOPE = aws.IONQ_ENTERPRISE_ARN.rsplit("/", 1)[1]

# Published Forte-Enterprise-1 calibration used only to estimate expected success in readiness.csv.
EST_F2Q = 0.9859
EST_F1Q = 0.9998
EST_FSPAM = 0.996


def plan() -> list[dict]:
    """Deterministic 33-task schedule: 25 verbatim training + 8 prospective validation."""
    training = [(alg, cfg) for alg, cfgs in circuits.TRAIN.items() for cfg in cfgs]
    random.Random(34).shuffle(training)
    # Put RV4-D2 first so --first-per-device ($8.30) proves both verbatim acceptance
    # and non-cancellation of mirror circuits before submitting the remaining 24 tasks.
    probe = ("rv", "RV4-D2")
    training.remove(probe)
    training.insert(0, probe)

    held = list(circuits.VALIDATION)
    random.Random(11).shuffle(held)

    rows: list[dict] = []
    for algorithm, config in training:
        rows.append(
            dict(
                key=f"training-{config}-r1",
                stage="training",
                vendor="ionq",
                device_arn=aws.IONQ_ENTERPRISE_ARN,
                campaign_id="ionq-enterprise-verbatim-train-v2",
                window=1,
                algorithm=algorithm,
                config=config,
                split="train",
                group="development",
                shots=SHOTS,
                repetition=1,
            )
        )
    for algorithm, config, group in held:
        rows.append(
            dict(
                key=f"validation-{config}-r1",
                stage="validation",
                vendor="ionq",
                device_arn=aws.IONQ_ENTERPRISE_ARN,
                campaign_id="ionq-enterprise-verbatim-validation-v2",
                window=2,
                algorithm=algorithm,
                config=config,
                split="validation",
                group=group,
                shots=SHOTS,
                repetition=1,
            )
        )
    return rows


def estimate(rows: list[dict]) -> Decimal:
    return sum((aws.task_price(r["device_arn"], r["shots"]) for r in rows), Decimal(0))


def records(root: Path):
    """Verify frozen v2 verbatim requests against manifest hashes and bucket."""
    entries = list(study.frozen_records(root, plan(), CAMPAIGN))
    manifest = aws.read_json(root / "manifest.json")
    bucket = manifest["bucket"]
    for row, path, p, _ in entries:
        request = aws.read_json(path / "request.json")
        action = aws.read_json(path / "action.json")
        if (
            request["deviceArn"] != row["device_arn"]
            or request["shots"] != row["shots"]
            or request["clientToken"] != p["run_id"]
            or request["outputS3Bucket"] != bucket
            or p["config_id"] != row["config"]
            or json.loads(request["action"]) != action
            or "#pragma braket verbatim" not in action["source"]
        ):
            raise ValueError(f"Incorrect frozen verbatim request: {path}")
    return entries


def prepare(root: Path, bucket: str, *, report: Path | None = None):
    """Compile, verify, and freeze all 33 verbatim requests locally."""
    aws.validate_bucket(bucket)
    root.mkdir(parents=True, exist_ok=True)
    manifest = root / "manifest.json"
    with aws.locked(root):
        if manifest.exists():
            if aws.read_json(manifest)["bucket"] != bucket:
                raise ValueError("Existing IonQ v2 campaign uses a different bucket")
        else:
            rows = plan()
            hashes = {}
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore", message="Device does not support global phase")
                for row in rows:
                    print("Preparing", row["key"], flush=True)
                    journal = study.prepare_task(
                        root,
                        row,
                        bucket,
                        campaign=CAMPAIGN,
                        circuit_builder=circuits.build_circuit,
                    )
                    if journal["status"] != "prepared":
                        raise ValueError("Cannot recreate a manifest after submission")
                    hashes[row["key"]] = journal["prepared_hash"]
            aws.write_json(
                manifest,
                {
                    "design": CAMPAIGN,
                    "compilation": "verbatim_native_gpi_gpi2_zz_pi2",
                    "bucket": bucket,
                    "rows": rows,
                    "hashes": hashes,
                    "estimated_usd": str(estimate(rows)),
                },
            )
        entries = records(root)
        audit = []
        for row, _, p, _ in entries:
            check = p["local_check"]
            submitted = p["submitted_qiskit_features"]
            n_zz = check["zz_gates"]
            n_1q = check["one_qubit_gates"]
            n_meas = len(p["clbit_to_qubit"])
            est_success = (EST_F2Q**n_zz) * (EST_F1Q**n_1q) * (EST_FSPAM**n_meas)
            audit.append(
                dict(
                    key=row["key"],
                    device=p["device_arn"].split("/")[-1],
                    split=row["split"],
                    group=row["group"],
                    algorithm=p["algorithm_name"],
                    config=row["config"],
                    qubits=len(check["active_qubits"]),
                    measured=n_meas,
                    zz_gates=n_zz,
                    one_qubit_gates=n_1q,
                    total_gates=check["gates"],
                    depth=submitted["depth"],
                    est_success=round(est_success, 4),
                    verifier=check["method"],
                    error_bound=check["max_probability_error"],
                    qward=p["package_versions"]["qiskit-qward"],
                    shots=p["shots"],
                    usd=p["cost_estimate_usd"],
                )
            )
        destination = report or root / "readiness.csv"
        destination.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(audit).to_csv(destination, index=False)
        print(f"Verified {len(entries)} verbatim requests. No submissions. See {destination}")


def validate(root: Path):
    """Validate all 33 verbatim circuits offline without AWS credentials."""
    if (root / "manifest.json").exists():
        prepare(root, aws.read_json(root / "manifest.json")["bucket"])
        return
    with TemporaryDirectory() as scratch:
        prepare(Path(scratch), "offline-dry-run", report=root / "readiness.csv")


def export(root: Path):
    path = study.dataset_path(root, CAMPAIGN)
    frame = study.export_entries(records(root), path)
    print(frame.groupby(["meta.backend_name", "meta.split"]).size().to_string(), path, sep="\n")
    return frame


def select(entries, stage: str):
    return [entry for entry in entries if entry[0]["stage"] == stage]


def _fit_and_freeze(root: Path, entries):
    path = root / "predictions.json"
    if path.exists():
        raise ValueError("Predictions already frozen. Keep the existing file.")
    train = [e for e in entries if e[0]["split"] == "train"]
    held = [e for e in entries if e[0]["split"] == "validation"]
    if len(train) != 25 or any(j["status"] != "completed" for _, _, _, j in train):
        raise ValueError("Finish training recovery. All 25 verbatim Enterprise results are required.")
    if any(j["status"] != "prepared" for _, _, _, j in held):
        raise ValueError("Validation tasks must still be unsubmitted before freezing predictions.")

    frame = pd.DataFrame([study.dataset_row(*e) for e in train])
    folder = root / "training"
    folder.mkdir(exist_ok=True)
    frame.to_csv(folder / "dataset.csv", index=False)
    bundle = load_ml_dataset(folder)
    folds = assign_config_folds(bundle.frame, balance=True)
    folds.to_csv(folder / "folds.csv")
    for target, (column, _, _) in TARGETS.items():
        usable = bundle.frame.loc[np.isfinite(bundle.frame[column]), "meta.config_id"]
        sizes = folds.loc[usable].apply(lambda s: s.value_counts()).fillna(0)
        if len(sizes) != 5 or sizes.min().min() < 3 or len(usable) - sizes.max().max() < MIN_TRAIN_ROWS:
            raise ValueError(f"Insufficient usable rows for {target} in one or more training folds")

    features = pd.DataFrame.from_dict(
        {r["config"]: study.circuit_columns(p) for r, _, p, _ in held}, orient="index"
    )
    features = _align_submitted_circuit_features(features)
    features["a.quantum_specific_present"] = features["a.quantum_specific.available"].astype(float)

    models, preds_df = {}, {}
    for target, (column, _, _) in TARGETS.items():
        print(f"Fitting {SCOPE} verbatim circuit-only model for {target}", flush=True)
        tr = bundle.frame.loc[np.isfinite(bundle.frame[column])].copy()
        pool = _usable_columns(tr, bundle.circuit_features, min_non_null=0.60)
        with warnings.catch_warnings():
            fit = _nested_fold(tr, tr.iloc[:0], column, pool, [], random_state=11)
        cols = fit["footprint"]
        if not cols:
            raise ValueError(f"No usable circuit footprint for {target}")
        selected = fit["regimes"]["circuit_only"]
        name = selected["selected"]
        choice = selected["perModel"][name]
        pipeline = build_models(random_state=11)[name].set_params(**choice["params"])
        info = _save_regime_model(
            folder / "models",
            SCOPE,
            target,
            column,
            "circuit_only",
            {"model": name, "label": name, "cv": {}},
            pipeline,
            tr,
            cols,
            len(tr),
        )
        model = joblib.load(folder / info["path"])["pipeline"]
        x = features.reindex(columns=cols).apply(pd.to_numeric, errors="coerce")
        preds_df[target] = np.clip(model.predict(x), 0.0, 1.0)
        models[target] = dict(
            name=name,
            features=cols,
            sha256=aws.file_hash(folder / info["path"]),
            path=info["path"],
            train_rows=len(tr),
            params=choice["params"],
        )
    estimates = pd.DataFrame(preds_df, index=features.index)
    predictions = {r["key"]: estimates.loc[r["config"]].to_dict() for r, *_ in held}
    aws.write_json(
        path,
        {
            "frozen_at": aws.now(),
            "design": CAMPAIGN,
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
    print(f"Commit the frozen predictions before submitting v2 validation: {path}")


def verify_predictions(root: Path, entries, *, require_commit: bool = False):
    path = root / "predictions.json"
    if not path.exists():
        raise ValueError("Freeze predictions before submitting v2 validation")
    frozen = aws.read_json(path)
    held = {r["key"]: j for r, _, _, j in entries if r["split"] == "validation"}
    if (
        aws.read_json(root / "prediction_hash.json") != aws.file_hash(path)
        or frozen["manifest_sha256"] != aws.file_hash(root / "manifest.json")
        or frozen["training_sha256"] != aws.file_hash(root / "training" / "dataset.csv")
        or frozen["scope"] != SCOPE
        or set(frozen["predictions"]) != set(held)
    ):
        raise ValueError("Changed predictions, manifest, or training data")
    for key, values in frozen["predictions"].items():
        if set(values) != set(TARGETS) or not all(
            math.isfinite(v) and 0 <= v <= 1 for v in values.values()
        ):
            raise ValueError(f"Invalid prediction for {key}")
        started = held[key].get("submission_started_at")
        if started and datetime.fromisoformat(started) <= datetime.fromisoformat(frozen["frozen_at"]):
            raise ValueError("Validation submission predates frozen predictions")
    if require_commit:
        committed = subprocess.run(
            ["git", "show", "HEAD:./predictions.json"], cwd=root, capture_output=True
        )
        if committed.returncode or committed.stdout != path.read_bytes():
            raise ValueError("Commit the frozen predictions.json before validation submission")
    return frozen["predictions"]


def score(root: Path, entries):
    predictions = verify_predictions(root, entries)
    prospective = [e for e in entries if e[0]["split"] == "validation"]
    rows = []
    for row, path, p, j in prospective:
        if j["status"] != "completed":
            print(f"Excluded {row['key']}: {j['status']}")
            continue
        observed = study.dataset_row(row, path, p, j)
        qubits = p["logical_features"]["num_qubits"]
        for target, (column, _, _) in TARGETS.items():
            pred = predictions[row["key"]][target]
            actual = observed[column]
            rows.append(
                dict(
                    device=observed["meta.backend_name"],
                    evaluation="prospective_verbatim",
                    config=row["config"],
                    qubits=qubits,
                    group=row["group"],
                    key=row["key"],
                    task_arn=j["task_arn"],
                    target=target,
                    predicted=pred,
                    observed=actual,
                    absolute_error=abs(actual - pred),
                    success_interval_95_wilson=(
                        observed["f.success_interval_95_wilson"] if target == "success" else None
                    ),
                )
            )
    scores = pd.DataFrame(rows).sort_values(["qubits", "config", "target"])
    scores.to_csv(root / "scores.csv", index=False)
    for target, grp in scores.groupby("target"):
        ev = evaluate_predictions(
            grp["observed"].to_numpy(), grp["predicted"].to_numpy(), grp["config"].to_numpy()
        )
        print(
            f"  {target:10s}: n={ev['n']} R2={ev['r2']:.3f} "
            f"CI=[{ev['r2CiLow']}, {ev['r2CiHigh']}] MAE={ev['mae']:.4f} verdict={ev['h1Verdict']}"
        )
    print(root / "scores.csv")
    return scores


def submit(root: Path, client, stage: str, available, first: bool = False):
    budget = Decimal(str(available))
    if not budget.is_finite() or budget < estimate(plan()):
        raise ValueError(f"Full v2 schedule needs USD {estimate(plan())} at campaign start")
    with aws.locked(root):
        entries = records(root)
        if stage != "training":
            verify_predictions(root, entries, require_commit=True)
        selected = select(entries, stage)
        if any(j["status"] in {"submitting", "submission_unknown"} for _, _, _, j in selected):
            raise ValueError("Reconcile ambiguous submission with recover --task KEY ARN first")
        return study.submit_entries(selected[:1] if first else selected, {"ionq": client})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("plan", "export", "freeze-predictions", "score"):
        commands.add_parser(name)
    commands.add_parser("validate", help="compile and verify all 33 verbatim circuits offline")
    prep = commands.add_parser("prepare", help="check S3 access in us-east-1, then freeze requests")
    prep.add_argument("--bucket", required=True, help="existing Braket results bucket in us-east-1")
    prep.add_argument("--profile")
    for name in ("preflight", "submit", "recover"):
        cmd = commands.add_parser(name)
        cmd.add_argument("--stage", choices=STAGES, required=True)
        cmd.add_argument("--profile")
        if name == "submit":
            cmd.add_argument(
                "--available-usd", required=True, help="starting allowance for all 33 tasks (273.90)"
            )
            cmd.add_argument("--first-per-device", action="store_true")
            cmd.add_argument("--wait-for-devices", action="store_true")
        if name == "recover":
            cmd.add_argument("--task", nargs=2, action="append", metavar=("KEY", "ARN"))
            cmd.add_argument("--wait", action="store_true")
    args = parser.parse_args(argv)
    if args.command not in {"plan", "validate", "prepare"} and not (ROOT / "manifest.json").exists():
        parser.error("Run ionq-v2 prepare --bucket BUCKET in this checkout first")
    if args.command == "plan":
        rows = plan()
        print(pd.DataFrame(rows)[["key", "stage", "group", "algorithm", "config", "shots"]].to_string(index=False))
        print(f"\n{len(rows)} verbatim tasks (25 train + 8 validation), USD {estimate(rows):.2f}")
        print(f"First-task smoke check (--first-per-device): {rows[0]['key']} (USD {aws.task_price(rows[0]['device_arn'], SHOTS):.2f})")
    elif args.command == "validate":
        validate(ROOT)
    elif args.command == "prepare":
        aws.validate_bucket(args.bucket)
        client = aws.AWSClient(args.profile, "us-east-1")
        client.check_bucket(args.bucket)
        print(f"Verified access to {args.bucket} in us-east-1 for account {client.identity()['Account']}")
        prepare(ROOT, args.bucket)
    elif args.command == "export":
        export(ROOT)
    elif args.command == "freeze-predictions":
        with aws.locked(ROOT):
            _fit_and_freeze(ROOT, records(ROOT))
    elif args.command == "score":
        with aws.locked(ROOT):
            score(ROOT, records(ROOT))
    else:
        client = aws.AWSClient(args.profile, "us-east-1")
        if args.command == "preflight":
            print("AWS account", client.identity()["Account"])
            if study._preflight_entries(select(records(ROOT), args.stage), {"ionq": client}):
                raise SystemExit("QPU unavailable. No tasks submitted.")
            print("Preflight passed for pending tasks in", args.stage)
        elif args.command == "submit":
            while submit(ROOT, client, args.stage, args.available_usd, args.first_per_device):
                if not args.wait_for_devices:
                    raise SystemExit("QPU unavailable. Resume with the same submit command.")
                print("Rechecking in 60 seconds.", flush=True)
                time.sleep(60)
        else:
            while True:
                with aws.locked(ROOT):
                    states = study.recover_entries(
                        records(ROOT), {"ionq": client}, args.stage, dict(args.task or [])
                    )
                print(states, flush=True)
                if not args.wait or not (
                    set(states) - {"completed", "prepared", "failed", "cancelled"}
                ):
                    break
                time.sleep(60)
            if states.get("completed"):
                export(ROOT)


if __name__ == "__main__":
    try:
        main()
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
