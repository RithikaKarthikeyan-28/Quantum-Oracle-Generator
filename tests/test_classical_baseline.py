"""Unit tests for Phase 1: validation, Boolean oracles, classical solvers, and complexity formulas."""

from __future__ import annotations

import pytest

from benchmarks.classical_solver import (
    CountingBooleanOracle,
    build_classical_bv_oracle,
    build_classical_dj_oracle,
    bv_classical_queries,
    bv_quantum_queries,
    compute_query_comparison_data,
    compute_query_comparison_row,
    dj_classical_worst_case_queries,
    dj_quantum_queries,
    generate_nonzero_mask,
    solve_bv_classical,
    solve_dj_classical,
    validate_binary_string,
    validate_dj_case,
    validate_nonzero_mask,
    validate_qubit_count,
)
from config.settings import BENCHMARK_QUBIT_SIZES


class TestInputValidation:
    """Verify input validation across qubit counts, oracle cases, and bitstrings."""

    @pytest.mark.parametrize("n", [2, 4, 8, 12])
    def test_valid_qubit_counts(self, n: int) -> None:
        assert validate_qubit_count(n) == n

    @pytest.mark.parametrize("bad_n", [0, 1, -3, 13, 100])
    def test_out_of_range_qubit_counts(self, bad_n: int) -> None:
        with pytest.raises(ValueError):
            validate_qubit_count(bad_n)

    @pytest.mark.parametrize("bad_type", [True, False, 3.0, "4", None])
    def test_non_integer_qubit_counts(self, bad_type: object) -> None:
        with pytest.raises(TypeError):
            validate_qubit_count(bad_type)  # type: ignore[arg-type]

    @pytest.mark.parametrize(
        "raw,expected",
        [
            ("constant_0", "constant_0"),
            ("Constant 0", "constant_0"),
            ("CONSTANT-1", "constant_1"),
            ("balanced", "balanced"),
        ],
    )
    def test_valid_dj_cases(self, raw: str, expected: str) -> None:
        assert validate_dj_case(raw) == expected

    def test_invalid_dj_case(self) -> None:
        with pytest.raises(ValueError):
            validate_dj_case("unbalanced")

    def test_valid_binary_strings(self) -> None:
        assert validate_binary_string("01") == "01"
        assert validate_binary_string(" 101101 ") == "101101"
        assert validate_binary_string("111111111111") == "111111111111"

    @pytest.mark.parametrize("bad_str", ["", "0", "1", "1010101010101", "102", "abc", "10 01"])
    def test_invalid_binary_strings(self, bad_str: str) -> None:
        with pytest.raises(ValueError):
            validate_binary_string(bad_str)

    def test_nonzero_mask_rejects_all_zeros(self) -> None:
        with pytest.raises(ValueError):
            validate_nonzero_mask("0000", 4)


class TestBooleanOracles:
    """Verify Boolean oracle mathematical properties and query counting."""

    @pytest.mark.parametrize("n", [2, 3, 4])
    def test_constant_oracles_exhaustively(self, n: int) -> None:
        oracle_0 = build_classical_dj_oracle("constant_0", n)
        oracle_1 = build_classical_dj_oracle("constant_1", n)
        all_inputs = [format(i, f"0{n}b") for i in range(1 << n)]

        assert all(oracle_0.evaluate_without_counting(x) == 0 for x in all_inputs)
        assert all(oracle_1.evaluate_without_counting(x) == 1 for x in all_inputs)

    @pytest.mark.parametrize("n", [2, 3, 4, 5, 6])
    @pytest.mark.parametrize("use_x_wrapping", [True, False])
    def test_balanced_oracles_are_exact_50_50(self, n: int, use_x_wrapping: bool) -> None:
        oracle = build_classical_dj_oracle("balanced", n, seed=42, use_x_wrapping=use_x_wrapping)
        all_inputs = [format(i, f"0{n}b") for i in range(1 << n)]
        outputs = [oracle.evaluate_without_counting(x) for x in all_inputs]

        assert sum(outputs) == (1 << (n - 1))
        assert len(outputs) - sum(outputs) == (1 << (n - 1))

    def test_seed_reproducibility_for_nonzero_mask(self) -> None:
        m1 = generate_nonzero_mask(8, seed=123)
        m2 = generate_nonzero_mask(8, seed=123)
        assert m1 == m2
        assert "1" in m1

    def test_query_counter_increments_and_resets(self) -> None:
        oracle = build_classical_bv_oracle("1011")
        assert oracle.query_count == 0
        assert oracle("1000") == 1
        assert oracle("0100") == 0
        assert oracle.query_count == 2
        oracle.reset_counter()
        assert oracle.query_count == 0
        assert oracle.query_history == []


class TestClassicalSolvers:
    """Verify classical Deutsch-Jozsa and Bernstein-Vazirani reference solvers."""

    @pytest.mark.parametrize("n", [2, 4, 6, 8, 12])
    @pytest.mark.parametrize("case,expected_val", [("constant_0", 0), ("constant_1", 1)])
    def test_classical_dj_constant(self, n: int, case: str, expected_val: int) -> None:
        oracle = build_classical_dj_oracle(case, n)
        result = solve_dj_classical(oracle)

        assert result.classification == "Constant"
        assert result.inferred_constant_value == expected_val
        assert result.queries_used == (1 << (n - 1)) + 1
        assert result.worst_case_queries == (1 << (n - 1)) + 1
        assert result.first_differing_pair is None

    @pytest.mark.parametrize("n", [2, 4, 6, 8, 12])
    def test_classical_dj_balanced(self, n: int) -> None:
        oracle = build_classical_dj_oracle("balanced", n, seed=99, use_x_wrapping=True)
        result = solve_dj_classical(oracle)

        assert result.classification == "Balanced"
        assert result.inferred_constant_value is None
        assert 2 <= result.queries_used <= result.worst_case_queries
        assert result.first_differing_pair is not None
        (_, out_a), (_, out_b) = result.first_differing_pair
        assert out_a != out_b

    def test_classical_dj_worst_case_adversarial_balanced(self) -> None:
        n = 4
        half = 1 << (n - 1)
        adversarial = CountingBooleanOracle(
            n_qubits=n,
            oracle_type="balanced",
            _fn=lambda x: 0 if int(x, 2) < half else 1,
        )
        result = solve_dj_classical(adversarial)

        assert result.classification == "Balanced"
        assert result.queries_used == half + 1

    @pytest.mark.parametrize(
        "secret",
        [
            "00",
            "11",
            "0000",
            "1010",
            "101101",
            "11111111",
            "010101010101",
        ],
    )
    def test_classical_bv_recovery(self, secret: str) -> None:
        oracle = build_classical_bv_oracle(secret)
        result = solve_bv_classical(oracle)

        assert result.recovered_secret == secret
        assert result.queries_used == len(secret)
        assert result.theoretical_queries == len(secret)


class TestComplexityCalculations:
    """Verify mathematical query complexity and scaling tables."""

    def test_complexity_formulas(self) -> None:
        assert dj_quantum_queries() == 1
        assert bv_quantum_queries() == 1
        assert dj_classical_worst_case_queries(2) == 3
        assert dj_classical_worst_case_queries(4) == 9
        assert dj_classical_worst_case_queries(12) == 2049
        assert bv_classical_queries(8) == 8

    def test_comparison_table_for_benchmark_sizes(self) -> None:
        rows = compute_query_comparison_data(BENCHMARK_QUBIT_SIZES)
        assert [row["n_qubits"] for row in rows] == [2, 4, 6, 8, 10, 12]

        row_8 = compute_query_comparison_row(8)
        assert row_8["dj_classical_queries"] == 129
        assert row_8["dj_quantum_queries"] == 1
        assert row_8["dj_query_reduction"] == 128
        assert row_8["bv_classical_queries"] == 8
        assert row_8["bv_quantum_queries"] == 1
        assert row_8["bv_query_reduction"] == 7
