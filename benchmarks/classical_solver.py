"""Classical Boolean oracle definitions, query counters, reference solvers, and complexity formulas."""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Callable

from config.settings import (
    BENCHMARK_QUBIT_SIZES,
    MAX_QUBITS,
    MIN_QUBITS,
    VALID_DJ_CASES,
)


def validate_qubit_count(n: int) -> int:
    """Validate that qubit count ``n`` is an integer in [MIN_QUBITS, MAX_QUBITS]."""
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError(f"Qubit count must be an integer, got {type(n).__name__}.")
    if n < MIN_QUBITS or n > MAX_QUBITS:
        raise ValueError(
            f"Qubit count n={n} is out of supported range [{MIN_QUBITS}, {MAX_QUBITS}]."
        )
    return n


def validate_dj_case(case: str) -> str:
    """Normalise and validate the Deutsch-Jozsa oracle case identifier."""
    if not isinstance(case, str):
        raise TypeError(f"Oracle case must be a string, got {type(case).__name__}.")
    normalized = case.strip().lower().replace("-", "_").replace(" ", "_")
    if normalized not in VALID_DJ_CASES:
        raise ValueError(
            f"Invalid Deutsch-Jozsa case '{case}'. Expected one of {VALID_DJ_CASES}."
        )
    return normalized


def validate_binary_string(
    bitstring: str,
    min_len: int = MIN_QUBITS,
    max_len: int = MAX_QUBITS,
    name: str = "secret_s",
) -> str:
    """Validate that ``bitstring`` contains only '0'/'1' and has length in [min_len, max_len]."""
    if not isinstance(bitstring, str):
        raise TypeError(f"{name} must be a string, got {type(bitstring).__name__}.")
    cleaned = bitstring.strip()
    if not cleaned:
        raise ValueError(f"{name} cannot be empty.")
    if any(ch not in ("0", "1") for ch in cleaned):
        raise ValueError(
            f"{name}='{cleaned}' contains invalid characters; only '0' and '1' are allowed."
        )
    if len(cleaned) < min_len or len(cleaned) > max_len:
        raise ValueError(
            f"{name} length {len(cleaned)} is out of supported range [{min_len}, {max_len}]."
        )
    return cleaned


def validate_nonzero_mask(mask: str, n: int) -> str:
    """Validate an n-bit binary mask and ensure it contains at least one '1'."""
    validate_qubit_count(n)
    cleaned = validate_binary_string(mask, min_len=n, max_len=n, name="mask")
    if "1" not in cleaned:
        raise ValueError("Balanced oracle mask must be nonzero (contain at least one '1').")
    return cleaned


def validate_bitstring_input(x: str, n: int) -> str:
    """Validate an n-bit query input string ``x``."""
    return validate_binary_string(x, min_len=n, max_len=n, name="input_x")


def generate_nonzero_mask(n: int, seed: int | None = None) -> str:
    """Generate a reproducible random nonzero n-bit binary mask."""
    validate_qubit_count(n)
    rng = random.Random(seed)
    value = rng.randint(1, (1 << n) - 1)
    return format(value, f"0{n}b")


def generate_random_secret(n: int, seed: int | None = None) -> str:
    """Generate a reproducible random n-bit binary secret string."""
    validate_qubit_count(n)
    rng = random.Random(seed)
    value = rng.randint(0, (1 << n) - 1)
    return format(value, f"0{n}b")


@dataclass
class CountingBooleanOracle:
    """Black-box Boolean function f: {0,1}^n -> {0,1} with an explicit query counter."""

    n_qubits: int
    oracle_type: str
    _fn: Callable[[str], int]
    metadata: dict[str, object] = field(default_factory=dict)
    query_count: int = 0
    query_history: list[tuple[str, int]] = field(default_factory=list)

    def __post_init__(self) -> None:
        validate_qubit_count(self.n_qubits)

    def __call__(self, x: str) -> int:
        """Query the black-box oracle on input bitstring ``x`` and increment the query counter."""
        validated_x = validate_bitstring_input(x, self.n_qubits)
        result = int(self._fn(validated_x)) & 1
        self.query_count += 1
        self.query_history.append((validated_x, result))
        return result

    def reset_counter(self) -> None:
        """Reset recorded queries and query counter without altering the oracle function."""
        self.query_count = 0
        self.query_history.clear()

    def evaluate_without_counting(self, x: str) -> int:
        """Evaluate f(x) for verification without modifying solver query statistics."""
        validated_x = validate_bitstring_input(x, self.n_qubits)
        return int(self._fn(validated_x)) & 1


def build_classical_dj_oracle(
    case: str,
    n: int,
    mask: str | None = None,
    seed: int | None = None,
    use_x_wrapping: bool = True,
) -> CountingBooleanOracle:
    """Create a classical Boolean oracle matching the Deutsch-Jozsa specification.

    For ``balanced``:
    - Without X-wrapping: ``f(x) = popcount(x) mod 2``.
    - With X-wrapping and nonzero mask ``m``: ``f(x) = popcount(x XOR m) mod 2``.
    Both forms flip output whenever any single input bit flips, guaranteeing an exact
    50/50 split of 0s and 1s across all 2^n inputs.
    """
    validated_n = validate_qubit_count(n)
    validated_case = validate_dj_case(case)

    if validated_case == "constant_0":
        return CountingBooleanOracle(
            n_qubits=validated_n,
            oracle_type="constant_0",
            _fn=lambda _x: 0,
            metadata={"case": "constant_0", "mask": None, "use_x_wrapping": False},
        )

    if validated_case == "constant_1":
        return CountingBooleanOracle(
            n_qubits=validated_n,
            oracle_type="constant_1",
            _fn=lambda _x: 1,
            metadata={"case": "constant_1", "mask": None, "use_x_wrapping": False},
        )

    resolved_mask: str | None = None
    if use_x_wrapping:
        if mask is not None:
            resolved_mask = validate_nonzero_mask(mask, validated_n)
        else:
            resolved_mask = generate_nonzero_mask(validated_n, seed=seed)

        def balanced_fn(x: str) -> int:
            return sum(int(x[i]) ^ int(resolved_mask[i]) for i in range(validated_n)) % 2

    else:
        def balanced_fn(x: str) -> int:
            return sum(int(ch) for ch in x) % 2

    return CountingBooleanOracle(
        n_qubits=validated_n,
        oracle_type="balanced",
        _fn=balanced_fn,
        metadata={
            "case": "balanced",
            "mask": resolved_mask,
            "use_x_wrapping": use_x_wrapping,
            "seed": seed,
        },
    )


def build_classical_bv_oracle(secret_s: str) -> CountingBooleanOracle:
    """Create a classical Bernstein-Vazirani oracle implementing f(x) = (s . x) mod 2."""
    validated_secret = validate_binary_string(secret_s, name="secret_s")
    n = len(validated_secret)

    def bv_fn(x: str) -> int:
        return sum(int(validated_secret[i]) & int(x[i]) for i in range(n)) % 2

    return CountingBooleanOracle(
        n_qubits=n,
        oracle_type="bernstein_vazirani",
        _fn=bv_fn,
        metadata={"secret_s": validated_secret},
    )


@dataclass(frozen=True)
class ClassicalDJResult:
    """Result from the deterministic classical Deutsch-Jozsa solver."""

    n_qubits: int
    classification: str
    inferred_constant_value: int | None
    queries_used: int
    worst_case_queries: int
    first_differing_pair: tuple[tuple[str, int], tuple[str, int]] | None
    queried_samples: tuple[tuple[str, int], ...]


@dataclass(frozen=True)
class ClassicalBVResult:
    """Result from the deterministic classical Bernstein-Vazirani solver."""

    n_qubits: int
    recovered_secret: str
    queries_used: int
    theoretical_queries: int
    basis_queries: tuple[tuple[str, int], ...]


def solve_dj_classical(oracle: CountingBooleanOracle) -> ClassicalDJResult:
    """Deterministically classify an oracle as 'Constant' or 'Balanced'.

    Queries up to 2^(n-1) + 1 distinct bitstrings sequentially. Stops immediately
    if two inputs yield differing outputs (proving Balanced); otherwise proves
    Constant after 2^(n-1) + 1 identical outputs.
    """
    n = oracle.n_qubits
    worst_case = dj_classical_worst_case_queries(n)
    oracle.reset_counter()

    first_input = format(0, f"0{n}b")
    first_output = oracle(first_input)

    for idx in range(1, worst_case):
        candidate = format(idx, f"0{n}b")
        output = oracle(candidate)
        if output != first_output:
            return ClassicalDJResult(
                n_qubits=n,
                classification="Balanced",
                inferred_constant_value=None,
                queries_used=oracle.query_count,
                worst_case_queries=worst_case,
                first_differing_pair=((first_input, first_output), (candidate, output)),
                queried_samples=tuple(oracle.query_history),
            )

    return ClassicalDJResult(
        n_qubits=n,
        classification="Constant",
        inferred_constant_value=first_output,
        queries_used=oracle.query_count,
        worst_case_queries=worst_case,
        first_differing_pair=None,
        queried_samples=tuple(oracle.query_history),
    )


def solve_bv_classical(oracle: CountingBooleanOracle) -> ClassicalBVResult:
    """Recover the hidden bitstring ``s`` using exactly n standard-basis queries."""
    n = oracle.n_qubits
    oracle.reset_counter()

    recovered_bits: list[str] = []
    for pos in range(n):
        basis_vector = ["0"] * n
        basis_vector[pos] = "1"
        query_str = "".join(basis_vector)
        bit_val = oracle(query_str)
        recovered_bits.append(str(bit_val))

    return ClassicalBVResult(
        n_qubits=n,
        recovered_secret="".join(recovered_bits),
        queries_used=oracle.query_count,
        theoretical_queries=bv_classical_queries(n),
        basis_queries=tuple(oracle.query_history),
    )


def dj_classical_worst_case_queries(n: int) -> int:
    """Return deterministic classical worst-case queries for Deutsch-Jozsa: 2^(n-1) + 1."""
    validate_qubit_count(n)
    return (1 << (n - 1)) + 1


def dj_quantum_queries() -> int:
    """Return quantum oracle query complexity for Deutsch-Jozsa: 1."""
    return 1


def bv_classical_queries(n: int) -> int:
    """Return classical oracle query complexity for Bernstein-Vazirani: n."""
    validate_qubit_count(n)
    return n


def bv_quantum_queries() -> int:
    """Return quantum oracle query complexity for Bernstein-Vazirani: 1."""
    return 1


def compute_query_comparison_row(n: int) -> dict[str, object]:
    """Compute classical vs quantum query complexity metrics for ``n`` input qubits."""
    validate_qubit_count(n)
    dj_c = dj_classical_worst_case_queries(n)
    dj_q = dj_quantum_queries()
    bv_c = bv_classical_queries(n)
    bv_q = bv_quantum_queries()
    return {
        "n_qubits": n,
        "dj_classical_queries": dj_c,
        "dj_quantum_queries": dj_q,
        "dj_query_reduction": dj_c - dj_q,
        "dj_speedup_factor": float(dj_c) / dj_q,
        "bv_classical_queries": bv_c,
        "bv_quantum_queries": bv_q,
        "bv_query_reduction": bv_c - bv_q,
        "bv_speedup_factor": float(bv_c) / bv_q,
        "dj_classical_notation": "O(2^(n-1))",
        "dj_quantum_notation": "O(1)",
        "bv_classical_notation": "O(n)",
        "bv_quantum_notation": "O(1)",
    }


def compute_query_comparison_data(
    qubit_sizes: tuple[int, ...] | list[int] = BENCHMARK_QUBIT_SIZES,
) -> list[dict[str, object]]:
    """Compute classical vs quantum query comparison rows across multiple qubit counts."""
    return [compute_query_comparison_row(n) for n in qubit_sizes]
