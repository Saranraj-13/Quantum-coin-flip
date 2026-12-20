"""Matplotlib visualization helpers for Quantum Coin Flip.

Provides dark-navy and purple themed charts for:
- Quantum circuit diagram rendering via Qiskit's Matplotlib drawer
- Probability distribution bar chart for outcomes 0 and 1 with a 50% reference line
- Session experiment history trend chart
"""

from __future__ import annotations

from typing import Mapping, Sequence

import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from qiskit import QuantumCircuit

# Theme palette aligned with the Streamlit dark navy & purple dashboard.
BG_DARK_NAVY = "#0B1026"
CARD_NAVY = "#131A36"
GRID_SLATE = "#263159"
TEXT_LIGHT = "#F1F5F9"
TEXT_MUTED = "#94A3B8"
PURPLE_PRIMARY = "#8B5CF6"
PURPLE_GLOW = "#C084FC"
CYAN_ACCENT = "#38BDF8"
ROSE_REF = "#F472B6"


def create_circuit_figure(circuit: QuantumCircuit) -> Figure:
    """Render a Qiskit QuantumCircuit diagram styled for a dark navy/purple UI.

    Args:
        circuit: The Qiskit QuantumCircuit to draw.

    Returns:
        A Matplotlib Figure containing the quantum circuit diagram.

    Raises:
        ValueError: If circuit is None or not a QuantumCircuit.
    """
    if not isinstance(circuit, QuantumCircuit):
        raise ValueError("A valid Qiskit QuantumCircuit instance is required.")

    quantum_style = {
        "backgroundcolor": CARD_NAVY,
        "linecolor": "#A5B4FC",
        "textcolor": TEXT_LIGHT,
        "gatetextcolor": TEXT_LIGHT,
        "subtextcolor": TEXT_MUTED,
        "creglinecolor": "#64748B",
        "displaycolor": {
            "h": (PURPLE_PRIMARY, TEXT_LIGHT),
            "initialize": ("#4F46E5", TEXT_LIGHT),
            "measure": ("#0284C7", TEXT_LIGHT),
        },
        "fontsize": 12,
        "subfontsize": 9,
    }

    fig = circuit.draw(output="mpl", style=quantum_style, fold=-1)
    fig.patch.set_facecolor(CARD_NAVY)
    return fig


def create_probability_bar_chart(zeros: int, ones: int, shots: int) -> Figure:
    """Create a bar chart showing the probability distribution for 0 and 1.

    Displays a horizontal 50% reference line and annotates each bar with its
    measured percentage and exact shot count.

    Args:
        zeros: Count of measured '0' outcomes.
        ones: Count of measured '1' outcomes.
        shots: Total number of measurement shots.

    Returns:
        A Matplotlib Figure containing the probability bar chart.

    Raises:
        ValueError: If shots <= 0 or counts are negative.
    """
    if shots <= 0 or zeros < 0 or ones < 0:
        raise ValueError("Counts must be non-negative and shots must be greater than zero.")

    zero_pct = (zeros / shots) * 100.0
    one_pct = (ones / shots) * 100.0

    labels = ["Outcome 0 (Heads)", "Outcome 1 (Tails)"]
    percentages = [zero_pct, one_pct]
    counts = [zeros, ones]
    bar_colors = [CYAN_ACCENT, PURPLE_PRIMARY]

    fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=140)
    fig.patch.set_facecolor(CARD_NAVY)
    ax.set_facecolor(BG_DARK_NAVY)

    bars = ax.bar(
        labels,
        percentages,
        width=0.48,
        color=bar_colors,
        edgecolor=[ "#7DD3FC", PURPLE_GLOW ],
        linewidth=1.5,
        zorder=3,
    )

    # 50% theoretical superposition reference line.
    ax.axhline(
        50.0,
        color=ROSE_REF,
        linestyle="--",
        linewidth=1.8,
        zorder=4,
        label="Expected Superposition (50.0%)",
    )

    # Annotate bars with percentage and exact counts.
    for bar, pct, count in zip(bars, percentages, counts):
        height = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            min(height + 2.5, 94.0),
            f"{pct:.2f}%\n({count:,} / {shots:,})",
            ha="center",
            va="bottom",
            color=TEXT_LIGHT,
            fontsize=10.5,
            fontweight="bold",
        )

    ax.set_ylim(0, 105)
    ax.set_ylabel("Probability (%)", color=TEXT_LIGHT, fontsize=11, fontweight="bold")
    ax.set_title(
        f"Measurement Probability Distribution ({shots:,} Shots)",
        color=TEXT_LIGHT,
        fontsize=12.5,
        fontweight="bold",
        pad=14,
    )

    ax.tick_params(axis="x", colors=TEXT_LIGHT, labelsize=10.5)
    ax.tick_params(axis="y", colors=TEXT_MUTED, labelsize=9.5)
    ax.grid(axis="y", color=GRID_SLATE, linestyle=":", linewidth=0.9, zorder=0)

    for spine_name in ("top", "right"):
        ax.spines[spine_name].set_visible(False)
    ax.spines["left"].set_color(GRID_SLATE)
    ax.spines["bottom"].set_color(GRID_SLATE)

    legend = ax.legend(
        loc="upper right",
        facecolor=CARD_NAVY,
        edgecolor=GRID_SLATE,
        labelcolor=TEXT_LIGHT,
        fontsize=9.5,
    )
    legend.get_frame().set_alpha(0.92)

    fig.tight_layout()
    return fig


def create_history_trend_chart(history: Sequence[Mapping[str, object]]) -> Figure:
    """Plot 0% and 1% across session experiments against the 50% reference line.

    Args:
        history: Sequence of session history dictionaries containing
            'run_id', 'shots', 'zero_pct', and 'one_pct'.

    Returns:
        A Matplotlib Figure visualizing outcome balance across runs.
    """
    if not history:
        raise ValueError("History must contain at least one experiment.")

    run_labels = [f"#{item['run_id']}\n({item['shots']})" for item in history]
    zero_pcts = [float(item["zero_pct"]) for item in history]
    one_pcts = [float(item["one_pct"]) for item in history]
    x_positions = list(range(len(run_labels)))

    fig, ax = plt.subplots(figsize=(7.6, 3.8), dpi=140)
    fig.patch.set_facecolor(CARD_NAVY)
    ax.set_facecolor(BG_DARK_NAVY)

    ax.plot(
        x_positions,
        zero_pcts,
        marker="o",
        linewidth=2.2,
        color=CYAN_ACCENT,
        label="Outcome 0 (%)",
        zorder=3,
    )
    ax.plot(
        x_positions,
        one_pcts,
        marker="s",
        linewidth=2.2,
        color=PURPLE_GLOW,
        label="Outcome 1 (%)",
        zorder=3,
    )
    ax.axhline(
        50.0,
        color=ROSE_REF,
        linestyle="--",
        linewidth=1.5,
        label="Ideal 50% Reference",
        zorder=2,
    )

    ax.set_xticks(x_positions)
    ax.set_xticklabels(run_labels, color=TEXT_LIGHT, fontsize=9)
    ax.set_ylim(0, 100)
    ax.set_ylabel("Percentage (%)", color=TEXT_LIGHT, fontsize=10.5, fontweight="bold")
    ax.set_title(
        "Session History: Outcome Balance Across Experiments",
        color=TEXT_LIGHT,
        fontsize=12,
        fontweight="bold",
        pad=12,
    )
    ax.tick_params(axis="y", colors=TEXT_MUTED, labelsize=9)
    ax.grid(True, color=GRID_SLATE, linestyle=":", linewidth=0.8, zorder=0)

    for spine_name in ("top", "right"):
        ax.spines[spine_name].set_visible(False)
    ax.spines["left"].set_color(GRID_SLATE)
    ax.spines["bottom"].set_color(GRID_SLATE)

    ax.legend(
        loc="upper right",
        facecolor=CARD_NAVY,
        edgecolor=GRID_SLATE,
        labelcolor=TEXT_LIGHT,
        fontsize=9,
    )
    fig.tight_layout()
    return fig
