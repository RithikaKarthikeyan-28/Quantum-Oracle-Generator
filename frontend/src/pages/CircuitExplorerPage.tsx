import React, { useEffect, useState } from "react";
import { apiClient } from "../api/client";
import { CircuitStepper } from "../components/CircuitStepper";
import { CircuitViewer } from "../components/CircuitViewer";
import { EducationalPanel } from "../components/EducationalPanel";
import { KpiStrip } from "../components/KpiCard";
import type { CircuitTraceResponse, ExplorerResponse } from "../types/quantum";

export const CircuitExplorerPage: React.FC = () => {
  const [algorithm, setAlgorithm] = useState<"Deutsch-Jozsa" | "Bernstein-Vazirani">("Deutsch-Jozsa");
  const [nQubits, setNQubits] = useState<number>(4);
  const [djCase, setDjCase] = useState<string>("balanced");
  const [secretS, setSecretS] = useState<string>("101101");
  const [activeView, setActiveView] = useState<"architecture" | "stepper">("architecture");
  const [data, setData] = useState<ExplorerResponse | null>(null);
  const [trace, setTrace] = useState<CircuitTraceResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    const load = async () => {
      setData(null);
      setTrace(null);
      setError(null);
      setLoading(true);
      try {
        const body = {
          algorithm,
          n: nQubits,
          dj_case: djCase,
          secret_s: secretS,
        };
        const [res, traceRes] = await Promise.all([
          apiClient.exploreCircuit(body),
          apiClient.getCircuitTrace(body),
        ]);
        if (active) {
          setData(res);
          setTrace(traceRes);
        }
      } catch (err) {
        if (active) {
          setData(null);
          setTrace(null);
          setError(err instanceof Error ? err.message : "Failed to load circuit.");
        }
      } finally {
        if (active) setLoading(false);
      }
    };
    void load();
    return () => {
      active = false;
    };
  }, [algorithm, nQubits, djCase, secretS]);

  return (
    <div className="lab-split">
      <aside className="lab-controls">
        <h1 className="lab-title">Circuits</h1>
        <p className="lab-desc">Inspect all five architectural layers, gate statistics, and mathematical proofs.</p>

        <div className="subtab-bar">
          <button type="button" className={`subtab-btn ${algorithm === "Deutsch-Jozsa" ? "active" : ""}`} onClick={() => setAlgorithm("Deutsch-Jozsa")}>
            Deutsch–Jozsa
          </button>
          <button type="button" className={`subtab-btn ${algorithm === "Bernstein-Vazirani" ? "active" : ""}`} onClick={() => setAlgorithm("Bernstein-Vazirani")}>
            Bernstein–Vazirani
          </button>
        </div>

        {algorithm === "Deutsch-Jozsa" ? (
          <>
            <div className="field-group">
              <label className="field-label" htmlFor="ce-n">Input qubits (2–12)</label>
              <input id="ce-n" type="number" className="input" min={2} max={12} value={nQubits} onChange={(e) => setNQubits(Math.min(12, Math.max(2, Number(e.target.value) || 2)))} />
            </div>
            <div className="field-group">
              <label className="field-label" htmlFor="ce-case">Oracle case</label>
              <select id="ce-case" className="select" value={djCase} onChange={(e) => setDjCase(e.target.value)}>
                <option value="balanced">Balanced</option>
                <option value="constant_0">Constant 0</option>
                <option value="constant_1">Constant 1</option>
              </select>
            </div>
          </>
        ) : (
          <div className="field-group">
            <label className="field-label" htmlFor="ce-secret">Secret string (2–12 bits)</label>
            <input id="ce-secret" className="input" maxLength={12} value={secretS} onChange={(e) => setSecretS(e.target.value)} />
          </div>
        )}
      </aside>

      <section className="lab-workspace">
        {error ? <div className="alert alert-error">{error}</div> : null}
        {loading ? <div className="alert alert-info">Loading circuit...</div> : null}

        {data ? (
          <>
            <KpiStrip
              items={[
                { label: "Total qubits", value: String(data.metrics.total_qubits), sub: `${data.metrics.n_input_qubits} input + 1 ancilla` },
                { label: "Classical bits", value: String(data.metrics.classical_bits) },
                { label: "Decomposed depth", value: String(data.metrics.decomposed_depth) },
                { label: "Oracle queries", value: String(data.metrics.oracle_queries), sub: `${data.oracle_gate_count} oracle ops` },
              ]}
            />

            <div className="subtab-bar">
              <button
                type="button"
                className={`subtab-btn ${activeView === "architecture" ? "active" : ""}`}
                onClick={() => setActiveView("architecture")}
              >
                Architecture &amp; Gates
              </button>
              <button
                type="button"
                className={`subtab-btn ${activeView === "stepper" ? "active" : ""}`}
                onClick={() => setActiveView("stepper")}
              >
                Step-by-Step &amp; Bloch Sphere
              </button>
            </div>

            {activeView === "architecture" ? (
              <>
                <CircuitViewer
                  opsHigh={data.circuit_ops_high}
                  opsDecomposed={data.circuit_ops_decomposed}
                  totalQubits={data.metrics.total_qubits}
                  metrics={data.metrics}
                  asciiHigh={data.ascii_high}
                  asciiDecomposed={data.ascii_decomposed}
                  pngHighBase64={data.circuit_png_base64}
                  pngDecomposedBase64={data.decomposed_circuit_png_base64}
                  filenamePrefix={`explorer_${algorithm.toLowerCase()}`}
                  showControlsToolbar
                />

                <h3 style={{ margin: "1.4rem 0 0.7rem" }}>Step-by-step quantum explanation</h3>
                <EducationalPanel algorithm={algorithm} />
              </>
            ) : trace ? (
              <CircuitStepper trace={trace} />
            ) : null}
          </>
        ) : null}
      </section>
    </div>
  );
};
