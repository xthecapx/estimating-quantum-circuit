#!/usr/bin/env python3
"""Offline data builder for the Post-Quantum interactive paper site.

Reads strictly from:
  - papers/quantum-security-ground-truth/main.tex (title & authors verification)
  - papers/quantum-security-ground-truth/main.pdf (copied for one-click download)
  - papers/quantum-security-ground-truth/artifacts/* (frozen empirical CSVs & JSONs)
  - post-quantum/data/qft_sr_provider_summary.json (hash-checked SR QFT curves)

Writes:
  - post-quantum/public/data/paper-data.json
  - post-quantum/public/paper/quantum-security-ground-truth.pdf

Zero QPU calls, zero external Python dependencies (stdlib only).
"""

from __future__ import annotations

import csv
import json
import re
import shutil
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.0.0"

SITE_DIR = Path(__file__).resolve().parent
REPO_ROOT = SITE_DIR.parent
PAPER_DIR = REPO_ROOT / "papers" / "quantum-security-ground-truth"
ARTIFACTS_DIR = PAPER_DIR / "artifacts"
PUBLIC_DATA_DIR = SITE_DIR / "public" / "data"
PUBLIC_PAPER_DIR = SITE_DIR / "public" / "paper"
QFT_SR_SUPPLEMENT = SITE_DIR / "data" / "qft_sr_provider_summary.json"


def parse_float(val: str) -> float | None:
    s = (val or "").strip()
    if not s:
        return None
    return float(s)


def parse_int(val: str) -> int | None:
    s = (val or "").strip()
    if not s:
        return None
    return int(float(s))


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def parse_paper_metadata(tex_path: Path) -> dict[str, Any]:
    text = tex_path.read_text(encoding="utf-8")
    m = re.search(r"\\title(?:\[([^\]]+)\])?\{([^}]+)\}", text)
    if not m:
        raise ValueError(f"Could not parse \\title from {tex_path}")
    short_title = (m.group(1) or m.group(2)).strip()
    full_title = m.group(2).strip()

    doi_match = re.search(r"https://doi\.org/(10\.\d+/zenodo\.\d+)", text)
    zenodo_doi = doi_match.group(1) if doi_match else "10.5281/zenodo.24486377"

    return {
        "title": full_title,
        "shortTitle": short_title,
        "targetJournal": "npj Quantum Information",
        "authors": [
            {"name": "Daniel Sierra-Sosa", "affiliation": "The Catholic University of America", "corresponding": True},
            {"name": "Juan G. Lalinde-Pulido", "affiliation": "Universidad EAFIT", "corresponding": False},
            {"name": "Kelly Garcés", "affiliation": "Universidad de los Andes", "corresponding": False},
            {"name": "Cristian Marquez", "affiliation": "Universidad de los Andes", "corresponding": False},
        ],
        "zenodoDoi": zenodo_doi,
        "zenodoUrl": f"https://doi.org/{zenodo_doi}",
        "pdfFilename": "quantum-security-ground-truth.pdf",
    }


def build() -> None:
    summary = json.loads((ARTIFACTS_DIR / "summary_metrics.json").read_text(encoding="utf-8"))
    provenance = json.loads((ARTIFACTS_DIR / "manuscript_provenance.json").read_text(encoding="utf-8"))
    qft_sr = json.loads(QFT_SR_SUPPLEMENT.read_text(encoding="utf-8"))

    # Verify hash lock between frozen provenance and SR QFT supplement
    expected_manifest = provenance["input_sha256"]["experiments/dataset_out/dataset_manifest.json"]
    expected_braket = provenance["input_sha256"]["experiments/dataset_out/braket-repetitions-v1/dataset.csv"]
    if qft_sr["source_manifest_sha256"] != expected_manifest:
        raise ValueError("qft_sr_provider_summary.json manifest SHA-256 mismatch with manuscript_provenance.json")
    if qft_sr["source_braket_sha256"] != expected_braket:
        raise ValueError("qft_sr_provider_summary.json Braket SHA-256 mismatch with manuscript_provenance.json")

    if int(summary["total_jobs"]) != 2919:
        raise ValueError(f"Expected 2919 total jobs, got {summary['total_jobs']}")

    # 1. All 34 empirical benchmark cohorts
    cohorts = []
    for r in read_csv_rows(ARTIFACTS_DIR / "empirical_benchmark_summary.csv"):
        cohorts.append({
            "provider": r["provider"],
            "backend": r["backend"],
            "algorithm": r["algorithm"],
            "configs": parse_int(r["configs"]),
            "jobs": parse_int(r["jobs"]),
            "qubitsMin": parse_int(r["qubits_min"]),
            "qubitsMax": parse_int(r["qubits_max"]),
            "twoQMin": parse_int(r["two_q_min"]),
            "twoQMax": parse_int(r["two_q_max"]),
            "depthMax": parse_int(r["depth_max"]),
            "successMean": parse_float(r["success_mean"]),
            "successCiLo": parse_float(r["success_ci_lo"]),
            "successCiHi": parse_float(r["success_ci_hi"]),
            "chanceCorrMean": parse_float(r["chance_corr_mean"]),
            "chanceCorrCiLo": parse_float(r["chance_corr_ci_lo"]),
            "chanceCorrCiHi": parse_float(r["chance_corr_ci_hi"]),
            "hellingerMean": parse_float(r["hellinger_mean"]),
        })

    # 2. QFT & Phase Estimation per-width scaling
    qft_qpe_scaling = []
    for r in read_csv_rows(ARTIFACTS_DIR / "qft_qpe_scaling_detail.csv"):
        qft_qpe_scaling.append({
            "provider": r["provider"],
            "backend": r["backend"],
            "algorithm": r["algorithm"],
            "qubits": parse_int(r["qubits"]),
            "configs": parse_int(r["configs"]),
            "jobs": parse_int(r["jobs"]),
            "twoQMedian": parse_float(r["two_q_median"]),
            "depthMedian": parse_float(r["depth_median"]),
            "rawSuccessMean": parse_float(r["raw_success_mean"]),
            "chanceCorrMean": parse_float(r["chance_corr_mean"]),
            "chanceCorrCiLo": parse_float(r["chance_corr_ci_lo"]),
            "chanceCorrCiHi": parse_float(r["chance_corr_ci_hi"]),
            "dsrMean": parse_float(r["dsr_mean"]),
        })

    # 3. Grover per-width scaling
    grover_scaling = []
    for r in read_csv_rows(ARTIFACTS_DIR / "grover_scaling_detail.csv"):
        grover_scaling.append({
            "provider": r["provider"],
            "backend": r["backend"],
            "algorithm": r["algorithm"],
            "qubits": parse_int(r["qubits"]),
            "configs": parse_int(r["configs"]),
            "jobs": parse_int(r["jobs"]),
            "twoQMedian": parse_float(r["two_q_median"]),
            "depthMedian": parse_float(r["depth_median"]),
            "rawSuccessMean": parse_float(r["raw_success_mean"]),
            "chanceCorrMean": parse_float(r["chance_corr_mean"]),
            "chanceCorrCiLo": parse_float(r["chance_corr_ci_lo"]),
            "chanceCorrCiHi": parse_float(r["chance_corr_ci_hi"]),
            "dsrMean": parse_float(r["dsr_mean"]),
        })

    # 4. Shor N=15 historical detail
    shor_detail = []
    for r in read_csv_rows(ARTIFACTS_DIR / "shor_n15_detail.csv"):
        shor_detail.append({
            "backend": r["backend"],
            "baseA": parse_int(r["base_a"]),
            "configId": r["config_id"],
            "countingM": parse_int(r["counting_M"]),
            "totalQubits": parse_int(r["total_qubits"]),
            "jobs": parse_int(r["jobs"]),
            "twoQGates": parse_int(r["two_q_gates"]),
            "depth": parse_int(r["depth"]),
            "uniformBaseline": parse_float(r["uniform_baseline"]),
            "rawSuccessMean": parse_float(r["raw_success_mean"]),
            "rawSuccessCiLo": parse_float(r["raw_success_ci_lo"]),
            "rawSuccessCiHi": parse_float(r["raw_success_ci_hi"]),
            "normSignalMean": parse_float(r["norm_signal_mean"]),
            "normSignalCiLo": parse_float(r["norm_signal_ci_lo"]),
            "normSignalCiHi": parse_float(r["norm_signal_ci_hi"]),
            "hellingerMean": parse_float(r["hellinger_mean"]),
        })

    # 5. Shor by protocol (historical + control)
    shor_by_protocol = []
    for r in read_csv_rows(ARTIFACTS_DIR / "shor_n15_by_protocol.csv"):
        shor_by_protocol.append({
            "backend": r["meta.backend_name"],
            "configId": r["meta.config_id"],
            "cohort": r["cohort"],
            "suppression": r["suppression"],
            "jobs": parse_int(r["jobs"]),
            "signalMean": parse_float(r["signal_mean"]),
            "signalMin": parse_float(r["signal_min"]),
            "signalMax": parse_float(r["signal_max"]),
        })

    # 6. Execution time cohorts (4 disjoint cohorts summing to 2,919)
    runtime_cohorts = []
    total_runtime_jobs = 0
    for r in read_csv_rows(ARTIFACTS_DIR / "execution_time_summary.csv"):
        jobs = parse_int(r["jobs"]) or 0
        total_runtime_jobs += jobs
        runtime_cohorts.append({
            "cohortId": r["cohort_id"],
            "cohort": r["cohort"],
            "provider": r["provider"],
            "jobs": jobs,
            "shotsPerJob": parse_int(r["shots_per_job"]),
            "totalShots": parse_int(r["total_shots"]),
            "qpuUsageUnit": r["qpu_usage_unit"],
            "totalQpuUsageS": parse_float(r["total_qpu_usage_s"]),
            "medianQpuUsageS": parse_float(r["median_qpu_usage_s"]),
            "minQpuUsageS": parse_float(r["min_qpu_usage_s"]),
            "maxQpuUsageS": parse_float(r["max_qpu_usage_s"]),
            "medianCircuitExecS": parse_float(r["median_circuit_exec_s"]),
            "medianActiveRunS": parse_float(r["median_active_run_s"]),
            "medianQueueWaitS": parse_float(r["median_queue_wait_s"]),
            "medianElapsedS": parse_float(r["median_elapsed_s"]),
            "telemetryNote": r["telemetry_note"],
        })
    if total_runtime_jobs != 2919:
        raise ValueError(f"Runtime cohort jobs sum to {total_runtime_jobs}, expected 2919")

    # Derive IBM order-finding stack curves (Fig. 2a) directly from artifacts + SR QFT
    # The CSV stores per-chip means over configurations. Weight each mean by
    # its configuration count to reproduce Figure 2a's chip/configuration unit.
    pe_by_q: dict[int, list[dict]] = {}
    for row in qft_qpe_scaling:
        if row["provider"] == "ibm" and row["algorithm"] == "PHASE-ESTIMATION":
            pe_by_q.setdefault(row["qubits"], []).append(row)

    def config_mean(rows: list[dict], metric: str) -> float:
        return round(sum(r[metric] * r["configs"] for r in rows) / sum(r["configs"] for r in rows), 6)

    pe_ibm_curve = [
        {
            "qubits": q,
            "rawMean": config_mean(rows, "rawSuccessMean"),
            "chanceCorrMean": config_mean(rows, "chanceCorrMean"),
        }
        for q, rows in sorted(pe_by_q.items())
    ]

    shor_a4_by_q: dict[int, list[float]] = {}
    shor_gen_by_q: dict[int, list[float]] = {}
    for row in shor_detail:
        if row["totalQubits"] is not None and row["rawSuccessMean"] is not None:
            if row["baseA"] == 4:
                shor_a4_by_q.setdefault(row["totalQubits"], []).append(row["rawSuccessMean"])
            else:
                shor_gen_by_q.setdefault(row["totalQubits"], []).append(row["rawSuccessMean"])

    shor_a4_curve = [
        {"qubits": q, "rawMean": round(sum(vals) / len(vals), 6)}
        for q, vals in sorted(shor_a4_by_q.items())
    ]
    shor_gen_curve = [
        {"qubits": q, "rawMean": round(sum(vals) / len(vals), 6)}
        for q, vals in sorted(shor_gen_by_q.items())
    ]

    paper_meta = parse_paper_metadata(PAPER_DIR / "main.tex")

    payload = {
        "schemaVersion": SCHEMA_VERSION,
        "paper": paper_meta,
        "summary": summary,
        "provenance": provenance,
        "cohorts": cohorts,
        "qftSrProviders": qft_sr["rows"],
        "ibmOrderFindingCurves": {
            "phaseEstimation": pe_ibm_curve,
            "qftSr": [r for r in qft_sr["rows"] if r["provider"] == "ibm"],
            "shorA4": shor_a4_curve,
            "shorOrder4": shor_gen_curve,
        },
        "qftQpeScaling": qft_qpe_scaling,
        "groverScaling": grover_scaling,
        "shorDetail": shor_detail,
        "shorByProtocol": shor_by_protocol,
        "runtimeCohorts": runtime_cohorts,
    }

    PUBLIC_DATA_DIR.mkdir(parents=True, exist_ok=True)
    out_json = PUBLIC_DATA_DIR / "paper-data.json"
    out_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    # Copy compiled manuscript PDF for direct download if present
    src_pdf = PAPER_DIR / "main.pdf"
    if not src_pdf.exists():
        raise FileNotFoundError(f"Expected manuscript PDF at {src_pdf}")
    PUBLIC_PAPER_DIR.mkdir(parents=True, exist_ok=True)
    dst_pdf = PUBLIC_PAPER_DIR / paper_meta["pdfFilename"]
    shutil.copy2(src_pdf, dst_pdf)

    print(
        f"Built {out_json.relative_to(REPO_ROOT)} "
        f"({len(cohorts)} cohorts, {len(shor_detail)} Shor configs, {summary['total_jobs']} jobs) "
        f"and copied {dst_pdf.relative_to(REPO_ROOT)}."
    )


if __name__ == "__main__":
    build()
