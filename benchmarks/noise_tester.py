"""Quantum noise stress testing using Qiskit AerSimulator and depolarising NoiseModel."""

from __future__ import annotations

from dataclasses import dataclass

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error

from algorithms.bernstein_vazirani import (
    BVResult,
    build_bernstein_vazirani_circuit,
    solve_bernstein_vazirani,
)
from benchmarks.classical_solver import validate_binary_string
from config.settings import (
    NOISE_PRESET_CX_ERROR,
    NOISE_PRESET_SECRET,
    NOISE_PRESET_SHOTS,
)
from services.simulator import validate_shots


def validate_error_rate(error_rate: float) -> float:
    """Validate that depolarising error rate lies in [0.0, 1.0]."""
    if isinstance(error_rate, bool) or not isinstance(error_rate, (int, float)):
        raise TypeError(f"Error rate must be a number, got {type(error_rate).__name__}.")
    rate = float(error_rate)
    if rate < 0.0 or rate > 1.0:
        raise ValueError(f"CX error rate must be in [0.0, 1.0], got {rate}.")
    return rate


def hamming_distance(a: str, b: str) -> int:
    """Compute Hamming distance between two equal-length bitstrings."""
    if len(a) != len(b):
        raise ValueError(f"Bitstrings must have equal length, got {len(a)} and {len(b)}.")
    return sum(ch_a != ch_b for ch_a, ch_b in zip(a, b))


def build_cx_depolarizing_noise_model(cx_error_rate: float) -> NoiseModel:
    """Create a Qiskit Aer NoiseModel applying two-qubit depolarising error to CX gates."""
    rate = validate_error_rate(cx_error_rate)
    noise_model = NoiseModel()
    if rate > 0.0:
        cx_error = depolarizing_error(rate, 2)
        noise_model.add_all_qubit_quantum_error(cx_error, ["cx"])
    return noise_model


@dataclass(frozen=True)
class BitwiseMajorityVoteResult:
    """Outcome of bit-wise majority-vote post-processing over shot counts."""

    recovered_secret: str
    matches_secret: bool
    per_bit_correct_fraction: tuple[float, ...]
    per_bit_one_fraction: tuple[float, ...]
    tied_bit_positions: tuple[int, ...]


@dataclass(frozen=True)
class BatchMajorityVoteResult:
    """Outcome of repeated-run majority voting across multiple independent executions."""

    num_runs: int
    shots_per_run: int
    run_modal_secrets: tuple[str, ...]
    run_bitwise_secrets: tuple[str, ...]
    modal_majority_secret: str
    modal_majority_matches: bool
    bitwise_majority_secret: str
    bitwise_majority_matches: bool
    single_run_exact_match_rate: float


@dataclass(frozen=True)
class NoiseExperimentResult:
    """Complete results from an ideal-vs-noisy Bernstein-Vazirani stress test."""

    secret_s: str
    n_qubits: int
    cx_error_rate: float
    shots: int
    ideal_result: BVResult
    noisy_counts: dict[str, int]
    transpiled_circuit: QuantumCircuit
    circuit_depth: int
    cx_gate_count: int
    exact_recovery_count: int
    exact_recovery_probability: float
    incorrect_measurement_probability: float
    most_frequent_noisy_bitstring: str
    most_frequent_noisy_count: int
    hamming_distribution: dict[int, int]
    hamming_probabilities: dict[int, float]
    mean_hamming_distance: float
    neighbour_errors: tuple[dict[str, object], ...]
    majority_vote: BitwiseMajorityVoteResult


def compute_bitwise_majority_vote(
    counts: dict[str, int],
    target_secret: str,
) -> BitwiseMajorityVoteResult:
    """Recover each bit position independently by majority vote across all shots."""
    if not counts:
        raise ValueError("Counts dictionary cannot be empty.")
    total_shots = sum(counts.values())
    n = len(target_secret)

    ones_per_pos = [0] * n
    for bitstring, count in counts.items():
        if len(bitstring) != n:
            raise ValueError(f"Expected {n}-bit outcome, got '{bitstring}'.")
        for idx, ch in enumerate(bitstring):
            if ch == "1":
                ones_per_pos[idx] += count

    recovered_bits: list[str] = []
    per_bit_one_frac: list[float] = []
    per_bit_correct_frac: list[float] = []
    tied_positions: list[int] = []

    for idx in range(n):
        ones = ones_per_pos[idx]
        zeros = total_shots - ones
        one_frac = ones / total_shots
        per_bit_one_frac.append(one_frac)
        if ones == zeros:
            tied_positions.append(idx)
            bit = "0"
        else:
            bit = "1" if ones > zeros else "0"
        recovered_bits.append(bit)
        correct_count = ones if target_secret[idx] == "1" else zeros
        per_bit_correct_frac.append(correct_count / total_shots)

    recovered = "".join(recovered_bits)
    return BitwiseMajorityVoteResult(
        recovered_secret=recovered,
        matches_secret=(recovered == target_secret),
        per_bit_correct_fraction=tuple(per_bit_correct_frac),
        per_bit_one_fraction=tuple(per_bit_one_frac),
        tied_bit_positions=tuple(tied_positions),
    )


def analyze_hamming_distances(
    counts: dict[str, int],
    target_secret: str,
    top_neighbours: int = 10,
) -> tuple[dict[int, int], dict[int, float], float, tuple[dict[str, object], ...]]:
    """Compute Hamming-distance counts, probabilities, mean distance, and top error strings."""
    n = len(target_secret)
    total_shots = sum(counts.values())
    dist_counts: dict[int, int] = {d: 0 for d in range(n + 1)}
    neighbours: list[dict[str, object]] = []
    weighted_sum = 0

    for bitstring, count in counts.items():
        d = hamming_distance(bitstring, target_secret)
        dist_counts[d] += count
        weighted_sum += d * count
        if d > 0:
            neighbours.append(
                {
                    "bitstring": bitstring,
                    "count": count,
                    "probability": count / total_shots,
                    "hamming_distance": d,
                }
            )

    neighbours.sort(key=lambda item: (-int(item["count"]), int(item["hamming_distance"]), str(item["bitstring"])))
    dist_probs = {d: cnt / total_shots for d, cnt in dist_counts.items()}
    mean_dist = weighted_sum / total_shots
    return dist_counts, dist_probs, mean_dist, tuple(neighbours[:top_neighbours])


def run_bv_noise_experiment(
    secret_s: str = NOISE_PRESET_SECRET,
    cx_error_rate: float = NOISE_PRESET_CX_ERROR,
    shots: int = NOISE_PRESET_SHOTS,
    seed: int | None = 42,
) -> NoiseExperimentResult:
    """Run an ideal vs noisy AerSimulator Bernstein-Vazirani experiment.

    Transpiles the circuit onto AerSimulator with ``optimization_level=0`` so that
    custom oracle gates are decomposed to basis gates (including ``cx``) without
    altering the oracle's CX structure, ensuring the CX depolarising NoiseModel
    applies directly to every oracle CX gate.
    """
    validated_secret = validate_binary_string(secret_s, name="secret_s")
    validated_rate = validate_error_rate(cx_error_rate)
    validated_shots = validate_shots(shots)

    ideal_result = solve_bernstein_vazirani(
        validated_secret, shots=validated_shots, seed=seed
    )
    qc, _ = build_bernstein_vazirani_circuit(validated_secret)

    noise_model = build_cx_depolarizing_noise_model(validated_rate)
    simulator = AerSimulator(noise_model=noise_model)
    # Preserve exact oracle CX gates during basis decomposition for faithful noise injection.
    transpiled_qc = transpile(qc, simulator, optimization_level=0)

    run_kwargs: dict[str, object] = {"shots": validated_shots}
    if seed is not None:
        run_kwargs["seed_simulator"] = seed
    raw_noisy = simulator.run(transpiled_qc, **run_kwargs).result().get_counts()
    sorted_noisy = sorted(raw_noisy.items(), key=lambda kv: (-int(kv[1]), kv[0]))
    noisy_counts = {str(bitstr): int(cnt) for bitstr, cnt in sorted_noisy}

    exact_count = noisy_counts.get(validated_secret, 0)
    exact_prob = exact_count / validated_shots
    incorrect_prob = 1.0 - exact_prob

    top_noisy_str, top_noisy_cnt = next(iter(noisy_counts.items()))
    dist_counts, dist_probs, mean_dist, neighbours = analyze_hamming_distances(
        noisy_counts, validated_secret
    )
    majority_vote = compute_bitwise_majority_vote(noisy_counts, validated_secret)

    transpiled_ops = {str(k): int(v) for k, v in transpiled_qc.count_ops().items()}

    return NoiseExperimentResult(
        secret_s=validated_secret,
        n_qubits=len(validated_secret),
        cx_error_rate=validated_rate,
        shots=validated_shots,
        ideal_result=ideal_result,
        noisy_counts=noisy_counts,
        transpiled_circuit=transpiled_qc,
        circuit_depth=transpiled_qc.depth(),
        cx_gate_count=transpiled_ops.get("cx", 0),
        exact_recovery_count=exact_count,
        exact_recovery_probability=exact_prob,
        incorrect_measurement_probability=incorrect_prob,
        most_frequent_noisy_bitstring=top_noisy_str,
        most_frequent_noisy_count=top_noisy_cnt,
        hamming_distribution=dist_counts,
        hamming_probabilities=dist_probs,
        mean_hamming_distance=mean_dist,
        neighbour_errors=neighbours,
        majority_vote=majority_vote,
    )


def run_batch_majority_vote_experiment(
    secret_s: str = NOISE_PRESET_SECRET,
    cx_error_rate: float = NOISE_PRESET_CX_ERROR,
    shots_per_run: int = 64,
    num_runs: int = 15,
    base_seed: int = 100,
) -> BatchMajorityVoteResult:
    """Evaluate majority-vote recovery across ``num_runs`` independent noisy executions."""
    validated_secret = validate_binary_string(secret_s, name="secret_s")
    validated_rate = validate_error_rate(cx_error_rate)
    validated_shots = validate_shots(shots_per_run)
    if num_runs < 1:
        raise ValueError(f"num_runs must be >= 1, got {num_runs}.")

    qc, _ = build_bernstein_vazirani_circuit(validated_secret)
    simulator = AerSimulator(noise_model=build_cx_depolarizing_noise_model(validated_rate))
    transpiled_qc = transpile(qc, simulator, optimization_level=0)

    modal_runs: list[str] = []
    bitwise_runs: list[str] = []
    exact_modal_hits = 0

    for run_idx in range(num_runs):
        raw_counts = (
            simulator.run(
                transpiled_qc,
                shots=validated_shots,
                seed_simulator=base_seed + run_idx,
            )
            .result()
            .get_counts()
        )
        counts = {str(k): int(v) for k, v in raw_counts.items()}
        modal = max(counts.items(), key=lambda kv: (kv[1], kv[0]))[0]
        if modal == validated_secret:
            exact_modal_hits += 1
        modal_runs.append(modal)
        bitwise_runs.append(compute_bitwise_majority_vote(counts, validated_secret).recovered_secret)

    # Majority across the num_runs string predictions
    modal_tally: dict[str, int] = {}
    for s in modal_runs:
        modal_tally[s] = modal_tally.get(s, 0) + 1
    modal_majority = max(modal_tally.items(), key=lambda kv: (kv[1], kv[0]))[0]

    # Bit-wise majority across the num_runs recovered bitstrings
    bitwise_tally = {s: 1 for s in bitwise_runs}
    agg_counts: dict[str, int] = {}
    for s in bitwise_runs:
        agg_counts[s] = agg_counts.get(s, 0) + 1
    _ = bitwise_tally
    bitwise_majority = compute_bitwise_majority_vote(agg_counts, validated_secret).recovered_secret

    return BatchMajorityVoteResult(
        num_runs=num_runs,
        shots_per_run=validated_shots,
        run_modal_secrets=tuple(modal_runs),
        run_bitwise_secrets=tuple(bitwise_runs),
        modal_majority_secret=modal_majority,
        modal_majority_matches=(modal_majority == validated_secret),
        bitwise_majority_secret=bitwise_majority,
        bitwise_majority_matches=(bitwise_majority == validated_secret),
        single_run_exact_match_rate=exact_modal_hits / num_runs,
    )
