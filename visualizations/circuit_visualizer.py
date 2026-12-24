"""Quantum circuit diagram rendering utilities."""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from matplotlib.figure import Figure
from qiskit import QuantumCircuit

from config.settings import THEME
from services.circuit_metrics import decompose_oracle_gates

_QUANTUM_CIRCUIT_STYLE: dict[str, object] = {
    "backgroundcolor": THEME["bg_primary"],
    "textcolor": THEME["text_primary"],
    "subtextcolor": THEME["text_secondary"],
    "linecolor": THEME["border_strong"],
    "creglinecolor": THEME["text_secondary"],
    "gatetextcolor": THEME["text_primary"],
    "gatefacecolor": THEME["bg_panel"],
    "barrierfacecolor": THEME["border"],
    "displaycolor": {
        "h": (THEME["bg_panel"], THEME["text_primary"]),
        "x": (THEME["bg_panel"], THEME["text_primary"]),
        "cx": (THEME["accent_indigo"], "#FFFFFF"),
        "measure": (THEME["bg_panel"], THEME["text_primary"]),
    },
}


def render_circuit_figure(
    circuit: QuantumCircuit,
    decomposed: bool = False,
    fold: int = 24,
) -> Figure:
    """Render a Qiskit QuantumCircuit as a styled Matplotlib Figure."""
    target_circuit = decompose_oracle_gates(circuit) if decomposed else circuit
    depth_cols = max(4, target_circuit.depth())
    folded_rows = max(1, (depth_cols + fold - 1) // fold)
    fig_width = min(14.0, max(7.5, 2.4 + 0.75 * min(fold, depth_cols)))
    fig_height = max(3.0, 0.62 * (target_circuit.num_qubits + 1) * folded_rows)

    fig = Figure(figsize=(fig_width, fig_height), dpi=130, facecolor=THEME["bg_primary"])
    ax = fig.add_subplot(111)
    target_circuit.draw(
        output="mpl",
        ax=ax,
        style=_QUANTUM_CIRCUIT_STYLE,
        fold=fold,
    )
    fig.patch.set_facecolor(THEME["bg_primary"])
    fig.tight_layout()
    return fig


def circuit_to_text(circuit: QuantumCircuit, decomposed: bool = False) -> str:
    """Return a clean ASCII/Unicode text diagram of a QuantumCircuit."""
    target_circuit = decompose_oracle_gates(circuit) if decomposed else circuit
    return str(target_circuit.draw(output="text"))
