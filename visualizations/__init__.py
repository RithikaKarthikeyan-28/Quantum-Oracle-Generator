"""Visualisation package for quantum circuits, histograms, and benchmark charts."""

import matplotlib

# Ensure headless Agg backend is selected before Qiskit or pyplot initializes TkAgg.
matplotlib.use("Agg")

from visualizations.charts import (
    generate_all_benchmark_figures,
    plot_bv_linear_growth,
    plot_classical_vs_quantum_comparison,
    plot_combined_complexity_comparison,
    plot_dj_exponential_growth,
    plot_quantum_query_constancy,
)
from visualizations.circuit_visualizer import circuit_to_text, render_circuit_figure
from visualizations.histogram import (
    plot_hamming_distance_distribution,
    plot_ideal_vs_noisy_comparison,
    plot_measurement_histogram,
)

__all__ = [
    "circuit_to_text",
    "render_circuit_figure",
    "plot_measurement_histogram",
    "plot_ideal_vs_noisy_comparison",
    "plot_hamming_distance_distribution",
    "plot_dj_exponential_growth",
    "plot_bv_linear_growth",
    "plot_classical_vs_quantum_comparison",
    "plot_quantum_query_constancy",
    "plot_combined_complexity_comparison",
    "generate_all_benchmark_figures",
]
