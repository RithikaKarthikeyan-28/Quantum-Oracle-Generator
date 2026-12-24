import React, { useEffect, useRef, useState } from "react";
import { apiClient } from "../api/client";
import { CircuitViewer } from "../components/CircuitViewer";
import { EducationalPanel } from "../components/EducationalPanel";
import { HistogramChart } from "../components/HistogramChart";
import { KpiStrip } from "../components/KpiCard";
import type { DJRunResponse } from "../types/quantum";

interface DeutschJozsaPageProps {
  onRecordHistory: (module: string, config: string, outcome: string, queries: number) => void;
}

export const DeutschJozsaPage: React.FC<DeutschJozsaPageProps> = ({ onRecordHistory }) => {
  const [nQubits, setNQubits] = useState<number>(4);
  const [oracleCase, setOracleCase] = useState<string>("balanced");
  const [useXWrapping, setUseXWrapping] = useState<boolean>(true);
  const [seed, setSeed] = useState<number>(42);
  const [shots, setShots] = useState<number>(1024);
  const [activeTab, setActiveTab] = useState<"results" | "gates" | "theory">("results");
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<DJRunResponse | null>(null);
  const requestIdRef = useRef<number>(0);

  const clearResults = () => {
    requestIdRef.current += 1;
    setResult(null);
    setError(null);
    setLoading(false);
  };

  const execute = async (record = true) => {
    const reqId = ++requestIdRef.current;
    setResult(null);
    setLoading(true);
    setError(null);
    try {
      const data = await apiClient.runDeutschJozsa({
        case: oracleCase,
        n: nQubits,
        shots,
        seed: oracleCase === "balanced" && useXWrapping ? seed : null,
        use_x_wrapping: useXWrapping,
      });
      if (reqId !== requestIdRef.current) return;
      setResult(data);
      if (record) {
        onRecordHistory(
          "Deutsch–Jozsa",
          `n=${nQubits}, case=${oracleCase}, shots=${shots}`,
          `${data.quantum.classification} (P(0^n)=${(data.quantum.all_zero_probability * 100).toFixed(1)}%)`,
          data.quantum.oracle_queries
        );
      }
    } catch (err) {
      if (reqId !== requestIdRef.current) return;
      setResult(null);
      setError(err instanceof Error ? err.message : "Execution failed.");
    } finally {
      if (reqId === requestIdRef.current) {
        setLoading(false);
      }
    }
  };

  useEffect(() => {
    void execute(false);
    return () => {
      requestIdRef.current += 1;
    };
  }, []);

  const zeroKey = result ? "0".repeat(result.quantum.n_qubits) : "0000";

  return (
    <div className="lab-split">
      <aside className="lab-controls">
        <h1 className="lab-title">Deutsch–Jozsa</h1>
        <p className="lab-desc">Is the hidden function constant or balanced? One query decides.</p>

        <div className="field-group">
          <label className="field-label" htmlFor="dj-n">
            Input qubits (2–12)
          </label>
          <input
            id="dj-n"
            type="number"
            className="input"
            min={2}
            max={12}
            value={nQubits}
            onChange={(e) => {
              clearResults();
              setNQubits(Math.min(12, Math.max(2, Number(e.target.value) || 2)));
            }}
          />
        </div>

        <div className="field-group">
          <label className="field-label" htmlFor="dj-case">
            Oracle type
          </label>
          <select
            id="dj-case"
            className="select"
            value={oracleCase}
            onChange={(e) => {
              clearResults();
              setOracleCase(e.target.value);
            }}
          >
            <option value="balanced">Balanced</option>
            <option value="constant_0">Constant 0</option>
            <option value="constant_1">Constant 1</option>
          </select>
        </div>

        <div className="field-group">
          <label className="field-label" htmlFor="dj-shots">
            Shots
          </label>
          <select
            id="dj-shots"
            className="select"
            value={shots}
            onChange={(e) => {
              clearResults();
              setShots(Number(e.target.value));
            }}
          >
            {[128, 256, 512, 1024, 2048, 4096].map((s) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
        </div>

        {oracleCase === "balanced" ? (
          <>
            <div className="field-group">
              <label className="field-label" htmlFor="dj-seed">
                Mask seed
              </label>
              <input
                id="dj-seed"
                type="number"
                className="input"
                value={seed}
                min={0}
                max={999999}
                disabled={!useXWrapping}
                onChange={(e) => {
                  clearResults();
                  setSeed(Number(e.target.value));
                }}
              />
            </div>

            <label style={{ display: "flex", alignItems: "center", gap: "0.45rem", fontSize: "0.82rem", color: "var(--ink-secondary)", marginBottom: "1rem", cursor: "pointer" }}>
              <input
                type="checkbox"
                checked={useXWrapping}
                onChange={(e) => {
                  clearResults();
                  setUseXWrapping(e.target.checked);
                }}
              />
              <span>Enable X-wrapping nonzero mask</span>
            </label>
          </>
        ) : null}

        <button type="button" className="btn btn-primary" style={{ width: "100%" }} onClick={() => void execute(true)} disabled={loading}>
          {loading ? "Running..." : "Run circuit"}
        </button>
      </aside>

      <section className="lab-workspace">
        {error ? <div className="alert alert-error">{error}</div> : null}
        {loading ? <div className="alert alert-info">Running Deutsch–Jozsa simulation...</div> : null}
        {!result && !loading && !error ? (
          <div className="alert alert-info">Parameters changed. Click <strong>Run circuit</strong> to compute updated results.</div>
        ) : null}

        {result ? (
          <>
            <div className="result-banner">
              <span className="result-banner-title">{result.quantum.classification}</span>
              <span className="result-banner-meta mono">
                Observed: P({zeroKey}) = {(result.quantum.all_zero_probability * 100).toFixed(1)}%
              </span>
            </div>

            <KpiStrip
              items={[
                { label: "Quantum queries", value: String(result.quantum.oracle_queries) },
                { label: "Classical worst case", value: String(result.classical.worst_case_queries), sub: `Solver used: ${result.classical.queries_used}` },
                { label: "Shots", value: String(result.quantum.shots) },
              ]}
            />

            <div className="subtab-bar">
              <button type="button" className={`subtab-btn ${activeTab === "results" ? "active" : ""}`} onClick={() => setActiveTab("results")}>
                Results
              </button>
              <button type="button" className={`subtab-btn ${activeTab === "gates" ? "active" : ""}`} onClick={() => setActiveTab("gates")}>
                Gate details
              </button>
              <button type="button" className={`subtab-btn ${activeTab === "theory" ? "active" : ""}`} onClick={() => setActiveTab("theory")}>
                Theory
              </button>
            </div>

            {activeTab === "results" ? (
              <>
                <CircuitViewer
                  opsHigh={result.quantum.circuit_ops_high}
                  opsDecomposed={result.quantum.circuit_ops_decomposed}
                  totalQubits={result.quantum.metrics.total_qubits}
                  metrics={result.quantum.metrics}
                  asciiHigh={result.quantum.ascii_high}
                  asciiDecomposed={result.quantum.ascii_decomposed}
                  pngHighBase64={result.quantum.circuit_png_base64}
                  pngDecomposedBase64={result.quantum.decomposed_circuit_png_base64}
                  filenamePrefix={`dj_n${result.quantum.n_qubits}`}
                  showControlsToolbar={false}
                  forceDecomposed={false}
                />
                <HistogramChart
                  counts={result.quantum.counts}
                  title={`Measurement distribution (n=${result.quantum.n_qubits}, ${result.oracle.oracle_type})`}
                  highlightBitstring={zeroKey}
                  pngBase64={result.quantum.histogram_png_base64}
                  csvContent={result.quantum.counts_csv}
                  filenamePrefix={`dj_n${result.quantum.n_qubits}`}
                />
              </>
            ) : null}

            {activeTab === "gates" ? (
              <>
                {result.oracle.mask ? (
                  <div className="alert alert-info mono">
                    Balanced nonzero X-wrapping mask: {result.oracle.mask} &bull; Oracle gates: {result.oracle.gate_count} &bull; Oracle depth: {result.oracle.depth}
                  </div>
                ) : null}
                <CircuitViewer
                  opsHigh={result.quantum.circuit_ops_high}
                  opsDecomposed={result.quantum.circuit_ops_decomposed}
                  totalQubits={result.quantum.metrics.total_qubits}
                  metrics={result.quantum.metrics}
                  asciiHigh={result.quantum.ascii_high}
                  asciiDecomposed={result.quantum.ascii_decomposed}
                  pngHighBase64={result.quantum.circuit_png_base64}
                  pngDecomposedBase64={result.quantum.decomposed_circuit_png_base64}
                  filenamePrefix={`dj_n${result.quantum.n_qubits}`}
                  showControlsToolbar
                  forceDecomposed
                />
              </>
            ) : null}

            {activeTab === "theory" ? <EducationalPanel algorithm="Deutsch-Jozsa" /> : null}
          </>
        ) : null}
      </section>
    </div>
  );
};
