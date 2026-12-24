"""Simulation and circuit inspection services."""

from services.circuit_metrics import (
    CircuitMetrics,
    decompose_oracle_gates,
    extract_circuit_metrics,
)
from services.simulator import run_ideal_sampler, validate_shots

__all__ = [
    "CircuitMetrics",
    "decompose_oracle_gates",
    "extract_circuit_metrics",
    "run_ideal_sampler",
    "validate_shots",
]
