# Experiment & Implementation Log
### Quantum Oracle Generator & Query Complexity Solver

---

## Phase 0 — Environment Verification (2026-12-23)
- **Python**: `3.12.10` isolated inside `.venv` (chosen over system Python `3.14` for full binary wheel support).
- **Verified Packages**: `qiskit==2.6.3`, `qiskit-aer==0.18.4`, `numpy==2.5.5`, `pandas==3.1.2`, `matplotlib==3.11.2`, `pylatexenc==2.11`, `streamlit==1.69.0`, `pytest==9.2.0`.
- **API Checks**:
  - `StatevectorSampler().run([qc], shots=16)` returned `{'0': 7, '1': 9}`.
  - `AerSimulator(noise_model=nm)` after `transpile(qc, sim)` decomposed custom `.to_gate()` oracles to `cx` basis gates and injected 2% depolarising noise (`{'11': 253, '01': 1, '10': 2}` over 256 shots).

---

## Phase 1 — Classical Baseline & Query Complexity
- Implemented `CountingBooleanOracle`, `solve_dj_classical`, and `solve_bv_classical` in `benchmarks/classical_solver.py`.
- Verified exhaustive 50/50 balanced distributions for `n = 2..6` and exact deterministic query counts:
  - DJ Classical worst-case: `3` (`n=2`), `9` (`n=4`), `33` (`n=6`), `129` (`n=8`), `513` (`n=10`), `2049` (`n=12`).
  - BV Classical basis queries: `2, 4, 6, 8, 10, 12`.
- Pytest: **68 passed in 0.29s**.

---

## Phase 2 — Dynamic Quantum Oracle Factory
- Implemented `create_dj_oracle` (`oracles/dj_oracle.py`) and `create_bv_oracle` (`oracles/bv_oracle.py`) with `.to_gate()` encapsulation.
- Exhaustive `Statevector` checks confirmed $U_f |x\rangle|y\rangle = |x\rangle|y \oplus f(x)\rangle$ across all $2^{n+1}$ computational basis states for $n = 2, 3, 4$.
- Sample DJ Balanced (`n=4, seed=42`): `mask=1011`, `gate_count=10`, `depth=6`.
- Sample BV (`secret_s="101101"`): `cx_count=4`, `depth=4`.
- Pytest: **125 passed in 6.34s**.

---

## Phase 3 — Quantum Algorithm Solvers
- Implemented `solve_deutsch_jozsa` and `solve_bernstein_vazirani` using `StatevectorSampler`.
- Observed Results:
  - DJ Constant 1 (`n=4, shots=1024`): `classification='Constant'`, `P(0000)=1.0`, `counts={'0000': 1024}`, `oracle_queries=1`.
  - DJ Balanced (`n=4, seed=42, shots=1024`): `classification='Balanced'`, `P(0000)=0.0`, `counts={'1111': 1024}`, `oracle_queries=1`.
  - BV (`secret_s="101101"`):
    - `shots=1`: recovered `'101101'`, `exact_match=True`, `oracle_queries=1`.
    - `shots=1024`: `counts={'101101': 1024}`, `decomposed_depth=8`, `gate_stats={'h': 13, 'measure': 6, 'cx': 4, 'x': 1}`.
- Resolved Windows Tcl/Tk headless `draw(output="mpl")` error by enforcing `Agg` backend and explicit `Figure` + `ax` rendering, and added selective oracle decomposition (`decompose_oracle_gates`) to preserve readable `H`/`X`/`CX` gate counts.
- Pytest: **161 passed in 4.45s**.

---

## Phase 4 — Query Complexity Benchmarking
- Executed `run_experimental_benchmark` (`shots=1024, seed=42`) for `n = 2, 4, 6, 8, 10, 12`, exported `results/benchmark_results.csv`, and generated 5 Matplotlib charts in `results/figures/`.
- Empirical classical vs quantum queries matched analytical formulas (`DJ: 2^(n-1)+1 vs 1`, `BV: n vs 1`), while simulator wall-clock time increased with `n` (`4.314 ms` at `n=4` to `21.253 ms` at `n=12`) due to classical $2^{n+1}$ statevector simulation.
- Pytest: **166 passed in 7.69s**.

---

## Phase 5 — Quantum Noise Experiments
- Executed official `AerSimulator` noise preset: `n=8`, `secret_s="11111111"`, `2%` two-qubit `CX` depolarising error, `2048` shots (`seed=42`).
- Measured Observations:
  - Transpiled `cx` count: `8`, transpiled circuit depth: `20`.
  - Ideal recovery: `100.00%` (`2048/2048`).
  - Noisy exact recovery: **`90.0879%`** (`1845/2048`), incorrect outcomes: **`9.9121%`**.
  - Mean Hamming distance: **`0.2866`**; Hamming counts `{0: 1845, 1: 85, 2: 27, 3: 27, 4: 13, 5: 18, 6: 15, 7: 9, 8: 9}`.
  - Shared-ancilla error propagation caused contiguous prefix flips (e.g. `'00011111'` distance `3` with `27` shots).
  - Bit-wise majority vote recovered `'11111111'` (minimum per-bit accuracy `93.31%`); 15-batch majority vote (`64` shots/run) also recovered `'11111111'`.
- Pytest: **176 passed in 4.90s**.

---

## Phases 6 & 7 — React + TypeScript UI, FastAPI Backend & Verification
- Replaced initial prototype with a dedicated **React 18 + TypeScript + Vite** SPA (`frontend/`) backed by a **FastAPI + Uvicorn** REST API (`api/`), featuring interactive SVG circuit diagrams, interactive probability & complexity charts, PNG/CSV exports, and 8 full pages.
- Verified TypeScript strict compilation and production bundling (`tsc --noEmit && vite build`, 0 errors, built `dist/` in 3.30s).
- Verified all 27 Python modules and all FastAPI REST + SPA endpoints via `TestClient(app)`.
- Pytest: **206 passed in 16.69s**.
