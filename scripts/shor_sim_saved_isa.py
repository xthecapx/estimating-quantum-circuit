#!/usr/bin/env python3
"""Simulate the exact saved ISA circuits that ran on hardware (offline, no QPU).

One record per (backend, config) for every Shor N=15 config on Fez and Kingston.
Loads `isa.qpy` and the frozen success set from `prepared.json`, then runs
  - noiseless Aer on the saved ISA circuit (a bug or label check: expect about 0.5),
  - noisy Aer from the matching fake backend (what calibration noise alone predicts),
and reports both beside the mean hardware success of that record.

Usage: PYTHONPATH=. .venv/bin/python scripts/shor_sim_saved_isa.py --out report/shor_sim_saved_isa.csv
"""
from __future__ import annotations
import argparse, json, pathlib
import pandas as pd
from qiskit import qpy
from qiskit_aer import AerSimulator
from qiskit_ibm_runtime import fake_provider

V2 = pathlib.Path("experiments/shor/data/qpu/v2")
FAKE = {"ibm_kingston": "FakeKingston", "ibm_fez": "FakeFez"}


def rate(counts, success):
    n = sum(counts.values())
    return sum(v for k, v in counts.items() if k.replace(" ", "") in success) / n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--shots", type=int, default=8192)
    a = ap.parse_args()
    ideal = AerSimulator(method="statevector")
    noisy = {k: AerSimulator.from_backend(getattr(fake_provider, v)()) for k, v in FAKE.items()}
    rows, seen = [], set()
    for f in sorted(V2.glob("SHOR-N15*_IBM_ibm_*.json")):
        d = json.load(open(f))
        be, cid = d["backend_name"], d["config_id"]
        if be not in FAKE or (be, cid) in seen:
            continue
        art = V2 / d["artifact_directory"]
        prep = json.load(open(art / "prepared.json"))
        succ = set(prep["payload"]["success_set"])
        with open(art / "isa.qpy", "rb") as fh:
            isa = qpy.load(fh)[0]
        hw = [r["success_rate"] for r in d["individual_results"]
              if r.get("status") == "completed" and "success_rate" in r]
        if not hw:
            continue
        p_u = prep["config"]["classical_random_prob"]
        p_ideal = rate(ideal.run(isa, shots=a.shots).result().get_counts(), succ)
        p_noisy = rate(noisy[be].run(isa, shots=a.shots).result().get_counts(), succ)
        p_hw = sum(hw) / len(hw)
        sig = lambda x: (x - p_u) / (0.5 - p_u)
        rows.append({
            "backend": be, "config_id": cid, "record": f.stem[-8:],
            "two_q_gates": isa.count_ops().get("cz", 0), "depth": isa.depth(),
            "uniform": round(p_u, 5),
            "p_noiseless": round(p_ideal, 4), "p_noisy_sim": round(p_noisy, 4),
            "p_hardware": round(p_hw, 4),
            "signal_noiseless": round(sig(p_ideal), 3), "signal_noisy_sim": round(sig(p_noisy), 3),
            "signal_hardware": round(sig(p_hw), 3),
            "gap_p_sim_minus_hw": round(p_noisy - p_hw, 4),
        })
        seen.add((be, cid))
        print(rows[-1], flush=True)
    pd.DataFrame(rows).to_csv(a.out, index=False)


if __name__ == "__main__":
    main()
