"""Unit tests for Phase 4: classical vs quantum query benchmarking and visualisations."""

from __future__ import annotations

from pathlib import Path

from matplotlib.figure import Figure
import pandas as pd
import pytest

from benchmarks.query_benchmark import (
    benchmark_dataframe_to_csv_bytes,
    build_analytical_benchmark_table,
    export_benchmark_csv,
    run_experimental_benchmark,
)
from visualizations.charts import (
    generate_all_benchmark_figures,
    plot_bv_linear_growth,
    plot_classical_vs_quantum_comparison,
    plot_combined_complexity_comparison,
    plot_dj_exponential_growth,
    plot_quantum_query_constancy,
)


class TestQueryBenchmark:
    """Verify analytical and empirical benchmark tables and CSV export."""

    def test_analytical_benchmark_scaling_values(self) -> None:
        df = build_analytical_benchmark_table((2, 4, 6, 8, 10, 12))
        assert list(df["n_qubits"]) == [2, 4, 6, 8, 10, 12]
        assert list(df["dj_classical_queries"]) == [3, 9, 33, 129, 513, 2049]
        assert list(df["dj_quantum_queries"]) == [1, 1, 1, 1, 1, 1]
        assert list(df["bv_classical_queries"]) == [2, 4, 6, 8, 10, 12]
        assert list(df["bv_quantum_queries"]) == [1, 1, 1, 1, 1, 1]
        assert list(df["dj_query_reduction"]) == [2, 8, 32, 128, 512, 2048]
        assert list(df["bv_query_reduction"]) == [1, 3, 5, 7, 9, 11]

    def test_empirical_benchmark_matches_theory(self) -> None:
        df = run_experimental_benchmark(qubit_sizes=(2, 4, 6, 8), shots=128, seed=42)
        assert (df["empirical_dj_classical_queries"] == df["dj_classical_queries"]).all()
        assert (df["empirical_dj_quantum_queries"] == 1).all()
        assert (df["dj_quantum_classified"] == "Balanced").all()
        assert (df["empirical_bv_classical_queries"] == df["bv_classical_queries"]).all()
        assert (df["empirical_bv_quantum_queries"] == 1).all()
        assert df["bv_quantum_exact_match"].all()
        assert (df["simulation_shots"] == 128).all()

    def test_csv_export_and_bytes(self, tmp_path: Path) -> None:
        df = build_analytical_benchmark_table((2, 4, 6))
        out_csv = export_benchmark_csv(df, tmp_path / "bench.csv")
        assert out_csv.exists()
        reloaded = pd.read_csv(out_csv)
        assert list(reloaded["n_qubits"]) == [2, 4, 6]
        csv_bytes = benchmark_dataframe_to_csv_bytes(df)
        assert b"dj_classical_queries" in csv_bytes

    def test_invalid_qubit_size_raises(self) -> None:
        with pytest.raises(ValueError):
            build_analytical_benchmark_table((2, 13))


class TestBenchmarkVisualisations:
    """Verify all 5 benchmark Matplotlib charts and figure file export."""

    def test_all_five_charts_render_and_save(self, tmp_path: Path) -> None:
        df = build_analytical_benchmark_table((2, 4, 6, 8, 10, 12))
        figs = [
            plot_dj_exponential_growth(df),
            plot_bv_linear_growth(df),
            plot_classical_vs_quantum_comparison(df),
            plot_quantum_query_constancy(df),
            plot_combined_complexity_comparison(df),
        ]
        assert all(isinstance(fig, Figure) for fig in figs)
        # Verify DJ exponential chart uses logarithmic y-axis
        assert figs[0].axes[0].get_yscale() == "log"

        saved = generate_all_benchmark_figures(df, output_dir=tmp_path)
        assert len(saved) == 5
        for path in saved.values():
            assert path.exists()
            assert path.stat().st_size > 0
