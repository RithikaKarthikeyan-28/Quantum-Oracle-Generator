# Quantum Oracle Generator & Query Complexity Solver
### An Interactive Implementation of Deutsch–Jozsa and Bernstein–Vazirani Algorithms

A modular, academically rigorous quantum computing experimentation platform built with **Python 3.12**, **Qiskit v2.6.3** (`StatevectorSampler`), **Qiskit Aer 0.18.4** (`AerSimulator`), **FastAPI**, **React 18**, **TypeScript**, **Matplotlib**, and **Pandas**.

Developed for **Project 15** of the Quantum Computing Virtual Internship, this application dynamically constructs reversible quantum oracles ($U_f |x\rangle|y\rangle = |x\rangle|y \oplus f(x)\rangle$), executes ideal and noisy quantum query algorithms across $n = 2$ to $12$ qubits, benchmarks classical versus quantum query complexity, and analyses depolarising noise resilience.

---

## Key Capabilities

1. **Dynamic Quantum Oracle Factory (`oracles/`)**:
   - **Deutsch–Jozsa Oracles (`create_dj_oracle`)**: Generates `constant_0`, `constant_1`, and mathematically guaranteed `balanced` circuits using `CX` gates and reproducible nonzero-mask `X`-wrapping, encapsulated via `.to_gate()`.
   - **Bernstein–Vazirani Oracles (`create_bv_oracle`)**: Validates 2–12 bit secrets, reverses bit strings for Qiskit's little-endian qubit ordering, applies `CX` gates for `'1'` bits, and converts to reusable gates.
2. **Ideal Quantum Solvers (`algorithms/`)**:
   - **Deutsch–Jozsa (`solve_deutsch_jozsa`)**: Classifies Constant ($P(|0\rangle^{\otimes n}) = 100\%$) vs Balanced ($P(|0\rangle^{\otimes n}) = 0\%$) in **1 oracle query** via `StatevectorSampler`.
   - **Bernstein–Vazirani (`solve_bernstein_vazirani`)**: Recovers hidden $n$-bit strings in **1 oracle query** under both single-shot (`shots=1`) and repeated-shot (`shots=1024`) execution.
3. **Classical Baseline & Query Benchmarking (`benchmarks/`)**:
   - Explicit query-counting classical reference solvers ($2^{n-1}+1$ worst-case DJ, $n$ basis queries BV), scaling tables for $n \in \{2, 4, 6, 8, 10, 12\}$, 5 Matplotlib complexity charts, and downloadable CSV exports.
4. **Quantum Noise Stress Tester (`benchmarks/noise_tester.py`)**:
   - Uses `AerSimulator` with a two-qubit `CX` depolarising `NoiseModel` (official preset: $n=8$, $s=\text{"11111111"}$, $2\%$ CX error, $2048$ shots), Hamming-distance error spectrum analysis, and bit-wise/batch majority-vote post-processing.
5. **Interactive Quantum Laboratory UI (`frontend/`, `api/`)**:
   - Dedicated **React + TypeScript + Vite** SPA powered by a **FastAPI** backend featuring **Overview**, **Deutsch–Jozsa Lab**, **Bernstein–Vazirani Lab**, **Oracle Generator**, **Query Benchmark**, **Noise Laboratory**, **Circuit Explorer**, and **Documentation**.

---

## Project Architecture

```text
Quantum-Oracle-Solver/
├── requirements.txt               # Python backend dependencies
├── .gitignore                     # Git exclusions (incl. node_modules, dist)
├── api/
│   ├── __init__.py
│   ├── schemas.py                 # Pydantic request schemas
│   └── main.py                    # FastAPI REST API + built React SPA host
├── frontend/
│   ├── package.json               # React + TypeScript + Vite + Lucide icons
│   ├── tsconfig.json              # Strict TypeScript config
│   ├── vite.config.ts             # Dev server proxy (/api -> 127.0.0.1:8000)
│   └── src/
│       ├── App.tsx                # 8-page router + live session history
│       ├── index.css              # Midnight/indigo/violet/cyan design system
│       ├── api/client.ts          # Typed REST client & PNG/CSV downloaders
│       ├── types/quantum.ts       # Strict TypeScript response types
│       ├── components/            # Sidebar, KPI cards, interactive SVG circuits & charts
│       └── pages/                 # Overview, DJ Lab, BV Lab, Oracle Generator, Benchmark, Noise, Explorer, Docs
├── config/
│   ├── __init__.py
│   └── settings.py                # Centralised bounds, presets, and UI theme palette
├── oracles/
│   ├── __init__.py
│   ├── dj_oracle.py               # Dynamic Deutsch-Jozsa oracle factory
│   └── bv_oracle.py               # Dynamic Bernstein-Vazirani oracle factory
├── algorithms/
│   ├── __init__.py
│   ├── deutsch_jozsa.py           # Ideal Deutsch-Jozsa solver (StatevectorSampler)
│   └── bernstein_vazirani.py      # Ideal Bernstein-Vazirani solver (StatevectorSampler)
├── services/
│   ├── __init__.py
│   ├── simulator.py               # StatevectorSampler execution wrapper
│   ├── circuit_metrics.py         # Selective oracle decomposition & gate metrics
│   └── experiment_service.py      # Backend orchestration & CSV serialization
├── benchmarks/
│   ├── __init__.py
│   ├── classical_solver.py        # Classical DJ/BV solvers, validation & query counters
│   ├── query_benchmark.py         # Analytical & empirical scaling benchmarks
│   └── noise_tester.py            # AerSimulator CX depolarising stress tester
├── visualizations/
│   ├── __init__.py
│   ├── circuit_visualizer.py      # Headless Matplotlib & ASCII circuit renderers
│   ├── histogram.py               # Measurement & Hamming-distance histograms
│   └── charts.py                  # Five query-complexity Matplotlib charts
├── tests/                         # 206 unit, FastAPI & SPA integration tests
├── results/
│   ├── benchmark_results.csv      # Generated n=2..12 benchmark dataset
│   └── figures/                   # Saved circuit, complexity & noise PNGs
└── docs/
    ├── project_report.md          # Complete technical project report
    ├── quantum_concepts.md        # Mathematical & beginner-friendly concepts guide
    ├── experiment_log.md          # Phased execution & observation log
    ├── test_report.md             # Automated test & verification report
    └── presentation_ppt.md        # 12-section internship presentation content
```

---

## Installation Instructions

1. Navigate to the project folder:
   ```powershell
   cd c:\Users\LEN\Desktop\1M1B-Kiaraa\Quantum-Oracle-Solver
   ```
2. Create and activate a Python 3.12 virtual environment (already configured in `.venv`):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Install Python & frontend dependencies:
   ```powershell
   pip install -r requirements.txt
   cd frontend
   npm install
   npm run build
   cd ..
   ```

---

## Execution Instructions

### Option A: Single-Server Mode (FastAPI serving production React build)
```powershell
.\.venv\Scripts\python.exe -m uvicorn api.main:app --port 8000
# Open http://127.0.0.1:8000
```

### Option B: Development Mode (FastAPI + Vite Hot Reload)
```powershell
# Terminal 1 (Backend API on port 8000)
.\.venv\Scripts\python.exe -m uvicorn api.main:app --reload --port 8000

# Terminal 2 (React + TypeScript dev server on port 5173)
cd frontend
npm run dev
```

### Run Tests & Typechecks
```powershell
.\.venv\Scripts\Activate.ps1
$env:PYTHONPATH = (Get-Location).Path
pytest tests -v
cd frontend; npm run typecheck
```

---

## Verified Experimental Highlights

| Experiment | Configuration | Measured Result |
|---|---|---|
| **Deutsch–Jozsa (Ideal)** | $n=4$, Balanced (`seed=42`), $1024$ shots | Classified `Balanced` ($P(|0000\rangle)=0.00\%$) in **1 oracle query** |
| **Deutsch–Jozsa (Ideal)** | $n=4$, Constant 1, $1024$ shots | Classified `Constant` ($P(|0000\rangle)=100.00\%$) in **1 oracle query** |
| **Bernstein–Vazirani (1-Shot)** | $s=\text{"101101"}$, $1$ shot | Recovered `101101` (`exact_match=True`) in **1 oracle query** |
| **Query Scaling ($n=12$)** | Classical vs Quantum | DJ: **2,049 → 1** queries; BV: **12 → 1** queries |
| **Official Noise Preset** | $n=8$, $s=\text{"11111111"}$, $2\%$ CX error, $2048$ shots | Exact recovery **90.09%** ($1845/2048$), mean Hamming distance **0.2866** |
| **Automated Test Suite** | `pytest tests -v` | **206 passed in 16.69s** (`0` failed, `0` skipped) |

---

## Documentation Index

- [Project Report](docs/project_report.md)
- [Quantum Concepts Guide](docs/quantum_concepts.md)
- [Experiment Log](docs/experiment_log.md)
- [Test Report](docs/test_report.md)
- [Internship PPT Content (12 Sections)](docs/presentation_ppt.md)
