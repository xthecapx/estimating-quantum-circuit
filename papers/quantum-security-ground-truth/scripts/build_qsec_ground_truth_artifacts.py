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
SHOR_CONTROL_CAMPAIGN_ID = "kingston-shor-suppression-control-v1-2026-12-06"
SHOR_CONTROL_BACKEND = "ibm_kingston"
SHOR_CONTROL_CONFIG_ID = "SHOR-N15-A2-M3"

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
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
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
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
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
        "g.quantum_seconds",
        "g.circuit_execution_seconds",
        "g.run_seconds",
        "g.queue_seconds",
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
        "g.submitted_at",
        "g.finished_at",
    ]
    brk = pd.read_csv(BRAKET_CSV, usecols=usecols)
    brk["provider"] = np.where(
        brk["meta.backend_name"].str.contains("Cepheus", na=False),
        "rigetti",
        np.where(brk["meta.backend_name"].str.contains("Forte", na=False), "ionq", "other"),
    )
    brk["exec_two_qubit_gates"] = brk["submitted.two_qubit_gates"]
    brk["exec_depth"] = brk["submitted.depth"]
    submitted_utc = pd.to_datetime(brk["g.submitted_at"], utc=True)
    finished_utc = pd.to_datetime(brk["g.finished_at"], utc=True)
    brk["elapsed_seconds"] = (finished_utc - submitted_utc).dt.total_seconds()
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


def select_shor_control_subset(ibm_shor_jobs: pd.DataFrame) -> pd.DataFrame:
    """Return all 10 same-batch Kingston base-2 M=3 control jobs across all 4 settings."""
    sub = ibm_shor_jobs[
        (ibm_shor_jobs["meta.campaign_id"] == SHOR_CONTROL_CAMPAIGN_ID)
        & (ibm_shor_jobs["meta.backend_name"] == SHOR_CONTROL_BACKEND)
        & (ibm_shor_jobs["meta.config_id"] == SHOR_CONTROL_CONFIG_ID)
        & (ibm_shor_jobs["suppression"].isin(["twdd", "tw", "dd", "none"]))
    ].copy()
    if len(sub) != 10:
        raise ValueError(f"Expected 10 base-2 control jobs, found {len(sub)}")
    return sub


def build_shor_detail(ibm: pd.DataFrame) -> pd.DataFrame:
    """Original campaign protocol Shor detail (209 historical twdd jobs, excluding control batch)."""
    shor = ibm[
        (ibm["meta.algorithm"] == "SHOR")
        & (ibm["suppression"] == "twdd")
        & (ibm["meta.campaign_id"] != SHOR_CONTROL_CAMPAIGN_ID)
    ].copy()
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
    # Shor lines show the original campaign protocol (209 historical twirling + DD jobs),
    # keeping the 12-job Kingston control batch distinct.
    ibm_all = ibm_all[
        ~(
            (ibm_all["meta.algorithm"] == "SHOR")
            & (
                (ibm_all["suppression"] != "twdd")
                | (ibm_all["meta.campaign_id"] == SHOR_CONTROL_CAMPAIGN_ID)
            )
        )
    ]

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
        label="Phase estimation",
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
        label="Shor N = 15 (a = 4)",
        zorder=4,
    )
    ax1.plot(
        shor_gen["a.num_qubits"],
        shor_gen["f.fidelity.success_rate"] * 100,
        color="#D55E00",
        linewidth=2.3,
        label="Shor N = 15 (a = 2, 7)",
        zorder=5,
    )

    ax1.text(-0.11, 1.04, "a", transform=ax1.transAxes, fontsize=11, fontweight="bold", va="bottom", ha="left")
    ax1.set_title("Order-finding components (IBM Heron r2)", pad=8)
    ax1.set_xlabel("Circuit width (qubits)")
    ax1.set_ylabel("Success rate (%)")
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
            ax2.plot(sub["a.num_qubits"], sub["min"] * 100, color=color, linewidth=1.0, alpha=0.45, zorder=3)
            ax2.plot(sub["a.num_qubits"], sub["max"] * 100, color=color, linewidth=1.0, alpha=0.45, zorder=3)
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
    band_patch = mpatches.Patch(facecolor="#888888", edgecolor="#666666", alpha=0.22, label="Observed job range")
    handles, labels = ax2.get_legend_handles_labels()
    handles.append(band_patch)
    labels.append("Observed job range")

    ax2.text(-0.11, 1.04, "b", transform=ax2.transAxes, fontsize=11, fontweight="bold", va="bottom", ha="left")
    ax2.set_title("QFT round trip across cloud providers", pad=8)
    ax2.set_xlabel("Circuit width (qubits)")
    ax2.set_ylabel("Success rate (%)")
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

    Panel A: original campaign protocol (209 historical twirling + DD jobs).
             Line = mean over IBM backends, band = observed range across backend means.
    Panel B: single-batch protocol control on ibm_kingston (SHOR-N15-A2-M3,
             campaign kingston-shor-suppression-control-v1-2026-12-06):
             box plots (median, IQR, and min-max whiskers) across all four
             configurations (twdd n=2, tw n=2, dd n=2, none n=4).
    """
    from matplotlib.lines import Line2D
    from matplotlib.colors import to_rgba

    colors = {4: "#009E73", 2: "#0072B2", 7: "#D55E00"}
    fig, (ax, bx) = plt.subplots(
        1, 2, figsize=(11.2, 4.1), gridspec_kw={"wspace": 0.24}
    )

    # Panel A: original campaign protocol signal across IBM Heron r2 backends
    ax.axhline(0.0, color="#444444", linestyle=":", linewidth=1.2, zorder=1)
    for base_a in [4, 2, 7]:
        sub = shor_df[shor_df["base_a"] == base_a]
        g = sub.groupby("counting_M")["norm_signal_mean"].agg(["mean", "min", "max"]).sort_index() * 100.0
        ax.fill_between(g.index, g["min"], g["max"], color=colors[base_a], alpha=0.16, zorder=2)
        ax.plot(g.index, g["min"], color=colors[base_a], linewidth=1.0, alpha=0.45, zorder=3)
        ax.plot(g.index, g["max"], color=colors[base_a], linewidth=1.0, alpha=0.45, zorder=3)
        ax.plot(g.index, g["mean"], color=colors[base_a], linewidth=2.3, label=f"a = {base_a}", zorder=4)
    ax.text(-0.11, 1.04, "a", transform=ax.transAxes, fontsize=11, fontweight="bold", va="bottom", ha="left")
    ax.set_title("Original campaign protocol (IBM Heron r2)", pad=8)
    ax.set_xlabel("Counting qubits M")
    ax.set_ylabel("Normalized signal (%)")
    ax.set_xlim(1.7, 6.3)
    ax.set_xticks([2, 3, 4, 5, 6])
    ax.set_ylim(-10.0, 50.0)
    ax.set_yticks([-10, 0, 10, 20, 30, 40, 50])
    handles, labels = ax.get_legend_handles_labels()
    handles.append(Line2D([], [], color="#444444", linestyle=":", linewidth=1.2))
    labels.append("Random baseline (0%)")
    handles.append(mpatches.Patch(facecolor="#888888", edgecolor="#666666", alpha=0.22))
    labels.append("Range across backends")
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

    # Panel B: single-batch base-2 control across all four configurations (box plots, no dots)
    ctrl = select_shor_control_subset(ibm_shor_jobs)
    conditions = [
        ("twdd", "Twirling + DD\nenabled", "#D55E00"),
        ("tw", "Twirling\nonly", "#E69F00"),
        ("dd", "DD\nonly", "#009E73"),
        ("none", "Both\ndisabled", "#0072B2"),
    ]
    bx.axhline(0.0, color="#444444", linestyle=":", linewidth=1.2, zorder=1)
    for i, (key, _, col) in enumerate(conditions):
        vals = ctrl[ctrl["suppression"] == key]["shor_norm_signal"].to_numpy() * 100.0
        bx.boxplot(
            [vals],
            positions=[i],
            widths=0.38,
            patch_artist=True,
            whis=(0, 100),
            manage_ticks=False,
            zorder=4,
            boxprops={"facecolor": to_rgba(col, 0.25), "edgecolor": col, "linewidth": 1.6},
            medianprops={"color": col, "linewidth": 2.3},
            whiskerprops={"color": col, "linewidth": 1.4},
            capprops={"color": col, "linewidth": 1.4},
        )
        bx.text(
            i,
            float(np.max(vals)) + 3.0,
            f"n={len(vals)}",
            ha="center",
            va="bottom",
            fontsize=8.0,
            color=col,
            fontweight="bold",
        )

    bx.set_xticks(range(len(conditions)))
    bx.set_xticklabels([lbl for _, lbl, _ in conditions], fontsize=8.0)
    bx.set_xlim(-0.55, len(conditions) - 0.45)
    bx.set_ylim(-15.0, 92.0)
    bx.set_yticks([-10, 0, 20, 40, 60, 80])
    bx.text(-0.11, 1.04, "b", transform=bx.transAxes, fontsize=11, fontweight="bold", va="bottom", ha="left")
    bx.set_title("IBM Kingston (a = 2, M = 3)", pad=8)
    bx.set_xlabel("Execution configuration")
    bx.set_ylabel("Normalized signal (%)")

    b_handles = [
        Line2D([], [], color="#444444", linestyle=":", linewidth=1.2),
    ]
    b_labels = ["Random baseline (0%)"]
    bx.legend(
        b_handles,
        b_labels,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.22),
        ncol=1,
        frameon=True,
        framealpha=0.95,
        fontsize=7.8,
    )

    for ext in ("pdf", "png"):
        fig.savefig(FIGURES_DIR / f"shor_n15_reality.{ext}")
    plt.close(fig)


def build_runtime_summary_table(ibm: pd.DataFrame, brk: pd.DataFrame) -> pd.DataFrame:
    """Disjoint four-cohort execution-time and shot summary across all 2,919 jobs."""
    ibm_ru = ibm[ibm["g.cost_rus"].notna()].copy()
    ibm_ru["qpu_usage_s"] = ibm_ru["g.cost_rus"] * 60.0
    ibm_old = ibm[ibm["g.cost_rus"].isna()].copy()

    rigetti = brk[brk["meta.backend_name"] == "Cepheus-1-108Q"].copy()
    ionq = brk[brk["meta.backend_name"] == "Forte-1"].copy()

    rows: list[dict[str, Any]] = [
        {
            "cohort_id": "ibm_heron_ru",
            "cohort": "IBM Heron r2, RU records",
            "provider": "ibm",
            "jobs": int(len(ibm_ru)),
            "shots_per_job": int(ibm_ru["meta.shots"].median()),
            "total_shots": int(ibm_ru["meta.shots"].sum()),
            "qpu_usage_unit": "seconds (g.cost_rus * 60)",
            "total_qpu_usage_s": round(float(ibm_ru["qpu_usage_s"].sum()), 1),
            "median_qpu_usage_s": round(float(ibm_ru["qpu_usage_s"].median()), 3),
            "min_qpu_usage_s": round(float(ibm_ru["qpu_usage_s"].min()), 3),
            "max_qpu_usage_s": round(float(ibm_ru["qpu_usage_s"].max()), 3),
            "median_circuit_exec_s": round(float(ibm_ru["g.circuit_execution_seconds"].median()), 3),
            "median_active_run_s": round(float(ibm_ru["g.run_seconds"].median()), 2),
            "median_queue_wait_s": round(float(ibm_ru["g.queue_seconds"].median()), 1),
            "median_elapsed_s": None,
            "telemetry_note": "Resource Unit telemetry (1 RU = 60 s QPU usage); submission-to-completion not summarized because queue wait and active run are separated.",
        },
        {
            "cohort_id": "ibm_fez_whole_s",
            "cohort": "IBM Fez, older whole-second records",
            "provider": "ibm",
            "jobs": int(len(ibm_old)),
            "shots_per_job": int(ibm_old["meta.shots"].median()),
            "total_shots": int(ibm_old["meta.shots"].sum()),
            "qpu_usage_unit": "whole seconds (g.quantum_seconds)",
            "total_qpu_usage_s": round(float(ibm_old["g.quantum_seconds"].sum()), 1),
            "median_qpu_usage_s": round(float(ibm_old["g.quantum_seconds"].median()), 1),
            "min_qpu_usage_s": round(float(ibm_old["g.quantum_seconds"].min()), 1),
            "max_qpu_usage_s": round(float(ibm_old["g.quantum_seconds"].max()), 1),
            "median_circuit_exec_s": None,
            "median_active_run_s": round(float(ibm_old["g.run_seconds"].median()), 2),
            "median_queue_wait_s": round(float(ibm_old["g.queue_seconds"].median()), 1),
            "median_elapsed_s": None,
            "telemetry_note": "Earlier whole-second IBM usage schema on ibm_fez; circuit execution time not logged.",
        },
        {
            "cohort_id": "rigetti_braket",
            "cohort": "Rigetti Cepheus-1-108Q, Braket",
            "provider": "rigetti",
            "jobs": int(len(rigetti)),
            "shots_per_job": int(rigetti["meta.shots"].median()),
            "total_shots": int(rigetti["meta.shots"].sum()),
            "qpu_usage_unit": "not isolated",
            "total_qpu_usage_s": None,
            "median_qpu_usage_s": None,
            "min_qpu_usage_s": None,
            "max_qpu_usage_s": None,
            "median_circuit_exec_s": None,
            "median_active_run_s": None,
            "median_queue_wait_s": None,
            "median_elapsed_s": round(float(rigetti["elapsed_seconds"].median()), 1),
            "telemetry_note": "Braket export logs shot counts and UTC submission-to-completion elapsed time (combining queue, compilation, and execution).",
        },
        {
            "cohort_id": "ionq_braket",
            "cohort": "IonQ Forte-1, Braket, exploratory",
            "provider": "ionq",
            "jobs": int(len(ionq)),
            "shots_per_job": int(ionq["meta.shots"].median()),
            "total_shots": int(ionq["meta.shots"].sum()),
            "qpu_usage_unit": "not isolated",
            "total_qpu_usage_s": None,
            "median_qpu_usage_s": None,
            "min_qpu_usage_s": None,
            "max_qpu_usage_s": None,
            "median_circuit_exec_s": None,
            "median_active_run_s": None,
            "median_queue_wait_s": None,
            "median_elapsed_s": round(float(ionq["elapsed_seconds"].median()), 1),
            "telemetry_note": "Exploratory 100-shot runs; Braket export logs shot counts and UTC submission-to-completion elapsed time only.",
        },
    ]

    df = pd.DataFrame(rows)
    if int(df["jobs"].sum()) != len(ibm) + len(brk):
        raise ValueError(
            f"Runtime summary cohort sum mismatch: {int(df['jobs'].sum())} vs {len(ibm) + len(brk)}"
        )
    return df


def write_runtime_summary_markdown(df: pd.DataFrame, path: Path) -> None:
    lines = [
        "# Execution Time and Shot Summary (2,919 Completed Jobs)",
        "",
        "Four disjoint cohorts covering all 2,919 completed jobs (2,693 IBM Heron r2 and 226 Amazon Braket). Commercial pricing is outside scope; all quantities are physical execution times, job timestamps, and shot counts from frozen exports.",
        "",
        "| Cohort | Jobs | Shots/job | Total shots | Total reported QPU usage | Median reported QPU usage | Median circuit execution | Median active job runtime | Median submission-to-completion time |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for _, r in df.iterrows():
        cid = r["cohort_id"]
        if cid == "ibm_heron_ru":
            tot_qpu = f"{float(r['total_qpu_usage_s']):,.1f} s"
            med_qpu = f"{float(r['median_qpu_usage_s']):.3f} s"
            med_circ = f"{float(r['median_circuit_exec_s']):.3f} s"
            med_run = f"{float(r['median_active_run_s']):.2f} s"
            med_elap = "Not summarized"
        elif cid == "ibm_fez_whole_s":
            tot_qpu = f"{int(round(float(r['total_qpu_usage_s']))):,} whole s"
            med_qpu = f"{int(round(float(r['median_qpu_usage_s'])))} whole s"
            med_circ = "Not isolated"
            med_run = f"{float(r['median_active_run_s']):.2f} s"
            med_elap = "Not summarized"
        else:
            tot_qpu = "Not isolated"
            med_qpu = "Not isolated"
            med_circ = "Not isolated"
            med_run = "Not isolated"
            med_elap = f"{float(r['median_elapsed_s']):.1f} s"

        lines.append(
            f"| {r['cohort']} | {int(r['jobs']):,} | {int(r['shots_per_job']):,} | {int(r['total_shots']):,} | "
            f"{tot_qpu} | {med_qpu} | {med_circ} | {med_run} | {med_elap} |"
        )
    lines.append("")
    lines.append("Notes: IBM reported QPU usage equals `g.cost_rus * 60` for the 2,289 RU-logged jobs and `g.quantum_seconds` for the 404 older `ibm_fez` jobs. Active job runtime is `g.run_seconds` (running to finished). Median IBM queue wait (`g.queue_seconds`, created to running) is 526.4 s across all 2,693 IBM jobs. Braket submission-to-completion time (`g.finished_at - g.submitted_at` in UTC) combines queueing, compilation, and execution.")
    path.write_text("\n".join(lines) + "\n")


def write_shor_by_protocol(ibm: pd.DataFrame, path: Path) -> pd.DataFrame:
    """Write full Shor protocol breakdown keeping historical and control cohorts distinct."""
    shor_jobs = ibm[ibm["meta.algorithm"] == "SHOR"].copy()
    shor_jobs["shor_norm_signal"] = (
        (shor_jobs["f.fidelity.success_rate"] - shor_jobs["config.classical_random_prob"])
        / (0.5 - shor_jobs["config.classical_random_prob"])
    )
    shor_jobs["cohort"] = np.where(
        shor_jobs["meta.campaign_id"] == SHOR_CONTROL_CAMPAIGN_ID,
        "control",
        "historical",
    )
    grouped = (
        shor_jobs.groupby(["meta.backend_name", "meta.config_id", "cohort", "suppression"])
        .agg(
            jobs=("shor_norm_signal", "size"),
            signal_mean=("shor_norm_signal", "mean"),
            signal_min=("shor_norm_signal", "min"),
            signal_max=("shor_norm_signal", "max"),
        )
        .round(4)
        .reset_index()
    )
    grouped.to_csv(path, index=False)
    return shor_jobs


def build_summary_metrics(combined: pd.DataFrame, ibm: pd.DataFrame, brk: pd.DataFrame, shor_jobs: pd.DataFrame) -> dict[str, Any]:
    """Build machine-readable summary_metrics.json with temporal telemetry and zero currency."""
    ibm_ru = ibm[ibm["g.cost_rus"].notna()].copy()
    qpu_s = ibm_ru["g.cost_rus"] * 60.0
    ibm_old = ibm[ibm["g.cost_rus"].isna()].copy()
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

    ctrl = select_shor_control_subset(shor_jobs)
    ctrl_stats = {}
    for arm in ("twdd", "tw", "dd", "none"):
        vals = ctrl[ctrl["suppression"] == arm]["shor_norm_signal"].to_numpy()
        ctrl_stats[arm] = {
            "jobs": int(len(vals)),
            "mean_signal": round(float(np.mean(vals)), 4),
            "min_signal": round(float(np.min(vals)), 4),
            "max_signal": round(float(np.max(vals)), 4),
        }

    rigetti = brk[brk["meta.backend_name"] == "Cepheus-1-108Q"]
    ionq = brk[brk["meta.backend_name"] == "Forte-1"]

    return {
        "total_jobs": int(len(combined)),
        "ibm_jobs": int(len(ibm)),
        "braket_jobs": int(len(brk)),
        "jobs_by_provider": {k: int(v) for k, v in combined["provider"].value_counts().items()},
        "jobs_by_backend": {k: int(v) for k, v in combined["meta.backend_name"].value_counts().items()},
        "ibm_calibration_medians": cal_summary,
        "ibm_qpu_usage_seconds": {
            "unit": "seconds (g.cost_rus * 60)",
            "jobs_with_ru": int(len(qpu_s)),
            "total_s": round(float(qpu_s.sum()), 1),
            "median_s": round(float(qpu_s.median()), 3),
            "mean_s": round(float(qpu_s.mean()), 3),
            "min_s": round(float(qpu_s.min()), 3),
            "max_s": round(float(qpu_s.max()), 3),
            "median_circuit_execution_s": round(float(ibm_ru["g.circuit_execution_seconds"].median()), 3),
            "median_active_run_s": round(float(ibm_ru["g.run_seconds"].median()), 2),
            "all_ibm_median_queue_s": round(float(ibm["g.queue_seconds"].median()), 1),
            "older_whole_second_jobs": int(len(ibm_old)),
            "older_whole_second_total_s": int(round(float(ibm_old["g.quantum_seconds"].sum()))),
            "older_whole_second_median_s": int(round(float(ibm_old["g.quantum_seconds"].median()))),
            "older_whole_second_median_active_run_s": round(float(ibm_old["g.run_seconds"].median()), 2),
        },
        "braket_telemetry": {
            "rigetti_jobs": int(len(rigetti)),
            "rigetti_total_shots": int(rigetti["meta.shots"].sum()),
            "rigetti_median_elapsed_s": round(float(rigetti["elapsed_seconds"].median()), 1),
            "ionq_jobs": int(len(ionq)),
            "ionq_total_shots": int(ionq["meta.shots"].sum()),
            "ionq_median_elapsed_s": round(float(ionq["elapsed_seconds"].median()), 1),
        },
        "shor_control_comparison": {
            "campaign_id": SHOR_CONTROL_CAMPAIGN_ID,
            "backend": SHOR_CONTROL_BACKEND,
            "config_id": SHOR_CONTROL_CONFIG_ID,
            "arms": ctrl_stats,
        },
        "bootstrap_config": {"draws": BOOTSTRAP_DRAWS, "seed": BOOTSTRAP_SEED},
    }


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

    # 1b. Execution-time and shot summary table (four disjoint cohorts, zero currency)
    runtime_tbl = build_runtime_summary_table(ibm, brk)
    runtime_tbl.to_csv(ARTIFACTS_DIR / "execution_time_summary.csv", index=False)
    write_runtime_summary_markdown(runtime_tbl, ARTIFACTS_DIR / "execution_time_summary.md")

    # 2. Shor N=15 diagnostic detail (209 historical original-protocol jobs)
    shor_df = build_shor_detail(ibm)
    shor_df.to_csv(ARTIFACTS_DIR / "shor_n15_detail.csv", index=False)

    # 3. Grover & QFT/QPE scaling tables
    grover_df = build_width_scaling(combined, ["GROVER"])
    grover_df.to_csv(ARTIFACTS_DIR / "grover_scaling_detail.csv", index=False)
    qft_pe_df = build_width_scaling(combined, ["QFT", "PHASE-ESTIMATION"])
    qft_pe_df.to_csv(ARTIFACTS_DIR / "qft_qpe_scaling_detail.csv", index=False)

    # 4. Full Shor protocol breakdown (historical vs control preserved) and summary JSON
    shor_jobs = write_shor_by_protocol(ibm, ARTIFACTS_DIR / "shor_n15_by_protocol.csv")
    summary = build_summary_metrics(combined, ibm, brk, shor_jobs)
    (ARTIFACTS_DIR / "summary_metrics.json").write_text(json.dumps(summary, indent=2) + "\n")

    # 5. Active publication figures
    plot_decay_wall(combined)
    plot_shor_n15_reality(shor_df, shor_jobs)

    print(f"OK: Audited {len(combined)} jobs (IBM={len(ibm)}, Braket={len(brk)}).")
    print(f"Artifacts -> {ARTIFACTS_DIR}")
    print(f"Figures   -> {FIGURES_DIR}")


if __name__ == "__main__":
    main()
