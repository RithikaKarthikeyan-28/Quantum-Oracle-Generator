# Complete Project & UI/UX Design Specification
## Quantum Oracle Generator & Query Complexity Solver
*(Prepared for Technical & UI/UX Design Review)*

---

## 1. Product Purpose & Target Audience

**Title:** Quantum Oracle Generator & Query Complexity Solver — An Interactive Implementation of Deutsch–Jozsa and Bernstein–Vazirani Algorithms  
**Domain:** Scientific / Quantum Computing Experimentation & Education Platform  
**Audience:**
- Quantum computing internship evaluators & technical interviewers
- Students and engineers learning black-box quantum query algorithms
- Researchers comparing ideal (`StatevectorSampler`) vs noisy (`AerSimulator`) multi-qubit behaviour

**Core User Flows:**
1. Generate reversible quantum oracles ($U_f |x\rangle|y\rangle = |x\rangle|y \oplus f(x)\rangle$) for $n = 2..12$ qubits.
2. Execute **Deutsch–Jozsa** (Constant vs Balanced classification) and **Bernstein–Vazirani** (single-query hidden bitstring recovery) on Qiskit v2.6.3.
3. Benchmark deterministic classical query counts ($2^{n-1}+1$ and $n$) against quantum $O(1)$ queries.
4. Stress-test Bernstein–Vazirani under two-qubit `CX` depolarising noise via Qiskit Aer (`AerSimulator`), analysing Hamming-distance error clusters and majority-vote recovery.
5. Inspect circuit layers, gate metrics, ASCII/SVG/Matplotlib diagrams, and export CSV/PNG evidence.

---

## 2. Full Technical Stack & Architecture

| Layer | Technology | Files & Responsibilities |
|---|---|---|
| **Quantum Core** | Python `3.12.10`, `qiskit 2.6.3`, `qiskit-aer 0.18.4` | [config/settings.py](../config/settings.py), [oracles/](../oracles), [algorithms/](../algorithms), [benchmarks/](../benchmarks), [services/](../services) |
| **Visualisation Engine** | `matplotlib 3.11.2`, `pylatexenc 2.11` | [visualizations/](../visualizations) (headless `Agg` circuit diagrams, histograms, Hamming spectra, 5 scaling charts) |
| **REST API Server** | `fastapi 0.168.4`, `uvicorn 0.58.0`, `pydantic 2.14.4` | [api/schemas.py](../api/schemas.py), [api/main.py](../api/main.py) (JSON endpoints + base64 PNG/CSV + serves built React SPA) |
| **Frontend SPA** | `react 18.3.1`, `typescript 5.6.3`, `vite 5.4.21`, `lucide-react 0.468.0` | [frontend/src/](../frontend/src) (8-page dashboard, custom SVG circuit & chart renderers, typed API client) |
| **Automated Tests** | `pytest 9.2.0` | `206` unit, `Statevector`, `AerSimulator`, and FastAPI/SPA integration tests |

---

## 3. Visual Design System & Layout Tokens

Defined in [frontend/src/index.css](../frontend/src/index.css) and mirrored in [config/settings.py](../config/settings.py).

### 3.1 Colour Palette (Editorial Off-White & Forest Pine)
| Token | Hex / Value | Usage |
|---|---|---|
| `--bg-canvas` | `#F4F4EE` | Primary warm parchment/off-white canvas |
| `--bg-surface` | `#FAFAF7` | Subtle surface for circuit diagram frame, table headers, accordions |
| `--bg-paper` | `#FFFFFF` | Sharp rectangular inputs, gate tiles, secondary buttons |
| `--bg-banner` | `#283930` | Dark forest result banner & active sub-tab fill |
| `--band-odd` / `--band-even` | `#EEF2EE` / `#DDE7DF` | Alternating sage-tinted circuit phase bands (`Prepare`, `Superpose`, `Query once`, `Interfere`, `Measure`) |
| `--ink-primary` | `#242A27` | Headings, bold KPI numerals, gate borders, hairline dividers |
| `--ink-secondary` | `#58615B` | Descriptions, labels, inactive nav links |
| `--pine` | `#2B5B46` | Primary CTA buttons, active top-nav underline, `Uf` block fill, exact-match bars |
| `--rust` | `#8B3A1E` | Error / noisy mismatch bars, classical worst-case curves, validation errors |

### 3.2 Typography & Shell
- **UI Font:** `Inter` (`700–800` tight-tracked headings `-0.025em`); **Monospace:** `IBM Plex Mono` (`tabular-nums`) for inputs, bitstrings, gate labels, and numeric tables.
- **Navigation:** Sticky `58px` top horizontal header (`Quantum Oracle Lab` left; `Overview`, `Deutsch–Jozsa`, `Bernstein–Vazirani`, `Oracles`, `Benchmarks`, `Noise`, `Circuits`, `Docs` right with `3px` `#2B5B46` active bottom underline) collapsing to a `[ Menu ]` drawer below `960px`.
- **Lab Split Layout:** `280px` left control column separated by a `1px solid #C8CCC0` vertical hairline rule (`1px` sharp rectangular inputs & full-width `#2B5B46` CTA) paired with an open right workspace (`result-banner` + hairline `KpiStrip` + `Results | Gate details | Theory` sub-tabs + 5-phase SVG circuit).

---

## 4. Shared Components — Minute Details

### 4.1 `Sidebar.tsx`
- **Brand Header:** `40x40px` rounded-square (`11px` radius) gradient icon (`#6366F1 -> #22D3EE`) containing a custom 22px SVG atom orbital emblem + title `"Quantum Oracle Lab"` + subtitle `"DJ & BV Query Solver"`.
- **Navigation Rail:** 8 full-width buttons with `16px` `lucide-react` icons (`Home`, `Atom`, `KeyRound`, `Puzzle`, `BarChart3`, `Activity`, `Cpu`, `BookOpen`).
  - Active item gets indigo/violet gradient fill (`rgba(99,102,241,0.22)` -> `rgba(139,92,246,0.16)`) + lavender border (`rgba(196,181,253,0.38)`).
- **Bottom Status Card (`.engine-badge`):** Live-polled `/api/health` displaying Qiskit version (`2.6.3`), Aer version (`0.18.4`), and qubit range (`n = 2 to 12`).

### 4.2 `KpiCard.tsx`
- Accepts `label`, `value`, optional `delta`, and `accent` color (rendered as `border-left: 3px solid <accent>`).
- `SectionHeader` renders optional cyan eyebrow pill + `h1` title + muted subtitle.

### 4.3 `CircuitViewer.tsx`
- **Top Toolbar:** Title + 2-state view toggle (`High-Level Oracle Block` vs `Decomposed Gate View`) + `Download PNG` button (`downloadBase64Png`).
- **4-Card Telemetry Strip:** `Total Qubits` (`n input + 1 ancilla`), `Classical Bits`, `Circuit Depth` (`decomposed` + delta `High-level depth`), `Oracle Queries` (`1` + `CX gates` count).
- **Interactive SVG Circuit (`InteractiveCircuitSvg`):**
  - Greedy column-packing layout across `totalQubits` wires (`leftPad=68`, `colWidth=64`, `rowHeight=42`, `topPad=24`), horizontally scrollable if deep.
  - Input wires `q0..q{n-1}` in lavender (`rgba(196,181,253,0.45)`), ancilla wire `q{n} (anc)` in cyan (`rgba(34,211,238,0.45)`).
  - Visual gate encoding:
    - `barrier`: vertical dashed slate divider.
    - `cx`: cyan vertical connector, solid control dot (`r=5.5`), target circle (`r=11`) with `+` crosshair.
    - Multi-qubit `U_f` oracle gate: vertical violet-bordered translucent indigo box spanning involved qubits labeled `U_f`.
    - Single-qubit gates: `30x28px` rounded-6 tiles (`H` in indigo `#6366F1`, `X` in violet `#8B5CF6`, `M` measure in dark `#171E33` with cyan border).
    - Every gate has a native SVG `<title>` hover tooltip.
- **Collapsible Accordion (`<details>`):** Reveals decomposed gate counts summary, full Qiskit ASCII diagram (`<pre>`), and high-DPI Matplotlib PNG render.

### 4.4 `HistogramChart.tsx`
- **Toolbar:** Title + `Histogram PNG` download + `Counts CSV` download.
- **Asymmetric Split (`.grid-asym`):**
  - **Left (`580x290` SVG):** Top `16` outcomes sorted descending by shot count. Highlighted target bitstring in cyan `#22D3EE`; non-target outcomes in violet `#8B5CF6`; neutral in indigo `#6366F1`. Hovering a bar highlights stroke/opacity and displays `<title>` tooltip (`bitstring: X% (N shots)`). X-axis labels rotate `-28deg` when `> 5` bars.
  - **Right (Scrollable Table):** Sticky header, `max-height: 310px`, columns `Bitstring`, `Shots`, `Probability`.

### 4.5 `ComplexityCharts.tsx`
- **`720x320` SVG Plotter** switching cleanly across 5 modes:
  1. `dj_exponential_growth.png` (Log10 Y-axis, violet classical `2^(n-1)+1` vs cyan quantum `1`, numeric data labels).
  2. `bv_linear_growth.png` (Linear Y-axis, indigo classical `n` vs cyan quantum `1`).
  3. `classical_vs_quantum_comparison.png` (Log10 multi-series overlay).
  4. `quantum_query_constancy.png` (Grouped `O(1)` bars for DJ & BV with dashed emerald `1`-query bound line).
  5. `combined_complexity_comparison.png` (Log10 asymptotic curves).
- Paired on `QueryBenchmarkPage` with a collapsible high-resolution Matplotlib PNG render + PNG download button.

### 4.6 `EducationalPanel.tsx`
- Renders 8 `<details>` accordions tailored to either `Deutsch-Jozsa` or `Bernstein-Vazirani` (questions 1 and 5 expanded by default): problem definition, oracle definition, pre-oracle state, `|−⟩` ancilla reason, phase kickback, post-oracle layer, final Hadamard math, and measurement interpretation.

---

## 5. Page-by-Page Breakdown (All 8 Pages)

### Page 1: `Overview` (`OverviewPage.tsx`)
- **Hero Banner:** Eyebrow badge + H1 project title + concise summary referencing Qiskit `StatevectorSampler` & `AerSimulator`.
- **4 KPI Cards:** `Algorithms Implemented (2)`, `Supported Qubit Range (2–12)`, `Quantum Oracle Queries (1 Query)`, `Simulation Modules (2 Engines)`.
- **Asymmetric Main Grid:**
  - **Left:** 2 algorithm overview cards (`Deutsch–Jozsa` with violet `Exponential Separation` badge; `Bernstein–Vazirani` with cyan `Linear Separation` badge) + 5-column horizontal `Quantum Execution Workflow` cards (`1. Initialise` → `2. Superpose` → `3. Query U_f` → `4. Interfere` → `5. Measure`).
  - **Right:** 6 full-width `Quick Module Launch` buttons (first two primary gradient, four secondary dark) navigating directly to labs.
- **Bottom Section (`Recent Experiment Results`):** Session history table (`Time`, `Module`, `Configuration`, `Outcome`, `Quantum Queries`, capped at last 12 runs) or an informational empty-state banner before first run.

### Page 2: `Deutsch–Jozsa Lab` (`DeutschJozsaPage.tsx`)
- **Controls (Left Card):**
  - Range slider: `Input Qubits (n)` (`2..12`, default `4`).
  - Select dropdown: `Oracle Type` (`Balanced`, `Constant 0`, `Constant 1`).
  - Conditional controls (shown only when `Balanced` is selected): checkbox `Enable random nonzero mask X-wrapping` (default `true`), checkbox `Use reproducible random seed` (default `true`), numeric input `Random Seed` (`0..999999`, default `42`).
  - Select dropdown: `Measurement Shots` (`128, 256, 512, 1024, 2048, 4096`, default `1024`).
  - Primary CTA button: `Execute Deutsch–Jozsa Algorithm` (shows `"Running StatevectorSampler..."` while loading).
- **Specification Card (Right Card):** Explains `|0⟩^n|1⟩` → `H^(n+1)` → `U_f` → `H^n` and expected 100% vs 0% all-zero probabilities.
- **States:**
  - *Empty state:* Info banner prompting execution.
  - *Error state:* Red alert banner on API `400` validation error.
  - *Result state:* Green classification banner (`Constant` or `Balanced` + `P(0^n)`), 4 KPI cards (`Classification`, `P(All-Zero)`, `Quantum Queries = 1`, `Classical Queries` + worst-case bound), monospace balanced mask/gate/depth caption, `HistogramChart`, and `CircuitViewer`.

### Page 3: `Bernstein–Vazirani Lab` (`BernsteinVaziraniPage.tsx`)
- **Controls (Left Card):**
  - Slider: `Random Secret Length (n)` (`2..12`, default `6`) + secondary button `Generate Random Secret String` (calls `GET /api/bv/random-secret`).
  - Monospace text input: `Secret Binary String (s)` (`maxLength=12`, default `"101101"`).
  - Radio group (`Execution Mode`): `Repeated Shots (1024 shots)`, `Single-Shot Ideal Recovery (1 shot)`, or `Custom Shot Count` (reveals numeric input `1..8192`, default `512`).
  - Live client-side validation alert (`empty`, non-`0/1` characters, or length outside `2..12`) that disables the primary `Execute Bernstein–Vazirani Solver` button until valid.
- **Info Card (Right Card):** Explains Qiskit little-endian reversal and single-shot recovery.
- **Result State:** Success/error banner (`Exact Secret Recovered: ... in 1 oracle query`), 4 KPI cards (`Entered Secret`, `Recovered Secret` + `EXACT MATCH`, `Quantum vs Classical = 1 vs n`, `Depth & Oracle CX`), `HistogramChart`, and `CircuitViewer`.

### Page 4: `Oracle Generator` (`OracleGeneratorPage.tsx`)
- **Top Control Bar:** Mode tabs (`Deutsch–Jozsa Oracle` vs `Bernstein–Vazirani Oracle`).
  - *DJ controls:* 4-column grid (`n` slider `2..12`, `Oracle Case` select, `Balanced X-Wrapping` checkbox, `Mask Seed` input).
  - *BV controls:* Monospace secret input (`2–12` bits) + `Rebuild Oracle` button.
  - Auto-fetches `POST /api/oracle/preview` on parameter change.
- **Results:** 4 KPI cards (`Oracle Type`/`Secret String` + reversed string, `Oracle Gate Count`, `Oracle Depth`, `Generated Mask`/`CX Gate Count`), `InteractiveCircuitSvg` card with `Download Oracle PNG`, and asymmetric bottom split (`ASCII Oracle Subcircuit` `<pre>` + `Truth Table Preview` table for `n <= 4`, or info note for `n > 4`).

### Page 5: `Query Benchmark` (`QueryBenchmarkPage.tsx`)
- **Controls Card:** Toggleable pill buttons for every `n = 2..12` (default `[2, 4, 6, 8, 10, 12]`), checkbox `Run live classical & Qiskit StatevectorSampler empirical verification`, shots dropdown (`128, 512, 1024, 2048`), and `Run Benchmark` button (auto-runs analytical benchmark on page mount).
- **Results:**
  - 4 KPI cards (`Max Qubits` + domain size `2^n`, `Max Classical DJ Queries`, `Max Classical BV Queries`, `Quantum Oracle Queries = 1`).
  - Info callout explicitly distinguishing **oracle queries**, **measurement shots**, and **simulator wall-clock runtime**.
  - Full comparison table (`Qubits`, `DJ Classical`, `DJ Quantum`, `DJ Saved`, `BV Classical`, `BV Quantum`, `BV Saved`, `Notations`, plus `DJ Sim (ms)` when empirical mode is active) + `Download Benchmark CSV`.
  - 5-tab interactive `ComplexityCharts` viewer + `Download Matplotlib PNG` + collapsible high-DPI Matplotlib preview.

### Page 6: `Noise Laboratory` (`NoiseLabPage.tsx`)
- **Controls (Left Card):**
  - Secondary preset button: `Load Official Preset (n=8, 2% CX, 2048 shots)` (resets `secret="11111111"`, `cxErrorPct=2.0`, `shots=2048`, `seed=42`, `runBatchMv=true`).
  - Text input `Secret Binary String` (live validation disables run button if invalid).
  - Slider `CX Depolarising Error Rate`: `0.00%` to `20.00%` (`step=0.25%`, default `2.00%`).
  - 2-column `Shots` (`256, 512, 1024, 2048, 4096`) and `Seed` (`42`).
  - Checkbox `Also run 15-batch repeated majority vote` (default `true`).
  - Primary CTA: `Run Noisy Simulation`.
- **Methodology Card (Right):** Explains `optimization_level=0` transpilation and shared-ancilla correlated error propagation.
- **Result State:**
  - 5-column KPI strip (`Exact Recovery %`, `Incorrect Prob %`, `Mean Hamming Dist`, `CX Gates & Depth`, `Bitwise Majority` with `MATCH`/`MISMATCH`).
  - 2-column chart cards (`Ideal vs Noisy Distribution` PNG + `Hamming-Distance Error Spectrum` PNG, each with `PNG` download button).
  - 2-column bottom cards: `Top Error Neighbour Bitstrings` table (`Bitstring`, `Shots`, `Probability`, `Hamming Dist` + `Noisy CSV` download) and `Majority-Vote Post-Processing Analysis` (bit-wise recovered secret, min per-bit accuracy, 15-run batch modal majority, single-run exact modal rate, and explicit explanation of limitations).

### Page 7: `Circuit Explorer` (`CircuitExplorerPage.tsx`)
- **Controls Card:** Algorithm tabs (`Deutsch–Jozsa Circuit` vs `Bernstein–Vazirani Circuit`) + `n`/case selectors or secret input (auto-loads `POST /api/explorer`).
- **5-Column Layer Breakdown Strip:** `1. Initialisation` (`|0⟩^n |1⟩`), `2. Hadamard Layer` (`|+⟩^n ⊗ |−⟩`), `3. Oracle Layer` (`1 U_f (k ops)`), `4. Final Hadamard`, `5. Measurement`.
- **Full `CircuitViewer`** (High-Level vs Decomposed SVG, 4 KPIs, ASCII, Matplotlib PNG).
- **`EducationalPanel`** (8 interactive Q&A accordions for the active algorithm).

### Page 8: `Documentation` (`DocumentationPage.tsx`)
- **2-Column Overview Cards:** `Modular Architecture` (mapping `config/`, `oracles/`, `algorithms/`, `benchmarks/`, `api/`, `frontend/`) and `Verified Experimental Benchmarks` (citing exact measured DJ/BV/Noise results and `docs/` references).
- **Execution Commands Card:** Monospace code block for single-server Uvicorn (`port 8000`) and dual dev-mode (`uvicorn` + `vite`).

---

## 6. Focused Questions to Ask a UI/UX Designer

When sharing this spec (and screenshots/live app) with a designer, these specific areas will yield the highest-impact feedback:

1. **Information Density & Vertical Scroll on Lab Pages:**
   On `Deutsch–Jozsa Lab`, `Bernstein–Vazirani Lab`, and `Noise Laboratory`, results stack KPIs → Histogram+Table → CircuitViewer vertically. Would a **tabbed results workspace** (`Results & Distribution` | `Circuit Architecture` | `Theory & Comparison`) or a **2-column sticky-sidebar-controls + results canvas** reduce scrolling and improve focus?
2. **Interactive SVG Circuit Scaling at `n = 10..12` Qubits:**
   For 12 input qubits + 1 ancilla (`13` wires), `InteractiveCircuitSvg` is ~`560px` tall and scrolls horizontally on decomposed views. Should we introduce **compact wire density mode**, **zoom/pan controls**, or **phase-layer background bands** (`Init | H | U_f | H | Measure`) directly behind the SVG gates?
3. **Charts Consistency (Native SVG vs Matplotlib PNGs):**
   Currently `HistogramChart` and `ComplexityCharts` render native dark SVGs while `NoiseLabPage` displays backend-rendered Matplotlib PNG images (`Ideal vs Noisy` and `Hamming Spectrum`). Should we convert `NoiseLabPage` charts to **matching interactive SVG charts** so hover tooltips, font crispness, and responsive scaling are 100% uniform across all pages?
4. **Control Panel vs Specification Card Pairing (`.grid-asym-ctrl`):**
   Before clicking Execute, the right-hand card holds static explanatory text and sits above an empty-state info banner. Could that empty state instead show a **live preview / example output skeleton** or **pre-run the default configuration on first load** so the workspace feels alive immediately?
5. **Colour Contrast & Semantic Hierarchy:**
   Are `#94A3B8` muted subtitles on `#171E33` cards readable enough across all monitors? Does using `#22D3EE` (cyan) for *both* ancilla wires, target bars, and section eyebrows dilute its semantic meaning—should ancilla/target highlights have a distinct hue from navigation eyebrows?
6. **Mobile & Tablet Navigation (`<= 1080px`):**
   At `<= 1080px`, the `268px` sidebar stacks as a full-height list above the main content, pushing the active page below the fold. Should we convert it into a **collapsible drawer / top segmented bar** on tablet & mobile breakpoints?
7. **Typography & Micro-Interactions:**
   Are `1.48rem` KPI numerals bold enough relative to `1.6rem` page titles, and would subtle loading skeletons / animated bar transitions improve perceived responsiveness during 2048-shot `AerSimulator` runs?
