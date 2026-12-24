"""Dynamic quantum oracle generator for the Bernstein-Vazirani algorithm."""

from __future__ import annotations

from dataclasses import dataclass

from qiskit import QuantumCircuit
from qiskit.circuit import Gate

from benchmarks.classical_solver import validate_binary_string


@dataclass(frozen=True)
class BVOracleSpec:
    """Encapsulates a dynamically constructed Bernstein-Vazirani oracle and metrics."""

    secret_s: str
    reversed_secret: str
    n_qubits: int
    total_qubits: int
    circuit: QuantumCircuit
    gate: Gate
    cx_count: int
    gate_count: int
    depth: int
    gate_counts_by_op: dict[str, int]


def create_bv_oracle(secret_s: str) -> BVOracleSpec:
    """Construct a reversible Bernstein-Vazirani oracle U_f|x>|y> = |x>|y XOR (s.x mod 2)>.

    Args:
        secret_s: Binary secret string of length 2 to 12 (MSB on the left).

    Returns:
        BVOracleSpec containing the subcircuit, reusable ``.to_gate()`` Gate, and metrics.
    """
    validated_secret = validate_binary_string(secret_s, name="secret_s")
    n = len(validated_secret)
    reversed_secret = validated_secret[::-1]

    oracle_qc = QuantumCircuit(n + 1, name=f"BV_{validated_secret}")
    ancilla_idx = n

    # Reverse secret_s so bit s[n-1-i] controls qubit q[i] in Qiskit little-endian order.
    for qubit_idx, bit in enumerate(reversed_secret):
        if bit == "1":
            oracle_qc.cx(qubit_idx, ancilla_idx)

    oracle_gate = oracle_qc.to_gate(label=f"U_f (s={validated_secret})")
    op_counts = {str(k): int(v) for k, v in oracle_qc.count_ops().items()}

    return BVOracleSpec(
        secret_s=validated_secret,
        reversed_secret=reversed_secret,
        n_qubits=n,
        total_qubits=n + 1,
        circuit=oracle_qc,
        gate=oracle_gate,
        cx_count=op_counts.get("cx", 0),
        gate_count=sum(op_counts.values()),
        depth=oracle_qc.depth(),
        gate_counts_by_op=op_counts,
    )
