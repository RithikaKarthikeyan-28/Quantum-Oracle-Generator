"""Circuit inspection utilities for depth, qubit/classical bit counts, and gate statistics."""

from __future__ import annotations

from dataclasses import dataclass

from qiskit import QuantumCircuit


@dataclass(frozen=True)
class CircuitMetrics:
    """Structural and gate-level statistics for an algorithm circuit."""

    n_input_qubits: int
    n_ancilla_qubits: int
    total_qubits: int
    classical_bits: int
    oracle_queries: int
    high_level_depth: int
    decomposed_depth: int
    high_level_gate_count: int
    decomposed_gate_count: int
    cx_count: int
    h_count: int
    x_count: int
    measure_count: int
    gate_counts_by_op: dict[str, int]


_STANDARD_READABLE_GATES = frozenset(
    {"h", "x", "y", "z", "s", "sdg", "t", "tdg", "cx", "cz", "id", "barrier", "measure", "reset"}
)


def decompose_oracle_gates(circuit: QuantumCircuit) -> QuantumCircuit:
    """Decompose custom oracle gates while preserving standard H/X/CX gates for readability."""
    custom_gate_names = sorted(
        {
            instr.operation.name
            for instr in circuit.data
            if instr.operation.name not in _STANDARD_READABLE_GATES
            and instr.operation.definition is not None
        }
    )
    if not custom_gate_names:
        return circuit.copy()
    return circuit.decompose(gates_to_decompose=custom_gate_names)


def extract_circuit_metrics(
    circuit: QuantumCircuit,
    n_input_qubits: int,
    oracle_queries: int = 1,
) -> CircuitMetrics:
    """Extract both high-level and decomposed gate statistics from a circuit."""
    decomposed = decompose_oracle_gates(circuit)

    high_ops = {
        str(k): int(v)
        for k, v in circuit.count_ops().items()
        if str(k) != "barrier"
    }
    decomp_ops = {
        str(k): int(v)
        for k, v in decomposed.count_ops().items()
        if str(k) != "barrier"
    }

    high_gate_count = sum(v for k, v in high_ops.items() if k != "measure")
    decomp_gate_count = sum(v for k, v in decomp_ops.items() if k != "measure")

    return CircuitMetrics(
        n_input_qubits=n_input_qubits,
        n_ancilla_qubits=circuit.num_qubits - n_input_qubits,
        total_qubits=circuit.num_qubits,
        classical_bits=circuit.num_clbits,
        oracle_queries=oracle_queries,
        high_level_depth=circuit.depth(),
        decomposed_depth=decomposed.depth(),
        high_level_gate_count=high_gate_count,
        decomposed_gate_count=decomp_gate_count,
        cx_count=decomp_ops.get("cx", 0),
        h_count=decomp_ops.get("h", 0),
        x_count=decomp_ops.get("x", 0),
        measure_count=decomp_ops.get("measure", 0),
        gate_counts_by_op=decomp_ops,
    )
