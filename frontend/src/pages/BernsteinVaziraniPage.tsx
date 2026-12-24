import React, { useEffect, useMemo, useRef, useState } from "react";
import { apiClient } from "../api/client";
import { CircuitViewer } from "../components/CircuitViewer";
import { EducationalPanel } from "../components/EducationalPanel";
import { HistogramChart } from "../components/HistogramChart";
import { KpiStrip } from "../components/KpiCard";
import type { BVRunResponse } from "../types/quantum";

interface BernsteinVaziraniPageProps {
  onRecordHistory: (module: string, config: string, outcome: string, queries: number) => void;
}

function validateSecret(secret: string): string | null {
  const cleaned = secret.trim();
  if (!cleaned) return "Secret string cannot be empty.";
  if (/[^01]/.test(cleaned)) return "Only binary characters '0' and '1' are allowed.";
  if (cleaned.length < 2 || cleaned.length > 12) return "Secret length must be between 2 and 12 bits.";
  return null;
}

export const BernsteinVaziraniPage: React.FC<BernsteinVaziraniPageProps> = ({ onRecordHistory }) => {
  const [secretInput, setSecretInput] = useState<string>("101101");
  const [randomLength, setRandomLength] = useState<number>(6);
  const [shots, setShots] = useState<number>(1024);
  const [activeTab, setActiveTab] = useState<"results" | "gates" | "theory">("results");
  const [loading, setLoading] = useState<boolean>(false);
  const [apiError, setApiError] = useState<string | null>(null);
  const [result, setResult] = useState<BVRunResponse | null>(null);
  const requestIdRef = useRef<number>(0);

  const validationError = useMemo(() => validateSecret(secretInput), [secretInput]);

  const clearResults = () => {
    requestIdRef.current += 1;
    setResult(null);
    setApiError(null);
    setLoading(false);
  };

  const execute = async (record = true, overrideSecret?: string, overrideShots?: number) => {
    const targetSecret = (overrideSecret ?? secretInput).trim();
    if (validateSecret(targetSecret)) {
      clearResults();
      return;
    }
    const targetShots = overrideShots ?? shots;
    const reqId = ++requestIdRef.current;
    setResult(null);
    setLoading(true);
    setApiError(null);
    try {
      const data = await apiClient.runBernsteinVazirani({
        secret_s: targetSecret,
        shots: targetShots,
      });
      if (reqId !== requestIdRef.current) return;
      setResult(data);
      if (record) {
        onRecordHistory(
          "Bernstein–Vazirani",
          `s=${data.entered_secret}, shots=${data.shots}`,
          `Recovered ${data.recovered_secret} (Match=${data.exact_match})`,
          data.oracle_queries
        );
      }
    } catch (err) {
      if (reqId !== requestIdRef.current) return;
      setResult(null);
      setApiError(err instanceof Error ? err.message : "Execution failed.");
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

  const handleGenerateRandom = async () => {
    const reqId = ++requestIdRef.current;
    setResult(null);
    setApiError(null);
    try {
      const data = await apiClient.getRandomSecret(randomLength);
      if (reqId !== requestIdRef.current) return;
      setSecretInput(data.secret_s);
      setApiError(null);
    } catch (err) {
      if (reqId !== requestIdRef.current) return;
      setApiError(err instanceof Error ? err.message : "Failed to generate random secret.");
    }
  };

  return (
    <div className="lab-split">
      <aside className="lab-controls">
        <h1 className="lab-title">Bernstein–Vazirani</h1>
        <p className="lab-desc">Recover a hidden n-bit secret string from f(x) = s · x mod 2 in one query.</p>

        <div className="field-group">
          <label className="field-label" htmlFor="bv-secret">
            Secret string (2–12 bits)
          </label>
          <input
            id="bv-secret"
            type="text"
            className="input"
            maxLength={12}
            value={secretInput}
            onChange={(e) => {
              clearResults();
              setSecretInput(e.target.value);
            }}
          />
        </div>

        <div className="field-group">
          <label className="field-label" htmlFor="bv-shots">
            Shots (use 1 for single-shot demo)
          </label>
          <select
            id="bv-shots"
            className="select"
            value={shots}
            onChange={(e) => {
              clearResults();
              setShots(Number(e.target.value));
            }}
          >
            {[1, 64, 256, 1024, 2048].map((s) => (
              <option key={s} value={s}>{s === 1 ? "1 (single-shot)" : s}</option>
            ))}
          </select>
        </div>

        <div className="field-group">
          <label className="field-label" htmlFor="bv-rand-len">
            Random secret length: <span className="mono">{randomLength}</span>
          </label>
          <input id="bv-rand-len" type="range" min={2} max={12} value={randomLength} onChange={(e) => setRandomLength(Number(e.target.value))} />
          <button type="button" className="btn btn-secondary" style={{ width: "100%", marginTop: "0.45rem" }} onClick={handleGenerateRandom}>
            Random secret
          </button>
        </div>

        {validationError ? <div className="alert alert-error">{validationError}</div> : null}

        <button
          type="button"
          className="btn btn-primary"
          style={{ width: "100%" }}
          disabled={Boolean(validationError) || loading}
          onClick={() => void execute(true)}
        >
          {loading ? "Running..." : "Run circuit"}
        </button>
      </aside>

      <section className="lab-workspace">
        {apiError ? <div className="alert alert-error">{apiError}</div> : null}
        {loading ? <div className="alert alert-info">Running Bernstein–Vazirani simulation...</div> : null}
        {!result && !loading && !apiError && !validationError ? (
          <div className="alert alert-info">Parameters changed. Click <strong>Run circuit</strong> to compute updated results.</div>
        ) : null}

        {result ? (
          <>
            <div className={`result-banner ${result.exact_match ? "" : "error"}`}>
              <span className="result-banner-title">Recovered: {result.recovered_secret}</span>
              <span className="result-banner-meta mono">
                {result.exact_match ? "Exact match" : `Expected ${result.entered_secret}`} &bull; P ={" "}
                {(result.recovery_probability * 100).toFixed(1)}%
              </span>
            </div>

            <KpiStrip
              items={[
                { label: "Quantum queries", value: String(result.oracle_queries) },
                { label: "Classical queries", value: String(result.classical.queries_used) },
                { label: "Oracle CX gates", value: String(result.oracle.cx_count) },
                { label: "Circuit depth", value: String(result.depth) },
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
                  opsHigh={result.circuit_ops_high}
                  opsDecomposed={result.circuit_ops_decomposed}
                  totalQubits={result.metrics.total_qubits}
                  metrics={result.metrics}
                  asciiHigh={result.ascii_high}
                  asciiDecomposed={result.ascii_decomposed}
                  pngHighBase64={result.circuit_png_base64}
                  pngDecomposedBase64={result.decomposed_circuit_png_base64}
                  filenamePrefix={`bv_${result.entered_secret}`}
                  showControlsToolbar={false}
                  forceDecomposed={false}
                />
                <HistogramChart
                  counts={result.counts}
                  title={`Measurement distribution (s=${result.entered_secret}, shots=${result.shots})`}
                  highlightBitstring={result.entered_secret}
                  pngBase64={result.histogram_png_base64}
                  csvContent={result.counts_csv}
                  filenamePrefix={`bv_${result.entered_secret}`}
                />
              </>
            ) : null}

            {activeTab === "gates" ? (
              <>
                <div className="alert alert-info mono">
                  Entered: {result.oracle.secret_s} &bull; Reversed for Qiskit little-endian: {result.oracle.reversed_secret} &bull; CX gates: {result.oracle.cx_count}
                </div>
                <CircuitViewer
                  opsHigh={result.circuit_ops_high}
                  opsDecomposed={result.circuit_ops_decomposed}
                  totalQubits={result.metrics.total_qubits}
                  metrics={result.metrics}
                  asciiHigh={result.ascii_high}
                  asciiDecomposed={result.ascii_decomposed}
                  pngHighBase64={result.circuit_png_base64}
                  pngDecomposedBase64={result.decomposed_circuit_png_base64}
                  filenamePrefix={`bv_${result.entered_secret}`}
                  showControlsToolbar
                  forceDecomposed
                />
              </>
            ) : null}

            {activeTab === "theory" ? <EducationalPanel algorithm="Bernstein-Vazirani" /> : null}
          </>
        ) : null}
      </section>
    </div>
  );
};
