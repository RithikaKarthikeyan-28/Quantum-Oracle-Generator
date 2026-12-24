"""Matplotlib visualisations for classical vs quantum query complexity benchmarks."""

from __future__ import annotations

from pathlib import Path

from matplotlib.figure import Figure
import numpy as np
import pandas as pd

from config.settings import FIGURES_DIR, THEME


def _create_styled_axes(
    figsize: tuple[float, float] = (8.6, 4.6),
) -> tuple[Figure, object]:
    """Create an editorial off-white Matplotlib Figure and single Axes."""
    fig = Figure(figsize=figsize, dpi=140, facecolor=THEME["bg_primary"])
    ax = fig.add_subplot(111)
    ax.set_facecolor(THEME["bg_secondary"])
    ax.tick_params(colors=THEME["text_secondary"], labelsize=9)
    ax.grid(True, which="both", color=THEME["border"], linestyle="--", linewidth=0.6, alpha=0.8)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_color(THEME["border_strong"])
    return fig, ax


def _style_legend(ax: object) -> None:
    """Apply consistent dark-panel legend styling."""
    legend = ax.legend(
        facecolor=THEME["bg_secondary"],
        edgecolor=THEME["border"],
        labelcolor=THEME["text_primary"],
        fontsize=9,
    )
    legend.get_frame().set_alpha(0.92)


def plot_dj_exponential_growth(df: pd.DataFrame) -> Figure:
    """Chart 1: Deutsch-Jozsa exponential classical vs constant quantum growth (log y-axis)."""
    fig, ax = _create_styled_axes()
    n_vals = df["n_qubits"].to_numpy()
    classical_q = df["dj_classical_queries"].to_numpy()
    quantum_q = df["dj_quantum_queries"].to_numpy()

    ax.plot(
        n_vals,
        classical_q,
        marker="o",
        linewidth=2.4,
        markersize=7,
        color=THEME["danger"],
        label="Classical Deterministic Worst-Case: 2^(n-1) + 1",
    )
    ax.plot(
        n_vals,
        quantum_q,
        marker="s",
        linewidth=2.4,
        markersize=7,
        color=THEME["accent_indigo"],
        label="Quantum Deutsch-Jozsa: 1 query",
    )
    ax.set_yscale("log")
    ax.set_xticks(n_vals)
    ax.set_xlabel("Number of Input Qubits (n)", color=THEME["text_primary"], fontweight="bold")
    ax.set_ylabel("Oracle Queries (log scale)", color=THEME["text_primary"], fontweight="bold")
    ax.set_title(
        "Deutsch-Jozsa Query Complexity: Exponential Classical vs Constant Quantum",
        color=THEME["text_primary"],
        fontsize=11,
        fontweight="bold",
        pad=12,
    )
    for x, y in zip(n_vals, classical_q):
        ax.annotate(
            f"{int(y)}",
            (x, y),
            textcoords="offset points",
            xytext=(0, 8),
            ha="center",
            color=THEME["text_primary"],
            fontsize=8,
        )
    _style_legend(ax)
    fig.tight_layout()
    return fig


def plot_bv_linear_growth(df: pd.DataFrame) -> Figure:
    """Chart 2: Bernstein-Vazirani linear classical vs constant quantum query growth."""
    fig, ax = _create_styled_axes()
    n_vals = df["n_qubits"].to_numpy()
    classical_q = df["bv_classical_queries"].to_numpy()
    quantum_q = df["bv_quantum_queries"].to_numpy()

    ax.plot(
        n_vals,
        classical_q,
        marker="o",
        linewidth=2.4,
        markersize=7,
        color=THEME["danger"],
        label="Classical Basis Queries: n",
    )
    ax.plot(
        n_vals,
        quantum_q,
        marker="s",
        linewidth=2.4,
        markersize=7,
        color=THEME["accent_indigo"],
        label="Quantum Bernstein-Vazirani: 1 query",
    )
    ax.fill_between(n_vals, quantum_q, classical_q, color=THEME["accent_indigo"], alpha=0.10)
    ax.set_xticks(n_vals)
    ax.set_ylim(0, max(classical_q) + 2)
    ax.set_xlabel("Number of Input Qubits (n)", color=THEME["text_primary"], fontweight="bold")
    ax.set_ylabel("Oracle Queries", color=THEME["text_primary"], fontweight="bold")
    ax.set_title(
        "Bernstein-Vazirani Query Complexity: Linear Classical O(n) vs Quantum O(1)",
        color=THEME["text_primary"],
        fontsize=11,
        fontweight="bold",
        pad=12,
    )
    for x, y in zip(n_vals, classical_q):
        ax.annotate(
            f"{int(y)}",
            (x, y),
            textcoords="offset points",
            xytext=(0, 7),
            ha="center",
            color=THEME["text_primary"],
            fontsize=8,
        )
    _style_legend(ax)
    fig.tight_layout()
    return fig


def plot_classical_vs_quantum_comparison(df: pd.DataFrame) -> Figure:
    """Chart 3: Grouped bar comparison of classical vs quantum oracle queries."""
    fig, ax = _create_styled_axes(figsize=(9.2, 4.8))
    n_vals = df["n_qubits"].to_numpy()
    x_pos = np.arange(len(n_vals))
    width = 0.25

    dj_c = df["dj_classical_queries"].to_numpy()
    bv_c = df["bv_classical_queries"].to_numpy()
    q_both = df["dj_quantum_queries"].to_numpy()

    ax.bar(x_pos - width, dj_c, width=width, color=THEME["danger"], edgecolor=THEME["border_strong"], linewidth=0.6, label="Classical DJ: 2^(n-1)+1")
    ax.bar(x_pos, bv_c, width=width, color=THEME["text_secondary"], edgecolor=THEME["border_strong"], linewidth=0.6, label="Classical BV: n")
    ax.bar(x_pos + width, q_both, width=width, color=THEME["accent_indigo"], edgecolor=THEME["border_strong"], linewidth=0.6, label="Quantum DJ / BV: 1")

    ax.set_yscale("log")
    ax.set_xticks(x_pos)
    ax.set_xticklabels([f"n={int(n)}" for n in n_vals])
    ax.set_xlabel("Input Register Size", color=THEME["text_primary"], fontweight="bold")
    ax.set_ylabel("Oracle Queries (log scale)", color=THEME["text_primary"], fontweight="bold")
    ax.set_title(
        "Classical vs Quantum Oracle Query Comparison Across Input Sizes",
        color=THEME["text_primary"],
        fontsize=11,
        fontweight="bold",
        pad=12,
    )
    _style_legend(ax)
    fig.tight_layout()
    return fig


def plot_quantum_query_constancy(df: pd.DataFrame) -> Figure:
    """Chart 4: Quantum oracle query count remaining constant at 1 across input sizes."""
    fig, ax = _create_styled_axes(figsize=(8.6, 4.2))
    n_vals = df["n_qubits"].to_numpy()
    x_pos = np.arange(len(n_vals))
    width = 0.32

    dj_q = df["dj_quantum_queries"].to_numpy()
    bv_q = df["bv_quantum_queries"].to_numpy()

    ax.bar(x_pos - width / 2, dj_q, width=width, color=THEME["accent_indigo"], edgecolor=THEME["border_strong"], linewidth=0.6, label="Quantum Deutsch-Jozsa")
    ax.bar(x_pos + width / 2, bv_q, width=width, color=THEME["text_secondary"], edgecolor=THEME["border_strong"], linewidth=0.6, label="Quantum Bernstein-Vazirani")
    ax.axhline(1.0, color=THEME["border_strong"], linestyle=":", linewidth=1.3, label="O(1) Single-Query Bound")

    ax.set_xticks(x_pos)
    ax.set_xticklabels([f"n={int(n)}" for n in n_vals])
    ax.set_ylim(0, 2.0)
    ax.set_yticks([0, 1, 2])
    ax.set_xlabel("Input Register Size", color=THEME["text_primary"], fontweight="bold")
    ax.set_ylabel("Oracle Queries per Execution", color=THEME["text_primary"], fontweight="bold")
    ax.set_title(
        "Quantum Query Count Invariance Across Input Sizes (1 Oracle Query)",
        color=THEME["text_primary"],
        fontsize=11,
        fontweight="bold",
        pad=12,
    )
    _style_legend(ax)
    fig.tight_layout()
    return fig


def plot_combined_complexity_comparison(df: pd.DataFrame) -> Figure:
    """Chart 5: Combined log-scale complexity curves and query-reduction summary."""
    fig = Figure(figsize=(11.5, 4.6), dpi=140, facecolor=THEME["bg_primary"])
    ax1 = fig.add_subplot(121)
    ax2 = fig.add_subplot(122)

    for ax in (ax1, ax2):
        ax.set_facecolor(THEME["bg_secondary"])
        ax.tick_params(colors=THEME["text_secondary"], labelsize=9)
        ax.grid(True, which="both", color=THEME["border"], linestyle="--", linewidth=0.6, alpha=0.8)
        ax.set_axisbelow(True)
        for spine in ax.spines.values():
            spine.set_color(THEME["border_strong"])

    n_vals = df["n_qubits"].to_numpy()

    # Left panel: Combined complexity curves
    ax1.plot(n_vals, df["dj_classical_queries"], marker="o", lw=2.2, color=THEME["danger"], label="Classical DJ O(2^(n-1))")
    ax1.plot(n_vals, df["bv_classical_queries"], marker="^", lw=2.2, color=THEME["text_secondary"], label="Classical BV O(n)")
    ax1.plot(n_vals, df["dj_quantum_queries"], marker="s", lw=2.2, color=THEME["accent_indigo"], label="Quantum DJ & BV O(1)")
    ax1.set_yscale("log")
    ax1.set_xticks(n_vals)
    ax1.set_xlabel("Input Qubits (n)", color=THEME["text_primary"], fontweight="bold")
    ax1.set_ylabel("Oracle Queries (log scale)", color=THEME["text_primary"], fontweight="bold")
    ax1.set_title("Asymptotic Query Scaling", color=THEME["text_primary"], fontsize=10.5, fontweight="bold")
    _style_legend(ax1)

    # Right panel: Absolute query reduction achieved by quantum solvers
    ax2.plot(n_vals, df["dj_query_reduction"], marker="o", lw=2.2, color=THEME["danger"], label="DJ Query Reduction")
    ax2.plot(n_vals, df["bv_query_reduction"], marker="^", lw=2.2, color=THEME["accent_indigo"], label="BV Query Reduction")
    ax2.set_yscale("log")
    ax2.set_xticks(n_vals)
    ax2.set_xlabel("Input Qubits (n)", color=THEME["text_primary"], fontweight="bold")
    ax2.set_ylabel("Queries Saved (log scale)", color=THEME["text_primary"], fontweight="bold")
    ax2.set_title("Quantum Query Reduction vs Classical", color=THEME["text_primary"], fontsize=10.5, fontweight="bold")
    _style_legend(ax2)

    fig.suptitle(
        "Combined Quantum vs Classical Query Complexity Analysis",
        color=THEME["text_primary"],
        fontsize=12,
        fontweight="bold",
        y=1.01,
    )
    fig.tight_layout()
    return fig


def generate_all_benchmark_figures(
    df: pd.DataFrame,
    output_dir: Path | str = FIGURES_DIR,
) -> dict[str, Path]:
    """Generate and save all five benchmark Matplotlib figures as PNGs."""
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    generators = {
        "dj_exponential_growth.png": plot_dj_exponential_growth,
        "bv_linear_growth.png": plot_bv_linear_growth,
        "classical_vs_quantum_comparison.png": plot_classical_vs_quantum_comparison,
        "quantum_query_constancy.png": plot_quantum_query_constancy,
        "combined_complexity_comparison.png": plot_combined_complexity_comparison,
    }

    saved: dict[str, Path] = {}
    for filename, fn in generators.items():
        fig = fn(df)
        target = out_path / filename
        fig.savefig(target, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
        saved[filename] = target
    return saved
