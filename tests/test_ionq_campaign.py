"""No credentials or hardware. Exercise the actual Forte requests and recovery files."""

from collections import Counter
from decimal import Decimal
import json
import shutil
from types import SimpleNamespace

import pytest

pytest.importorskip("braket.devices")
pytest.importorskip("qiskit_braket_provider")
pytest.importorskip("qiskit_qasm3_import")
pytest.importorskip("lightgbm")
import pandas as pd

from experiments import aws_campaign as aws, braket_study as study
from experiments import (
    ionq_campaign as campaign,
    ionq_circuits as circuits,
    ionq_validation as validation,
)
from experiments.ml_dataset import TARGETS, campaign_role


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    import boto3

    def forbidden(*args, **kwargs):
        pytest.fail("Unexpected AWS session")

    monkeypatch.setattr(boto3, "Session", forbidden)


class FakeIonQ:
    """Synthetic counts in Braket column order, including permuted PE measurements."""

    def __init__(self, entries):
        self.inputs = {p["run_id"]: p for _, _, p, _ in entries}
        self.requests = {}
        self.status = "ONLINE"

    def identity(self):
        return {"Account": "123456789012"}

    def check_bucket(self, bucket):
        assert bucket == "test-results"

    def device(self, arn):
        assert arn == aws.IONQ_ENTERPRISE_ARN
        props = {
            "paradigm": {"qubitCount": 36},
            "service": {"shotsRange": [100, 5000]},
            "action": {
                "braket.ir.openqasm.program": {
                    "supportedOperations": ["h", "rx", "ry", "rz", "cnot", "x"]
                }
            },
        }
        return dict(
            deviceName=arn.split("/")[-1],
            deviceArn=arn,
            deviceStatus=self.status,
            deviceType="QPU",
            deviceCapabilities=json.dumps(props),
        )

    def create(self, request):
        assert request["deviceArn"] == aws.IONQ_ENTERPRISE_ARN
        assert "ionq" in request["deviceParameters"]
        arn = "arn:aws:braket:us-east-1:123456789012:quantum-task/" + request["clientToken"]
        assert arn not in self.requests
        self.requests[arn] = request
        return arn

    def task(self, arn):
        r = self.requests[arn]
        return dict(
            quantumTaskArn=arn,
            status="COMPLETED",
            deviceArn=r["deviceArn"],
            shots=r["shots"],
            outputS3Bucket=r["outputS3Bucket"],
            tags=r["tags"],
            endedAt=aws.now(),
        )

    def result(self, meta):
        arn = meta["quantumTaskArn"]
        request = self.requests[arn]
        p = self.inputs[request["clientToken"]]
        mapping = p["clbit_to_qubit"]
        measured = sorted(mapping)
        ideal = next(iter(p["reference"]))
        good = "".join(ideal[::-1][mapping.index(q)] for q in measured)
        bad = ("0" if good[0] == "1" else "1") + good[1:]
        successes = 95 - p["local_check"]["gates"] % 91
        return json.dumps(
            {
                "taskMetadata": dict(id=arn, deviceId=meta["deviceArn"], shots=100),
                "additionalMetadata": {"action": json.loads(request["action"])},
                "measuredQubits": measured,
                "measurementProbabilities": {good: successes / 100, bad: (100 - successes) / 100},
            }
        )


def test_plan_and_roles():
    rows = campaign.plan()
    assert Counter(r["stage"] for r in rows) == {"training": 25, "validation": 4}
    assert campaign.estimate(rows) == Decimal("240.70")
    assert len(set(r["key"] for r in rows)) == 29
    assert all(r["shots"] == 100 and campaign_role(r["campaign_id"]) == r["split"] for r in rows)
    sets = {s: {r["config"] for r in rows if r["stage"] == s} for s in campaign.STAGES}
    assert not sets["training"] & sets["validation"]
    assert rows[0]["config"] == "BV11-ONES"
    assert set(circuits.archive()) & sets["training"] == circuits.ANCHORS.keys()
    assert not set(circuits.archive()) & sets["validation"]
    assert not set.union(*sets.values()) & study.IONQ_VAL
    assert {r["device_arn"] for r in rows} == {aws.IONQ_ENTERPRISE_ARN}


def test_wrong_wide_reference_fails():
    circuit, _, reference, _ = circuits.circuit_inputs("ghz", "GHZ36")
    compiled, braket, action = aws.data.translate(circuit)
    mapping = aws.data.measurement_map(compiled)
    assert set(reference) == {"0" * 36, "1" * 36}
    with pytest.raises(ValueError, match="analytical output"):
        circuits.verify_sparse(braket, action, mapping, {"0" * 36: 1.0}, 100)


@pytest.mark.parametrize("reason", ["missing", "forbidden", "wrong-region"])
def test_cli_rejects_unusable_bucket_before_freeze(tmp_path, monkeypatch, reason):
    from botocore.exceptions import ClientError

    def head_bucket(Bucket):
        assert Bucket == "operator-results"
        if reason == "wrong-region":
            return {"BucketRegion": "us-west-1"}
        code = "404" if reason == "missing" else "403"
        raise ClientError({"Error": {"Code": code}}, "HeadBucket")

    def connect(self, profile, region):
        assert profile == "operator" and region == "us-east-1"
        self.region = region
        self.s3 = SimpleNamespace(head_bucket=head_bucket)

    monkeypatch.setattr(campaign, "ROOT", tmp_path)
    monkeypatch.setattr(aws.AWSClient, "__init__", connect)
    with pytest.raises(ValueError, match="us-east-1"):
        campaign.main(["prepare", "--bucket", "operator-results", "--profile", "operator"])
    assert not list(tmp_path.iterdir())


@pytest.fixture(scope="module")
def prepared(tmp_path_factory):
    root = tmp_path_factory.mktemp("ionq") / "data" / campaign.CAMPAIGN
    campaign.prepare(root, "test-results")
    return root


def test_preparation(prepared, monkeypatch):
    entries = campaign.records(prepared)
    hashes = aws.file_hash(prepared / "manifest.json")
    monkeypatch.setattr(campaign, "ROOT", prepared)
    monkeypatch.setattr(aws, "AWSClient", lambda profile, region: FakeIonQ(entries))
    campaign.main(["prepare", "--bucket", "test-results"])
    assert aws.file_hash(prepared / "manifest.json") == hashes
    with pytest.raises(ValueError, match="different bucket"):
        campaign.prepare(prepared, "other-results")
    assert len({p["run_id"] for _, _, p, _ in entries}) == 29
    for row, path, p, journal in entries:
        assert journal["status"] == "prepared"
        assert path.parent.name == campaign.CAMPAIGN
        check = p["local_check"]
        assert 0 < check["gates"] <= 2000
        assert check["max_probability_error"] < 1e-8
        assert check["active_qubits"] == list(range(p["logical_features"]["num_qubits"]))
        assert set(check["counts"]) <= set(p["reference"])
        if row["group"] == "anchor":
            _, old, original, _ = circuits.archive()[row["config"]]
            assert aws.read_json(path / "action.json") == aws.read_json(old / "action.json")
            assert p["success_set"] == original["success_set"]
        else:
            assert len(p["success_set"]) == (3 if row["algorithm"] == "pe" else len(p["reference"]))
    for stage in campaign.STAGES:
        assert any(len(p["clbit_to_qubit"]) == 36 for _, _, p, _ in campaign.select(entries, stage))
    assert sorted(
        p["logical_features"]["num_qubits"] for r, _, p, _ in entries if r["group"] == "anchor"
    ) == [2, 3, 5, 6, 10]
    assert sorted(
        p["logical_features"]["num_qubits"] for r, _, p, _ in campaign.select(entries, "validation")
    ) == [12, 18, 30, 36]


def test_full_rehearsal(prepared, tmp_path, monkeypatch):
    shutil.copytree(prepared.parents[1], tmp_path / "experiments")
    root = tmp_path / "experiments" / "data" / campaign.CAMPAIGN
    client = FakeIonQ(campaign.records(root))
    with pytest.raises(ValueError, match="240.70"):
        campaign.submit(root, client, "training", "199.20")
    with pytest.raises(ValueError, match="Finish training"):
        validation.freeze(root, campaign.records(root))
    with pytest.raises(ValueError, match="Freeze predictions"):
        campaign.submit(root, client, "validation", "240.70")
    client.status = "OFFLINE"
    assert campaign.submit(root, client, "training", "240.70") == {"ionq"}
    assert not client.requests
    client.status = "ONLINE"
    monkeypatch.setattr(campaign, "ROOT", root)
    monkeypatch.setattr(aws, "AWSClient", lambda profile, region: client)

    def run(stage, first=False):
        campaign.main(
            ["submit", "--stage", stage, "--available-usd", "240.70"]
            + (["--first-per-device"] if first else [])
        )
        campaign.main(["recover", "--stage", stage, "--wait"])

    run("training", first=True)
    run("training", first=True)
    assert len(client.requests) == 1
    run("training")
    assert len(client.requests) == 25
    incomplete = campaign.records(root)
    incomplete[0][-1]["status"] = "failed"
    with pytest.raises(ValueError, match="All 25"):
        validation.freeze(root, incomplete)

    def mock_fit(folder, bundle, features):
        assert len(bundle.frame) == 25
        assert set(bundle.frame["meta.split"]) == {"train"}
        assert set(bundle.frame["meta.backend_name"]) == {"Forte-Enterprise-1"}
        assert set(features.index) == set(circuits.archive()) | set(circuits.VALIDATION.values())
        assert not set(bundle.frame["meta.config_id"]) & set(circuits.UNSEEN)
        folds = pd.read_csv(folder / "folds.csv", index_col=0)
        assert folds.shape == (25, 3)
        assert all(folds[c].value_counts().tolist() == [5] * 5 for c in folds)
        return {}, pd.DataFrame(0.5, index=features.index, columns=list(TARGETS))

    monkeypatch.setattr(validation, "fit_predict", mock_fit)
    campaign.main(["freeze-predictions"])
    with pytest.raises(ValueError, match="already frozen"):
        campaign.main(["freeze-predictions"])
    with pytest.raises(ValueError, match="Commit"):
        run("validation")
    commit = SimpleNamespace(returncode=0, stdout=(root / "predictions.json").read_bytes())
    monkeypatch.setattr(validation, "subprocess", SimpleNamespace(run=lambda *a, **kw: commit))
    run("validation")
    frame = campaign.export(root)
    assert len(frame) == len(client.requests) == 29
    assert frame["meta.job_id"].is_unique
    scores = validation.score(root, campaign.records(root))
    assert len(scores) == 12 * len(TARGETS)
    assert set(frame["meta.backend_name"]) == {"Forte-Enterprise-1"}
    assert set(scores.query("evaluation == 'prospective'")["config"]) == set(
        circuits.VALIDATION.values()
    )
    transfer = scores.query("evaluation == 'retrospective'")
    assert set(transfer.device) == {"Forte-1"}
    assert set(transfer.query("group == 'seen_config'")["config"]) == set(circuits.ANCHORS)
    assert set(transfer.query("group == 'unseen_config'")["config"]) == set(circuits.UNSEEN)
    pairs = pd.read_csv(root / "matched_pairs.csv")
    assert len(pairs) == 5 * len(TARGETS)
    assert set(pairs["config"]) == set(circuits.ANCHORS)
    assert set(pairs["qubits"]) == {2, 3, 5, 6, 10}
    assert set(pairs.enterprise_task_arn) <= set(frame["meta.job_id"])
    assert not set(pairs.forte_task_arn) & set(frame["meta.job_id"])
    assert pairs.enterprise_minus_forte_observed.to_numpy() == pytest.approx(
        (pairs.enterprise_training_observed - pairs.forte_observed).to_numpy()
    )
    assert scores["absolute_error"].notna().all()
    assert scores.query('target == "success"')["success_interval_95_wilson"].notna().all()
    # Exercise the static builder against the complete mock validation run.
    from dashboard.build import load_tables

    tables = root.parents[1] / "dataset_out"
    (tables / "dataset.csv").write_text("meta.run_id\n")
    (tables / "references.csv").write_text("run_id,accepted_json,ideal_json\n")
    (tables / study.CAMPAIGN).mkdir()
    shutil.copy(study.dataset_path(study.CAMPAIGN_DIR), tables / study.CAMPAIGN / "dataset.csv")
    panel = load_tables(tables)["ionqValidation"]
    assert panel["training"] == 25 and panel["planned"] == 4
    assert len(panel["points"]) == 12
    for point in panel["points"]:
        measured = scores[scores.config == point["config"]].set_index("target")
        assert point["observed"] == pytest.approx(measured.observed.to_dict())
        assert point["predicted"] == pytest.approx(measured.predicted.to_dict())
    assert "arn:aws" not in json.dumps(panel)
    (root / "predictions.json").write_text("{}")
    with pytest.raises(ValueError, match="frozen training checkpoint"):
        load_tables(tables)
    with pytest.raises(ValueError, match="Changed predictions"):
        validation.verify_predictions(root, campaign.records(root))
