#!/usr/bin/env python3
"""Generate clean, minimal vector diagram for Section 2 (Software Security Infrastructure)
of the Quantum Security paper.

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
from matplotlib.patches import Arc, Circle, Ellipse, FancyBboxPatch, Polygon


PAPER_DIR = Path(__file__).resolve().parents[1]
FIGURES_DIR = PAPER_DIR / "figures"

# Muted, colorblind-safe academic palette matching the clean architecture layout
TIERS = {
    "critical": {"ec": "#A04E2E", "fc": "#FBF1EC", "code": "#A04E2E"},
    "high":     {"ec": "#9B7B2F", "fc": "#FBF7EC", "code": "#9B7B2F"},
    "low":      {"ec": "#2D6E5E", "fc": "#EEF7F4", "code": "#2D6E5E"},
    "neutral":  {"ec": "#6B7280", "fc": "#FFFFFF", "code": "#4B5563"},
}


def setup_style() -> None:
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
        "font.size": 9,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.12,
        "pdf.fonttype": 42,  # TrueType embedding for crisp vector text
        "ps.fonttype": 42,
    })


def draw_icon(ax: plt.Axes, kind: str, cx: float, cy: float, color: str) -> None:
    """Draw a minimal, crisp vector line icon centered at (cx, cy)."""
    lw = 1.15
    if kind == "terminal":
        r = FancyBboxPatch(
            (cx - 0.14, cy - 0.10), 0.28, 0.20,
            boxstyle="round,pad=0.0,rounding_size=0.03",
            facecolor="none", edgecolor=color, linewidth=lw, zorder=5,
        )
        ax.add_patch(r)
        ax.plot([cx - 0.08, cx - 0.03, cx - 0.08], [cy + 0.04, cy, cy - 0.04], color=color, lw=lw, zorder=5)
        ax.plot([cx, cx + 0.08], [cy - 0.04, cy - 0.04], color=color, lw=lw, zorder=5)
    elif kind == "lock":
        body = FancyBboxPatch(
            (cx - 0.11, cy - 0.12), 0.22, 0.15,
            boxstyle="round,pad=0.0,rounding_size=0.025",
            facecolor="none", edgecolor=color, linewidth=lw, zorder=5,
        )
        ax.add_patch(body)
        shackle = Arc((cx, cy + 0.03), 0.14, 0.16, theta1=0, theta2=180, color=color, lw=lw, zorder=5)
        ax.add_patch(shackle)
        ax.plot([cx, cx], [cy - 0.03, cy - 0.075], color=color, lw=lw, zorder=5)
    elif kind == "layers":
        # Three stacked isometric diamonds
        for dy in (0.06, 0.0, -0.06):
            pts = [
                (cx, cy + dy + 0.055),
                (cx + 0.13, cy + dy),
                (cx, cy + dy - 0.055),
                (cx - 0.13, cy + dy),
            ]
            if dy == 0.06:
                poly = Polygon(pts, closed=True, facecolor="none", edgecolor=color, lw=lw, zorder=5)
                ax.add_patch(poly)
            else:
                ax.plot(
                    [cx - 0.13, cx, cx + 0.13],
                    [cy + dy, cy + dy - 0.055, cy + dy],
                    color=color, lw=lw, zorder=5,
                )
    elif kind == "database":
        w, h = 0.24, 0.07
        top = Ellipse((cx, cy + 0.09), w, h, facecolor="none", edgecolor=color, lw=lw, zorder=5)
        ax.add_patch(top)
        ax.plot([cx - w / 2, cx - w / 2], [cy + 0.09, cy - 0.09], color=color, lw=lw, zorder=5)
        ax.plot([cx + w / 2, cx + w / 2], [cy + 0.09, cy - 0.09], color=color, lw=lw, zorder=5)
        mid = Arc((cx, cy), w, h, theta1=180, theta2=360, color=color, lw=lw, zorder=5)
        bot = Arc((cx, cy - 0.09), w, h, theta1=180, theta2=360, color=color, lw=lw, zorder=5)
        ax.add_patch(mid)
        ax.add_patch(bot)
    elif kind == "archive":
        lid = FancyBboxPatch(
            (cx - 0.14, cy + 0.045), 0.28, 0.065,
            boxstyle="round,pad=0.0,rounding_size=0.015",
            facecolor="none", edgecolor=color, lw=lw, zorder=5,
        )
        box = FancyBboxPatch(
            (cx - 0.12, cy - 0.115), 0.24, 0.16,
            boxstyle="round,pad=0.0,rounding_size=0.015",
            facecolor="none", edgecolor=color, lw=lw, zorder=5,
        )
        ax.add_patch(lid)
        ax.add_patch(box)
        ax.plot([cx - 0.045, cx + 0.045], [cy - 0.025, cy - 0.025], color=color, lw=lw, zorder=5)
    elif kind == "cert":
        doc = FancyBboxPatch(
            (cx - 0.12, cy - 0.12), 0.24, 0.24,
            boxstyle="round,pad=0.0,rounding_size=0.02",
            facecolor="none", edgecolor=color, lw=lw, zorder=5,
        )
        ax.add_patch(doc)
        ax.plot([cx - 0.07, cx + 0.06], [cy + 0.05, cy + 0.05], color=color, lw=1.0, zorder=5)
        ax.plot([cx - 0.07, cx + 0.02], [cy + 0.0, cy + 0.0], color=color, lw=1.0, zorder=5)
        seal = Circle((cx + 0.045, cy - 0.055), 0.038, facecolor="none", edgecolor=color, lw=1.0, zorder=5)
        ax.add_patch(seal)
    elif kind == "password":
        box = FancyBboxPatch(
            (cx - 0.15, cy - 0.085), 0.30, 0.17,
            boxstyle="round,pad=0.0,rounding_size=0.03",
            facecolor="none", edgecolor=color, lw=lw, zorder=5,
        )
        ax.add_patch(box)
        for dx in (-0.08, 0.0, 0.08):
            ax.plot(cx + dx, cy, marker="*", markersize=4.5, color=color, zorder=5)
    elif kind == "key":
        head = Circle((cx + 0.06, cy + 0.06), 0.07, facecolor="none", edgecolor=color, lw=lw, zorder=5)
        ax.add_patch(head)
        ax.plot([cx + 0.01, cx - 0.12], [cy + 0.01, cy - 0.12], color=color, lw=lw, zorder=5)
        ax.plot([cx - 0.06, cx - 0.02], [cy - 0.06, cy - 0.10], color=color, lw=lw, zorder=5)
        ax.plot([cx - 0.10, cx - 0.06], [cy - 0.10, cy - 0.14], color=color, lw=lw, zorder=5)
    elif kind == "code":
        win = FancyBboxPatch(
            (cx - 0.14, cy - 0.10), 0.28, 0.20,
            boxstyle="round,pad=0.0,rounding_size=0.025",
            facecolor="none", edgecolor=color, lw=lw, zorder=5,
        )
        ax.add_patch(win)
        ax.plot([cx - 0.14, cx + 0.14], [cy + 0.035, cy + 0.035], color=color, lw=0.9, zorder=5)
        ax.text(cx, cy - 0.035, "</>", ha="center", va="center", fontsize=6.4, fontweight="bold", color=color, zorder=5)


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
    icon: str,
) -> None:
    st = TIERS[tier]
    box = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.0,rounding_size=0.08",
        facecolor=st["fc"],
        edgecolor=st["ec"],
        linewidth=1.15,
        zorder=3,
    )
    ax.add_patch(box)

    pad_x = 0.13
    if code:
        ax.text(
            x + pad_x,
            y + h - 0.22,
            code,
            ha="left",
            va="center",
            fontsize=8.4,
            fontweight="bold",
            color=st["code"],
            zorder=5,
        )
        ax.text(
            x + pad_x,
            y + h * 0.48,
            title,
            ha="left",
            va="center",
            fontsize=8.0,
            fontweight="bold",
            color="#1F2937",
            zorder=5,
        )
        ax.text(
            x + pad_x,
            y + h * 0.22,
            subtitle,
            ha="left",
            va="center",
            fontsize=6.8,
            color="#4B5563",
            zorder=5,
        )
    else:
        ax.text(
            x + pad_x,
            y + h * 0.48,
            title,
            ha="left",
            va="center",
            fontsize=8.0,
            fontweight="bold",
            color="#1F2937",
            zorder=5,
        )
        ax.text(
            x + pad_x,
            y + h * 0.22,
            subtitle,
            ha="left",
            va="center",
            fontsize=6.8,
            color="#4B5563",
            zorder=5,
        )

    draw_icon(ax, icon, x + w - 0.27, y + h - 0.25, st["ec"])


def draw_straight_arrow(
    ax: plt.Axes,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    color: str = "#4B5563",
    ls: str = "-",
    lw: float = 1.15,
) -> None:
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops=dict(
            arrowstyle="-|>,head_length=0.42,head_width=0.22",
            color=color,
            lw=lw,
            ls=ls,
            shrinkA=0,
            shrinkB=0,
        ),
        zorder=2,
    )


def draw_elbow_arrow(
    ax: plt.Axes,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    y_bend: float,
    color: str = "#6B7280",
    ls: str = "--",
    lw: float = 1.1,
) -> None:
    """Draw a crisp 90-degree orthogonal connector (up -> across -> up with arrowhead)."""
    ax.plot([x1, x1, x2], [y1, y_bend, y_bend], color=color, linestyle=ls, linewidth=lw, zorder=2)
    draw_straight_arrow(ax, x2, y_bend, x2, y2, color=color, ls=ls, lw=lw)


def build_security_infrastructure_map() -> None:
    """Clean vector architecture map placing Modules M1–M8 in an aligned grid."""
    fig, ax = plt.subplots(figsize=(11.8, 5.45))
    ax.set_xlim(0.0, 12.2)
    ax.set_ylim(-0.05, 5.65)
    ax.axis("off")

    # Title + subtle horizontal divider
    ax.text(
        0.25,
        5.38,
        "Cryptographic dependencies across production software infrastructure (M1–M8)",
        ha="left",
        va="center",
        fontsize=11.5,
        fontweight="bold",
        color="#111827",
    )
    ax.plot([0.25, 11.95], [5.14, 5.14], color="#E5E7EB", linewidth=1.0)

    # Column grid: 5 equal cards in top row; columns 1..4 aligned in bottom row
    w_box = 2.08
    h_box = 1.26
    gap = 0.28
    xs = [0.34 + i * (w_box + gap) for i in range(5)]  # 0.34, 2.70, 5.06, 7.42, 9.78
    cx = [x + w_box / 2 for x in xs]

    y_top = 3.22
    y_bot = 1.08

    # Top container: Runtime Request & Data Path
    top_lane = FancyBboxPatch(
        (0.18, 2.98),
        11.86,
        1.98,
        boxstyle="round,pad=0.0,rounding_size=0.10",
        facecolor="#F9FAFB",
        edgecolor="#D1D5DB",
        linewidth=1.0,
        zorder=0,
    )
    ax.add_patch(top_lane)
    ax.text(0.36, 4.74, "Runtime request and data path", fontsize=8.4, fontweight="bold", color="#374151", va="center")

    # Bottom container: aligned tightly around M3..M4
    bot_left = xs[1] - 0.18
    bot_right = xs[4] + w_box + 0.18
    bot_lane = FancyBboxPatch(
        (bot_left, 0.72),
        bot_right - bot_left,
        1.82,
        boxstyle="round,pad=0.0,rounding_size=0.10",
        facecolor="#F9FAFB",
        edgecolor="#D1D5DB",
        linewidth=1.0,
        zorder=0,
    )
    ax.add_patch(bot_lane)
    ax.text(
        xs[1],
        0.90,
        "Supporting security infrastructure and supply chain",
        fontsize=8.4,
        fontweight="bold",
        color="#374151",
        va="center",
    )

    # Top Row: Clients -> M1 -> M8 -> M6 -> M2
    draw_module_box(ax, xs[0], y_top, w_box, h_box, "", "Clients & APIs", "Users / External", "neutral", "terminal")
    draw_module_box(ax, xs[1], y_top, w_box, h_box, "M1", "Transport Layer", "TLS 1.3 · VPN", "critical", "lock")
    draw_module_box(ax, xs[2], y_top, w_box, h_box, "M8", "App Access & State", "Roles · Sessions", "low", "layers")
    draw_module_box(ax, xs[3], y_top, w_box, h_box, "M6", "Bulk Data at Rest", "Database · Disk (AES-256)", "low", "database")
    draw_module_box(ax, xs[4], y_top, w_box, h_box, "M2", "Long-Term Archives", "Backups · Records", "critical", "archive")

    ym = y_top + h_box / 2
    for i in range(4):
        draw_straight_arrow(ax, xs[i] + w_box, ym, xs[i + 1] - 0.02, ym, color="#374151", ls="-", lw=1.2)

    # Bottom Row: M3, M7, M5, M4 (aligned under M1, M8, M6, M2)
    draw_module_box(ax, xs[1], y_bot, w_box, h_box, "M3", "Identity & Certificates", "Certificates · Login · SSH", "high", "cert")
    draw_module_box(ax, xs[2], y_bot, w_box, h_box, "M7", "Passwords & Hashes", "Password Hashing · SHA-3", "low", "password")
    draw_module_box(ax, xs[3], y_bot, w_box, h_box, "M5", "Key Management", "Key Wrapping · Vaults", "high", "key")
    draw_module_box(ax, xs[4], y_bot, w_box, h_box, "M4", "Software Signing", "Code · Firmware · Releases", "high", "code")

    # Crisp orthogonal dashed support connectors
    y_src = y_bot + h_box
    y_dst = y_top - 0.01
    y_bend = (y_src + y_dst) / 2 - 0.03
    dash_col = "#6B7280"

    # Straight vertical dependencies
    draw_straight_arrow(ax, cx[1], y_src, cx[1], y_dst, color=dash_col, ls="--", lw=1.1)  # M3 -> M1
    draw_straight_arrow(ax, cx[2], y_src, cx[2], y_dst, color=dash_col, ls="--", lw=1.1)  # M7 -> M8
    draw_straight_arrow(ax, cx[3], y_src, cx[3], y_dst, color=dash_col, ls="--", lw=1.1)  # M5 -> M6
    draw_straight_arrow(ax, cx[4], y_src, cx[4], y_dst, color=dash_col, ls="--", lw=1.1)  # M4 -> M2

    # 90-degree elbow cross-column dependencies
    draw_elbow_arrow(ax, cx[1] + 0.60, y_src, cx[2] - 0.60, y_dst, y_bend, color=dash_col, ls="--", lw=1.1)  # M3 -> M8
    draw_elbow_arrow(ax, cx[3] + 0.60, y_src, cx[4] - 0.60, y_dst, y_bend, color=dash_col, ls="--", lw=1.1)  # M5 -> M2

    # Clean two-row legend at bottom (box tiers on row 1, arrow styles on row 2)
    y_leg1 = 0.38
    y_leg2 = 0.12
    leg_cols = [0.36, 3.35, 7.45]

    tier_items = [
        (leg_cols[0], "critical", "Capture exposure (M1, M2)"),
        (leg_cols[1], "high", "Trust infrastructure migration (M3, M4, M5)"),
        (leg_cols[2], "low", "Algorithm and dependency review (M6, M7, M8)"),
    ]
    for lx, tier_key, lbl in tier_items:
        st = TIERS[tier_key]
        swatch = FancyBboxPatch(
            (lx, y_leg1 - 0.065), 0.22, 0.13,
            boxstyle="round,pad=0.0,rounding_size=0.02",
            facecolor=st["fc"], edgecolor=st["ec"], linewidth=1.1, zorder=4,
        )
        ax.add_patch(swatch)
        ax.text(lx + 0.30, y_leg1, lbl, ha="left", va="center", fontsize=7.9, color="#374151")

    draw_straight_arrow(ax, leg_cols[0], y_leg2, leg_cols[0] + 0.42, y_leg2, color="#374151", ls="-", lw=1.2)
    ax.text(leg_cols[0] + 0.52, y_leg2, "Runtime request / data flow", ha="left", va="center", fontsize=7.9, color="#374151")

    draw_straight_arrow(ax, leg_cols[1], y_leg2, leg_cols[1] + 0.42, y_leg2, color=dash_col, ls="--", lw=1.15)
    ax.text(leg_cols[1] + 0.52, y_leg2, "Supporting cryptographic dependency", ha="left", va="center", fontsize=7.9, color="#374151")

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
