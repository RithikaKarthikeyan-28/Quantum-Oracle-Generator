import React, { useEffect, useMemo, useRef, useState } from "react";
import { Download } from "lucide-react";
import { apiClient, downloadBase64Png, downloadTextFile } from "../api/client";
import { HorizontalComparisonBars } from "../components/HorizontalComparisonBars";
import { KpiStrip } from "../components/KpiCard";
import type { NoiseRunResponse } from "../types/quantum";

interface NoiseLabPageProps {
  onRecordHistory: (module: string, config: string, outcome: string, queries: number) => void;
}

export const NoiseLabPage: React.FC<NoiseLabPageProps> = ({ onRecordHistory }) => {
  const [secretS, setSecretS] = useState<string>("11111111");
  const [cxErrorPct, setCxErrorPct] = useState<number>(2.0);
  const [shots, setShots] = useState<number>(2048);
  const [seed, setSeed] = useState<number>(42);
  const [runBatchMv, setRunBatchMv] = useState<boolean>(true);
  const [activeTab, setActiveTab] = useState<"comparison" | "hamming" | "majority">("comparison");
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<NoiseRunResponse | null>(null);
  const requestIdRef = useRef<number>(0);

  const secretError = useMemo(() => {
    const clean = secretS.trim();
    if (!clean || /[^01]/.test(clean) || clean.length < 2 || clean.length > 12) {
      return "Secret must be a 2–12 bit binary string.";
    }
    return null;
  }, [secretS]);

  const clearResults = () => {
    requestIdRef.current += 1;
    setResult(null);
    setError(null);
    setLoading(false);
  };

  const executeNoise = async (
    record = true,
    override?: { s: string; ratePct: number; sh: number; sd: number }
  ) => {
    const s = (override?.s ?? secretS).trim();
    if (!s || /[^01]/.test(s) || s.length < 2 || s.length > 12) {
      clearResults();
      return;
    }
    const ratePct = override?.ratePct ?? cxErrorPct;
    const sh = override?.sh ?? shots;
    const sd = override?.sd ?? seed;
    const reqId = ++requestIdRef.current;

    setResult(null);
    setLoading(true);
    setError(null);
    try {
      const res = await apiClient.runNoiseExperiment({
        secret_s: s,
        cx_error_rate: ratePct / 100.0,
        shots: sh,
        seed: sd,
        run_batch_mv: runBatchMv,
      });
      if (reqId !== requestIdRef.current) return;
      setResult(res);
      if (record) {
        onRecordHistory(
          "Noise lab",
          `s=${res.secret_s}, CX=${ratePct.toFixed(2)}%, shots=${res.shots}`,
          `Exact=${(res.exact_recovery_probability * 100).toFixed(1)}%, mean d=${res.mean_hamming_distance.toFixed(2)}`,
          1
        );
      }
    } catch (err) {
      if (reqId !== requestIdRef.current) return;
      setResult(null);
      setError(err instanceof Error ? err.message : "Noisy simulation failed.");
    } finally {
      if (reqId === requestIdRef.current) {
        setLoading(false);
      }
    }
  };

  useEffect(() => {
    void executeNoise(false);
    return () => {
      requestIdRef.current += 1;
    };
  }, []);

  const loadPreset = () => {
    setSecretS("11111111");
    setCxErrorPct(2.0);
    setShots(2048);
    setSeed(42);
    setRunBatchMv(true);
    void executeNoise(true, { s: "11111111", ratePct: 2.0, sh: 2048, sd: 42 });
  };

  return (
    <div className="lab-split">
      <aside className="lab-controls">
        <h1 className="lab-title">Noise lab</h1>

        <button type="button" className="btn btn-secondary" style={{ width: "100%", marginBottom: "1rem" }} onClick={loadPreset}>
          Load official preset
        </button>

        <div className="field-group">
          <label className="field-label" htmlFor="noise-secret">
            Secret string
          </label>
          <input
            id="noise-secret"
            className="input"
            maxLength={12}
            value={secretS}
            onChange={(e) => {
              clearResults();
              setSecretS(e.target.value);
            }}
          />
        </div>

        <div className="field-group">
          <label className="field-label" htmlFor="noise-cx">
            CX error rate (%)
          </label>
          <input
            id="noise-cx"
            type="number"
            className="input"
            min={0}
            max={20}
            step={0.25}
            value={cxErrorPct.toFixed(2)}
            onChange={(e) => {
              clearResults();
              setCxErrorPct(Math.min(20, Math.max(0, Number(e.target.value) || 0)));
            }}
          />
        </div>

        <div className="field-group">
          <label className="field-label" htmlFor="noise-shots">
            Shots
          </label>
          <input
            id="noise-shots"
            type="number"
            className="input"
            min={64}
            max={16384}
            step={64}
            value={shots}
            onChange={(e) => {
              clearResults();
              setShots(Math.min(16384, Math.max(64, Number(e.target.value) || 2048)));
            }}
          />
        </div>

        <div className="field-group">
          <label className="field-label" htmlFor="noise-seed">
            Seed
          </label>
          <input
            id="noise-seed"
            type="number"
            className="input"
            min={0}
            max={999999}
            value={seed}
            onChange={(e) => {
              clearResults();
              setSeed(Number(e.target.value) || 0);
            }}
          />
        </div>

        <label style={{ display: "flex", gap: "0.45rem", fontSize: "0.82rem", color: "var(--ink-secondary)", marginBottom: "1rem", cursor: "pointer" }}>
          <input
            type="checkbox"
            checked={runBatchMv}
            onChange={(e) => {
              clearResults();
              setRunBatchMv(e.target.checked);
            }}
          />
          <span>Run 15-batch majority vote</span>
        </label>

        {secretError ? <div className="alert alert-error">{secretError}</div> : null}

        <button
          type="button"
          className="btn btn-primary"
          style={{ width: "100%" }}
          disabled={Boolean(secretError) || loading}
          onClick={() => void executeNoise(true)}
        >
          {loading ? "Simulating..." : "Run noisy simulation"}
        </button>
      </aside>

      <section className="lab-workspace">
        {error ? <div className="alert alert-error">{error}</div> : null}
        {loading ? <div className="alert alert-info">Running noisy AerSimulator simulation...</div> : null}
        {!result && !loading && !error && !secretError ? (
          <div className="alert alert-info">Parameters changed. Click <strong>Run noisy simulation</strong> to compute updated results.</div>
        ) : null}

        {result ? (
          <>
            <p style={{ margin: "0 0 0.75rem", fontSize: "0.88rem", color: "var(--ink-secondary)" }}>
              AerSimulator (CX depolarising {(result.cx_error_rate * 100).toFixed(2)}%, {result.shots} shots,{" "}
              {result.cx_gate_count} oracle CX gates, depth {result.circuit_depth}).
            </p>

            <KpiStrip
              items={[
                {
                  label: "Exact recovery",
                  value: `${(result.exact_recovery_probability * 100).toFixed(1)}%`,
                  sub: `${result.exact_recovery_count} / ${result.shots} shots`,
                },
                {
                  label: "Incorrect",
                  value: `${(result.incorrect_measurement_probability * 100).toFixed(1)}%`,
                },
                {
                  label: "Mean Hamming distance",
                  value: result.mean_hamming_distance.toFixed(2),
                },
                {
                  label: "Majority vote",
                  value: result.majority_vote.matches_secret ? "Match" : "Mismatch",
                  sub: result.majority_vote.recovered_secret,
                },
              ]}
            />

            <div className="subtab-bar">
              <button type="button" className={`subtab-btn ${activeTab === "comparison" ? "active" : ""}`} onClick={() => setActiveTab("comparison")}>
                Ideal vs noise
              </button>
              <button type="button" className={`subtab-btn ${activeTab === "hamming" ? "active" : ""}`} onClick={() => setActiveTab("hamming")}>
                Hamming errors
              </button>
              <button type="button" className={`subtab-btn ${activeTab === "majority" ? "active" : ""}`} onClick={() => setActiveTab("majority")}>
                Majority vote &amp; exports
              </button>
            </div>

            {activeTab === "comparison" ? (
              <HorizontalComparisonBars
                secretS={result.secret_s}
                idealCounts={result.ideal_counts}
                noisyCounts={result.noisy_counts}
                totalShots={result.shots}
              />
            ) : null}

            {activeTab === "hamming" ? (
              <div>
                <div className="grid-2" style={{ marginBottom: "1rem" }}>
                  <div className="paper-box">
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.6rem" }}>
                      <strong>Hamming-distance spectrum</strong>
                      <button type="button" className="btn btn-secondary" onClick={() => downloadBase64Png(result.hamming_png_base64, "noise_hamming_distance.png")}>
                        <Download size={14} /> PNG
                      </button>
                    </div>
                    <div className="mpl-frame">
                      <img src={`data:image/png;base64,${result.hamming_png_base64}`} alt="Hamming distance spectrum" />
                    </div>
                  </div>

                  <div className="paper-box">
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.6rem" }}>
                      <strong>Ideal vs noisy Matplotlib plot</strong>
                      <button type="button" className="btn btn-secondary" onClick={() => downloadBase64Png(result.comparison_png_base64, "noise_ideal_vs_noisy.png")}>
                        <Download size={14} /> PNG
                      </button>
                    </div>
                    <div className="mpl-frame">
                      <img src={`data:image/png;base64,${result.comparison_png_base64}`} alt="Ideal vs Noisy plot" />
                    </div>
                  </div>
                </div>

                {result.neighbour_errors.length > 0 ? (
                  <div className="table-wrap">
                    <table>
                      <thead>
                        <tr>
                          <th>Bitstring</th>
                          <th>Shots</th>
                          <th>Probability</th>
                          <th>Hamming distance</th>
                        </tr>
                      </thead>
                      <tbody>
                        {result.neighbour_errors.map((err) => (
                          <tr key={err.bitstring}>
                            <td className="mono">{err.bitstring}</td>
                            <td className="mono">{err.count}</td>
                            <td className="mono">{(err.probability * 100).toFixed(2)}%</td>
                            <td className="mono">{err.hamming_distance}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <div className="alert alert-success">Zero incorrect shots observed at this error rate.</div>
                )}
              </div>
            ) : null}

            {activeTab === "majority" ? (
              <div className="paper-box">
                <h3 style={{ marginTop: 0 }}>Majority-vote post-processing</h3>
                <ul style={{ lineHeight: 1.7, fontSize: "0.9rem" }}>
                  <li>
                    <strong>Bit-wise majority recovered:</strong> <code className="mono">{result.majority_vote.recovered_secret}</code> (
                    {result.majority_vote.matches_secret ? "Exact match" : "Mismatch"})
                  </li>
                  <li>
                    <strong>Minimum per-bit accuracy:</strong>{" "}
                    {(Math.min(...result.majority_vote.per_bit_correct_fraction) * 100).toFixed(2)}%
                  </li>
                  {result.batch_majority_vote ? (
                    <>
                      <li>
                        <strong>15-run batch modal majority:</strong>{" "}
                        <code className="mono">{result.batch_majority_vote.modal_majority_secret}</code> (
                        {result.batch_majority_vote.modal_majority_matches ? "Match" : "Mismatch"})
                      </li>
                      <li>
                        <strong>Single-run modal hit rate:</strong>{" "}
                        {(result.batch_majority_vote.single_run_exact_match_rate * 100).toFixed(1)}%
                      </li>
                    </>
                  ) : null}
                </ul>
                <p style={{ fontSize: "0.86rem", color: "var(--ink-secondary)", lineHeight: 1.55 }}>
                  Majority voting improves recovery when stochastic bit errors remain below 50% per position, but fails
                  under systematic bias (&ge;50%) or strong ancilla-correlated multi-bit errors, and sacrifices single-shot efficiency.
                </p>
                <button type="button" className="btn btn-secondary" onClick={() => downloadTextFile(result.csv_content, `noise_bv_${result.secret_s}.csv`)}>
                  <Download size={14} /> Download full noisy CSV
                </button>
              </div>
            ) : null}
          </>
        ) : null}
      </section>
    </div>
  );
};
