"""Unit tests for Phase 2: Deutsch-Jozsa dynamic quantum oracle factory."""

from __future__ import annotations

import pytest
from qiskit import QuantumCircuit
from qiskit.circuit import Gate
from qiskit.quantum_info import Statevector

from benchmarks.classical_solver import build_classical_dj_oracle
from oracles.dj_oracle import create_dj_oracle


class TestDJOracleStructure:
    """Verify oracle construction, gate conversion, and circuit metrics."""

    @pytest.mark.parametrize("n", [2, 4, 8, 12])
    def test_constant_0_oracle(self, n: int) -> None:
        spec = create_dj_oracle("constant_0", n)
        assert spec.oracle_type == "constant_0"
        assert spec.n_qubits == n
        assert spec.total_qubits == n + 1
        assert isinstance(spec.gate, Gate)
        assert spec.gate.num_qubits == n + 1
        assert spec.gate_count == 0
        assert spec.cx_count == 0
        assert spec.x_count == 0
        assert spec.depth == 0
        assert spec.mask is None

    @pytest.mark.parametrize("n", [2, 4, 8, 12])
    def test_constant_1_oracle(self, n: int) -> None:
        spec = create_dj_oracle("constant_1", n)
        assert spec.oracle_type == "constant_1"
        assert spec.n_qubits == n
        assert isinstance(spec.gate, Gate)
        assert spec.gate_count == 1
        assert spec.x_count == 1
        assert spec.cx_count == 0
        assert spec.depth == 1
        assert spec.mask is None

    @pytest.mark.parametrize("n", [2, 4, 8, 12])
    def test_balanced_oracle_with_x_wrapping(self, n: int) -> None:
        spec = create_dj_oracle("balanced", n, seed=7, use_x_wrapping=True)
        assert spec.oracle_type == "balanced"
        assert spec.n_qubits == n
        assert isinstance(spec.gate, Gate)
        assert spec.cx_count == n
        assert spec.mask is not None
        assert len(spec.mask) == n
        assert "1" in spec.mask
        assert spec.x_count == 2 * spec.mask.count("1")
        assert spec.gate_count == spec.cx_count + spec.x_count

    @pytest.mark.parametrize("n", [2, 4, 8, 12])
    def test_balanced_oracle_without_x_wrapping(self, n: int) -> None:
        spec = create_dj_oracle("balanced", n, use_x_wrapping=False)
        assert spec.cx_count == n
        assert spec.x_count == 0
        assert spec.mask is None
        assert spec.depth == n

    def test_balanced_seed_reproducibility(self) -> None:
        spec_a = create_dj_oracle("balanced", 6, seed=101)
        spec_b = create_dj_oracle("balanced", 6, seed=101)
        assert spec_a.mask == spec_b.mask
        assert spec_a.gate_counts_by_op == spec_b.gate_counts_by_op

    @pytest.mark.parametrize("bad_case", ["invalid", "random", ""])
    def test_invalid_oracle_case_raises(self, bad_case: str) -> None:
        with pytest.raises(ValueError):
            create_dj_oracle(bad_case, 4)

    @pytest.mark.parametrize("bad_n", [0, 1, 13])
    def test_invalid_qubit_count_raises(self, bad_n: int) -> None:
        with pytest.raises(ValueError):
            create_dj_oracle("balanced", bad_n)

    def test_all_zero_mask_raises(self) -> None:
        with pytest.raises(ValueError):
            create_dj_oracle("balanced", 4, mask="0000")


class TestDJOracleQuantumTruthTable:
    """Verify U_f|x>|y> = |x>|y XOR f(x)> exactly across all basis states."""

    @pytest.mark.parametrize("case", ["constant_0", "constant_1", "balanced"])
    @pytest.mark.parametrize("n", [2, 3, 4])
    def test_reversible_unitary_action_matches_classical_f(self, case: str, n: int) -> None:
        q_spec = create_dj_oracle(case, n, seed=21, use_x_wrapping=True)
        c_oracle = build_classical_dj_oracle(
            case, n, mask=q_spec.mask, use_x_wrapping=q_spec.use_x_wrapping
        )

        test_circuit = QuantumCircuit(n + 1)
        test_circuit.append(q_spec.gate, range(n + 1))

        balanced_ones = 0
        for x_int in range(1 << n):
            x_bits = format(x_int, f"0{n}b")
            fx = c_oracle.evaluate_without_counting(x_bits)
            balanced_ones += fx
            for y_bit in (0, 1):
                # Qiskit Statevector label is MSB..LSB: q[n] (ancilla) followed by q[n-1]..q[0]
                initial = Statevector.from_label(f"{y_bit}{x_bits}")
                evolved = initial.evolve(test_circuit)
                expected = Statevector.from_label(f"{y_bit ^ fx}{x_bits}")
                assert evolved.equiv(expected)

        if case == "constant_0":
            assert balanced_ones == 0
        elif case == "constant_1":
            assert balanced_ones == (1 << n)
        else:
            assert balanced_ones == (1 << (n - 1))
