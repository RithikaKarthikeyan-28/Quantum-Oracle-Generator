"""Step-by-step exact statevector and reduced-state Bloch vector tracer."""

from __future__ import annotations

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from services.circuit_metrics import decompose_oracle_gates


def _classify_single_qubit_state(
    rx: float,
    ry: float,
    rz: float,
    radius: float,
) -> str:
    """Return a concise readable label for a single-qubit reduced Bloch vector."""
    if radius < 0.05:
        return "Maximally mixed (entangled)"
    if radius < 0.995:
        return "Mixed (entangled)"
    if rz > 0.98:
        return "|0⟩"
    if rz < -0.98:
        return "|1⟩"
    if rx > 0.98:
        return "|+⟩"
    if rx < -0.98:
        return "|−⟩"
    if ry > 0.98:
        return "|+i⟩"
    if ry < -0.98:
        return "|−i⟩"
    return "Superposition"


def _reduced_bloch_vector(
    sv_data: np.ndarray,
    total_qubits: int,
    qubit_index: int,
    n_input_qubits: int,
) -> dict[str, object]:
    """Compute the exact 1-qubit reduced density matrix and Bloch vector.

    Uses direct tensor contraction over Qiskit's little-endian statevector
    (qubit q corresponds to bit q of the basis index, i.e. axis N - 1 - q).
    """
    tensor = sv_data.reshape((2,) * total_qubits)
    axis = total_qubits - 1 - qubit_index
    # Move target qubit axis to front -> shape (2, 2^(N-1))
    mat_psi = np.moveaxis(tensor, axis, 0).reshape(2, -1)
    # Exact reduced density matrix rho_q = Tr_{!= q}(|psi><psi|)
    rho = mat_psi @ mat_psi.conj().T

    rx = float(np.real(2.0 * rho[0, 1]))
    ry = float(np.real(-2.0 * np.imag(rho[0, 1])))
    rz = float(np.real(rho[0, 0] - rho[1, 1]))

    # Clamp tiny floating-point overshoot beyond unit radius
    raw_radius = float(np.sqrt(rx * rx + ry * ry + rz * rz))
    if raw_radius > 1.0:
        rx /= raw_radius
        ry /= raw_radius
        rz /= raw_radius
        radius = 1.0
    else:
        radius = raw_radius

    purity = float(np.clip(np.real(np.trace(rho @ rho)), 0.5, 1.0))
    p0 = float(np.clip(np.real(rho[0, 0]), 0.0, 1.0))
    p1 = float(np.clip(np.real(rho[1, 1]), 0.0, 1.0))

    label = "anc" if qubit_index >= n_input_qubits else f"q{qubit_index}"
    return {
        "qubit": qubit_index,
        "label": label,
        "rx": round(rx, 4),
        "ry": round(ry, 4),
        "rz": round(rz, 4),
        "radius": round(radius, 4),
        "purity": round(purity, 4),
        "p0": round(p0, 4),
        "p1": round(p1, 4),
        "is_mixed": radius < 0.995,
        "state_label": _classify_single_qubit_state(rx, ry, rz, radius),
    }


def _input_probabilities(
    sv_data: np.ndarray,
    total_qubits: int,
    n_input_qubits: int,
    max_entries: int = 16,
) -> list[dict[str, object]]:
    """Compute exact Born-rule probabilities for the input register (ancilla traced out)."""
    probs_full = np.abs(sv_data) ** 2
    n_states = 1 << n_input_qubits
    mask = n_states - 1
    # Sum probabilities over ancilla bits (upper bits above n_input_qubits)
    probs_input = np.zeros(n_states, dtype=np.float64)
    indices = np.arange(len(probs_full))
    np.add.at(probs_input, indices & mask, probs_full)

    nonzero = [
        (int(idx), float(p))
        for idx, p in enumerate(probs_input)
        if p > 1e-9
    ]
    nonzero.sort(key=lambda item: (-item[1], item[0]))
    return [
        {
            "bitstring": format(idx, f"0{n_input_qubits}b"),
            "probability": round(p, 6),
        }
        for idx, p in nonzero[:max_entries]
    ]


def _describe_step(
    gate_name: str,
    qubits: list[int],
    n_input_qubits: int,
    in_final_phase: bool,
) -> str:
    """Produce a short beginner-friendly explanation for a single executed gate."""
    def qname(idx: int) -> str:
        return "anc" if idx >= n_input_qubits else f"q{idx}"

    if gate_name == "x" and len(qubits) == 1:
        q = qubits[0]
        if q >= n_input_qubits:
            return f"Pauli-X flips the ancilla qubit ({qname(q)}) from |0⟩ to |1⟩ so Hadamard can prepare |−⟩."
        return f"Pauli-X flips {qname(q)} around the X axis (|0⟩ ↔ |1⟩), adjusting the oracle phase pattern."
    if gate_name == "h" and len(qubits) == 1:
        q = qubits[0]
        if q >= n_input_qubits:
            return f"Hadamard puts {qname(q)} into the |−⟩ state so oracle bit-flips act as phase kickback."
        if in_final_phase:
            return f"Final Hadamard on {qname(q)} interferes the oracle phases to decode the answer into |0⟩ or |1⟩."
        return f"Hadamard puts {qname(q)} into equal superposition |+⟩ = (|0⟩ + |1⟩)/√2."
    if gate_name == "cx" and len(qubits) == 2:
        ctrl, tgt = qubits[0], qubits[1]
        return (
            f"CNOT entangles/couples control {qname(ctrl)} with target {qname(tgt)}. "
            "When the ancilla is in |−⟩, this kicks back a −1 phase onto |1⟩."
        )
    if gate_name == "measure":
        q = qubits[0]
        return (
            f"Measures {qname(q)} in the computational basis (0 or 1). "
            "The chart shows the exact Born-rule outcome probabilities before collapse."
        )
    return f"Applies {gate_name.upper()} gate to {', '.join(qname(q) for q in qubits)}."


def trace_circuit_execution(
    circuit: QuantumCircuit,
    n_input_qubits: int,
) -> dict[str, object]:
    """Trace exact statevector, Bloch vectors, and probabilities step-by-step.

    Uses the decomposed circuit (so custom oracle gates expand into H, X, CX).
    """
    decomposed = decompose_oracle_gates(circuit)
    total_qubits = decomposed.num_qubits

    # Track barriers to label phase accurately (prep | oracle | final), while
    # excluding barriers from serialized circuit_ops and execution steps.
    circuit_ops: list[dict[str, object]] = []
    executable_instrs = []
    barrier_count = 0
    for instr in decomposed.data:
        op_name = str(instr.operation.name)
        if op_name == "barrier":
            barrier_count += 1
            continue
        q_idx = [decomposed.find_bit(q).index for q in instr.qubits]
        c_idx = [decomposed.find_bit(c).index for c in instr.clbits]
        label = str(getattr(instr.operation, "label", None) or op_name)
        circuit_ops.append(
            {
                "name": op_name,
                "label": label,
                "qubits": q_idx,
                "clbits": c_idx,
            }
        )
        executable_instrs.append((op_name, label, q_idx, c_idx, instr.operation, barrier_count >= 2))

    state = Statevector.from_int(0, 1 << total_qubits)
    sv_data = np.asarray(state.data, dtype=np.complex128)

    steps: list[dict[str, object]] = [
        {
            "step_index": 0,
            "op_index": None,
            "gate_name": "init",
            "gate_label": "Initial state",
            "qubits": [],
            "clbits": [],
            "is_measurement": False,
            "description": (
                f"Initial state: all {n_input_qubits} input qubits and the ancilla start in |0⟩ "
                "(pointing straight up along +Z on every Bloch sphere)."
            ),
            "bloch_vectors": [
                _reduced_bloch_vector(sv_data, total_qubits, q, n_input_qubits)
                for q in range(total_qubits)
            ],
            "input_probabilities": _input_probabilities(sv_data, total_qubits, n_input_qubits),
        }
    ]

    for idx, (op_name, label, q_idx, c_idx, operation, in_final_phase) in enumerate(executable_instrs):
        is_measure = op_name == "measure"
        if not is_measure:
            state = state.evolve(operation, qargs=q_idx)
            sv_data = np.asarray(state.data, dtype=np.complex128)

        steps.append(
            {
                "step_index": idx + 1,
                "op_index": idx,
                "gate_name": op_name,
                "gate_label": label.upper() if len(label) <= 3 else label,
                "qubits": q_idx,
                "clbits": c_idx,
                "is_measurement": is_measure,
                "description": _describe_step(
                    op_name,
                    q_idx,
                    n_input_qubits,
                    in_final_phase=in_final_phase,
                ),
                "bloch_vectors": [
                    _reduced_bloch_vector(sv_data, total_qubits, q, n_input_qubits)
                    for q in range(total_qubits)
                ],
                "input_probabilities": _input_probabilities(sv_data, total_qubits, n_input_qubits),
            }
        )

    return {
        "n_input_qubits": n_input_qubits,
        "total_qubits": total_qubits,
        "classical_bits": decomposed.num_clbits,
        "circuit_ops": circuit_ops,
        "steps": steps,
    }
