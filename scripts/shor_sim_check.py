#!/usr/bin/env python3
"""Offline simulation check for the Shor N=15 hardware circuits.

Question: are the near-zero normalized signals of the a=2 and a=7 families on
Fez and Kingston explained by the circuit or the success label (a bug), by noise,
or by neither? No QPU jobs are submitted and no network access is needed.

For every configuration it reports, with the exact hardware circuit builder
(`strategy="swap_network"`) and success rule:
  1. logical circuit, noiseless Aer
  2. transpiled circuit (fake backend, optimization level 3, seed 11), noiseless Aer
  3. transpiled circuit, noisy Aer from the fake backend calibration

Usage:
    PYTHONPATH=. .venv/bin/python scripts/shor_sim_check.py --out report/shor_sim_check.csv
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import pandas as pd
from qiskit import transpile
from qiskit_aer import AerSimulator
from qiskit_ibm_runtime import fake_provider
from qward.algorithms import Shor

from experiments.shor.shor_configs import CONFIGS_BY_ID
from experiments.shor.shor_success_metrics import evaluate_counts

CONFIG_IDS = (
    [f"SHOR-N15-A2-M{m}" for m in (3, 4, 5, 6)]
    + [f"SHOR-N15-A4-M{m}" for m in (2, 3, 4, 5, 6)]
    + [f"SHOR-N15-M{m}" for m in (3, 4, 5, 6)]  # a=7
)
SEED = 11
OPT_LEVEL = 3


def signal(p: float, p_u: float, p_i: float = 0.5) -> float:
    return (p - p_u) / (p_i - p_u)


def success(counts: dict, cfg) -> float:
    counts = {k.replace(" ", ""): v for k, v in counts.items()}
    shots = sum(counts.values())
    ev = evaluate_counts(
        counts,
        a=cfg.a,
        N=cfg.N,
        num_control=cfg.num_control,
        true_order=cfg.true_order,
        random_chance=cfg.classical_random_prob,
    )
    assert shots > 0
    return ev.success_rate


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--shots", type=int, default=1024)
    ap.add_argument("--noisy-shots", type=int, default=1024)
    ap.add_argument("--backends", default="FakeKingston,FakeFez")
    ap.add_argument("--configs", default=",".join(CONFIG_IDS))
    args = ap.parse_args()

    rows = []
    ideal_sim = AerSimulator(method="statevector")
    for backend_name in args.backends.split(","):
        fake = getattr(fake_provider, backend_name)()
        noisy_sim = AerSimulator.from_backend(fake)
        for cid in args.configs.split(","):
            cfg = CONFIGS_BY_ID[cid]
            t0 = time.perf_counter()
            logical = Shor(
                cfg.N, cfg.a, num_control=cfg.num_control,
                strategy=cfg.strategy, use_barriers=True,
            ).circuit
            p_u = cfg.classical_random_prob

            p_logical = success(
                ideal_sim.run(transpile(logical, ideal_sim, optimization_level=1),
                              shots=args.shots).result().get_counts(), cfg)

            isa = transpile(logical, backend=fake, optimization_level=OPT_LEVEL,
                            seed_transpiler=SEED)
            ops = isa.count_ops()
            two_q = sum(v for k, v in ops.items() if k in ("cz", "ecr", "cx"))
            p_isa = success(
                ideal_sim.run(isa, shots=args.shots).result().get_counts(), cfg)
            p_noisy = success(
                noisy_sim.run(isa, shots=args.noisy_shots).result().get_counts(), cfg)

            rows.append({
                "fake_backend": backend_name,
                "config_id": cid,
                "a": cfg.a,
                "M": cfg.num_control,
                "total_qubits": cfg.num_qubits,
                "two_q_gates": two_q,
                "depth": isa.depth(),
                "uniform_baseline": round(p_u, 5),
                "p_logical_noiseless": round(p_logical, 4),
                "p_isa_noiseless": round(p_isa, 4),
                "p_isa_noisy": round(p_noisy, 4),
                "signal_logical_noiseless": round(signal(p_logical, p_u), 4),
                "signal_isa_noiseless": round(signal(p_isa, p_u), 4),
                "signal_isa_noisy": round(signal(p_noisy, p_u), 4),
                "seconds": round(time.perf_counter() - t0, 1),
            })
            print(rows[-1], flush=True)
            args.out.parent.mkdir(parents=True, exist_ok=True)
            pd.DataFrame(rows).to_csv(args.out, index=False)


if __name__ == "__main__":
    main()
