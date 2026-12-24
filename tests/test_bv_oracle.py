"""Unit tests for Phase 2: Bernstein-Vazirani dynamic quantum oracle factory."""

from __future__ import annotations

import pytest
from qiskit import QuantumCircuit
from qiskit.circuit import Gate
from qiskit.quantum_info import Statevector

from benchmarks.classical_solver import build_classical_bv_oracle
from oracles.bv_oracle import create_bv_oracle


class TestBVOracleStructure:
    """Verify BV oracle construction, little-endian mapping, and metrics."""

    @pytest.mark.parametrize(
        "secret",
        ["00", "11", "1000", "0001", "101101", "11111111", "010101010101"],
    )
    def test_valid_bv_oracles(self, secret: str) -> None:
        spec = create_bv_oracle(secret)
        expected_cx = secret.count("1")

        assert spec.secret_s == secret
        assert spec.reversed_secret == secret[::-1]
        assert spec.n_qubits == len(secret)
        assert spec.total_qubits == len(secret) + 1
        assert isinstance(spec.gate, Gate)
        assert spec.gate.num_qubits == len(secret) + 1
        assert spec.cx_count == expected_cx
        assert spec.gate_count == expected_cx
        assert spec.depth == expected_cx

    def test_little_endian_cx_qubit_indices(self) -> None:
        # MSB is secret[0] -> controls q[n-1]; LSB is secret[-1] -> controls q[0].
        spec = create_bv_oracle("1000")
        cx_controls = [
            spec.circuit.find_bit(instr.qubits[0]).index
            for instr in spec.circuit.data
            if instr.operation.name == "cx"
        ]
        assert cx_controls == [3]

        spec_lsb = create_bv_oracle("0001")
        cx_controls_lsb = [
            spec_lsb.circuit.find_bit(instr.qubits[0]).index
            for instr in spec_lsb.circuit.data
            if instr.operation.name == "cx"
        ]
        assert cx_controls_lsb == [0]

    @pytest.mark.parametrize("bad_secret", ["", "0", "1", "1010101010101", "10a1", "22"])
    def test_invalid_secret_raises(self, bad_secret: str) -> None:
        with pytest.raises(ValueError):
            create_bv_oracle(bad_secret)


class TestBVOracleQuantumTruthTable:
    """Verify U_f|x>|y> = |x>|y XOR (s.x mod 2)> across all basis states."""

    @pytest.mark.parametrize(
        "secret",
        ["00", "10", "01", "11", "000", "101", "1000", "0001", "1101", "1111"],
    )
    def test_reversible_unitary_action_matches_dot_product(self, secret: str) -> None:
        n = len(secret)
        q_spec = create_bv_oracle(secret)
        c_oracle = build_classical_bv_oracle(secret)

        test_circuit = QuantumCircuit(n + 1)
        test_circuit.append(q_spec.gate, range(n + 1))

        for x_int in range(1 << n):
            x_bits = format(x_int, f"0{n}b")
            fx = c_oracle.evaluate_without_counting(x_bits)
            for y_bit in (0, 1):
                initial = Statevector.from_label(f"{y_bit}{x_bits}")
                evolved = initial.evolve(test_circuit)
                expected = Statevector.from_label(f"{y_bit ^ fx}{x_bits}")
                assert evolved.equiv(expected)
