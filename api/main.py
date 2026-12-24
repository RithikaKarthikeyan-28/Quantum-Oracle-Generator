"""FastAPI application exposing Qiskit v2.x & Aer quantum endpoints for the React UI."""

from __future__ import annotations

import base64
from dataclasses import asdict
import io
from pathlib import Path
import threading

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from matplotlib.figure import Figure
import qiskit
import qiskit_aer
from qiskit import QuantumCircuit

from algorithms.bernstein_vazirani import build_bernstein_vazirani_circuit
from algorithms.deutsch_jozsa import build_deutsch_jozsa_circuit
from api.schemas import (
    BenchmarkRequest,
    BVRunRequest,
    DJRunRequest,
    ExplorerRequest,
    NoiseRunRequest,
    OraclePreviewRequest,
)
from benchmarks.classical_solver import validate_binary_string
from config.settings import (
    BENCHMARK_QUBIT_SIZES,
    MAX_QUBITS,
    MIN_QUBITS,
    NOISE_PRESET_CX_ERROR,
    NOISE_PRESET_QUBITS,
    NOISE_PRESET_SECRET,
    NOISE_PRESET_SHOTS,
    PROJECT_ROOT,
)
from oracles.dj_oracle import create_dj_oracle
from services.circuit_metrics import decompose_oracle_gates, extract_circuit_metrics
from services.state_stepper import trace_circuit_execution
from services.experiment_service import (
    benchmark_dataframe_to_csv_bytes,
    counts_to_csv_bytes,
    generate_bv_secret,
    get_benchmark_table,
    noise_result_to_csv_bytes,
    run_bv_experiment,
    run_dj_experiment,
    run_noise_suite,
    run_oracle_factory_preview,
)
from visualizations.charts import (
    plot_bv_linear_growth,
    plot_classical_vs_quantum_comparison,
    plot_combined_complexity_comparison,
    plot_dj_exponential_growth,
    plot_quantum_query_constancy,
)
from visualizations.circuit_visualizer import circuit_to_text, render_circuit_figure
from visualizations.histogram import (
    plot_hamming_distance_distribution,
    plot_ideal_vs_noisy_comparison,
    plot_measurement_histogram,
)

app = FastAPI(
    title="Quantum Oracle Generator & Query Complexity Solver API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


_MPL_LOCK = threading.RLock()


def _fig_to_base64(fig: Figure) -> str:
    """Render a Matplotlib Figure to a PNG data-URI-ready base64 string."""
    buf = io.BytesIO()
    with _MPL_LOCK:
        fig.savefig(buf, format="png", dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    buf.seek(0)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def _serialize_circuit_ops(circuit: QuantumCircuit) -> list[dict[str, object]]:
    """Serialize QuantumCircuit instructions into JSON for interactive React SVG rendering."""
    ops: list[dict[str, object]] = []
    for instr in circuit.data:
        op_name = str(instr.operation.name)
        label = str(getattr(instr.operation, "label", None) or op_name)
        qubit_indices = [circuit.find_bit(q).index for q in instr.qubits]
        clbit_indices = [circuit.find_bit(c).index for c in instr.clbits]
        ops.append(
            {
                "name": op_name,
                "label": label,
                "qubits": qubit_indices,
                "clbits": clbit_indices,
            }
        )
    return ops


def _handle_validation_error(exc: Exception) -> HTTPException:
    return HTTPException(status_code=400, detail=str(exc))


@app.get("/api/health")
def health() -> dict[str, object]:
    """Return backend engine status and configuration bounds."""
    return {
        "status": "ok",
        "qiskit_version": qiskit.__version__,
        "aer_version": qiskit_aer.__version__,
        "min_qubits": MIN_QUBITS,
        "max_qubits": MAX_QUBITS,
        "benchmark_sizes": list(BENCHMARK_QUBIT_SIZES),
        "noise_preset": {
            "n_qubits": NOISE_PRESET_QUBITS,
            "secret_s": NOISE_PRESET_SECRET,
            "cx_error_rate": NOISE_PRESET_CX_ERROR,
            "shots": NOISE_PRESET_SHOTS,
        },
    }


@app.post("/api/dj/run")
def run_dj(req: DJRunRequest) -> dict[str, object]:
    """Execute Deutsch-Jozsa quantum and classical solvers."""
    try:
        res = run_dj_experiment(
            case=req.case,
            n=req.n,
            shots=req.shots,
            seed=req.seed,
            use_x_wrapping=req.use_x_wrapping,
            mask=req.mask,
        )
    except (ValueError, TypeError) as exc:
        raise _handle_validation_error(exc) from exc

    q_res = res["quantum_result"]
    c_res = res["classical_result"]
    o_spec = res["oracle_spec"]

    with _MPL_LOCK:
        fig_high = render_circuit_figure(q_res.circuit, decomposed=False)
        fig_dec = render_circuit_figure(q_res.circuit, decomposed=True)
        fig_hist = plot_measurement_histogram(
            q_res.counts,
            title=f"Deutsch-Jozsa Distribution (n={q_res.n_qubits}, {o_spec.oracle_type})",
            highlight_bitstring="0" * q_res.n_qubits,
        )
        circuit_png = _fig_to_base64(fig_high)
        decomposed_png = _fig_to_base64(fig_dec)
        histogram_png = _fig_to_base64(fig_hist)

    return {
        "timestamp": res["timestamp"],
        "oracle": {
            "oracle_type": o_spec.oracle_type,
            "n_qubits": o_spec.n_qubits,
            "total_qubits": o_spec.total_qubits,
            "gate_count": o_spec.gate_count,
            "cx_count": o_spec.cx_count,
            "x_count": o_spec.x_count,
            "depth": o_spec.depth,
            "mask": o_spec.mask,
            "use_x_wrapping": o_spec.use_x_wrapping,
            "gate_counts_by_op": o_spec.gate_counts_by_op,
        },
        "quantum": {
            "n_qubits": q_res.n_qubits,
            "shots": q_res.shots,
            "classification": q_res.classification,
            "all_zero_probability": q_res.all_zero_probability,
            "counts": q_res.counts,
            "oracle_queries": q_res.oracle_queries,
            "metrics": asdict(q_res.metrics),
            "circuit_ops_high": _serialize_circuit_ops(q_res.circuit),
            "circuit_ops_decomposed": _serialize_circuit_ops(q_res.decomposed_circuit),
            "ascii_high": circuit_to_text(q_res.circuit, decomposed=False),
            "ascii_decomposed": circuit_to_text(q_res.circuit, decomposed=True),
            "circuit_png_base64": circuit_png,
            "decomposed_circuit_png_base64": decomposed_png,
            "histogram_png_base64": histogram_png,
            "counts_csv": counts_to_csv_bytes(q_res.counts).decode("utf-8"),
        },
        "classical": {
            "classification": c_res.classification,
            "inferred_constant_value": c_res.inferred_constant_value,
            "queries_used": c_res.queries_used,
            "worst_case_queries": c_res.worst_case_queries,
        },
    }


@app.post("/api/bv/run")
def run_bv(req: BVRunRequest) -> dict[str, object]:
    """Execute Bernstein-Vazirani quantum and classical solvers."""
    try:
        res = run_bv_experiment(secret_s=req.secret_s, shots=req.shots, seed=req.seed)
    except (ValueError, TypeError) as exc:
        raise _handle_validation_error(exc) from exc

    q_res = res["quantum_result"]
    c_res = res["classical_result"]
    o_spec = q_res.oracle_spec

    with _MPL_LOCK:
        fig_high = render_circuit_figure(q_res.circuit, decomposed=False)
        fig_dec = render_circuit_figure(q_res.circuit, decomposed=True)
        fig_hist = plot_measurement_histogram(
            q_res.counts,
            title=f"Bernstein-Vazirani Distribution (s={q_res.entered_secret}, shots={q_res.shots})",
            highlight_bitstring=q_res.entered_secret,
        )
        circuit_png = _fig_to_base64(fig_high)
        decomposed_png = _fig_to_base64(fig_dec)
        histogram_png = _fig_to_base64(fig_hist)

    return {
        "timestamp": res["timestamp"],
        "entered_secret": q_res.entered_secret,
        "recovered_secret": q_res.recovered_secret,
        "exact_match": q_res.exact_match,
        "recovery_probability": q_res.recovery_probability,
        "n_qubits": q_res.n_qubits,
        "shots": q_res.shots,
        "counts": q_res.counts,
        "oracle_queries": q_res.oracle_queries,
        "depth": q_res.depth,
        "gate_stats": q_res.gate_stats,
        "oracle": {
            "secret_s": o_spec.secret_s,
            "reversed_secret": o_spec.reversed_secret,
            "n_qubits": o_spec.n_qubits,
            "total_qubits": o_spec.total_qubits,
            "cx_count": o_spec.cx_count,
            "gate_count": o_spec.gate_count,
            "depth": o_spec.depth,
        },
        "metrics": asdict(q_res.metrics),
        "circuit_ops_high": _serialize_circuit_ops(q_res.circuit),
        "circuit_ops_decomposed": _serialize_circuit_ops(q_res.decomposed_circuit),
        "ascii_high": circuit_to_text(q_res.circuit, decomposed=False),
        "ascii_decomposed": circuit_to_text(q_res.circuit, decomposed=True),
        "circuit_png_base64": circuit_png,
        "decomposed_circuit_png_base64": decomposed_png,
        "histogram_png_base64": histogram_png,
        "counts_csv": counts_to_csv_bytes(q_res.counts).decode("utf-8"),
        "classical": {
            "recovered_secret": c_res.recovered_secret,
            "queries_used": c_res.queries_used,
            "theoretical_queries": c_res.theoretical_queries,
        },
    }


@app.get("/api/bv/random-secret")
def random_bv_secret(n: int = Query(default=6, ge=MIN_QUBITS, le=MAX_QUBITS)) -> dict[str, str]:
    """Generate a random n-bit secret string."""
    try:
        return {"secret_s": generate_bv_secret(n)}
    except (ValueError, TypeError) as exc:
        raise _handle_validation_error(exc) from exc


@app.post("/api/oracle/preview")
def preview_oracle(req: OraclePreviewRequest) -> dict[str, object]:
    """Generate an oracle subcircuit preview, metrics, and optional truth table."""
    try:
        preview = run_oracle_factory_preview(
            algorithm=req.algorithm,
            n=req.n,
            dj_case=req.dj_case,
            use_x_wrapping=req.use_x_wrapping,
            seed=req.seed,
            secret_s=req.secret_s,
        )
    except (ValueError, TypeError) as exc:
        raise _handle_validation_error(exc) from exc

    spec = preview["spec"]
    truth_df = preview["truth_table"]
    with _MPL_LOCK:
        fig_oracle = render_circuit_figure(spec.circuit, decomposed=False)

    payload: dict[str, object] = {
        "algorithm": preview["algorithm"],
        "n_qubits": spec.n_qubits,
        "total_qubits": spec.total_qubits,
        "gate_count": spec.gate_count,
        "cx_count": spec.cx_count,
        "depth": spec.depth,
        "gate_counts_by_op": spec.gate_counts_by_op,
        "circuit_ops": _serialize_circuit_ops(spec.circuit),
        "ascii_circuit": circuit_to_text(spec.circuit, decomposed=False),
        "oracle_png_base64": _fig_to_base64(fig_oracle),
        "truth_table": truth_df.to_dict(orient="records") if truth_df is not None else None,
    }
    if req.algorithm == "Deutsch-Jozsa":
        payload["oracle_type"] = spec.oracle_type
        payload["x_count"] = spec.x_count
        payload["mask"] = spec.mask
        payload["use_x_wrapping"] = spec.use_x_wrapping
    else:
        payload["secret_s"] = spec.secret_s
        payload["reversed_secret"] = spec.reversed_secret
    return payload


@app.post("/api/benchmark")
def run_benchmark(req: BenchmarkRequest) -> dict[str, object]:
    """Compute classical vs quantum query complexity benchmarks and PNG charts."""
    if not req.qubit_sizes:
        raise HTTPException(status_code=400, detail="qubit_sizes cannot be empty.")
    try:
        sorted_sizes = sorted(set(req.qubit_sizes))
        df = get_benchmark_table(
            qubit_sizes=sorted_sizes,
            include_empirical=req.include_empirical,
            shots=req.shots,
            seed=req.seed,
        )
    except (ValueError, TypeError) as exc:
        raise _handle_validation_error(exc) from exc

    with _MPL_LOCK:
        charts = {
            "dj_exponential_growth.png": _fig_to_base64(plot_dj_exponential_growth(df)),
            "bv_linear_growth.png": _fig_to_base64(plot_bv_linear_growth(df)),
            "classical_vs_quantum_comparison.png": _fig_to_base64(plot_classical_vs_quantum_comparison(df)),
            "quantum_query_constancy.png": _fig_to_base64(plot_quantum_query_constancy(df)),
            "combined_complexity_comparison.png": _fig_to_base64(plot_combined_complexity_comparison(df)),
        }

    return {
        "include_empirical": req.include_empirical,
        "rows": df.to_dict(orient="records"),
        "csv_content": benchmark_dataframe_to_csv_bytes(df).decode("utf-8"),
        "charts_png_base64": charts,
    }


@app.post("/api/noise/run")
def run_noise(req: NoiseRunRequest) -> dict[str, object]:
    """Run ideal vs noisy AerSimulator CX depolarising experiment."""
    try:
        noise_res, batch_res = run_noise_suite(
            secret_s=req.secret_s,
            cx_error_rate=req.cx_error_rate,
            shots=req.shots,
            seed=req.seed,
            run_batch_mv=req.run_batch_mv,
        )
    except (ValueError, TypeError) as exc:
        raise _handle_validation_error(exc) from exc

    with _MPL_LOCK:
        fig_cmp = plot_ideal_vs_noisy_comparison(
            noise_res.ideal_result.counts,
            noise_res.noisy_counts,
            noise_res.secret_s,
        )
        fig_ham = plot_hamming_distance_distribution(
            noise_res.hamming_probabilities,
            noise_res.hamming_distribution,
            noise_res.secret_s,
        )
        comparison_png = _fig_to_base64(fig_cmp)
        hamming_png = _fig_to_base64(fig_ham)

    return {
        "secret_s": noise_res.secret_s,
        "n_qubits": noise_res.n_qubits,
        "cx_error_rate": noise_res.cx_error_rate,
        "shots": noise_res.shots,
        "circuit_depth": noise_res.circuit_depth,
        "cx_gate_count": noise_res.cx_gate_count,
        "ideal_counts": noise_res.ideal_result.counts,
        "noisy_counts": noise_res.noisy_counts,
        "exact_recovery_count": noise_res.exact_recovery_count,
        "exact_recovery_probability": noise_res.exact_recovery_probability,
        "incorrect_measurement_probability": noise_res.incorrect_measurement_probability,
        "most_frequent_noisy_bitstring": noise_res.most_frequent_noisy_bitstring,
        "most_frequent_noisy_count": noise_res.most_frequent_noisy_count,
        "hamming_distribution": {str(k): v for k, v in noise_res.hamming_distribution.items()},
        "hamming_probabilities": {str(k): v for k, v in noise_res.hamming_probabilities.items()},
        "mean_hamming_distance": noise_res.mean_hamming_distance,
        "neighbour_errors": list(noise_res.neighbour_errors),
        "majority_vote": asdict(noise_res.majority_vote),
        "batch_majority_vote": asdict(batch_res) if batch_res is not None else None,
        "comparison_png_base64": comparison_png,
        "hamming_png_base64": hamming_png,
        "csv_content": noise_result_to_csv_bytes(noise_res).decode("utf-8"),
    }


@app.post("/api/explorer")
def explore_circuit(req: ExplorerRequest) -> dict[str, object]:
    """Inspect 5-layer circuit architecture and gate statistics for DJ or BV."""
    try:
        if req.algorithm == "Deutsch-Jozsa":
            oracle_spec = create_dj_oracle(req.dj_case, req.n, seed=42)
            qc, _, _ = build_deutsch_jozsa_circuit(oracle_spec, req.n)
            metrics = extract_circuit_metrics(qc, n_input_qubits=req.n, oracle_queries=1)
        elif req.algorithm == "Bernstein-Vazirani":
            validated = validate_binary_string(req.secret_s, name="secret_s")
            qc, oracle_spec = build_bernstein_vazirani_circuit(validated)
            metrics = extract_circuit_metrics(qc, n_input_qubits=oracle_spec.n_qubits, oracle_queries=1)
        else:
            raise ValueError(f"Unknown algorithm '{req.algorithm}'.")
    except (ValueError, TypeError) as exc:
        raise _handle_validation_error(exc) from exc

    decomposed = decompose_oracle_gates(qc)
    with _MPL_LOCK:
        fig_high = render_circuit_figure(qc, decomposed=False)
        fig_dec = render_circuit_figure(qc, decomposed=True)

    return {
        "algorithm": req.algorithm,
        "oracle_gate_count": oracle_spec.gate_count,
        "metrics": asdict(metrics),
        "circuit_ops_high": _serialize_circuit_ops(qc),
        "circuit_ops_decomposed": _serialize_circuit_ops(decomposed),
        "ascii_high": circuit_to_text(qc, decomposed=False),
        "ascii_decomposed": circuit_to_text(qc, decomposed=True),
        "circuit_png_base64": _fig_to_base64(fig_high),
        "decomposed_circuit_png_base64": _fig_to_base64(fig_dec),
    }


@app.post("/api/explorer/trace")
def trace_explorer_circuit(req: ExplorerRequest) -> dict[str, object]:
    """Return exact step-by-step statevector evolution and reduced Bloch vectors."""
    try:
        if req.algorithm == "Deutsch-Jozsa":
            oracle_spec = create_dj_oracle(req.dj_case, req.n, seed=42)
            qc, _, _ = build_deutsch_jozsa_circuit(oracle_spec, req.n)
            n_input = req.n
        elif req.algorithm == "Bernstein-Vazirani":
            validated = validate_binary_string(req.secret_s, name="secret_s")
            qc, oracle_spec = build_bernstein_vazirani_circuit(validated)
            n_input = oracle_spec.n_qubits
        else:
            raise ValueError(f"Unknown algorithm '{req.algorithm}'.")
    except (ValueError, TypeError) as exc:
        raise _handle_validation_error(exc) from exc

    trace = trace_circuit_execution(qc, n_input_qubits=n_input)
    trace["algorithm"] = req.algorithm
    return trace


# Serve built React production bundle if present
_FRONTEND_DIST: Path = PROJECT_ROOT / "frontend" / "dist"
if _FRONTEND_DIST.is_dir():
    assets_dir = _FRONTEND_DIST / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}")
    def serve_react_spa(full_path: str) -> FileResponse:
        candidate = _FRONTEND_DIST / full_path
        if full_path and candidate.is_file():
            return FileResponse(str(candidate))
        return FileResponse(str(_FRONTEND_DIST / "index.html"))
