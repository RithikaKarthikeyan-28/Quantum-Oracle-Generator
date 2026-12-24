"""Deutsch-Jozsa quantum algorithm circuit builder and ideal solver."""

from __future__ import annotations

from dataclasses import dataclass

from qiskit import QuantumCircuit
from qiskit.circuit import Gate, Instruction

from benchmarks.classical_solver import validate_qubit_count
from config.settings import DEFAULT_DJ_SHOTS
from oracles.dj_oracle import DJOracleSpec
from services.circuit_metrics import (
    CircuitMetrics,
    decompose_oracle_gates,
    extract_circuit_metrics,
)
from services.simulator import run_ideal_sampler, validate_shots


@dataclass(frozen=True)
class DJResult:
    """Complete result from executing the Deutsch-Jozsa quantum algorithm."""

    n_qubits: int
    shots: int
    oracle_spec: DJOracleSpec | None
    oracle_label: str
    circuit: QuantumCircuit
    decomposed_circuit: QuantumCircuit
    counts: dict[str, int]
    all_zero_probability: float
    classification: str
    oracle_queries: int
    metrics: CircuitMetrics


def _resolve_oracle_gate(
    oracle: DJOracleSpec | Gate | Instruction | QuantumCircuit,
    n: int,
) -> tuple[Gate | Instruction, DJOracleSpec | None, str]:
    """Normalize an oracle specification, Gate, or subcircuit into a Gate."""
    expected_qubits = n + 1

    if isinstance(oracle, DJOracleSpec):
        if oracle.n_qubits != n:
            raise ValueError(
                f"Oracle expects n={oracle.n_qubits} input qubits, got n={n}."
            )
        return oracle.gate, oracle, oracle.oracle_type

    if isinstance(oracle, QuantumCircuit):
        if oracle.num_qubits != expected_qubits:
            raise ValueError(
                f"Oracle circuit must have {expected_qubits} qubits, got {oracle.num_qubits}."
            )
        gate = oracle.to_gate(label=oracle.name or "U_f")
        return gate, None, gate.name

    if isinstance(oracle, (Gate, Instruction)):
        if oracle.num_qubits != expected_qubits:
            raise ValueError(
                f"Oracle gate must have {expected_qubits} qubits, got {oracle.num_qubits}."
            )
        return oracle, None, getattr(oracle, "label", None) or oracle.name

    raise TypeError(
        "oracle must be a DJOracleSpec, Qiskit Gate/Instruction, or QuantumCircuit."
    )


def build_deutsch_jozsa_circuit(
    oracle: DJOracleSpec | Gate | Instruction | QuantumCircuit,
    n: int,
) -> tuple[QuantumCircuit, DJOracleSpec | None, str]:
    """Construct the full n-input + 1-ancilla Deutsch-Jozsa quantum circuit."""
    validated_n = validate_qubit_count(n)
    oracle_gate, oracle_spec, oracle_label = _resolve_oracle_gate(oracle, validated_n)

    qc = QuantumCircuit(validated_n + 1, validated_n, name="Deutsch_Jozsa")
    ancilla = validated_n

    # Layer 1: Prepare ancilla in |1> and all qubits in superposition |+>^n |->.
    qc.x(ancilla)
    qc.h(range(validated_n + 1))
    qc.barrier()

    # Layer 2: Single black-box oracle query U_f (triggers phase kickback).
    qc.append(oracle_gate, range(validated_n + 1))
    qc.barrier()

    # Layer 3: Final Hadamard interference on input register and measurement.
    qc.h(range(validated_n))
    qc.measure(range(validated_n), range(validated_n))

    return qc, oracle_spec, oracle_label


def solve_deutsch_jozsa(
    oracle: DJOracleSpec | Gate | Instruction | QuantumCircuit,
    n: int,
    shots: int = DEFAULT_DJ_SHOTS,
    seed: int | None = None,
) -> DJResult:
    """Execute the Deutsch-Jozsa algorithm via StatevectorSampler and classify the oracle.

    Classification rule:
    - Strictly all-zero measurement outcomes ("0"*n) -> "Constant"
    - Any nonzero measurement outcome -> "Balanced"
    """
    validated_shots = validate_shots(shots)
    qc, oracle_spec, oracle_label = build_deutsch_jozsa_circuit(oracle, n)
    counts = run_ideal_sampler(qc, shots=validated_shots, seed=seed)

    all_zero_key = "0" * n
    all_zero_count = counts.get(all_zero_key, 0)
    all_zero_prob = all_zero_count / validated_shots

    has_nonzero = any(bitstr != all_zero_key and cnt > 0 for bitstr, cnt in counts.items())
    classification = "Balanced" if has_nonzero else "Constant"

    decomposed = decompose_oracle_gates(qc)
    metrics = extract_circuit_metrics(qc, n_input_qubits=n, oracle_queries=1)

    return DJResult(
        n_qubits=n,
        shots=validated_shots,
        oracle_spec=oracle_spec,
        oracle_label=oracle_label,
        circuit=qc,
        decomposed_circuit=decomposed,
        counts=counts,
        all_zero_probability=all_zero_prob,
        classification=classification,
        oracle_queries=1,
        metrics=metrics,
    )
