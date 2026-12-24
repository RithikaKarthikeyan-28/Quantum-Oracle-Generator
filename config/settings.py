"""Centralised configuration constants for Quantum Oracle Solver."""

from __future__ import annotations

from pathlib import Path

# Project paths
PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent
RESULTS_DIR: Path = PROJECT_ROOT / "results"
FIGURES_DIR: Path = RESULTS_DIR / "figures"
DOCS_DIR: Path = PROJECT_ROOT / "docs"

# Supported input domain
MIN_QUBITS: int = 2
MAX_QUBITS: int = 12

# Ideal simulation defaults
DEFAULT_DJ_SHOTS: int = 1024
DEFAULT_BV_SHOTS: int = 1024

# Benchmarking configuration
BENCHMARK_QUBIT_SIZES: tuple[int, ...] = (2, 4, 6, 8, 10, 12)

# Official AerSimulator noise experiment preset
NOISE_PRESET_QUBITS: int = 8
NOISE_PRESET_SECRET: str = "11111111"
NOISE_PRESET_CX_ERROR: float = 0.02
NOISE_PRESET_SHOTS: int = 2048

# Supported Deutsch-Jozsa oracle cases
VALID_DJ_CASES: tuple[str, ...] = ("constant_0", "constant_1", "balanced")

# UI & Visualisation Theme Palette (Editorial Off-White + Forest Pine + Charcoal Ink + Rust)
THEME: dict[str, str] = {
    "bg_primary": "#F4F4EE",
    "bg_secondary": "#FAFAF7",
    "bg_panel": "#FFFFFF",
    "border": "#C8CCC0",
    "border_strong": "#242A27",
    "accent_indigo": "#2B5B46",
    "accent_violet": "#3D4A42",
    "accent_lavender": "#58615B",
    "accent_cyan": "#2B5B46",
    "text_primary": "#242A27",
    "text_secondary": "#58615B",
    "success": "#2B5B46",
    "warning": "#9E4424",
    "danger": "#8B3A1E",
}
