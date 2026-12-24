"""Pydantic request schemas for the Quantum Oracle Solver REST API."""

from __future__ import annotations

from pydantic import BaseModel, Field

from config.settings import (
    BENCHMARK_QUBIT_SIZES,
    DEFAULT_BV_SHOTS,
    DEFAULT_DJ_SHOTS,
    MAX_QUBITS,
    MIN_QUBITS,
    NOISE_PRESET_CX_ERROR,
    NOISE_PRESET_SECRET,
    NOISE_PRESET_SHOTS,
)


class DJRunRequest(BaseModel):
    case: str = Field(default="balanced")
    n: int = Field(default=4, ge=MIN_QUBITS, le=MAX_QUBITS)
    shots: int = Field(default=DEFAULT_DJ_SHOTS, ge=1, le=16384)
    seed: int | None = Field(default=42)
    use_x_wrapping: bool = Field(default=True)
    mask: str | None = Field(default=None)


class BVRunRequest(BaseModel):
    secret_s: str = Field(default="101101")
    shots: int = Field(default=DEFAULT_BV_SHOTS, ge=1, le=16384)
    seed: int | None = Field(default=42)


class OraclePreviewRequest(BaseModel):
    algorithm: str = Field(default="Deutsch-Jozsa")
    n: int = Field(default=4, ge=MIN_QUBITS, le=MAX_QUBITS)
    dj_case: str = Field(default="balanced")
    use_x_wrapping: bool = Field(default=True)
    seed: int | None = Field(default=42)
    secret_s: str = Field(default="101101")


class BenchmarkRequest(BaseModel):
    qubit_sizes: list[int] = Field(default_factory=lambda: list(BENCHMARK_QUBIT_SIZES))
    include_empirical: bool = Field(default=False)
    shots: int = Field(default=DEFAULT_DJ_SHOTS, ge=1, le=8192)
    seed: int = Field(default=42)


class NoiseRunRequest(BaseModel):
    secret_s: str = Field(default=NOISE_PRESET_SECRET)
    cx_error_rate: float = Field(default=NOISE_PRESET_CX_ERROR, ge=0.0, le=1.0)
    shots: int = Field(default=NOISE_PRESET_SHOTS, ge=1, le=16384)
    seed: int | None = Field(default=42)
    run_batch_mv: bool = Field(default=True)


class ExplorerRequest(BaseModel):
    algorithm: str = Field(default="Deutsch-Jozsa")
    n: int = Field(default=4, ge=MIN_QUBITS, le=MAX_QUBITS)
    dj_case: str = Field(default="balanced")
    secret_s: str = Field(default="101101")
