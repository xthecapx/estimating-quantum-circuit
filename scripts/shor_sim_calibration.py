#!/usr/bin/env python3
"""Calibrate the noisy simulator against hardware on circuits that DO work (offline).

For Grover / QFT / phase-estimation ISA circuits that ran on Fez and Kingston in
the 60-600 two-qubit gate band, compare noisy fake-backend simulation with the
hardware success rate. If the simulator over-predicts there as much as it does
for Shor a=2 / a=7, the Shor gap is a general simulator-vs-hardware gap, not
something specific to Shor.

Usage: PYTHONPATH=. .venv/bin/python scripts/shor_sim_calibration.py --out report/shor_sim_calibration.csv
"""
from __future__ import annotations
import argparse, json, pathlib
import pandas as pd
from qiskit import QuantumCircuit, qpy
from qiskit_aer import AerSimulator
from qiskit_ibm_runtime import fake_provider

FAKE = {"ibm_kingston": "FakeKingston", "ibm_fez": "FakeFez"}
ALGS = {"GROVER": "grover", "QFT": "qft", "PHASE-ESTIMATION": "phase_estimation"}


def compact(isa):
    """Keep only qubits that carry a real operation; drop barriers and delays on idle qubits."""
    skip = {"barrier", "delay"}
    used = sorted({isa.find_bit(x).index for i in isa.data
                   if i.operation.name not in skip for x in i.qubits})
    idx = {u: k for k, u in enumerate(used)}
    c = QuantumCircuit(len(used), isa.num_clbits)
    for i in isa.data:
        qs = [isa.find_bit(x).index for x in i.qubits]
        if not all(q in idx for q in qs):
            continue
        c.append(i.operation, [idx[q] for q in qs], [isa.find_bit(b).index for b in i.clbits])
    return c


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True)
    ap.add_argument("--shots", type=int, default=4096)
    ap.add_argument("--min-cz", type=int, default=60); ap.add_argument("--max-cz", type=int, default=600)
    ap.add_argument("--max-qubits", type=int, default=14)
    a = ap.parse_args()
    sims = {k: AerSimulator.from_backend(getattr(fake_provider, v)()) for k, v in FAKE.items()}
    rows, seen, skipped = [], set(), {"backend": 0, "dup": 0, "gates": 0, "width": 0, "no_hw": 0, "no_succ": 0}
    for alg, folder in ALGS.items():
        v2 = pathlib.Path(f"experiments/{folder}/data/qpu/v2")
        for f in sorted(v2.glob("*_IBM_ibm_*.json")):
            d = json.load(open(f)); be, cid = d["backend_name"], d["config_id"]
            if be not in FAKE: skipped["backend"] += 1; continue
            if (be, cid) in seen: skipped["dup"] += 1; continue
            art = v2 / d["artifact_directory"]
            with open(art / "isa.qpy", "rb") as fh: isa = qpy.load(fh)[0]
            cz = isa.count_ops().get("cz", 0)
            if not (a.min_cz <= cz <= a.max_cz): skipped["gates"] += 1; continue
            succ = set(json.load(open(art / "prepared.json"))["payload"].get("success_set") or [])
            if not succ: skipped["no_succ"] += 1; continue
            hw = [r["success_rate"] for r in (d.get("individual_results") or [])
                  if r.get("status") == "completed" and "success_rate" in r]
            if not hw: skipped["no_hw"] += 1; continue
            c = compact(isa)
            if c.num_qubits > a.max_qubits: skipped["width"] += 1; continue
            cts = sims[be].run(c, shots=a.shots).result().get_counts()
            n = sum(cts.values())
            sim = sum(v for k, v in cts.items() if k.replace(" ", "") in succ) / n
            rows.append(dict(alg=alg, backend=be, config=cid, two_q=cz, depth=isa.depth(),
                             qubits=c.num_qubits, p_sim_noisy=round(sim, 4),
                             p_hw=round(sum(hw) / len(hw), 4), success_set=len(succ)))
            seen.add((be, cid)); print(rows[-1], flush=True)
    print("skipped", skipped)
    pd.DataFrame(rows).to_csv(a.out, index=False)


if __name__ == "__main__":
    main()
