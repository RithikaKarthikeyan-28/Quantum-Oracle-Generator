"""Unit tests for Phase 3: Deutsch-Jozsa quantum solver and visualisations."""

from __future__ import annotations

from matplotlib.figure import Figure
import pytest

from algorithms.deutsch_jozsa import solve_deutsch_jozsa
from oracles.dj_oracle import create_dj_oracle
from visualizations.circuit_visualizer import circuit_to_text, render_circuit_figure
from visualizations.histogram import plot_measurement_histogram


class TestDeutschJozsaSolver:
    """Verify Deutsch-Jozsa classification, probabilities, and query counts."""

    @pytest.mark.parametrize("case", ["constant_0", "constant_1"])
    @pytest.mark.parametrize("n", [2, 4, 8, 12])
    def test_constant_oracles_yield_100_percent_all_zeros(self, case: str, n: int) -> None:
        oracle = create_dj_oracle(case, n)
        result = solve_deutsch_jozsa(oracle, n, shots=1024, seed=42)

        assert result.classification == "Constant"
        assert result.all_zero_probability == pytest.approx(1.0)
        assert result.counts == {"0" * n: 1024}
        assert result.oracle_queries == 1
        assert result.metrics.total_qubits == n + 1
        assert result.metrics.classical_bits == n

    @pytest.mark.parametrize("n", [2, 4, 8, 12])
    @pytest.mark.parametrize("use_x_wrapping,seed", [(True, 11), (True, 77), (False, None)])
    def test_balanced_oracles_yield_0_percent_all_zeros(
        self, n: int, use_x_wrapping: bool, seed: int | None
    ) -> None:
        oracle = create_dj_oracle("balanced", n, seed=seed, use_x_wrapping=use_x_wrapping)
        result = solve_deutsch_jozsa(oracle, n, shots=1024, seed=42)

        assert result.classification == "Balanced"
        assert result.all_zero_probability == pytest.approx(0.0)
        assert "0" * n not in result.counts
        assert sum(result.counts.values()) == 1024
        assert result.oracle_queries == 1
        assert result.metrics.cx_count == n

    def test_accepts_raw_gate_and_circuit_inputs(self) -> None:
        oracle = create_dj_oracle("balanced", 4, seed=5)
        res_gate = solve_deutsch_jozsa(oracle.gate, 4, shots=256)
        res_circ = solve_deutsch_jozsa(oracle.circuit, 4, shots=256)

        assert res_gate.classification == "Balanced"
        assert res_circ.classification == "Balanced"

    def test_invalid_inputs_raise(self) -> None:
        oracle = create_dj_oracle("constant_0", 4)
        with pytest.raises(ValueError):
            solve_deutsch_jozsa(oracle, 3)
        with pytest.raises(ValueError):
            solve_deutsch_jozsa(oracle, 4, shots=0)
        with pytest.raises(TypeError):
            solve_deutsch_jozsa("not_an_oracle", 4)  # type: ignore[arg-type]

    def test_visualisations_render_without_error(self) -> None:
        oracle = create_dj_oracle("balanced", 4, seed=42)
        result = solve_deutsch_jozsa(oracle, 4, shots=128)

        fig_circ = render_circuit_figure(result.circuit)
        fig_hist = plot_measurement_histogram(
            result.counts, title="DJ Balanced Test", highlight_bitstring="0000"
        )
        text_diag = circuit_to_text(result.circuit)

        assert isinstance(fig_circ, Figure)
        assert isinstance(fig_hist, Figure)
        assert "Deutsch_Jozsa" in text_diag or "U_f" in text_diag
