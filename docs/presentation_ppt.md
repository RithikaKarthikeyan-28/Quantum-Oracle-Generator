# Internship Project Presentation (PPT Content)
### Structured Strictly in the 12 Official Internship Sections

---

## Slide 1: Project Title
- **Title:** Quantum Oracle Generator & Query Complexity Solver – An Interactive Implementation of Deutsch–Jozsa and Bernstein–Vazirani Algorithms
- **Domain:** Quantum Computing & Quantum Algorithms (Project 15)
- **Tech Stack:** Python 3.12, Qiskit v2.6.3 (`StatevectorSampler`), Qiskit Aer 0.18.4 (`AerSimulator`), FastAPI, React 18, TypeScript, Vite, Matplotlib, Pandas

---

## Slide 2: Project Level
- **Level:** Intermediate-to-Advanced Applied Quantum Computing Project (Project 15)
- **Scope:** Full-stack quantum simulation platform combining reversible oracle synthesis, ideal & noisy Qiskit v2 execution, analytical vs empirical complexity benchmarking ($n = 2$ to $12$ qubits), automated testing (`206` pytest cases + strict TypeScript build), and an interactive React + TypeScript quantum laboratory.

---

## Slide 3: Problem Statement
- In black-box query problems, evaluating an unknown Boolean function $f: \{0,1\}^n \to \{0,1\}$ classically requires:
  - Up to **$2^{n-1} + 1$** deterministic queries in the worst case to distinguish a **Constant** function from a **Balanced** function (Deutsch–Jozsa problem).
  - **$n$** separate queries to learn an $n$-bit hidden string $s$ in $f(x) = s \cdot x \pmod 2$ (Bernstein–Vazirani problem).
- **Challenge:** Build an interactive system that dynamically constructs reversible quantum oracles, demonstrates single-query quantum speedups ($O(1)$), separates query complexity from measurement shots and simulator runtime, and quantifies how two-qubit `CX` gate noise degrades multi-qubit recovery.

---

## Slide 4: Project Overview
- **Unified Quantum Experimentation Platform** with 8 interactive modules:
  1. **Overview Dashboard:** Hero summary, KPI metrics, quantum workflow pipeline, quick navigation, and live experiment log.
  2. **Dynamic Oracle Generator (`oracles/`):** Synthesises `constant_0`, `constant_1`, `balanced` (CX + nonzero mask X-wrapping), and BV dot-product oracles encapsulated via `.to_gate()`.
  3. **Deutsch–Jozsa Lab (`algorithms/deutsch_jozsa.py`):** Ideal `StatevectorSampler` classification (`1024` shots) with `1` oracle query.
  4. **Bernstein–Vazirani Lab (`algorithms/bernstein_vazirani.py`):** Secret recovery in `1` oracle query (`shots=1` and `shots=1024`) with little-endian bit alignment.
  5. **Query Benchmark Lab (`benchmarks/query_benchmark.py`):** Scaling analysis for $n = 2, 4, 6, 8, 10, 12$, 5 Matplotlib charts, and CSV export.
  6. **Noise Laboratory (`benchmarks/noise_tester.py`):** `AerSimulator` 2% `CX` depolarising stress test (`n=8`, `2048` shots), Hamming-distance spectrum, and majority-vote analysis.
  7. **Circuit Explorer & Documentation:** 5-layer circuit decomposition, gate statistics, and 8-question mathematical walkthroughs.

---

## Slide 5: Quantum Computing Concepts Used
- **Quantum Superposition ($H^{\otimes n}$):** Prepares all $2^n$ input states simultaneously in equal amplitude.
- **Reversible Quantum Computation ($U_f |x\rangle|y\rangle = |x\rangle|y \oplus f(x)\rangle$):** Unitary encoding of Boolean functions via `X` and `CX` gates.
- **Ancilla $|-\rangle$ Preparation & Phase Kickback:** Initialising the target ancilla to $|-\rangle = \frac{|0\rangle-|1\rangle}{\sqrt{2}}$ converts bit-flips into input phases $(-1)^{f(x)}$.
- **Quantum Interference:** Second Hadamard layer constructively amplifies $|0^n\rangle$ (Constant), cancels $|0^n\rangle$ (Balanced), or isolates $|s\rangle$ (BV).
- **Query Complexity:** Solving both problems in **1 coherent oracle query** ($O(1)$).
- **Quantum Noise & Fidelity:** Two-qubit `CX` depolarising channel, Hamming-distance error spread, and majority-vote recovery limits.

---

## Slide 6: Tools and Technologies
- **Language:** Python `3.12.10`
- **Quantum SDK & Simulators:** `qiskit 2.6.3` (`QuantumCircuit`, `.to_gate()`, `Statevector`, `StatevectorSampler`), `qiskit-aer 0.18.4` (`AerSimulator`, `NoiseModel`, `depolarizing_error`)
- **Numerical & Data Libraries:** `numpy 2.5.5`, `pandas 3.1.2`
- **Visualisation:** `matplotlib 3.11.2`, `pylatexenc 2.11`
- **Backend API & Web Interface:** `fastapi 0.168.4`, `uvicorn 0.58.0`, `react 18.3.1`, `typescript 5.6.3`, `vite 5.4.21` (editorial off-white, forest-pine, charcoal-ink & rust-accent quantum laboratory theme)
- **Testing:** `pytest 9.2.0`, `fastapi.testclient.TestClient`, `tsc --noEmit`

---

## Slide 7: Methodology / Implementation
- **Phased Engineering Workflow (Phases 0–8):**
  - **Phase 0–1:** Environment setup, centralised validation (`n = 2..12`), and query-counting classical DJ/BV baselines.
  - **Phase 2:** Dynamic oracle factory reversing `secret_s` for Qiskit little-endian order (`q[0]` = LSB) and verifying all $2^{n+1}$ basis states against `Statevector`.
  - **Phase 3:** Full 5-layer DJ & BV circuits executed on `StatevectorSampler` with selective oracle gate decomposition for clear `H`/`X`/`CX` telemetry.
  - **Phase 4–5:** Scaling benchmarks (`n = 2..12`) and `AerSimulator` noise testing (`optimization_level=0` transpilation preserving all oracle `CX` gates).
  - **Phase 6–8:** Decoupled FastAPI + React/TypeScript SPA (`api/`, `frontend/`), 206 automated tests, and full documentation.

---

## Slide 8: Code
- **Dynamic BV Oracle (`oracles/bv_oracle.py`):**
  ```python
  reversed_secret = validated_secret[::-1]
  oracle_qc = QuantumCircuit(n + 1, name=f"BV_{validated_secret}")
  for qubit_idx, bit in enumerate(reversed_secret):
      if bit == "1":
          oracle_qc.cx(qubit_idx, n)
  oracle_gate = oracle_qc.to_gate(label=f"U_f (s={validated_secret})")
  ```
- **Deutsch–Jozsa Solver (`algorithms/deutsch_jozsa.py`):**
  ```python
  qc = QuantumCircuit(n + 1, n)
  qc.x(n)
  qc.h(range(n + 1))
  qc.append(oracle_gate, range(n + 1))
  qc.h(range(n))
  qc.measure(range(n), range(n))
  counts = run_ideal_sampler(qc, shots=1024)
  classification = "Balanced" if any(k != "0" * n for k in counts) else "Constant"
  ```

---

## Slide 9: Results and Outputs
- **Deutsch–Jozsa (`n=4`, `1024` shots):**
  - Constant 1: `Constant`, $P(|0000\rangle) = 100.00\%$ (`1` quantum query vs `9` classical queries).
  - Balanced (`seed=42`, mask `1011`): `Balanced`, $P(|0000\rangle) = 0.00\%$ (`1` quantum query).
- **Bernstein–Vazirani (`s="101101"`):**
  - `shots=1`: Recovered `"101101"` (`exact_match=True`, `1` query).
  - `shots=1024`: `{'101101': 1024}`, decomposed depth `8`, `4` CX gates.
- **Query Scaling at `n=12`:** DJ reduced from **`2,049` → `1`** query; BV reduced from **`12` → `1`** query.
- **Official Noise Experiment (`n=8`, `s="11111111"`, `2%` CX error, `2048` shots):**
  - Ideal recovery: `100.00%` | Noisy exact recovery: **`90.09%`** (`1845/2048`) | Incorrect: **`9.91%`**
  - Mean Hamming distance: **`0.2866`** | Top error neighbour: `'00011111'` (`27` shots, distance `3`)
  - Bit-wise majority vote recovered `"11111111"` (min per-bit accuracy `93.31%`).
- **Automated Verification:** **`206 / 206`** pytest tests passing (`16.69s`) + strict TypeScript build (`0` errors).

---

## Slide 10: Observations and Learnings
- **Exponential vs Linear Separation:** Quantum interference achieves $O(1)$ query complexity for both exponential (`DJ`) and linear (`BV`) classical baselines.
- **Query Complexity $\neq$ Simulator Runtime $\neq$ Shots:** An oracle query counts coherent calls to $U_f$ inside the circuit (`1`), whereas shots sample measurement statistics and classical statevector simulation scales with $2^{n+1}$ amplitudes.
- **Shared-Ancilla Correlated Noise:** Sequential `CX` gates sharing one ancilla propagate ancilla Pauli errors into multi-bit prefix/suffix flips (`d = 2, 3, 5...`), explaining why noise degrades multi-qubit circuits beyond single-bit independent error rates.
- **Endianness Matters:** Reversing `secret_s` when constructing Qiskit `CX` controls is essential for exact bitstring alignment.

---

## Slide 11: Challenges and Limitations
- **Technical Challenges Solved:**
  - Headless Windows `TkAgg` failure in `qc.draw(output="mpl")` resolved via `Agg` backend and explicit `Figure`/`ax` passing.
  - Over-decomposition of `H`/`X` gates into `U` gates solved with selective custom-gate decomposition (`decompose_oracle_gates`).
  - Preventing transpiler optimisation from altering oracle gate structure during noise injection (`optimization_level=0`).
- **Current Limitations:**
  - Statevector simulation is capped at $n = 2..12$ qubits for interactive responsiveness.
  - Noise model isolates two-qubit `CX` depolarising noise without hardware coupling maps (`SWAP` overhead) or $T_1/T_2$ thermal relaxation.
  - Majority voting fails if bias or correlated noise pushes per-bit error rates to $\ge 50\%$.

---

## Slide 12: Conclusion and Future Scope
- **Conclusion:** Successfully engineered a complete, mathematically verified, and interactive Qiskit v2.x platform demonstrating quantum oracle construction, single-query Deutsch–Jozsa and Bernstein–Vazirani solutions, classical-vs-quantum scaling, and noisy fidelity analysis.
- **Future Scope:**
  - Integrate hardware-topology-aware transpilation and realistic $T_1/T_2$ + readout noise profiles.
  - Add automated Boolean truth-table-to-reversible-circuit synthesis.
  - Expand the benchmarking suite with **Simon's Algorithm** and **Grover's Search**.
