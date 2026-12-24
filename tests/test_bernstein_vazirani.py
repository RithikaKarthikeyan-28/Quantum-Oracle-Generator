"""Unit tests for Phase 3: Bernstein-Vazirani quantum solver and bit-order accuracy."""

from __future__ import annotations

from matplotlib.figure import Figure
import pytest

from algorithms.bernstein_vazirani import solve_bernstein_vazirani
from visualizations.circuit_visualizer import render_circuit_figure
from visualizations.histogram import plot_measurement_histogram


class TestBernsteinVaziraniSolver:
    """Verify exact single-query secret recovery under ideal StatevectorSampler."""

    @pytest.mark.parametrize(
        "secret",
        [
            "00",
            "11",
            "0000",
            "1111",
            "1000",
            "0001",
            "101010",
            "101101",
            "11111111",
            "010101010101",
        ],
    )
    def test_one_shot_and_multi_shot_recovery(self, secret: str) -> None:
        one_shot = solve_bernstein_vazirani(secret, shots=1, seed=42)
        assert one_shot.entered_secret == secret
        assert one_shot.recovered_secret == secret
        assert one_shot.exact_match is True
        assert one_shot.recovery_probability == pytest.approx(1.0)
        assert one_shot.oracle_queries == 1

        multi_shot = solve_bernstein_vazirani(secret, shots=1024, seed=42)
        assert multi_shot.recovered_secret == secret
        assert multi_shot.exact_match is True
        assert multi_shot.counts == {secret: 1024}
        assert multi_shot.recovery_probability == pytest.approx(1.0)
        assert multi_shot.oracle_queries == 1
        assert multi_shot.gate_stats.get("cx", 0) == secret.count("1")

    def test_asymmetric_bit_order_is_never_reversed(self) -> None:
        res_msb = solve_bernstein_vazirani("100000", shots=64)
        res_lsb = solve_bernstein_vazirani("000001", shots=64)
        assert res_msb.recovered_secret == "100000"
        assert res_lsb.recovered_secret == "000001"

    def test_invalid_inputs_raise(self) -> None:
        with pytest.raises(ValueError):
            solve_bernstein_vazirani("1021")
        with pytest.raises(ValueError):
            solve_bernstein_vazirani("1010", shots=-5)

    def test_visualisations_render_without_error(self) -> None:
        result = solve_bernstein_vazirani("101101", shots=128)
        fig_circ = render_circuit_figure(result.circuit, decomposed=True)
        fig_hist = plot_measurement_histogram(
            result.counts,
            title="BV Ideal Recovery",
            highlight_bitstring=result.entered_secret,
        )
        assert isinstance(fig_circ, Figure)
        assert isinstance(fig_hist, Figure)
