"""Measurement distribution histogram visualisations."""

from __future__ import annotations

from matplotlib.figure import Figure

from config.settings import THEME


def plot_measurement_histogram(
    counts: dict[str, int],
    title: str = "Measurement Outcome Distribution",
    highlight_bitstring: str | None = None,
    max_bars: int = 16,
) -> Figure:
    """Create a styled Matplotlib bar chart of quantum measurement probabilities.

    Args:
        counts: Mapping from measured bitstring to shot count.
        title: Chart title.
        highlight_bitstring: Optional target bitstring highlighted in cyan/emerald.
        max_bars: Maximum number of top outcomes to display for readability.

    Returns:
        Matplotlib Figure ready for display or saving.
    """
    if not counts:
        raise ValueError("Cannot plot histogram for empty counts dictionary.")

    total_shots = sum(counts.values())
    if total_shots <= 0:
        raise ValueError("Total measurement shots must be positive.")

    sorted_items = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:max_bars]
    labels = [item[0] for item in sorted_items]
    values = [item[1] for item in sorted_items]
    probs = [v / total_shots for v in values]

    fig = Figure(figsize=(8.5, 4.4), dpi=130, facecolor=THEME["bg_primary"])
    ax = fig.add_subplot(111)
    ax.set_facecolor(THEME["bg_secondary"])

    colors = []
    for label in labels:
        if highlight_bitstring is not None and label == highlight_bitstring:
            colors.append(THEME["accent_indigo"])
        elif highlight_bitstring is not None:
            colors.append(THEME["danger"])
        else:
            colors.append(THEME["accent_indigo"])

    bars = ax.bar(range(len(labels)), probs, color=colors, edgecolor=THEME["border_strong"], linewidth=0.8, width=0.56)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=30 if len(labels) > 4 else 0, ha="right" if len(labels) > 4 else "center")
    ax.set_ylim(0.0, max(1.12, max(probs) * 1.18))
    ax.set_ylabel("Probability", color=THEME["text_primary"], fontsize=10, fontweight="bold")
    ax.set_xlabel("Measured Bitstring", color=THEME["text_primary"], fontsize=10, fontweight="bold")
    ax.set_title(title, color=THEME["text_primary"], fontsize=12, fontweight="bold", pad=12)

    ax.tick_params(colors=THEME["text_secondary"], labelsize=9)
    ax.grid(axis="y", color=THEME["border"], linestyle="--", linewidth=0.6, alpha=0.7)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_color(THEME["border"])

    for bar, count, prob in zip(bars, values, probs):
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            bar.get_height() + 0.02,
            f"{prob:.1%}\n({count})",
            ha="center",
            va="bottom",
            color=THEME["text_primary"],
            fontsize=8,
        )

    fig.tight_layout()
    return fig


def plot_ideal_vs_noisy_comparison(
    ideal_counts: dict[str, int],
    noisy_counts: dict[str, int],
    target_secret: str,
    max_outcomes: int = 10,
) -> Figure:
    """Plot side-by-side ideal vs noisy outcome probabilities for top outcomes."""
    ideal_total = max(1, sum(ideal_counts.values()))
    noisy_total = max(1, sum(noisy_counts.values()))

    top_noisy = [k for k, _ in sorted(noisy_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:max_outcomes]]
    outcomes = [target_secret] + [k for k in top_noisy if k != target_secret]
    outcomes = outcomes[:max_outcomes]

    ideal_probs = [ideal_counts.get(k, 0) / ideal_total for k in outcomes]
    noisy_probs = [noisy_counts.get(k, 0) / noisy_total for k in outcomes]

    fig = Figure(figsize=(9.2, 4.5), dpi=135, facecolor=THEME["bg_primary"])
    ax = fig.add_subplot(111)
    ax.set_facecolor(THEME["bg_secondary"])

    positions = list(range(len(outcomes)))
    width = 0.36
    ax.bar(
        [p - width / 2 for p in positions],
        ideal_probs,
        width=width,
        color=THEME["accent_indigo"],
        edgecolor=THEME["border_strong"],
        linewidth=0.7,
        label="Ideal (StatevectorSampler)",
    )
    ax.bar(
        [p + width / 2 for p in positions],
        noisy_probs,
        width=width,
        color=THEME["danger"],
        edgecolor=THEME["border_strong"],
        linewidth=0.7,
        label="Noisy (AerSimulator)",
    )

    ax.set_xticks(positions)
    ax.set_xticklabels(outcomes, rotation=28 if len(outcomes) > 4 else 0, ha="right" if len(outcomes) > 4 else "center")
    ax.set_ylim(0.0, 1.15)
    ax.set_xlabel("Measured Bitstring", color=THEME["text_primary"], fontweight="bold")
    ax.set_ylabel("Probability", color=THEME["text_primary"], fontweight="bold")
    ax.set_title(
        f"Ideal vs Noisy Recovery Distribution (Target: {target_secret})",
        color=THEME["text_primary"],
        fontsize=11,
        fontweight="bold",
        pad=12,
    )
    ax.tick_params(colors=THEME["text_secondary"], labelsize=8.5)
    ax.grid(axis="y", color=THEME["border"], linestyle="--", linewidth=0.6, alpha=0.65)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_color(THEME["border"])
    legend = ax.legend(
        facecolor=THEME["bg_secondary"],
        edgecolor=THEME["border"],
        labelcolor=THEME["text_primary"],
        fontsize=9,
    )
    legend.get_frame().set_alpha(0.92)
    fig.tight_layout()
    return fig


def plot_hamming_distance_distribution(
    hamming_probabilities: dict[int, float],
    hamming_counts: dict[int, int],
    target_secret: str,
) -> Figure:
    """Plot shot probability distribution grouped by Hamming distance from target_secret."""
    distances = sorted(hamming_probabilities.keys())
    probs = [hamming_probabilities[d] for d in distances]
    counts = [hamming_counts.get(d, 0) for d in distances]

    fig = Figure(figsize=(8.6, 4.2), dpi=135, facecolor=THEME["bg_primary"])
    ax = fig.add_subplot(111)
    ax.set_facecolor(THEME["bg_secondary"])

    colors = [
        THEME["accent_indigo"] if d == 0 else THEME["accent_violet"] if d == 1 else THEME["danger"]
        for d in distances
    ]
    bars = ax.bar(distances, probs, color=colors, edgecolor=THEME["border_strong"], linewidth=0.7, width=0.56)
    ax.set_xticks(distances)
    ax.set_ylim(0.0, max(1.12, max(probs) * 1.18))
    ax.set_xlabel(
        f"Hamming Distance from Secret ({target_secret})",
        color=THEME["text_primary"],
        fontweight="bold",
    )
    ax.set_ylabel("Probability", color=THEME["text_primary"], fontweight="bold")
    ax.set_title(
        "Hamming-Distance Error Spectrum Under CX Depolarising Noise",
        color=THEME["text_primary"],
        fontsize=11,
        fontweight="bold",
        pad=12,
    )
    ax.tick_params(colors=THEME["text_secondary"], labelsize=9)
    ax.grid(axis="y", color=THEME["border"], linestyle="--", linewidth=0.6, alpha=0.65)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_color(THEME["border"])

    for bar, cnt, prob in zip(bars, counts, probs):
        if cnt > 0:
            ax.text(
                bar.get_x() + bar.get_width() / 2.0,
                bar.get_height() + 0.02,
                f"{prob:.1%}\n({cnt})",
                ha="center",
                va="bottom",
                color=THEME["text_primary"],
                fontsize=8,
            )

    fig.tight_layout()
    return fig
