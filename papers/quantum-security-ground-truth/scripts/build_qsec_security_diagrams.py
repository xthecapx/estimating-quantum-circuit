#!/usr/bin/env python3
"""Generate clean, minimal vector diagram for Section 2 (Software Security Infrastructure)
of the Quantum Security Ground Truth paper.

Outputs strictly inside:
  papers/quantum-security-ground-truth/figures/
    - security_infrastructure_map.{pdf,png}

Run from the repository root:
  .venv/bin/python papers/quantum-security-ground-truth/scripts/build_qsec_security_diagrams.py
"""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

if not os.environ.get("MPLCONFIGDIR"):
    os.environ["MPLCONFIGDIR"] = tempfile.mkdtemp(prefix="mpl_qsec_diag_")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches


PAPER_DIR = Path(__file__).resolve().parents[1]
FIGURES_DIR = PAPER_DIR / "figures"

# Colorblind-safe Okabe-Ito risk tier styling
TIERS = {
    "critical": {"ec": "#D55E00", "fc": "#FDECE4", "badge": "#D55E00"},
    "high":     {"ec": "#C87A00", "fc": "#FFF6E0", "badge": "#C87A00"},
    "low":      {"ec": "#007A59", "fc": "#E6F5F0", "badge": "#007A59"},
    "neutral":  {"ec": "#555555", "fc": "#F2F4F7", "badge": "#555555"},
}


def setup_style() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
    })


def draw_module_box(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    code: str,
    title: str,
    subtitle: str,
    tier: str,
) -> None:
    st = TIERS[tier]
    box = mpatches.FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.02,rounding_size=0.12",
        facecolor=st["fc"],
        edgecolor=st["ec"],
        linewidth=1.7,
        zorder=3,
    )
    ax.add_patch(box)

    if code:
        pill = mpatches.FancyBboxPatch(
            (x + 0.08, y + h - 0.34),
            0.46,
            0.25,
            boxstyle="round,pad=0.01,rounding_size=0.07",
            facecolor=st["badge"],
            edgecolor="none",
            zorder=4,
        )
        ax.add_patch(pill)
        ax.text(
            x + 0.31,
            y + h - 0.215,
            code,
            ha="center",
            va="center",
            fontsize=7.3,
            fontweight="bold",
            color="white",
            zorder=5,
        )
        ax.text(
            x + w / 2,
            y + h * 0.48,
            title,
            ha="center",
            va="center",
            fontsize=8.3,
            fontweight="bold",
            color="#1A1A1A",
            zorder=5,
        )
        ax.text(
            x + w / 2,
            y + h * 0.18,
            subtitle,
            ha="center",
            va="center",
            fontsize=7.1,
            color="#444444",
            zorder=5,
        )
    else:
        ax.text(
            x + w / 2,
            y + h * 0.58,
            title,
            ha="center",
            va="center",
            fontsize=8.3,
            fontweight="bold",
            color="#1A1A1A",
            zorder=5,
        )
        if subtitle:
            ax.text(
                x + w / 2,
                y + h * 0.28,
                subtitle,
                ha="center",
                va="center",
                fontsize=7.1,
                color="#555555",
                zorder=5,
            )


def draw_arrow(
    ax: plt.Axes,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    color: str = "#444444",
    ls: str = "-",
    lw: float = 1.4,
) -> None:
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>,head_length=0.45,head_width=0.25", color=color, lw=lw, ls=ls),
        zorder=2,
    )


def build_security_infrastructure_map() -> None:
    """Clean architecture map placing Modules M1–M8 in a real production software stack
    using plain English labels (no unexplained jargon contractions).
    """
    fig, ax = plt.subplots(figsize=(11.4, 4.9))
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0.1, 5.55)
    ax.axis("off")

    top_lane = mpatches.FancyBboxPatch(
        (0.15, 2.95),
        11.9,
        1.95,
        boxstyle="round,pad=0.02,rounding_size=0.14",
        facecolor="#FAFAFA",
        edgecolor="#DCDCDC",
        linewidth=1.0,
        zorder=0,
    )
    bot_lane = mpatches.FancyBboxPatch(
        (0.15, 0.50),
        11.9,
        1.98,
        boxstyle="round,pad=0.02,rounding_size=0.14",
        facecolor="#FAFAFA",
        edgecolor="#DCDCDC",
        linewidth=1.0,
        zorder=0,
    )
    ax.add_patch(top_lane)
    ax.add_patch(bot_lane)

    ax.text(0.32, 4.72, "Runtime Request & Data Path", fontsize=8.0, fontweight="bold", color="#555555")
    ax.text(0.32, 0.62, "Supporting Security Infrastructure & Supply Chain", fontsize=8.0, fontweight="bold", color="#555555")

    # --- Top Row: Client -> M1 -> M8 -> M6 -> M2 ---
    y_top = 3.22
    h_box = 1.25
    draw_module_box(ax, 0.35, y_top, 1.55, h_box, "", "Clients & APIs", "Users / External", "neutral")
    draw_module_box(ax, 2.35, y_top, 2.05, h_box, "M1", "Transport Layer", "TLS 1.3 · VPN", "critical")
    draw_module_box(ax, 4.85, y_top, 2.05, h_box, "M8", "App Access & State", "Roles · Sessions", "low")
    draw_module_box(ax, 7.35, y_top, 2.05, h_box, "M6", "Bulk Data at Rest", "Database · Disk (AES-256)", "low")
    draw_module_box(ax, 9.85, y_top, 2.00, h_box, "M2", "Long-Term Archives", "Backups · Records", "critical")

    ym = y_top + h_box / 2
    draw_arrow(ax, 1.92, ym, 2.33, ym)
    draw_arrow(ax, 4.42, ym, 4.83, ym)
    draw_arrow(ax, 6.92, ym, 7.33, ym)
    draw_arrow(ax, 9.42, ym, 9.83, ym)

    # --- Bottom Row: M3, M7, M5, M4 ---
    y_bot = 0.96
    draw_module_box(ax, 1.25, y_bot, 2.35, h_box, "M3", "Identity & Certificates", "Certificates · Login · SSH", "high")
    draw_module_box(ax, 4.05, y_bot, 2.35, h_box, "M7", "Passwords & Hashes", "Password Hashing · SHA-3", "low")
    draw_module_box(ax, 6.85, y_bot, 2.35, h_box, "M5", "Key Management", "Key Wrapping · Vaults", "high")
    draw_module_box(ax, 9.65, y_bot, 2.20, h_box, "M4", "Software Signing", "Code · Firmware · Releases", "high")

    # Clean vertical dashed support connectors
    draw_arrow(ax, 2.75, y_bot + h_box, 3.10, y_top, color="#888888", ls="--", lw=1.2)
    draw_arrow(ax, 3.30, y_bot + h_box, 5.15, y_top, color="#888888", ls="--", lw=1.2)
    draw_arrow(ax, 5.55, y_bot + h_box, 5.85, y_top, color="#888888", ls="--", lw=1.2)
    draw_arrow(ax, 8.05, y_bot + h_box, 8.25, y_top, color="#888888", ls="--", lw=1.2)
    draw_arrow(ax, 8.75, y_bot + h_box, 10.35, y_top, color="#888888", ls="--", lw=1.2)
    draw_arrow(ax, 10.75, y_bot + h_box, 10.75, 2.93, color="#888888", ls="--", lw=1.2)

    ax.text(
        6.1,
        5.28,
        "Quantum Risk Map Across Real Software Security Infrastructure (M1–M8)",
        ha="center",
        va="center",
        fontsize=11.0,
        fontweight="bold",
        color="#111111",
    )

    leg_handles = [
        mpatches.Patch(facecolor=TIERS["critical"]["fc"], edgecolor=TIERS["critical"]["ec"], lw=1.5, label="Critical — Capture today, decrypt later (M1, M2)"),
        mpatches.Patch(facecolor=TIERS["high"]["fc"], edgecolor=TIERS["high"]["ec"], lw=1.5, label="High — Long migration lead time (M3, M4, M5)"),
        mpatches.Patch(facecolor=TIERS["low"]["fc"], edgecolor=TIERS["low"]["ec"], lw=1.5, label="Low / Moderate — Key-size hygiene only (M6, M7, M8)"),
    ]
    ax.legend(
        handles=leg_handles,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.04),
        ncol=3,
        frameon=True,
        framealpha=0.95,
        fontsize=7.9,
    )

    for ext in ("pdf", "png"):
        fig.savefig(FIGURES_DIR / f"security_infrastructure_map.{ext}")
    plt.close(fig)


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    setup_style()
    build_security_infrastructure_map()
    print(f"OK: Generated security_infrastructure_map -> {FIGURES_DIR}")


if __name__ == "__main__":
    main()
