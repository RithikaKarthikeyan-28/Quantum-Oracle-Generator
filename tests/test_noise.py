"""Unit tests for Phase 5: quantum noise stress testing, Hamming analysis, and majority voting."""

from __future__ import annotations

from matplotlib.figure import Figure
import pytest

from benchmarks.noise_tester import (
    build_cx_depolarizing_noise_model,
    compute_bitwise_majority_vote,
    hamming_distance,
    run_batch_majority_vote_experiment,
    run_bv_noise_experiment,
)
from visualizations.histogram import (
    plot_hamming_distance_distribution,
    plot_ideal_vs_noisy_comparison,
)


class TestNoiseModelAndHelpers:
    """Verify noise model setup, error validation, and Hamming distance helpers."""

    def test_noise_model_registers_cx_error(self) -> None:
        nm = build_cx_depolarizing_noise_model(0.02)
        assert "cx" in nm.noise_instructions

    def test_zero_noise_model_has_no_errors(self) -> None:
        nm = build_cx_depolarizing_noise_model(0.0)
        assert nm.noise_instructions == []

    @pytest.mark.parametrize("bad_rate", [-0.01, 1.05])
    def test_invalid_error_rate_raises(self, bad_rate: float) -> None:
        with pytest.raises(ValueError):
            build_cx_depolarizing_noise_model(bad_rate)

    def test_hamming_distance_calculation(self) -> None:
        assert hamming_distance("11111111", "11111111") == 0
        assert hamming_distance("11111111", "11111110") == 1
        assert hamming_distance("10101010", "01010101") == 8
        with pytest.raises(ValueError):
            hamming_distance("101", "10")


class TestNoisyBernsteinVazirani:
    """Verify official n=8 2% CX depolarising experiment and zero-noise baseline."""

    def test_zero_noise_baseline_matches_ideal(self) -> None:
        res = run_bv_noise_experiment(
            secret_s="11111111", cx_error_rate=0.0, shots=512, seed=42
        )
        assert res.cx_gate_count == 8
        assert res.exact_recovery_count == 512
        assert res.exact_recovery_probability == pytest.approx(1.0)
        assert res.incorrect_measurement_probability == pytest.approx(0.0)
        assert res.mean_hamming_distance == pytest.approx(0.0)

    def test_official_experiment_preset(self) -> None:
        res = run_bv_noise_experiment(
            secret_s="11111111", cx_error_rate=0.02, shots=2048, seed=42
        )
        assert res.n_qubits == 8
        assert res.cx_gate_count == 8
        assert res.shots == 2048
        assert sum(res.noisy_counts.values()) == 2048
        assert res.ideal_result.exact_match is True
        assert res.ideal_result.recovery_probability == pytest.approx(1.0)
        assert 0.0 < res.exact_recovery_probability < 1.0
        assert res.incorrect_measurement_probability == pytest.approx(
            1.0 - res.exact_recovery_probability
        )
        assert sum(res.hamming_distribution.values()) == 2048
        assert res.hamming_distribution[0] == res.exact_recovery_count
        assert res.mean_hamming_distance > 0.0
        assert len(res.neighbour_errors) > 0

        fig_cmp = plot_ideal_vs_noisy_comparison(
            res.ideal_result.counts, res.noisy_counts, res.secret_s
        )
        fig_ham = plot_hamming_distance_distribution(
            res.hamming_probabilities, res.hamming_distribution, res.secret_s
        )
        assert isinstance(fig_cmp, Figure)
        assert isinstance(fig_ham, Figure)


class TestMajorityVoteRecovery:
    """Verify bit-wise and batch majority voting, including failure cases."""

    def test_bitwise_majority_recovers_when_signal_dominates(self) -> None:
        counts = {"1111": 50, "1110": 20, "1101": 20, "1011": 20}
        mv = compute_bitwise_majority_vote(counts, "1111")
        assert mv.recovered_secret == "1111"
        assert mv.matches_secret is True

    def test_bitwise_majority_fails_under_systematic_bit_bias(self) -> None:
        # When bit 3 errs more than 50% of the time, bitwise majority predicts '0'.
        counts = {"1110": 70, "1111": 30}
        mv = compute_bitwise_majority_vote(counts, "1111")
        assert mv.recovered_secret == "1110"
        assert mv.matches_secret is False

    def test_batch_majority_vote_experiment(self) -> None:
        batch = run_batch_majority_vote_experiment(
            secret_s="11111111", cx_error_rate=0.02, shots_per_run=64, num_runs=9, base_seed=42
        )
        assert batch.num_runs == 9
        assert len(batch.run_modal_secrets) == 9
        assert len(batch.run_bitwise_secrets) == 9
        assert len(batch.modal_majority_secret) == 8
        assert len(batch.bitwise_majority_secret) == 8
