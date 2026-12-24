"""Query complexity benchmarking and empirical classical-vs-quantum comparison."""

from __future__ import annotations

from pathlib import Path
from time import perf_counter

import pandas as pd

from algorithms.bernstein_vazirani import solve_bernstein_vazirani
from algorithms.deutsch_jozsa import solve_deutsch_jozsa
from benchmarks.classical_solver import (
    build_classical_bv_oracle,
    build_classical_dj_oracle,
    compute_query_comparison_data,
    solve_bv_classical,
    solve_dj_classical,
    validate_qubit_count,
)
from config.settings import BENCHMARK_QUBIT_SIZES, DEFAULT_DJ_SHOTS, RESULTS_DIR
from oracles.dj_oracle import create_dj_oracle
from services.simulator import validate_shots


def build_analytical_benchmark_table(
    qubit_sizes: tuple[int, ...] | list[int] = BENCHMARK_QUBIT_SIZES,
) -> pd.DataFrame:
    """Build a DataFrame comparing theoretical classical and quantum query complexity."""
    validated_sizes = [validate_qubit_count(n) for n in qubit_sizes]
    rows = compute_query_comparison_data(validated_sizes)
    return pd.DataFrame(rows)


def run_experimental_benchmark(
    qubit_sizes: tuple[int, ...] | list[int] = BENCHMARK_QUBIT_SIZES,
    shots: int = DEFAULT_DJ_SHOTS,
    seed: int = 42,
) -> pd.DataFrame:
    """Run empirical classical and ideal quantum solvers across qubit sizes.

    Clearly separates oracle query complexity (calls to U_f / f(x)) from
    classical simulator wall-clock runtime and measurement shot count.
    """
    validated_shots = validate_shots(shots)
    records: list[dict[str, object]] = []

    for row in compute_query_comparison_data([validate_qubit_count(n) for n in qubit_sizes]):
        n = int(row["n_qubits"])

        # Empirical Classical DJ (Constant 0 exhibits worst-case 2^(n-1) + 1 queries)
        c_dj_oracle = build_classical_dj_oracle("constant_0", n)
        t0 = perf_counter()
        c_dj_res = solve_dj_classical(c_dj_oracle)
        c_dj_ms = (perf_counter() - t0) * 1000.0

        # Empirical Quantum DJ (Balanced oracle, 1 oracle query per shot evaluation)
        q_dj_oracle = create_dj_oracle("balanced", n, seed=seed)
        t0 = perf_counter()
        q_dj_res = solve_deutsch_jozsa(q_dj_oracle, n, shots=validated_shots, seed=seed)
        q_dj_ms = (perf_counter() - t0) * 1000.0

        # Empirical Classical BV (recover all-ones secret in n basis queries)
        secret = "1" * n
        c_bv_oracle = build_classical_bv_oracle(secret)
        t0 = perf_counter()
        c_bv_res = solve_bv_classical(c_bv_oracle)
        c_bv_ms = (perf_counter() - t0) * 1000.0

        # Empirical Quantum BV (1 oracle query regardless of n)
        t0 = perf_counter()
        q_bv_res = solve_bernstein_vazirani(secret, shots=validated_shots, seed=seed)
        q_bv_ms = (perf_counter() - t0) * 1000.0

        records.append(
            {
                **row,
                "empirical_dj_classical_queries": c_dj_res.queries_used,
                "empirical_dj_quantum_queries": q_dj_res.oracle_queries,
                "dj_quantum_classified": q_dj_res.classification,
                "empirical_bv_classical_queries": c_bv_res.queries_used,
                "empirical_bv_quantum_queries": q_bv_res.oracle_queries,
                "bv_quantum_exact_match": q_bv_res.exact_match,
                "simulation_shots": validated_shots,
                "dj_classical_wall_ms": round(c_dj_ms, 3),
                "dj_quantum_sim_wall_ms": round(q_dj_ms, 3),
                "bv_classical_wall_ms": round(c_bv_ms, 3),
                "bv_quantum_sim_wall_ms": round(q_bv_ms, 3),
            }
        )

    return pd.DataFrame(records)


def export_benchmark_csv(
    df: pd.DataFrame,
    output_path: Path | str = RESULTS_DIR / "benchmark_results.csv",
) -> Path:
    """Save benchmark results DataFrame to CSV, creating parent directories if needed."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return path


def benchmark_dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Serialize a benchmark DataFrame to UTF-8 CSV bytes for UI download."""
    return df.to_csv(index=False).encode("utf-8")
