"""Bernstein-Vazirani quantum algorithm circuit builder and ideal solver."""

from __future__ import annotations

from dataclasses import dataclass

from qiskit import QuantumCircuit

from benchmarks.classical_solver import validate_binary_string
from config.settings import DEFAULT_BV_SHOTS
from oracles.bv_oracle import BVOracleSpec, create_bv_oracle
from services.circuit_metrics import (
    CircuitMetrics,
    decompose_oracle_gates,
    extract_circuit_metrics,
)
from services.simulator import run_ideal_sampler, validate_shots


@dataclass(frozen=True)
class BVResult:
    """Complete result from executing the Bernstein-Vazirani quantum algorithm."""

    entered_secret: str
    recovered_secret: str
    exact_match: bool
    recovery_probability: float
    n_qubits: int
    shots: int
    counts: dict[str, int]
    oracle_spec: BVOracleSpec
    circuit: QuantumCircuit
    decomposed_circuit: QuantumCircuit
    oracle_queries: int
    depth: int
    gate_stats: dict[str, int]
    metrics: CircuitMetrics


def build_bernstein_vazirani_circuit(
    secret_s: str,
) -> tuple[QuantumCircuit, BVOracleSpec]:
    """Construct the complete Bernstein-Vazirani quantum circuit for ``secret_s``."""
    validated_secret = validate_binary_string(secret_s, name="secret_s")
    oracle_spec = create_bv_oracle(validated_secret)
    n = oracle_spec.n_qubits

    qc = QuantumCircuit(n + 1, n, name=f"Bernstein_Vazirani_{validated_secret}")
    ancilla = n

    # Layer 1: Initialise ancilla to |1> and apply Hadamards to create |+>^n |->.
    qc.x(ancilla)
    qc.h(range(n + 1))
    qc.barrier()

    # Layer 2: Single oracle query U_f|x>|-> = (-1)^(s.x) |x>|->.
    qc.append(oracle_spec.gate, range(n + 1))
    qc.barrier()

    # Layer 3: Hadamards on input register decode (-1)^(s.x) directly to |s>.
    qc.h(range(n))
    qc.measure(range(n), range(n))

    return qc, oracle_spec


def solve_bernstein_vazirani(
    secret_s: str,
    shots: int = DEFAULT_BV_SHOTS,
    seed: int | None = None,
) -> BVResult:
    """Execute the Bernstein-Vazirani algorithm using StatevectorSampler.

    Under ideal simulation, a single oracle query recovers ``secret_s`` with 100%
    probability, whether executed with ``shots=1`` or repeated shots.
    """
    validated_shots = validate_shots(shots)
    qc, oracle_spec = build_bernstein_vazirani_circuit(secret_s)
    counts = run_ideal_sampler(qc, shots=validated_shots, seed=seed)

    # Counts are sorted descending; most frequent bitstring is the recovered secret.
    recovered_secret = next(iter(counts))
    exact_match = recovered_secret == oracle_spec.secret_s
    recovery_probability = counts.get(oracle_spec.secret_s, 0) / validated_shots

    decomposed = decompose_oracle_gates(qc)
    metrics = extract_circuit_metrics(qc, n_input_qubits=oracle_spec.n_qubits, oracle_queries=1)

    return BVResult(
        entered_secret=oracle_spec.secret_s,
        recovered_secret=recovered_secret,
        exact_match=exact_match,
        recovery_probability=recovery_probability,
        n_qubits=oracle_spec.n_qubits,
        shots=validated_shots,
        counts=counts,
        oracle_spec=oracle_spec,
        circuit=qc,
        decomposed_circuit=decomposed,
        oracle_queries=1,
        depth=metrics.decomposed_depth,
        gate_stats=metrics.gate_counts_by_op,
        metrics=metrics,
    )
