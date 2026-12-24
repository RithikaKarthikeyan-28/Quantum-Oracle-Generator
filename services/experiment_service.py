"""Backend orchestration and export helpers connecting UI pages to quantum modules."""

from __future__ import annotations

from datetime import datetime
from typing import Any

import pandas as pd

from algorithms.bernstein_vazirani import BVResult, solve_bernstein_vazirani
from algorithms.deutsch_jozsa import DJResult, solve_deutsch_jozsa
from benchmarks.classical_solver import (
    build_classical_bv_oracle,
    build_classical_dj_oracle,
    generate_random_secret,
    solve_bv_classical,
    solve_dj_classical,
    validate_binary_string,
    validate_qubit_count,
)
from benchmarks.noise_tester import (
    BatchMajorityVoteResult,
    NoiseExperimentResult,
    run_batch_majority_vote_experiment,
    run_bv_noise_experiment,
)
from benchmarks.query_benchmark import (
    benchmark_dataframe_to_csv_bytes,
    build_analytical_benchmark_table,
    run_experimental_benchmark,
)
from oracles.bv_oracle import BVOracleSpec, create_bv_oracle
from oracles.dj_oracle import DJOracleSpec, create_dj_oracle


def run_dj_experiment(
    case: str,
    n: int,
    shots: int = 1024,
    seed: int | None = None,
    use_x_wrapping: bool = True,
    mask: str | None = None,
) -> dict[str, Any]:
    """Build a DJ oracle and run both quantum and classical solvers for comparison."""
    oracle_spec: DJOracleSpec = create_dj_oracle(
        case=case,
        n=n,
        mask=mask,
        seed=seed,
        use_x_wrapping=use_x_wrapping,
    )
    quantum_res: DJResult = solve_deutsch_jozsa(oracle_spec, n=n, shots=shots, seed=seed)

    classical_oracle = build_classical_dj_oracle(
        case=case,
        n=n,
        mask=oracle_spec.mask,
        seed=seed,
        use_x_wrapping=oracle_spec.use_x_wrapping,
    )
    classical_res = solve_dj_classical(classical_oracle)

    return {
        "oracle_spec": oracle_spec,
        "quantum_result": quantum_res,
        "classical_result": classical_res,
        "timestamp": datetime.now().strftime("%H:%M:%S"),
    }


def run_bv_experiment(
    secret_s: str,
    shots: int = 1024,
    seed: int | None = None,
) -> dict[str, Any]:
    """Validate secret_s and execute both quantum and classical BV solvers."""
    validated = validate_binary_string(secret_s, name="secret_s")
    quantum_res: BVResult = solve_bernstein_vazirani(validated, shots=shots, seed=seed)
    classical_oracle = build_classical_bv_oracle(validated)
    classical_res = solve_bv_classical(classical_oracle)

    return {
        "quantum_result": quantum_res,
        "classical_result": classical_res,
        "timestamp": datetime.now().strftime("%H:%M:%S"),
    }


def generate_bv_secret(n: int, seed: int | None = None) -> str:
    """Generate a random n-bit secret string within the supported qubit range."""
    validate_qubit_count(n)
    return generate_random_secret(n, seed=seed)


def run_oracle_factory_preview(
    algorithm: str,
    n: int = 4,
    dj_case: str = "balanced",
    use_x_wrapping: bool = True,
    seed: int | None = 42,
    secret_s: str = "1011",
) -> dict[str, Any]:
    """Build an oracle specification and optional small-n truth table preview."""
    if algorithm == "Deutsch-Jozsa":
        spec = create_dj_oracle(
            case=dj_case,
            n=n,
            seed=seed,
            use_x_wrapping=use_x_wrapping,
        )
        truth_df = None
        if n <= 4:
            c_oracle = build_classical_dj_oracle(
                case=dj_case,
                n=n,
                mask=spec.mask,
                use_x_wrapping=spec.use_x_wrapping,
            )
            rows = [
                {
                    "Input x": format(i, f"0{n}b"),
                    "f(x)": c_oracle.evaluate_without_counting(format(i, f"0{n}b")),
                }
                for i in range(1 << n)
            ]
            truth_df = pd.DataFrame(rows)
        return {"algorithm": algorithm, "spec": spec, "truth_table": truth_df}

    spec_bv: BVOracleSpec = create_bv_oracle(secret_s)
    truth_df = None
    if spec_bv.n_qubits <= 4:
        c_oracle = build_classical_bv_oracle(spec_bv.secret_s)
        rows = [
            {
                "Input x": format(i, f"0{spec_bv.n_qubits}b"),
                "s . x mod 2": c_oracle.evaluate_without_counting(
                    format(i, f"0{spec_bv.n_qubits}b")
                ),
            }
            for i in range(1 << spec_bv.n_qubits)
        ]
        truth_df = pd.DataFrame(rows)
    return {"algorithm": algorithm, "spec": spec_bv, "truth_table": truth_df}


def get_benchmark_table(
    qubit_sizes: list[int] | tuple[int, ...],
    include_empirical: bool = False,
    shots: int = 1024,
    seed: int = 42,
) -> pd.DataFrame:
    """Return either analytical or analytical+empirical benchmark DataFrame."""
    if include_empirical:
        return run_experimental_benchmark(qubit_sizes=qubit_sizes, shots=shots, seed=seed)
    return build_analytical_benchmark_table(qubit_sizes=qubit_sizes)


def run_noise_suite(
    secret_s: str,
    cx_error_rate: float,
    shots: int,
    seed: int | None = 42,
    run_batch_mv: bool = True,
) -> tuple[NoiseExperimentResult, BatchMajorityVoteResult | None]:
    """Execute noisy vs ideal BV simulation and optional repeated-run majority voting."""
    noise_res = run_bv_noise_experiment(
        secret_s=secret_s,
        cx_error_rate=cx_error_rate,
        shots=shots,
        seed=seed,
    )
    batch_res = None
    if run_batch_mv:
        batch_res = run_batch_majority_vote_experiment(
            secret_s=secret_s,
            cx_error_rate=cx_error_rate,
            shots_per_run=min(64, shots),
            num_runs=15,
            base_seed=(seed or 42) + 100,
        )
    return noise_res, batch_res


def counts_to_csv_bytes(counts: dict[str, int]) -> bytes:
    """Convert measurement counts dictionary into downloadable UTF-8 CSV bytes."""
    total = max(1, sum(counts.values()))
    rows = [
        {"bitstring": bitstr, "shots": cnt, "probability": round(cnt / total, 6)}
        for bitstr, cnt in counts.items()
    ]
    return pd.DataFrame(rows).to_csv(index=False).encode("utf-8")


def noise_result_to_csv_bytes(result: NoiseExperimentResult) -> bytes:
    """Export noisy measurement outcomes with Hamming distances to CSV bytes."""
    total = max(1, result.shots)
    rows = [
        {
            "bitstring": bitstr,
            "noisy_shots": cnt,
            "noisy_probability": round(cnt / total, 6),
            "ideal_shots": result.ideal_result.counts.get(bitstr, 0),
            "hamming_distance_from_secret": sum(
                a != b for a, b in zip(bitstr, result.secret_s)
            ),
        }
        for bitstr, cnt in result.noisy_counts.items()
    ]
    return pd.DataFrame(rows).to_csv(index=False).encode("utf-8")


__all__ = [
    "run_dj_experiment",
    "run_bv_experiment",
    "generate_bv_secret",
    "run_oracle_factory_preview",
    "get_benchmark_table",
    "run_noise_suite",
    "counts_to_csv_bytes",
    "noise_result_to_csv_bytes",
    "benchmark_dataframe_to_csv_bytes",
]
