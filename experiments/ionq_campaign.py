"""December Forte width sweep and prospective transfer to the unseen Enterprise QPU."""

import argparse
from datetime import datetime, timezone
from decimal import Decimal
from functools import cache
import json
from pathlib import Path
import random
from tempfile import TemporaryDirectory
import time
import warnings

import pandas as pd

from experiments import aws_campaign as aws, braket_study as study, ionq_circuits as circuits
from experiments.campaign_matrix import PAPERS

CAMPAIGN = "ionq-scaling-v1"
ROOT = PAPERS / "data" / CAMPAIGN
STAGES = ("training", "validation", "enterprise")
START = datetime(2026, 12, 18, 22, tzinfo=timezone.utc)
SHOTS = 100


def plan():
    training = [(a, c) for a, configs in circuits.TRAIN.items() for c in configs]
    random.Random(34).shuffle(training)  # First is BV11-ONES, exercises partial measurement.
    held = list(circuits.MATCHED.items())
    random.Random(11).shuffle(held)
    rows = []
    for window, (stage, cases) in enumerate(
        zip(STAGES, (training, held, held + [circuits.ANCHOR])), 1
    ):
        enterprise = stage == "enterprise"
        device = aws.IONQ_ENTERPRISE_ARN if enterprise else aws.IONQ_ARN
        split = "train" if stage == "training" else "validation"
        campaign_id = (
            f"ionq-scaling-{split}-v1" if not enterprise else "ionq-enterprise-validation-v1"
        )
        for algorithm, config in cases:
            group = "development" if split == "train" else "new"
            if enterprise and (algorithm, config) == circuits.ANCHOR:
                group = "anchor"
            elif split == "validation" and config == "SR18":
                group = "extrapolation"
            rows.append(
                dict(
                    key=f"{stage}-{config}-r1",
                    stage=stage,
                    vendor="ionq",
                    device_arn=device,
                    campaign_id=campaign_id,
                    window=window,
                    algorithm=algorithm,
                    config=config,
                    split=split,
                    group=group,
                    shots=SHOTS,
                    repetition=1,
                )
            )
    return rows


def estimate(rows):
    return sum(aws.task_price(r["device_arn"], r["shots"]) for r in rows)


def records(root):
    """Verify both device identities and require the five pairs to match exactly."""
    entries = list(study.frozen_records(root, plan(), CAMPAIGN))
    bucket = aws.read_json(root / "manifest.json")["bucket"]
    programs = {}
    for row, path, p, _ in entries:
        request = aws.read_json(path / "request.json")
        if (
            request["deviceArn"] != row["device_arn"]
            or request["shots"] != row["shots"]
            or request["clientToken"] != p["run_id"]
            or request["outputS3Bucket"] != bucket
            or p["config_id"] != row["config"]
            or json.loads(request["action"]) != aws.read_json(path / "action.json")
        ):
            raise ValueError(f"Incorrect frozen request: {path}")
        signature = (
            p["logical_circuit_hash"],
            p["artifact_hashes"]["action.json"],
            p["reference"],
            p["success_set"],
            p["clbit_to_qubit"],
        )
        if row["stage"] == "enterprise" and programs[row["config"]] != signature:
            raise ValueError(f"Different programs across devices: {row['config']}")
        programs[row["config"]] = signature
    return entries


def prepare(root, bucket, *, report=None):
    """Build the requests offline once the caller has selected and checked a bucket."""
    aws.validate_bucket(bucket)
    root.mkdir(parents=True, exist_ok=True)
    manifest = root / "manifest.json"
    with aws.locked(root):
        if manifest.exists():
            if aws.read_json(manifest)["bucket"] != bucket:
                raise ValueError("Existing IonQ campaign uses a different bucket")
        else:
            rows = plan()
            hashes = {}
            # Reuse the exact compiled action across devices, including floating point angles.
            build = cache(circuits.build_circuit)
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore", message="Device does not support global phase")
                for row in rows:
                    print("Preparing", row["key"], flush=True)
                    journal = study.prepare_task(
                        root, row, bucket, campaign=CAMPAIGN, circuit_builder=build
                    )
                    if journal["status"] != "prepared":
                        raise ValueError("Cannot recreate a manifest after submission")
                    hashes[row["key"]] = journal["prepared_hash"]
            aws.write_json(
                manifest,
                {
                    "design": CAMPAIGN,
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
            audit.append(
                dict(
                    key=row["key"],
                    device=p["device_arn"].split("/")[-1],
                    split=row["split"],
                    group=row["group"],
                    config=row["config"],
                    qubits=len(check["active_qubits"]),
                    measured=len(p["clbit_to_qubit"]),
                    gates=check["gates"],
                    two_qubit=submitted["two_qubit_gates"],
                    depth=submitted["depth"],
                    error_bound=check["max_probability_error"],
                    ideal=json.dumps(p["reference"]),
                    accepted=json.dumps(p["success_set"]),
                    qward=p["package_versions"]["qiskit-qward"],
                    shots=p["shots"],
                    usd=p["cost_estimate_usd"],
                )
            )
        destination = report or root / "readiness.csv"
        destination.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(audit).to_csv(destination, index=False)
        print(f"Verified {len(entries)} requests. No submissions. See {destination}")


def validate(root):
    """Check all 29 requests without credentials or persistent submission tokens."""
    if (root / "manifest.json").exists():
        prepare(root, aws.read_json(root / "manifest.json")["bucket"])
        return
    with TemporaryDirectory() as scratch:
        prepare(Path(scratch), "offline-dry-run", report=root / "readiness.csv")


def export(root):
    path = study.dataset_path(root, CAMPAIGN)
    frame = study.export_entries(records(root), path)
    print(frame.groupby(["meta.backend_name", "meta.split"]).size().to_string(), path, sep="\n")
    return frame


def select(entries, stage):
    return [entry for entry in entries if entry[0]["stage"] == stage]


def submit(root, client, stage, available, first=False):
    """Guard the paid path independently of preflight and recovery."""
    if datetime.now(timezone.utc) < START:
        raise ValueError(f"Paid submission is disabled before {START.isoformat()}")
    budget = Decimal(str(available))
    if not budget.is_finite() or budget < estimate(plan()):
        raise ValueError(f"The entire new schedule needs USD {estimate(plan())} at campaign start")
    with aws.locked(root):
        entries = records(root)
        if stage != "training":
            from experiments.ionq_validation import verify_predictions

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
    commands.add_parser("validate", help="check all circuits offline, no AWS account needed")
    prep = commands.add_parser("prepare", help="check S3 access, then freeze requests locally")
    prep.add_argument("--bucket", required=True, help="existing Braket results bucket in us-east-1")
    prep.add_argument("--profile")
    for name in ("preflight", "submit", "recover"):
        cmd = commands.add_parser(name)
        cmd.add_argument("--stage", choices=STAGES, required=True)
        cmd.add_argument("--profile")
        if name == "submit":
            cmd.add_argument(
                "--available-usd", required=True, help="starting allowance for all 29 tasks"
            )
            cmd.add_argument("--first-per-device", action="store_true")
            cmd.add_argument("--wait-for-devices", action="store_true")
        if name == "recover":
            cmd.add_argument("--task", nargs=2, action="append", metavar=("KEY", "ARN"))
            cmd.add_argument("--wait", action="store_true")
    args = parser.parse_args(argv)
    if (
        args.command not in {"plan", "validate", "prepare"}
        and not (ROOT / "manifest.json").exists()
    ):
        parser.error("Run ionq prepare --bucket BUCKET in this checkout first")
    if args.command == "plan":
        rows = plan()
        print(pd.DataFrame(rows)[["key", "device_arn", "group", "shots"]].to_string(index=False))
        print(f"{len(rows)} tasks, USD {estimate(rows):.2f}")
    elif args.command == "validate":
        validate(ROOT)
    elif args.command == "prepare":
        aws.validate_bucket(args.bucket)
        client = aws.AWSClient(args.profile, "us-east-1")
        client.check_bucket(args.bucket)
        print(
            f"Verified access to {args.bucket} in us-east-1 for account {client.identity()['Account']}"
        )
        prepare(ROOT, args.bucket)
    elif args.command == "export":
        export(ROOT)
    elif args.command in {"freeze-predictions", "score"}:
        from experiments import ionq_validation

        with aws.locked(ROOT):
            if args.command == "freeze-predictions":
                ionq_validation.freeze(ROOT, records(ROOT))
            else:
                ionq_validation.score(ROOT, records(ROOT))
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
