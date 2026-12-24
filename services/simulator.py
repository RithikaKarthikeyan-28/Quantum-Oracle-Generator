"""Qiskit StatevectorSampler execution wrapper for ideal quantum simulations."""

from __future__ import annotations

from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler


def validate_shots(shots: int) -> int:
    """Validate that measurement shots is a positive integer."""
    if isinstance(shots, bool) or not isinstance(shots, int):
        raise TypeError(f"Shots must be an integer, got {type(shots).__name__}.")
    if shots < 1:
        raise ValueError(f"Shots must be >= 1, got {shots}.")
    return shots


def run_ideal_sampler(
    circuit: QuantumCircuit,
    shots: int = 1024,
    seed: int | None = None,
) -> dict[str, int]:
    """Execute a measured circuit using Qiskit v2 StatevectorSampler.

    Args:
        circuit: Measured QuantumCircuit to sample.
        shots: Number of measurement shots.
        seed: Optional PRNG seed for deterministic sampling statistics.

    Returns:
        Dictionary mapping measured bitstrings to shot counts, sorted descending by count.
    """
    validated_shots = validate_shots(shots)
    sampler = StatevectorSampler(default_shots=validated_shots, seed=seed)
    job = sampler.run([circuit], shots=validated_shots)
    pub_result = job.result()[0]
    raw_counts = pub_result.join_data().get_counts()

    sorted_items = sorted(raw_counts.items(), key=lambda kv: (-int(kv[1]), kv[0]))
    return {str(bitstr): int(count) for bitstr, count in sorted_items}
