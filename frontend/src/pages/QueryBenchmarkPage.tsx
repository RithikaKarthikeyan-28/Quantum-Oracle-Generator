import React, { useEffect, useRef, useState } from "react";
import { Download } from "lucide-react";
import { apiClient, downloadBase64Png, downloadTextFile } from "../api/client";
import { InteractiveComplexityChart } from "../components/ComplexityCharts";
import { KpiStrip } from "../components/KpiCard";
import type { BenchmarkResponse } from "../types/quantum";

interface QueryBenchmarkPageProps {
  onRecordHistory: (module: string, config: string, outcome: string, queries: number) => void;
}

const CHART_TABS: Array<{
  key:
    | "dj_exponential_growth.png"
    | "bv_linear_growth.png"
    | "classical_vs_quantum_comparison.png"
    | "quantum_query_constancy.png"
    | "combined_complexity_comparison.png";
  label: string;
}> = [
  { key: "dj_exponential_growth.png", label: "DJ Exponential (Log)" },
  { key: "bv_linear_growth.png", label: "BV Linear" },
  { key: "classical_vs_quantum_comparison.png", label: "Classical vs Quantum" },
  { key: "quantum_query_constancy.png", label: "O(1) Constancy" },
  { key: "combined_complexity_comparison.png", label: "Combined" },
];

export const QueryBenchmarkPage: React.FC<QueryBenchmarkPageProps> = ({ onRecordHistory }) => {
  const [selectedSizes, setSelectedSizes] = useState<number[]>([2, 4, 6, 8, 10, 12]);
  const [includeEmpirical, setIncludeEmpirical] = useState<boolean>(false);
  const [shots, setShots] = useState<number>(1024);
  const [activeChart, setActiveChart] = useState<typeof CHART_TABS[number]["key"]>("dj_exponential_growth.png");
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [data, setData] = useState<BenchmarkResponse | null>(null);
  const requestIdRef = useRef<number>(0);

  const clearResults = () => {
    requestIdRef.current += 1;
    setData(null);
    setError(null);
    setLoading(false);
  };

  const toggleSize = (n: number) => {
    clearResults();
    setSelectedSizes((prev) =>
      prev.includes(n) ? prev.filter((item) => item !== n) : [...prev, n].sort((a, b) => a - b)
    );
  };

  const runBench = async (empiricalFlag = includeEmpirical) => {
    if (selectedSizes.length === 0) {
      clearResults();
      return;
    }
    const reqId = ++requestIdRef.current;
    setData(null);
    setLoading(true);
    setError(null);
    try {
      const res = await apiClient.runBenchmark({
        qubit_sizes: selectedSizes,
        include_empirical: empiricalFlag,
        shots,
      });
      if (reqId !== requestIdRef.current) return;
      setData(res);
      if (empiricalFlag) {
        const maxReduction = Math.max(...res.rows.map((r) => r.dj_query_reduction));
        onRecordHistory(
          "Benchmarks",
          `n=[${selectedSizes.join(",")}], shots=${shots}`,
          `Max DJ reduction=${maxReduction} queries`,
          1
        );
      }
    } catch (err) {
      if (reqId !== requestIdRef.current) return;
      setData(null);
      setError(err instanceof Error ? err.message : "Benchmark failed.");
    } finally {
      if (reqId === requestIdRef.current) {
        setLoading(false);
      }
    }
  };

  useEffect(() => {
    void runBench(false);
    return () => {
      requestIdRef.current += 1;
    };
  }, []);

  const maxRow = data?.rows[data.rows.length - 1];

  return (
    <div className="lab-split">
      <aside className="lab-controls">
        <h1 className="lab-title">Benchmarks</h1>
        <p className="lab-desc">Compare deterministic classical query growth against single-query quantum solvers.</p>

        <div className="field-group">
          <label className="field-label">Qubit counts</label>
          <div style={{ display: "flex", flexWrap: "wrap", gap: "0.35rem" }}>
            {Array.from({ length: 11 }, (_, idx) => idx + 2).map((n) => (
              <button
                key={n}
                type="button"
                className={`subtab-btn ${selectedSizes.includes(n) ? "active" : ""}`}
                style={{ padding: "0.35rem 0.6rem", fontSize: "0.8rem" }}
                onClick={() => toggleSize(n)}
              >
                {n}
              </button>
            ))}
          </div>
        </div>

        <div className="field-group">
          <label className="field-label" htmlFor="bm-shots">Shots (empirical check)</label>
          <select
            id="bm-shots"
            className="select"
            value={shots}
            onChange={(e) => {
              clearResults();
              setShots(Number(e.target.value));
            }}
          >
            {[128, 512, 1024, 2048].map((s) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
        </div>

        <label style={{ display: "flex", gap: "0.45rem", fontSize: "0.82rem", color: "var(--ink-secondary)", marginBottom: "1rem", cursor: "pointer" }}>
          <input
            type="checkbox"
            checked={includeEmpirical}
            onChange={(e) => {
              clearResults();
              setIncludeEmpirical(e.target.checked);
            }}
          />
          <span>Run live classical &amp; Qiskit empirical check</span>
        </label>

        {selectedSizes.length === 0 ? (
          <div className="alert alert-error">Select at least one qubit count to run the benchmark.</div>
        ) : null}

        <button type="button" className="btn btn-primary" style={{ width: "100%" }} disabled={selectedSizes.length === 0 || loading} onClick={() => void runBench(includeEmpirical)}>
          {loading ? "Running..." : "Run benchmark"}
        </button>
      </aside>

      <section className="lab-workspace">
        {error ? <div className="alert alert-error">{error}</div> : null}
        {loading ? <div className="alert alert-info">Running benchmark...</div> : null}
        {!data && !loading && !error && selectedSizes.length > 0 ? (
          <div className="alert alert-info">Parameters changed. Click <strong>Run benchmark</strong> to compute updated results.</div>
        ) : null}

        {data && maxRow ? (
          <>
            <KpiStrip
              items={[
                { label: "Max qubits", value: String(maxRow.n_qubits), sub: `2^${maxRow.n_qubits} = ${(1 << maxRow.n_qubits).toLocaleString()} states` },
                { label: "DJ classical worst case", value: maxRow.dj_classical_queries.toLocaleString(), sub: "2^(n-1) + 1" },
                { label: "BV classical queries", value: String(maxRow.bv_classical_queries), sub: "Linear O(n)" },
                { label: "Quantum oracle queries", value: "1", sub: "Constant O(1)" },
              ]}
            />

            <p style={{ margin: "0 0 1rem", fontSize: "0.86rem", color: "var(--ink-secondary)", lineHeight: 1.5 }}>
              One <strong>oracle query</strong> is a single coherent invocation of <code>U_f</code> per circuit execution
              (distinct from repeated measurement <strong>shots</strong> and classical statevector simulation runtime).
            </p>

            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "0.5rem", marginBottom: "0.65rem" }}>
              <div className="subtab-bar" style={{ marginBottom: 0 }}>
                {CHART_TABS.map((tab) => (
                  <button
                    key={tab.key}
                    type="button"
                    className={`subtab-btn ${activeChart === tab.key ? "active" : ""}`}
                    onClick={() => setActiveChart(tab.key)}
                  >
                    {tab.label}
                  </button>
                ))}
              </div>
              <div style={{ display: "flex", gap: "0.5rem" }}>
                <button type="button" className="btn btn-secondary" onClick={() => downloadBase64Png(data.charts_png_base64[activeChart], activeChart)}>
                  <Download size={14} /> PNG
                </button>
                <button type="button" className="btn btn-secondary" onClick={() => downloadTextFile(data.csv_content, "benchmark_results.csv")}>
                  <Download size={14} /> CSV
                </button>
              </div>
            </div>

            <InteractiveComplexityChart rows={data.rows} chartKey={activeChart} />

            <div className="table-wrap" style={{ marginTop: "1.1rem" }}>
              <table>
                <thead>
                  <tr>
                    <th>n</th>
                    <th>DJ Classical</th>
                    <th>DJ Quantum</th>
                    <th>DJ Saved</th>
                    <th>BV Classical</th>
                    <th>BV Quantum</th>
                    <th>BV Saved</th>
                    {data.include_empirical ? <th>DJ Sim (ms)</th> : null}
                  </tr>
                </thead>
                <tbody>
                  {data.rows.map((row) => (
                    <tr key={row.n_qubits}>
                      <td className="mono">{row.n_qubits}</td>
                      <td className="mono">{row.dj_classical_queries.toLocaleString()}</td>
                      <td className="mono" style={{ color: "var(--pine)", fontWeight: 700 }}>{row.dj_quantum_queries}</td>
                      <td className="mono">{row.dj_query_reduction.toLocaleString()}</td>
                      <td className="mono">{row.bv_classical_queries}</td>
                      <td className="mono" style={{ color: "var(--pine)", fontWeight: 700 }}>{row.bv_quantum_queries}</td>
                      <td className="mono">{row.bv_query_reduction}</td>
                      {data.include_empirical ? <td className="mono">{row.dj_quantum_sim_wall_ms?.toFixed(2)}</td> : null}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        ) : null}
      </section>
    </div>
  );
};
