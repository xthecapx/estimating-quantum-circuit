#!/usr/bin/env python3
"""Build reproducible tables, summary JSON, and publication figures for the
Quantum Security Ground Truth paper.

All outputs are written strictly inside:
  papers/quantum-security-ground-truth/artifacts/
  papers/quantum-security-ground-truth/figures/

Run from the repository root:
  .venv/bin/python papers/quantum-security-ground-truth/scripts/build_qsec_ground_truth_artifacts.py
"""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

# Ensure Matplotlib has a writable cache dir in sandboxed environments
if not os.environ.get("MPLCONFIGDIR"):
    os.environ["MPLCONFIGDIR"] = tempfile.mkdtemp(prefix="mpl_qsec_")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd


REPO_ROOT = Path(__file__).resolve().parents[3]
PAPER_DIR = Path(__file__).resolve().parents[1]
ARTIFACTS_DIR = PAPER_DIR / "artifacts"
FIGURES_DIR = PAPER_DIR / "figures"

IBM_EXPORT_DIR = REPO_ROOT / "experiments" / "dataset_out"
BRAKET_CSV = IBM_EXPORT_DIR / "braket-repetitions-v1" / "dataset.csv"

BOOTSTRAP_DRAWS = 1000
BOOTSTRAP_SEED = 42

# Colorblind-safe Okabe-Ito palette
PALETTE = {
    "SHOR": "#D55E00",              # vermilion
    "GROVER": "#CC79A7",            # reddish purple
    "PHASE-ESTIMATION": "#0072B2",  # blue
    "QFT": "#56B4E9",               # sky blue
    "BERNSTEIN-VAZIRANI": "#009E73",# bluish green
    "GHZ": "#E69F00",               # orange
    "RANDOM-VOLUMETRIC": "#7F7F7F", # neutral gray
    "VTP": "#332288",               # indigo
}

BACKEND_COLORS = {
    "ibm_kingston": "#0072B2",
    "ibm_fez": "#56B4E9",
    "ibm_marrakesh": "#009E73",
    "Cepheus-1-108Q": "#D55E00",
    "Forte-1": "#CC79A7",
}

BACKEND_LABELS = {
    "ibm_kingston": "IBM Kingston (156q Heron r2)",
    "ibm_fez": "IBM Fez (156q Heron r2)",
    "ibm_marrakesh": "IBM Marrakesh (156q Heron r2, val)",
    "Cepheus-1-108Q": "Rigetti Cepheus-1-108Q (108q)",
    "Forte-1": "IonQ Forte-1 (36q, n=10 expl.)",
}


def setup_plot_style() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "axes.titlesize": 10,
        "axes.titleweight": "bold",
        "axes.labelsize": 9,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "legend.fontsize": 7.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "grid.linestyle": "--",
        "figure.dpi": 150,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
    })


def config_cluster_bootstrap_mean(
    values: np.ndarray,
    n_draws: int = BOOTSTRAP_DRAWS,
    seed: int = BOOTSTRAP_SEED,
) -> tuple[float, float | None, float | None]:
    """Compute mean and 95% percentile bootstrap CI over configuration-level means."""
    arr = np.asarray(values, dtype=float)
    arr = arr[~np.isnan(arr)]
    if len(arr) == 0:
        return (float("nan"), None, None)
    point = float(np.mean(arr))
    if len(arr) < 2:
        return (point, None, None)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(n_draws, len(arr)))
    means = arr[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return (point, float(lo), float(hi))


def load_ibm_dataset() -> pd.DataFrame:
    manifest_path = IBM_EXPORT_DIR / "dataset_manifest.json"
    manifest = json.loads(manifest_path.read_text())
    usecols = [
        "meta.algorithm",
        "meta.config_id",
        "meta.backend_name",
        "meta.campaign_id",
        "meta.shots",
        "config.N",
        "config.a",
        "config.period",
        "config.classical_random_prob",
        "a.num_qubits",
        "b.depth",
        "b.two_qubit_gates",
        "b.two_qubit_depth",
        "c.one_qubit_gate_error.median",
        "c.two_qubit_gate_error.median",
        "c.readout_error.median",
        "c.t1_us.median",
        "c.t2_us.median",
        "f.fidelity.success_rate",
        "f.fidelity.chance_corrected_success",
        "f.fidelity.dsr",
        "f.fidelity.hellinger_fidelity",
        "f.fidelity.tvd",
        "g.cost_rus",
        "g.twirling_gates",
        "g.dynamical_decoupling",
    ]
    frames = []
    for part in manifest["parts"]:
        p = IBM_EXPORT_DIR / part["file"]
        df_part = pd.read_csv(p, usecols=usecols)
        if len(df_part) != part["rows"]:
            raise ValueError(
                f"Manifest row mismatch in {part['file']}: expected {part['rows']}, got {len(df_part)}"
            )
        frames.append(df_part)
    ibm = pd.concat(frames, ignore_index=True)
    if len(ibm) != manifest["rows"]:
        raise ValueError(f"Total IBM rows mismatch: expected {manifest['rows']}, got {len(ibm)}")
    ibm["provider"] = "ibm"
    ibm["suppression"] = ibm["g.twirling_gates"].map({True: "tw", False: ""}) + ibm["g.dynamical_decoupling"].map({True: "dd", False: ""})
    ibm.loc[ibm["suppression"] == "", "suppression"] = "none"
    ibm["exec_two_qubit_gates"] = ibm["b.two_qubit_gates"]
    ibm["exec_depth"] = ibm["b.depth"]
    return ibm


def load_braket_dataset() -> pd.DataFrame:
    usecols = [
        "meta.algorithm",
        "meta.config_id",
        "meta.backend_name",
        "meta.campaign_id",
        "meta.shots",
        "a.num_qubits",
        "submitted.depth",
        "submitted.two_qubit_gates",
        "submitted.two_qubit_depth",
        "f.fidelity.success_rate",
        "f.fidelity.chance_corrected_success",
        "f.fidelity.dsr",
        "f.fidelity.hellinger_fidelity",
        "f.fidelity.tvd",
    ]
    brk = pd.read_csv(BRAKET_CSV, usecols=usecols)
    brk["provider"] = np.where(
        brk["meta.backend_name"].str.contains("Cepheus", na=False),
        "rigetti",
        np.where(brk["meta.backend_name"].str.contains("Forte", na=False), "ionq", "other"),
    )
    brk["exec_two_qubit_gates"] = brk["submitted.two_qubit_gates"]
    brk["exec_depth"] = brk["submitted.depth"]
    return brk


def build_empirical_table(combined: pd.DataFrame) -> pd.DataFrame:
    """Empirical benchmark summary: config-clustered means and 95% bootstrap CIs."""
    rows: list[dict[str, Any]] = []
    # Aggregate to configuration level per (provider, backend, algorithm, config_id)
    cfg = combined.groupby(
        ["provider", "meta.backend_name", "meta.algorithm", "meta.config_id"],
        as_index=False,
    ).agg(
        jobs=("f.fidelity.success_rate", "count"),
        qubits=("a.num_qubits", "first"),
        two_q=("exec_two_qubit_gates", "median"),
        depth=("exec_depth", "median"),
        sr=("f.fidelity.success_rate", "mean"),
        adj=("f.fidelity.chance_corrected_success", "mean"),
        dsr=("f.fidelity.dsr", "mean"),
        hf=("f.fidelity.hellinger_fidelity", "mean"),
    )

    for (prov, backend, algo), grp in cfg.groupby(["provider", "meta.backend_name", "meta.algorithm"]):
        sr_m, sr_lo, sr_hi = config_cluster_bootstrap_mean(grp["sr"].to_numpy())
        adj_m, adj_lo, adj_hi = config_cluster_bootstrap_mean(grp["adj"].to_numpy())
        hf_m, hf_lo, hf_hi = config_cluster_bootstrap_mean(grp["hf"].to_numpy())
        rows.append({
            "provider": prov,
            "backend": backend,
            "algorithm": algo,
            "configs": int(len(grp)),
            "jobs": int(grp["jobs"].sum()),
            "qubits_min": int(grp["qubits"].min()),
            "qubits_max": int(grp["qubits"].max()),
            "two_q_min": int(round(grp["two_q"].min())),
            "two_q_max": int(round(grp["two_q"].max())),
            "depth_max": int(round(grp["depth"].max())),
            "success_mean": round(sr_m, 4),
            "success_ci_lo": round(sr_lo, 4) if sr_lo is not None else None,
            "success_ci_hi": round(sr_hi, 4) if sr_hi is not None else None,
            "chance_corr_mean": round(adj_m, 4),
            "chance_corr_ci_lo": round(adj_lo, 4) if adj_lo is not None else None,
            "chance_corr_ci_hi": round(adj_hi, 4) if adj_hi is not None else None,
            "hellinger_mean": round(hf_m, 4),
            "hellinger_ci_lo": round(hf_lo, 4) if hf_lo is not None else None,
            "hellinger_ci_hi": round(hf_hi, 4) if hf_hi is not None else None,
        })
    out = pd.DataFrame(rows).sort_values(["provider", "backend", "algorithm"]).reset_index(drop=True)
    return out


def build_shor_detail(ibm: pd.DataFrame) -> pd.DataFrame:
    shor = ibm[(ibm["meta.algorithm"] == "SHOR") & (ibm["suppression"] == "twdd")].copy()
    # Ideal continued-fraction order-finding success is 0.50 for all N=15 configs
    ideal_success = 0.50
    shor["shor_norm_signal"] = (
        (shor["f.fidelity.success_rate"] - shor["config.classical_random_prob"])
        / (ideal_success - shor["config.classical_random_prob"])
    )
    # Extract M (counting qubits = total_qubits - 4 for N=15)
    shor["counting_M"] = shor["a.num_qubits"] - 4

    rows: list[dict[str, Any]] = []
    for (backend, base_a, cfg_id), grp in shor.groupby(
        ["meta.backend_name", "config.a", "meta.config_id"]
    ):
        sig_m, sig_lo, sig_hi = config_cluster_bootstrap_mean(grp["shor_norm_signal"].to_numpy())
        sr_m, sr_lo, sr_hi = config_cluster_bootstrap_mean(grp["f.fidelity.success_rate"].to_numpy())
        rows.append({
            "backend": backend,
            "base_a": int(base_a),
            "config_id": cfg_id,
            "counting_M": int(grp["counting_M"].iloc[0]),
            "total_qubits": int(grp["a.num_qubits"].iloc[0]),
            "jobs": int(len(grp)),
            "two_q_gates": int(round(grp["b.two_qubit_gates"].median())),
            "depth": int(round(grp["b.depth"].median())),
            "uniform_baseline": round(float(grp["config.classical_random_prob"].iloc[0]), 5),
            "raw_success_mean": round(sr_m, 4),
            "raw_success_ci_lo": round(sr_lo, 4) if sr_lo is not None else None,
            "raw_success_ci_hi": round(sr_hi, 4) if sr_hi is not None else None,
            "norm_signal_mean": round(sig_m, 4),
            "norm_signal_ci_lo": round(sig_lo, 4) if sig_lo is not None else None,
            "norm_signal_ci_hi": round(sig_hi, 4) if sig_hi is not None else None,
            "dsr_mean": round(float(grp["f.fidelity.dsr"].mean()), 4),
            "hellinger_mean": round(float(grp["f.fidelity.hellinger_fidelity"].mean()), 4),
        })
    return pd.DataFrame(rows).sort_values(["backend", "base_a", "counting_M"]).reset_index(drop=True)


def build_width_scaling(combined: pd.DataFrame, algorithms: list[str]) -> pd.DataFrame:
    sub = combined[combined["meta.algorithm"].isin(algorithms)].copy()
    cfg = sub.groupby(
        ["provider", "meta.backend_name", "meta.algorithm", "a.num_qubits", "meta.config_id"],
        as_index=False,
    ).agg(
        jobs=("f.fidelity.success_rate", "count"),
        two_q=("exec_two_qubit_gates", "median"),
        depth=("exec_depth", "median"),
        sr=("f.fidelity.success_rate", "mean"),
        adj=("f.fidelity.chance_corrected_success", "mean"),
        dsr=("f.fidelity.dsr", "mean"),
        hf=("f.fidelity.hellinger_fidelity", "mean"),
    )
    rows: list[dict[str, Any]] = []
    for (prov, backend, algo, q), grp in cfg.groupby(
        ["provider", "meta.backend_name", "meta.algorithm", "a.num_qubits"]
    ):
        adj_m, adj_lo, adj_hi = config_cluster_bootstrap_mean(grp["adj"].to_numpy())
        sr_m, sr_lo, sr_hi = config_cluster_bootstrap_mean(grp["sr"].to_numpy())
        rows.append({
            "provider": prov,
            "backend": backend,
            "algorithm": algo,
            "qubits": int(q),
            "configs": int(len(grp)),
            "jobs": int(grp["jobs"].sum()),
            "two_q_median": round(float(grp["two_q"].median()), 1),
            "depth_median": round(float(grp["depth"].median()), 1),
            "raw_success_mean": round(sr_m, 4),
            "chance_corr_mean": round(adj_m, 4),
            "chance_corr_ci_lo": round(adj_lo, 4) if adj_lo is not None else None,
            "chance_corr_ci_hi": round(adj_hi, 4) if adj_hi is not None else None,
            "dsr_mean": round(float(grp["dsr"].mean()), 4),
        })
    return pd.DataFrame(rows).sort_values(["algorithm", "provider", "backend", "qubits"]).reset_index(drop=True)


def plot_decay_wall(combined: pd.DataFrame) -> None:
    """Clean, minimal two-panel empirical figure focused on the RSA-breaking
    algorithm stack (QFT -> Phase Estimation -> Shor N=15), using the COMPLETE
    IBM Heron r2 dataset (mean across ibm_fez, ibm_kingston, ibm_marrakesh).

    Y-axis: Success Rate (%) as defined in Sierra-Sosa et al. (2026) Eq. (1):
            exact fraction of shots matching the accepted target bitstring(s).
    Design rule: clean colored lines, no marker dots, no unexplained shaded
    regions, ultra-short legends; detailed definitions stay in prose/caption.
    """
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.2, 4.1), gridspec_kw={"wspace": 0.24}
    )

    is_qft_sr = (combined["meta.algorithm"] == "QFT") & (
        combined["meta.config_id"].str.match(r"^SR\d+$", na=False)
    )

    # =========================================================================
    # PANEL A: RSA-Breaking Stack Across ALL IBM Heron r2 Chips (Mean Success Rate)
    # =========================================================================
    ibm_all = combined[combined["provider"] == "ibm"].copy()
    # Shor lines show the main protocol (twirling and DD on). Unsuppressed Shor jobs are
    # corpus rows too; they appear in the Shor figure and control table.
    ibm_all = ibm_all[~((ibm_all["meta.algorithm"] == "SHOR") & (ibm_all["suppression"] != "twdd"))]

    # Aggregate to (backend, config_id) first so repeated runs weight each config equally
    ibm_cfg = ibm_all.groupby(
        ["meta.backend_name", "meta.algorithm", "meta.config_id", "a.num_qubits"],
        as_index=False,
    )["f.fidelity.success_rate"].mean()

    qft_sr_ibm = (
        ibm_cfg[
            (ibm_cfg["meta.algorithm"] == "QFT")
            & (ibm_cfg["meta.config_id"].str.match(r"^SR\d+$", na=False))
        ]
        .groupby("a.num_qubits", as_index=False)["f.fidelity.success_rate"]
        .mean()
        .sort_values("a.num_qubits")
    )
    pe_ibm = (
        ibm_cfg[ibm_cfg["meta.algorithm"] == "PHASE-ESTIMATION"]
        .groupby("a.num_qubits", as_index=False)["f.fidelity.success_rate"]
        .mean()
        .sort_values("a.num_qubits")
    )
    shor_ibm = ibm_cfg[ibm_cfg["meta.algorithm"] == "SHOR"].copy()
    is_a4 = shor_ibm["meta.config_id"].str.contains(r"-A4-", regex=True)
    shor_a4 = (
        shor_ibm[is_a4]
        .groupby("a.num_qubits", as_index=False)["f.fidelity.success_rate"]
        .mean()
        .sort_values("a.num_qubits")
    )
    shor_gen = (
        shor_ibm[~is_a4]
        .groupby("a.num_qubits", as_index=False)["f.fidelity.success_rate"]
        .mean()
        .sort_values("a.num_qubits")
    )

    ax1.plot(
        pe_ibm["a.num_qubits"],
        pe_ibm["f.fidelity.success_rate"] * 100,
        color="#0072B2",
        linewidth=2.3,
        label="Phase Estimation",
        zorder=4,
    )
    ax1.plot(
        qft_sr_ibm["a.num_qubits"],
        qft_sr_ibm["f.fidelity.success_rate"] * 100,
        color="#009E73",
        linewidth=2.3,
        label="QFT (SR)",
        zorder=5,
    )
    ax1.plot(
        shor_a4["a.num_qubits"],
        shor_a4["f.fidelity.success_rate"] * 100,
        color="#E69F00",
        linestyle="--",
        linewidth=2.2,
        label="Shor N=15 (a=4)",
        zorder=4,
    )
    ax1.plot(
        shor_gen["a.num_qubits"],
        shor_gen["f.fidelity.success_rate"] * 100,
        color="#D55E00",
        linewidth=2.3,
        label="Shor N=15 (a=2, 7)",
        zorder=5,
    )

    ax1.set_title("A. Order-Finding Components (IBM Heron r2)")
    ax1.set_xlabel("Circuit Width (Qubits)")
    ax1.set_ylabel("Success Rate (%)")
    ax1.set_xlim(1.6, 11.4)
    ax1.set_ylim(-2, 104)
    ax1.set_xticks(range(2, 12))
    ax1.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.17),
        ncol=2,
        frameon=True,
        framealpha=0.95,
        fontsize=7.8,
    )

    # =========================================================================
    # PANEL B: Exact Same QFT (SR) Across Providers (Mean Line + Min–Max Band)
    # =========================================================================
    qft_sr_raw = combined[is_qft_sr].copy()
    # Mean matches Panel A (equal weight per backend-config); min/max show full observed job range
    qft_sr_mean = (
        qft_sr_raw.groupby(["provider", "meta.backend_name", "meta.config_id", "a.num_qubits"], as_index=False)[
            "f.fidelity.success_rate"
        ]
        .mean()
        .groupby(["provider", "a.num_qubits"], as_index=False)["f.fidelity.success_rate"]
        .mean()
        .rename(columns={"f.fidelity.success_rate": "mean"})
    )
    qft_sr_bounds = (
        qft_sr_raw.groupby(["provider", "a.num_qubits"], as_index=False)["f.fidelity.success_rate"]
        .agg(min="min", max="max")
    )
    qft_sr_prov = (
        qft_sr_mean.merge(qft_sr_bounds, on=["provider", "a.num_qubits"])
        .sort_values(["provider", "a.num_qubits"])
    )

    provider_specs = [
        ("ionq", "IonQ Forte-1", "#CC79A7", "-"),
        ("ibm", "IBM Heron r2", "#009E73", "-"),
        ("rigetti", "Rigetti Cepheus-1-108Q", "#D55E00", "-"),
    ]
    for prov, label, color, ls in provider_specs:
        sub = qft_sr_prov[qft_sr_prov["provider"] == prov]
        if (sub["max"] > sub["min"]).any():
            ax2.fill_between(
                sub["a.num_qubits"],
                sub["min"] * 100,
                sub["max"] * 100,
                color=color,
                alpha=0.16,
                zorder=2,
            )
            ax2.plot(sub["a.num_qubits"], sub["min"] * 100, color=color, linewidth=0.7, alpha=0.45, zorder=3)
            ax2.plot(sub["a.num_qubits"], sub["max"] * 100, color=color, linewidth=0.7, alpha=0.45, zorder=3)
        ax2.plot(
            sub["a.num_qubits"],
            sub["mean"] * 100,
            color=color,
            linestyle=ls,
            linewidth=2.4,
            label=label,
            zorder=5 if prov == "ibm" else 4,
        )

    # Include shaded-band key cleanly in legend
    band_patch = mpatches.Patch(facecolor="#888888", edgecolor="#666666", alpha=0.22, label="Observed min–max range")
    handles, labels = ax2.get_legend_handles_labels()
    handles.append(band_patch)
    labels.append("Observed min–max")

    ax2.set_title("B. QFT Round Trip Across Cloud Providers")
    ax2.set_xlabel("Circuit Width (Qubits)")
    ax2.set_ylabel("Success Rate (%)")
    ax2.set_xlim(1.6, 11.4)
    ax2.set_ylim(-2, 104)
    ax2.set_xticks(range(2, 12))
    ax2.legend(
        handles=handles,
        labels=labels,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.17),
        ncol=2,
        frameon=True,
        framealpha=0.95,
        fontsize=7.8,
    )

    for ext in ("pdf", "png"):
        fig.savefig(FIGURES_DIR / f"decay_wall.{ext}")
    plt.close(fig)


def plot_shor_n15_reality(shor_df: pd.DataFrame, ibm_shor_jobs: pd.DataFrame) -> None:
    """Two-panel Shor N=15 Normalized Signal figure, styled like the decay wall.

    Normalized Signal = (P_observed - P_random) / (P_ideal - P_random), where
    P_ideal = 0.50 and P_random is the uniform-noise baseline for each M.
    0% = indistinguishable from random guessing; 100% = ideal noiseless QPU.

    Panel A: standard protocol (twirling and DD on). Line = mean over IBM backends,
             band = min-max across backends. Color encodes the base a.
    Panel B: ibm_kingston, M=3, box plots per suppression setting and base a.
             Boxes show IQR with median line, whiskers span min-max of jobs,
             and n is the job count.
    """
    from matplotlib.lines import Line2D
    from matplotlib.colors import to_rgba

    colors = {4: "#009E73", 2: "#0072B2", 7: "#D55E00"}
    fig, (ax, bx) = plt.subplots(
        1, 2, figsize=(11.2, 4.1), gridspec_kw={"wspace": 0.24}
    )

    # Panel A: independent Y-axis zoomed to standard-protocol signal range
    ax.axhline(0.0, color="#444444", linestyle=":", linewidth=1.2, zorder=1)
    for base_a in [4, 2, 7]:
        sub = shor_df[shor_df["base_a"] == base_a]
        g = sub.groupby("counting_M")["norm_signal_mean"].agg(["mean", "min", "max"]).sort_index() * 100.0
        ax.fill_between(g.index, g["min"], g["max"], color=colors[base_a], alpha=0.16, zorder=2)
        ax.plot(g.index, g["min"], color=colors[base_a], linewidth=0.7, alpha=0.45, zorder=3)
        ax.plot(g.index, g["max"], color=colors[base_a], linewidth=0.7, alpha=0.45, zorder=3)
        ax.plot(g.index, g["mean"], color=colors[base_a], linewidth=2.3, label=f"a = {base_a}", zorder=4)
    ax.set_title("A. Standard Protocol (IBM Heron r2)")
    ax.set_xlabel("Counting Qubits M")
    ax.set_ylabel("Normalized Signal (%)")
    ax.set_xlim(1.7, 6.3)
    ax.set_xticks([2, 3, 4, 5, 6])
    ax.set_ylim(-10.0, 50.0)
    ax.set_yticks([-10, 0, 10, 20, 30, 40, 50])
    handles, labels = ax.get_legend_handles_labels()
    handles.append(Line2D([], [], color="#444444", linestyle=":", linewidth=1.2))
    labels.append("Random baseline (0%)")
    handles.append(mpatches.Patch(facecolor="#888888", edgecolor="#666666", alpha=0.22))
    labels.append("Min–max across backends")
    ax.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.22),
        ncol=3,
        frameon=True,
        framealpha=0.95,
        fontsize=7.8,
    )

    # Panel B: independent Y-axis with box plots by execution setting
    kt = ibm_shor_jobs[
        (ibm_shor_jobs["meta.backend_name"] == "ibm_kingston")
        & ((ibm_shor_jobs["a.num_qubits"] - 4) == 3)
        & (ibm_shor_jobs["config.a"].isin([2, 4]))
    ]
    order = [
        ("twdd", "Twirling + DD\n(standard)"),
        ("tw", "Twirling\nonly"),
        ("dd", "DD\nonly"),
        ("none", "Both\noff"),
    ]
    bx.axhline(0.0, color="#444444", linestyle=":", linewidth=1.2, zorder=1)
    for i, (key, _) in enumerate(order):
        present = []
        for base_a in (2, 4):
            vals = kt[(kt["config.a"] == base_a) & (kt["suppression"] == key)]["shor_norm_signal"].to_numpy() * 100.0
            if len(vals) > 0:
                present.append((base_a, vals))
        offsets = [-0.18, 0.18] if len(present) == 2 else [0.0]
        for (base_a, vals), dx in zip(present, offsets):
            pos = i + dx
            col = colors[base_a]
            bp = bx.boxplot(
                [vals],
                positions=[pos],
                widths=0.28,
                patch_artist=True,
                whis=(0, 100),
                manage_ticks=False,
                zorder=4,
                boxprops={"facecolor": to_rgba(col, 0.25), "edgecolor": col, "linewidth": 1.5},
                medianprops={"color": col, "linewidth": 2.2},
                whiskerprops={"color": col, "linewidth": 1.3},
                capprops={"color": col, "linewidth": 1.3},
            )
            bx.text(
                pos,
                vals.max() + 2.8,
                f"n={len(vals)}",
                ha="center",
                va="bottom",
                fontsize=7.2,
                color=col,
            )

    bx.set_xticks(range(len(order)))
    bx.set_xticklabels([lbl for _, lbl in order], fontsize=8.0)
    bx.set_xlim(-0.55, len(order) - 0.45)
    bx.set_ylim(-42.0, 105.0)
    bx.set_yticks([-40, -20, 0, 20, 40, 60, 80, 100])
    bx.set_title("B. IBM Kingston (M = 3)")
    bx.set_xlabel("Execution Setting")
    bx.set_ylabel("Normalized Signal (%)")

    b_handles = [
        mpatches.Patch(facecolor=to_rgba(colors[2], 0.25), edgecolor=colors[2], linewidth=1.5),
        mpatches.Patch(facecolor=to_rgba(colors[4], 0.25), edgecolor=colors[4], linewidth=1.5),
        Line2D([], [], color="#444444", linestyle=":", linewidth=1.2),
    ]
    b_labels = ["a = 2", "a = 4", "Random baseline (0%)"]
    bx.legend(
        b_handles,
        b_labels,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.22),
        ncol=3,
        frameon=True,
        framealpha=0.95,
        fontsize=7.8,
    )

    for ext in ("pdf", "png"):
        fig.savefig(FIGURES_DIR / f"shor_n15_reality.{ext}")
    plt.close(fig)


def plot_capability_gap_roadmap() -> None:
    """Clean, minimal two-panel Capability Gap & Hardware Roadmap figure.
    Design rule: zero arrows, zero shaded boxes, ultra-short 1-line labels,
    compact legends; detailed specifications stay in roadmaps table and prose.

    Panel A: Log-log scale gap (2026 empirical NISQ vs FTQC roadmaps vs Shor).
    Panel B: 2026–2034 public hardware roadmap timeline for IBM, IonQ, and Rigetti.
    """
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(11.2, 4.1), gridspec_kw={"width_ratios": [1.0, 1.12], "wspace": 0.26}
    )

    # =========================================================================
    # PANEL A: Minimal Log-Log Capability Gap (Zero boxes, zero arrows)
    # =========================================================================
    ax1.scatter(
        [10],
        [500],
        color="#0072B2",
        marker="o",
        s=75,
        zorder=5,
        label="2026 NISQ (empirical)",
    )
    ax1.text(10, 1.3e3, "2026 NISQ", ha="center", va="bottom", fontsize=7.8, color="#0072B2", fontweight="bold")

    ax1.plot([200, 2000], [1e8, 1e9], color="#009E73", linestyle="-", linewidth=2.0, zorder=3)
    ax1.scatter(
        [200, 2000],
        [1e8, 1e9],
        color="#009E73",
        marker="s",
        s=68,
        zorder=5,
        label="IBM FTQC roadmap",
    )
    ax1.text(160, 2.2e7, "Starling (2029)", ha="center", va="top", fontsize=7.7, color="#007A59", fontweight="bold")
    ax1.text(1600, 1.8e8, "Blue Jay (2033+)", ha="center", va="top", fontsize=7.7, color="#007A59", fontweight="bold")

    ax1.scatter(
        [60000],
        [1e12],
        color="#CC79A7",
        marker="*",
        s=140,
        zorder=5,
        label="IonQ FTQC target",
    )
    ax1.text(48000, 3.0e12, "IonQ (2030)", ha="center", va="bottom", fontsize=7.8, color="#882255", fontweight="bold")

    ax1.scatter(
        [2330, 4098],
        [1.26e11, 3e9],
        color="#D55E00",
        marker="X",
        s=85,
        zorder=6,
        label="Shor break thresholds",
    )
    ax1.text(2330, 3.2e11, "ECC-256", ha="center", va="bottom", fontsize=7.8, color="#A63603", fontweight="bold")
    ax1.text(8.5e3, 3e9, "RSA-2048", ha="left", va="center", fontsize=7.8, color="#A63603", fontweight="bold")

    ax1.set_xscale("log")
    ax1.set_yscale("log")
    ax1.set_xlim(2, 2.5e5)
    ax1.set_ylim(50, 3e13)
    ax1.set_xlabel("Active / Logical Qubits (log scale)")
    ax1.set_ylabel("Usable Gate Budget (log scale)")
    ax1.set_title("A. Scale Gap: NISQ vs. Roadmaps & Shor")
    ax1.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.18),
        ncol=2,
        frameon=True,
        framealpha=0.95,
        fontsize=7.6,
    )

    # =========================================================================
    # PANEL B: Minimal 2026–2034 Public Hardware Roadmaps (IBM, IonQ, Rigetti)
    # =========================================================================
    tracks = [
        ("Rigetti", 0, "#D55E00"),
        ("IonQ", 1, "#CC79A7"),
        ("IBM", 2, "#009E73"),
    ]

    for _, y, col in tracks:
        ax2.axhline(y, color=col, alpha=0.25, linewidth=2.2, zorder=1)

    def add_pt(y: float, year: float, label: str, color: str, marker: str, dy: float = 0.17, size: int = 62) -> None:
        ax2.scatter([year], [y], color=color, marker=marker, s=size, zorder=5, edgecolors="white", linewidths=0.5)
        ax2.text(
            year,
            y + dy,
            label,
            ha="center",
            va="bottom" if dy > 0 else "top",
            fontsize=7.6,
            color="#222222",
        )

    # IBM
    add_pt(2, 2026.0, "Heron r2", "#0072B2", "o", dy=0.17)
    add_pt(2, 2029.0, "Starling", "#009E73", "s", dy=0.17)
    add_pt(2, 2033.0, "Blue Jay", "#009E73", "s", dy=0.17)

    # IonQ
    add_pt(1, 2026.0, "Forte-1", "#0072B2", "o", dy=0.17)
    add_pt(1, 2027.8, "10k–20k phys.", "#CC79A7", "^", dy=-0.18)
    add_pt(1, 2030.0, "2030 target", "#CC79A7", "s", dy=0.17)

    # Rigetti
    add_pt(0, 2026.0, "Cepheus 108q", "#0072B2", "o", dy=0.17)
    add_pt(0, 2029.3, "~1k phys.", "#D55E00", "^", dy=0.17)

    ax2.set_yticks([t[1] for t in tracks])
    ax2.set_yticklabels([t[0] for t in tracks], fontsize=8.6, fontweight="bold")
    ax2.set_xlim(2025.2, 2034.2)
    ax2.set_ylim(-0.48, 2.58)
    ax2.set_xticks([2026, 2028, 2030, 2032, 2034])
    ax2.set_xlabel("Year")
    ax2.set_title("B. Public Hardware Roadmaps (2026–2034)")
    ax2.grid(axis="y", visible=False)

    leg_handles = [
        plt.Line2D([0], [0], marker="o", color="w", markerfacecolor="#0072B2", markersize=6.5, label="Tested (2026)"),
        plt.Line2D([0], [0], marker="^", color="w", markerfacecolor="#666666", markersize=6.5, label="Physical target"),
        plt.Line2D([0], [0], marker="s", color="w", markerfacecolor="#009E73", markersize=6.5, label="Logical target"),
    ]
    ax2.legend(
        handles=leg_handles,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.18),
        ncol=3,
        frameon=True,
        framealpha=0.95,
        fontsize=7.6,
    )

    for ext in ("pdf", "png"):
        fig.savefig(FIGURES_DIR / f"capability_gap_roadmap.{ext}")
    plt.close(fig)


# Published public cloud tariffs (snapshot 2026-12-04; verify primary pages before submission)
IBM_USD_PER_RU = {
    "payg": 96.0,     # $96 / RU ($1.60 / QPU-second)
    "flex": 72.0,     # $72 / RU ($1.20 / QPU-second; 400 min / $28,800 annual floor)
    "premium": 48.0,  # $48 / RU ($0.80 / QPU-second; 5,200 min / $249,600 annual floor)
}
BRAKET_TASK_USD = 0.30
BRAKET_SHOT_USD = {
    "Cepheus-1-108Q": 0.000425,
    "Forte-1": 0.08000,
}


def build_pricing_table(ibm: pd.DataFrame, brk: pd.DataFrame) -> pd.DataFrame:
    """Observed cloud QPU billing (IBM RUs + AWS Braket tariffs), no prediction models."""
    rows: list[dict[str, Any]] = []

    # IBM observed RU billing (per backend & overall, plus Shor spotlight)
    ibm_ru = ibm.dropna(subset=["g.cost_rus"]).copy()
    ibm_ru["cost_s"] = ibm_ru["g.cost_rus"] * 60.0

    for label, sub in [
        ("IBM Heron r2 (all RU-reported jobs)", ibm_ru),
        ("IBM Heron r2 (Shor N=15)", ibm_ru[ibm_ru["meta.algorithm"] == "SHOR"]),
        ("IBM Heron r2 (Grover 2–5q)", ibm_ru[ibm_ru["meta.algorithm"] == "GROVER"]),
    ]:
        total_ru = float(sub["g.cost_rus"].sum())
        med_ru = float(sub["g.cost_rus"].median())
        med_s = float(sub["cost_s"].median())
        max_s = float(sub["cost_s"].max())
        rows.append({
            "platform": "IBM Quantum",
            "hardware_or_service": label,
            "billing_unit": "Resource Unit (1 RU = 60 s QPU)",
            "observed_jobs": int(len(sub)),
            "shots_per_job": 1024,
            "observed_total_usage": f"{total_ru:.3f} RU ({total_ru * 60:.1f} s)",
            "median_per_job_usd": round(med_ru * IBM_USD_PER_RU["payg"], 2),
            "normalized_1024_shot_usd": round(med_ru * IBM_USD_PER_RU["payg"], 2),
            "observed_cohort_usd": round(total_ru * IBM_USD_PER_RU["payg"], 2),
            "notes": f"PAYG $96/RU (med {med_s:.2f}s, max {max_s:.2f}s); Flex $72/RU; Premium $48/RU",
        })

    # AWS Braket exact tariffs
    for backend, rate in BRAKET_SHOT_USD.items():
        sub = brk[brk["meta.backend_name"] == backend]
        shots = int(sub["meta.shots"].median())
        per_job = BRAKET_TASK_USD + rate * shots
        norm_1024 = BRAKET_TASK_USD + rate * 1024
        total_usd = float((BRAKET_TASK_USD + rate * sub["meta.shots"]).sum())
        rows.append({
            "platform": "Amazon Braket",
            "hardware_or_service": f"Rigetti {backend}" if "Cepheus" in backend else f"IonQ {backend} (exploratory)",
            "billing_unit": f"${BRAKET_TASK_USD:.2f}/task + ${rate:.6f}/shot",
            "observed_jobs": int(len(sub)),
            "shots_per_job": shots,
            "observed_total_usage": f"{int(sub['meta.shots'].sum()):,} shots",
            "median_per_job_usd": round(per_job, 2),
            "normalized_1024_shot_usd": round(norm_1024, 2),
            "observed_cohort_usd": round(total_usd, 2),
            "notes": (
                "10k shots = $4.55/task"
                if "Cepheus" in backend
                else "2.5k-shot mitigation floor = $200.30; 10k shots = $800.30"
            ),
        })

    # Commercial error-management & managed function layers (public catalog/marketplace baselines)
    rows.append({
        "platform": "IBM Quantum Catalog",
        "hardware_or_service": "Qiskit Functions (incl. Qedma QESEM)",
        "billing_unit": "Enterprise plan + RUs (quantum + classical)",
        "observed_jobs": None,
        "shots_per_job": None,
        "observed_total_usage": "Gated (Flex / Premium)",
        "median_per_job_usd": None,
        "normalized_1024_shot_usd": None,
        "observed_cohort_usd": None,
        "notes": "Requires Flex ($28.8k/yr floor) or Premium ($249.6k/yr floor); mitigation adds QPU-time multipliers",
    })
    rows.append({
        "platform": "Q-CTRL (AWS / IBM)",
        "hardware_or_service": "Fire Opal / Performance Management",
        "billing_unit": "SaaS subscription + underlying QPU fees",
        "observed_jobs": None,
        "shots_per_job": None,
        "observed_total_usage": "Commercial SaaS / Function",
        "median_per_job_usd": None,
        "normalized_1024_shot_usd": None,
        "observed_cohort_usd": None,
        "notes": "AWS Marketplace tier starts ~$5,000/mo ($60k/yr) plus QPU runtime; error suppression only (not QEC)",
    })
    return pd.DataFrame(rows)


def write_pricing_markdown(df: pd.DataFrame, path: Path) -> None:
    lines = [
        "# Observed Cloud QPU & Error-Management Pricing (No Cost Prediction Models)",
        "",
        "IBM USD figures use published Pay-As-You-Go ($96/RU = $1.60/QPU-s); Flex ($72/RU) and Premium ($48/RU) require annual commitments. Commercial middleware rows reflect public catalog/marketplace baselines as of 2026-12-04 (verify primary listings at submission).",
        "",
        "| Platform | Hardware / Service | Billing Unit | Observed Jobs | Shots/Job | Observed Usage | Per-Job USD | 1,024-Shot USD | Cohort USD | Notes |",
        "|---|---|---|---:|---:|---|---:|---:|---:|---|",
    ]
    for _, r in df.iterrows():
        def fmt_int(v: Any) -> str:
            return "—" if pd.isna(v) or v is None else f"{int(v):,}"
        def fmt_usd(v: Any) -> str:
            return "—" if pd.isna(v) or v is None else f"${float(v):,.2f}"

        lines.append(
            f"| {r['platform']} | {r['hardware_or_service']} | {r['billing_unit']} | "
            f"{fmt_int(r['observed_jobs'])} | {fmt_int(r['shots_per_job'])} | {r['observed_total_usage']} | "
            f"{fmt_usd(r['median_per_job_usd'])} | {fmt_usd(r['normalized_1024_shot_usd'])} | "
            f"{fmt_usd(r['observed_cohort_usd'])} | {r['notes']} |"
        )
    path.write_text("\n".join(lines) + "\n")


def write_markdown_table(df: pd.DataFrame, path: Path) -> None:
    lines = [
        "# Multi-Provider Empirical Benchmark Summary (Config-Clustered 95% Bootstrap CIs)",
        "",
        "| Provider | Backend | Algorithm | Configs | Jobs | Qubits | 2Q Gates | Max Depth | Raw Success [95% CI] | Chance-Corr. Success [95% CI] | Hellinger [95% CI] |",
        "|---|---|---|---:|---:|---:|---:|---:|---|---|---|",
    ]
    for _, r in df.iterrows():
        def fmt(m: Any, lo: Any, hi: Any) -> str:
            if pd.isna(lo) or pd.isna(hi) or lo is None or hi is None:
                return f"{m:.3f} (n=1)"
            return f"{m:.3f} [{lo:.3f}, {hi:.3f}]"

        q_span = f"{r['qubits_min']}–{r['qubits_max']}" if r["qubits_min"] != r["qubits_max"] else f"{r['qubits_min']}"
        g2_span = f"{r['two_q_min']}–{r['two_q_max']}" if r["two_q_min"] != r["two_q_max"] else f"{r['two_q_min']}"
        lines.append(
            f"| {r['provider']} | `{r['backend']}` | {r['algorithm']} | {r['configs']} | {r['jobs']} | "
            f"{q_span} | {g2_span} | {r['depth_max']} | "
            f"{fmt(r['success_mean'], r['success_ci_lo'], r['success_ci_hi'])} | "
            f"{fmt(r['chance_corr_mean'], r['chance_corr_ci_lo'], r['chance_corr_ci_hi'])} | "
            f"{fmt(r['hellinger_mean'], r['hellinger_ci_lo'], r['hellinger_ci_hi'])} |"
        )
    path.write_text("\n".join(lines) + "\n")


def main() -> None:
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    setup_plot_style()

    ibm = load_ibm_dataset()
    brk = load_braket_dataset()

    common_cols = [
        "provider",
        "meta.backend_name",
        "meta.algorithm",
        "meta.config_id",
        "meta.campaign_id",
        "meta.shots",
        "a.num_qubits",
        "exec_two_qubit_gates",
        "exec_depth",
        "f.fidelity.success_rate",
        "f.fidelity.chance_corrected_success",
        "f.fidelity.dsr",
        "f.fidelity.hellinger_fidelity",
        "f.fidelity.tvd",
    ]
    brk["suppression"] = "none"
    combined = pd.concat([ibm[common_cols + ["suppression"]], brk[common_cols + ["suppression"]]], ignore_index=True)

    # 1. Empirical summary table
    empirical_tbl = build_empirical_table(combined)
    empirical_tbl.to_csv(ARTIFACTS_DIR / "empirical_benchmark_summary.csv", index=False)
    write_markdown_table(empirical_tbl, ARTIFACTS_DIR / "empirical_benchmark_summary.md")

    # 1b. Observed cloud QPU & middleware pricing table
    pricing_tbl = build_pricing_table(ibm, brk)
    pricing_tbl.to_csv(ARTIFACTS_DIR / "observed_cloud_pricing.csv", index=False)
    write_pricing_markdown(pricing_tbl, ARTIFACTS_DIR / "observed_cloud_pricing.md")

    # 2. Shor N=15 diagnostic detail
    shor_df = build_shor_detail(ibm)
    shor_df.to_csv(ARTIFACTS_DIR / "shor_n15_detail.csv", index=False)

    # 3. Grover & QFT/QPE scaling tables
    grover_df = build_width_scaling(combined, ["GROVER"])
    grover_df.to_csv(ARTIFACTS_DIR / "grover_scaling_detail.csv", index=False)
    qft_pe_df = build_width_scaling(combined, ["QFT", "PHASE-ESTIMATION"])
    qft_pe_df.to_csv(ARTIFACTS_DIR / "qft_qpe_scaling_detail.csv", index=False)

    # 4. Machine-readable audit summary JSON
    cost_s = ibm["g.cost_rus"].dropna() * 60.0
    cal_summary = {}
    for chip, g in ibm.groupby("meta.backend_name"):
        cal_summary[chip] = {
            "jobs": int(len(g)),
            "configs": int(g["meta.config_id"].nunique()),
            "median_2q_error": round(float(g["c.two_qubit_gate_error.median"].median()), 6),
            "median_1q_error": round(float(g["c.one_qubit_gate_error.median"].median()), 6),
            "median_readout_error": round(float(g["c.readout_error.median"].median()), 6),
            "median_t1_us": round(float(g["c.t1_us.median"].median()), 2),
            "median_t2_us": round(float(g["c.t2_us.median"].median()), 2),
        }

    summary = {
        "total_jobs": int(len(combined)),
        "ibm_jobs": int(len(ibm)),
        "braket_jobs": int(len(brk)),
        "jobs_by_provider": {k: int(v) for k, v in combined["provider"].value_counts().items()},
        "jobs_by_backend": {k: int(v) for k, v in combined["meta.backend_name"].value_counts().items()},
        "ibm_calibration_medians": cal_summary,
        "ibm_cost_seconds": {
            "jobs_with_ru": int(len(cost_s)),
            "median_s": round(float(cost_s.median()), 3),
            "mean_s": round(float(cost_s.mean()), 3),
            "max_s": round(float(cost_s.max()), 3),
        },
        "bootstrap_config": {"draws": BOOTSTRAP_DRAWS, "seed": BOOTSTRAP_SEED},
    }
    (ARTIFACTS_DIR / "summary_metrics.json").write_text(json.dumps(summary, indent=2) + "\n")

    # 5. Publication figures (semantic names — no fixed figure numbers)
    plot_decay_wall(combined)
    shor_jobs = ibm[ibm["meta.algorithm"] == "SHOR"].copy()
    shor_jobs["shor_norm_signal"] = (
        (shor_jobs["f.fidelity.success_rate"] - shor_jobs["config.classical_random_prob"])
        / (0.5 - shor_jobs["config.classical_random_prob"])
    )
    shor_jobs.groupby(["meta.backend_name", "meta.config_id", "suppression"]).agg(
        jobs=("shor_norm_signal", "size"), signal_mean=("shor_norm_signal", "mean"),
        signal_min=("shor_norm_signal", "min"), signal_max=("shor_norm_signal", "max"),
    ).round(4).reset_index().to_csv(ARTIFACTS_DIR / "shor_n15_by_protocol.csv", index=False)
    plot_shor_n15_reality(shor_df, shor_jobs)
    plot_capability_gap_roadmap()

    print(f"OK: Audited {len(combined)} jobs (IBM={len(ibm)}, Braket={len(brk)}).")
    print(f"Artifacts -> {ARTIFACTS_DIR}")
    print(f"Figures   -> {FIGURES_DIR}")


if __name__ == "__main__":
    main()
