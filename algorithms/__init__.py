"""Quantum algorithm solvers for Deutsch-Jozsa and Bernstein-Vazirani."""

from algorithms.bernstein_vazirani import (
    BVResult,
    build_bernstein_vazirani_circuit,
    solve_bernstein_vazirani,
)
from algorithms.deutsch_jozsa import (
    DJResult,
    build_deutsch_jozsa_circuit,
    solve_deutsch_jozsa,
)

__all__ = [
    "DJResult",
    "BVResult",
    "build_deutsch_jozsa_circuit",
    "solve_deutsch_jozsa",
    "build_bernstein_vazirani_circuit",
    "solve_bernstein_vazirani",
]
