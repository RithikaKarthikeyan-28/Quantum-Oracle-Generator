# Technical Project Report
## Quantum Oracle Generator & Query Complexity Solver
### An Interactive Implementation of Deutsch–Jozsa and Bernstein–Vazirani Algorithms

---

## 1. Executive Summary

This project delivers a complete, modular, and interactive quantum computing platform demonstrating quantum query advantage over classical deterministic algorithms. Built on **Qiskit v2.6.3** (`StatevectorSampler`), **Qiskit Aer 0.18.4** (`AerSimulator`), **FastAPI**, **React 18**, **TypeScript**, **Matplotlib**, and **Pandas**, the platform dynamically constructs reversible quantum oracles for $n = 2$ to $12$ qubits, executes the **Deutsch–Jozsa** and **Bernstein–Vazirani** algorithms, benchmarks classical vs quantum query scaling, and quantifies the impact of two-qubit `CX` depolarising noise.

---

## 2. System Architecture

The application follows strict separation of concerns across 7 layers:

1. **Configuration (`config/settings.py`)**: Centralises supported qubit range (`2–12`), shot defaults (`1024`), benchmark sizes (`2, 4, 6, 8, 10, 12`), the official noise preset (`n=8`, `s="11111111"`, `2%` CX error, `2048` shots), and UI theme palette.
2. **Dynamic Oracle Factory (`oracles/dj_oracle.py`, `oracles/bv_oracle.py`)**: Generates reversible `QuantumCircuit` subcircuits encapsulated via `.to_gate()` with gate/depth metadata.
3. **Quantum Solvers (`algorithms/deutsch_jozsa.py`, `algorithms/bernstein_vazirani.py`)**: Assemble complete 5-layer circuits (`Initialisation → Hadamard → Oracle → Final Hadamard → Measurement`) and execute them via Qiskit v2 `StatevectorSampler`.
4. **Services (`services/simulator.py`, `services/circuit_metrics.py`, `services/experiment_service.py`)**: Provide shot validation, selective oracle gate decomposition (preserving readable `H`/`X`/`CX` gate statistics), and backend-to-UI orchestration.
5. **Benchmarking & Noise (`benchmarks/classical_solver.py`, `benchmarks/query_benchmark.py`, `benchmarks/noise_tester.py`)**: Implement query-counting classical baselines, analytical/empirical scaling tables, CSV export, and `AerSimulator` noise stress testing.
6. **Visualisation (`visualizations/circuit_visualizer.py`, `visualizations/histogram.py`, `visualizations/charts.py`)**: Render headless `Agg` Matplotlib circuits, probability histograms, Hamming spectra, and 5 complexity plots.
7. **Backend API & React Frontend (`api/`, `frontend/`)**: A FastAPI REST server powering a dedicated dark-themed **React + TypeScript + Vite** 8-page quantum laboratory with interactive SVG circuits, probability charts, and PNG/CSV exports.

---

## 3. Experiment Methodology

1. **Oracle Verification**: Every generated DJ (`constant_0`, `constant_1`, `balanced`) and BV unitary was verified exhaustively against classical Boolean functions across all $2^{n+1}$ computational basis states $|x\rangle|y\rangle$ ($n = 2, 3, 4$) using `qiskit.quantum_info.Statevector`.
2. **Ideal Simulation (`StatevectorSampler`)**:
   - **Deutsch–Jozsa**: Executed with `1024` shots across $n \in \{2, 4, 8, 12\}$ for `constant_0`, `constant_1`, and `balanced` (with and without nonzero-mask X-wrapping).
   - **Bernstein–Vazirani**: Executed with both `shots=1` (single-shot recovery) and `shots=1024` across all-zero, all-one, alternating, and asymmetric bitstrings (`2–12` bits).
3. **Query Complexity Benchmarking**: Computed deterministic classical bounds ($2^{n-1}+1$ for DJ, $n$ for BV) and quantum oracle queries ($1$) across $n \in \{2, 4, 6, 8, 10, 12\}$, verified empirically against live classical and `StatevectorSampler` executions, and exported to [benchmark_results.csv](../results/benchmark_results.csv).
4. **Noisy Simulation (`AerSimulator`)**: Executed the official `n=8`, `s="11111111"` BV circuit transpiled with `optimization_level=0` onto `AerSimulator` with a `2%` two-qubit `CX` depolarising `NoiseModel` across `2048` shots (`seed=42`), measuring exact recovery, Hamming-distance distribution, and bit-wise/batch majority voting.

---

## 4. Measured Results & Visual Evidence

### 4.1 Ideal Quantum Solvers
- **Deutsch–Jozsa (`n=4`, `Balanced`, `seed=42`, `1024` shots)**: Classified as **Balanced** with $P(|0000\rangle) = 0.00\%$ in **1 oracle query** (classical worst-case bound: `9` queries).
- **Deutsch–Jozsa (`n=4`, `Constant 1`, `1024` shots)**: Classified as **Constant** with $P(|0000\rangle) = 100.00\%$ in **1 oracle query** (classical solver required `9` queries).
- **Bernstein–Vazirani (`s="101101"`)**:
  - `shots=1`: Recovered `"101101"` (`exact_match=True`) in **1 oracle query**.
  - `shots=1024`: `counts = {'101101': 1024}`, decomposed depth `8`, `4` oracle `CX` gates, `13` `H` gates, `1` `X` gate.

![DJ Balanced Circuit](../results/figures/dj_balanced_circuit.png)
![DJ Balanced Histogram](../results/figures/dj_balanced_histogram.png)
![BV 101101 Circuit](../results/figures/bv_101101_circuit.png)
![BV 101101 Histogram](../results/figures/bv_101101_histogram.png)

### 4.2 Classical vs Quantum Query Scaling (`n = 2..12`)

| Qubits ($n$) | DJ Classical ($2^{n-1}+1$) | DJ Quantum | DJ Reduction | BV Classical ($n$) | BV Quantum | BV Reduction | DJ Classical (ms) | DJ Q-Sim (ms) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 3 | 1 | 2 | 2 | 1 | 1 | 0.023 | 58.159 |
| 4 | 9 | 1 | 8 | 4 | 1 | 3 | 0.022 | 4.314 |
| 6 | 33 | 1 | 32 | 6 | 1 | 5 | 0.047 | 5.317 |
| 8 | 129 | 1 | 128 | 8 | 1 | 7 | 0.149 | 6.541 |
| 10 | 513 | 1 | 512 | 10 | 1 | 9 | 0.707 | 8.958 |
| 12 | 2049 | 1 | 2048 | 12 | 1 | 11 | 3.074 | 21.253 |

![Combined Complexity Comparison](../results/figures/combined_complexity_comparison.png)

### 4.3 Noisy Simulation (`n=8`, `s="11111111"`, `2%` CX Depolarising Error, `2048` Shots)
- **Transpiled Circuit**: `8` oracle `CX` gates, circuit depth `20`.
- **Ideal Exact Recovery**: `100.00%` (`2048 / 2048`).
- **Noisy Exact Recovery**: **`90.0879%`** (`1845 / 2048` shots); incorrect measurements: **`9.9121%`**.
- **Mean Hamming Distance**: `0.2866`.
- **Hamming Distance Breakdown**: `{0: 1845, 1: 85, 2: 27, 3: 27, 4: 13, 5: 18, 6: 15, 7: 9, 8: 9}`.
- **Top Error Neighbours**: `'00011111'` (`27` shots, distance `3`), `'01111111'` (`25` shots, distance `1`), `'00111111'` (`20` shots, distance `2`), `'00000111'` (`18` shots, distance `5`), `'00000011'` (`14` shots, distance `6`).
- **Majority Vote Post-Processing**: Bit-wise majority recovered `"11111111"` (`matches_secret=True`, minimum per-bit accuracy `93.31%`); 15-run batch majority (`64` shots/run) also recovered `"11111111"` with `100%` single-run modal hit rate.

![Ideal vs Noisy Comparison](../results/figures/noise_ideal_vs_noisy.png)
![Hamming Distance Distribution](../results/figures/noise_hamming_distance.png)

---

## 5. Limitations

1. **Classical Simulation Ceiling**: Supporting $n = 2..12$ qubits keeps statevector memory and runtime fast on standard CPUs; simulating $n \gg 25$ qubits classically becomes memory-prohibitive.
2. **Idealised All-to-All Coupling**: The `AerSimulator` noise experiment models two-qubit `CX` depolarising errors without hardware-specific qubit routing (`SWAP` insertion) or readout/thermal relaxation ($T_1/T_2$) noise.
3. **Oracle Assumption**: Both algorithms treat $U_f$ as a black-box unitary; constructing $U_f$ in practice still requires gate depth proportional to the function's circuit complexity.
4. **Majority-Vote Constraints**: Bit-wise majority voting requires multiple shots (sacrificing single-shot query efficiency) and fails if correlated ancilla errors or systematic bias cause any bit position's error rate to reach $\ge 50\%$.

---

## 6. Future Enhancements

- Add IBM Quantum hardware coupling-map transpilation and readout + $T_1/T_2$ thermal relaxation noise profiles.
- Support custom user-defined Boolean truth tables or algebraic normal forms (ANF) compiled automatically into reversible `Toffoli`/`CX` oracle networks.
- Extend the query complexity lab to include **Simon's Algorithm** and **Grover's Amplitude Amplification**.
