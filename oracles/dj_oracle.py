"""Dynamic quantum oracle generator for the Deutsch-Jozsa algorithm."""

from __future__ import annotations

from dataclasses import dataclass

from qiskit import QuantumCircuit
from qiskit.circuit import Gate

from benchmarks.classical_solver import (
    generate_nonzero_mask,
    validate_dj_case,
    validate_nonzero_mask,
    validate_qubit_count,
)


@dataclass(frozen=True)
class DJOracleSpec:
    """Encapsulates a dynamically constructed Deutsch-Jozsa oracle and its circuit metrics."""

    oracle_type: str
    n_qubits: int
    total_qubits: int
    circuit: QuantumCircuit
    gate: Gate
    gate_count: int
    cx_count: int
    x_count: int
    depth: int
    mask: str | None
    use_x_wrapping: bool
    seed: int | None
    gate_counts_by_op: dict[str, int]


def create_dj_oracle(
    case: str,
    n: int,
    mask: str | None = None,
    seed: int | None = None,
    use_x_wrapping: bool = True,
) -> DJOracleSpec:
    """Construct a reversible Deutsch-Jozsa oracle U_f|x>|y> = |x>|y XOR f(x)>.

    Args:
        case: One of ``'constant_0'``, ``'constant_1'``, or ``'balanced'``.
        n: Number of input qubits (2 to 12).
        mask: Optional nonzero n-bit string for balanced X-wrapping.
        seed: Optional random seed used when generating a random nonzero mask.
        use_x_wrapping: Whether to apply X-wrapping around the balanced CX layer.

    Returns:
        DJOracleSpec containing the subcircuit, reusable ``.to_gate()`` Gate, and metrics.
    """
    validated_case = validate_dj_case(case)
    validated_n = validate_qubit_count(n)

    oracle_qc = QuantumCircuit(validated_n + 1, name=f"DJ_{validated_case}")
    ancilla_idx = validated_n
    resolved_mask: str | None = None

    if validated_case == "constant_0":
        # f(x) = 0 -> |y XOR 0> = |y>; identity requires no gates.
        gate_label = "U_f (Const 0)"
    elif validated_case == "constant_1":
        # f(x) = 1 -> |y XOR 1> via an X flip on the ancilla qubit.
        oracle_qc.x(ancilla_idx)
        gate_label = "U_f (Const 1)"
    else:
        if use_x_wrapping:
            resolved_mask = (
                validate_nonzero_mask(mask, validated_n)
                if mask is not None
                else generate_nonzero_mask(validated_n, seed=seed)
            )
            # Map mask MSB->LSB onto Qiskit's little-endian input qubits q[n-1]..q[0].
            wrapped_qubits = [
                idx for idx, bit in enumerate(reversed(resolved_mask)) if bit == "1"
            ]
            for qubit in wrapped_qubits:
                oracle_qc.x(qubit)
            for qubit in range(validated_n):
                oracle_qc.cx(qubit, ancilla_idx)
            for qubit in wrapped_qubits:
                oracle_qc.x(qubit)
        else:
            for qubit in range(validated_n):
                oracle_qc.cx(qubit, ancilla_idx)

        gate_label = "U_f (Balanced)"

    oracle_gate = oracle_qc.to_gate(label=gate_label)
    op_counts = {str(k): int(v) for k, v in oracle_qc.count_ops().items()}

    return DJOracleSpec(
        oracle_type=validated_case,
        n_qubits=validated_n,
        total_qubits=validated_n + 1,
        circuit=oracle_qc,
        gate=oracle_gate,
        gate_count=sum(op_counts.values()),
        cx_count=op_counts.get("cx", 0),
        x_count=op_counts.get("x", 0),
        depth=oracle_qc.depth(),
        mask=resolved_mask,
        use_x_wrapping=use_x_wrapping if validated_case == "balanced" else False,
        seed=seed if validated_case == "balanced" and use_x_wrapping and mask is None else None,
        gate_counts_by_op=op_counts,
    )
