import React, { useEffect, useRef, useState } from "react";
import { Download } from "lucide-react";
import { apiClient, downloadBase64Png } from "../api/client";
import { InteractiveCircuitSvg } from "../components/CircuitViewer";
import { KpiStrip } from "../components/KpiCard";
import type { OraclePreviewResponse } from "../types/quantum";

export const OracleGeneratorPage: React.FC = () => {
  const [algorithm, setAlgorithm] = useState<"Deutsch-Jozsa" | "Bernstein-Vazirani">("Deutsch-Jozsa");
  const [nQubits, setNQubits] = useState<number>(4);
  const [djCase, setDjCase] = useState<string>("balanced");
  const [useXWrapping, setUseXWrapping] = useState<boolean>(true);
  const [seed, setSeed] = useState<number>(42);
  const [secretS, setSecretS] = useState<string>("101101");
  const [preview, setPreview] = useState<OraclePreviewResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const requestIdRef = useRef<number>(0);

  const loadPreview = async (isActive?: () => boolean) => {
    const reqId = ++requestIdRef.current;
    setPreview(null);
    setError(null);
    setLoading(true);
    try {
      const res = await apiClient.previewOracle({
        algorithm,
        n: nQubits,
        dj_case: djCase,
        use_x_wrapping: useXWrapping,
        seed,
        secret_s: secretS,
      });
      if ((isActive && !isActive()) || reqId !== requestIdRef.current) return;
      setPreview(res);
    } catch (err) {
      if ((isActive && !isActive()) || reqId !== requestIdRef.current) return;
      setPreview(null);
      setError(err instanceof Error ? err.message : "Failed to construct oracle.");
    } finally {
      if ((!isActive || isActive()) && reqId === requestIdRef.current) {
        setLoading(false);
      }
    }
  };

  useEffect(() => {
    let active = true;
    void loadPreview(() => active);
    return () => {
      active = false;
    };
  }, [algorithm, nQubits, djCase, useXWrapping, seed, secretS]);

  return (
    <div className="lab-split">
      <aside className="lab-controls">
        <h1 className="lab-title">Oracle generator</h1>
        <p className="lab-desc">Inspect reversible Uf |x⟩|y⟩ = |x⟩|y ⊕ f(x)⟩ gates built via .to_gate().</p>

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
              <label className="field-label" htmlFor="og-n">Input qubits (2–12)</label>
              <input id="og-n" type="number" className="input" min={2} max={12} value={nQubits} onChange={(e) => setNQubits(Math.min(12, Math.max(2, Number(e.target.value) || 2)))} />
            </div>
            <div className="field-group">
              <label className="field-label" htmlFor="og-case">Oracle type</label>
              <select id="og-case" className="select" value={djCase} onChange={(e) => setDjCase(e.target.value)}>
                <option value="balanced">Balanced</option>
                <option value="constant_0">Constant 0</option>
                <option value="constant_1">Constant 1</option>
              </select>
            </div>
            {djCase === "balanced" ? (
              <>
                <div className="field-group">
                  <label className="field-label" htmlFor="og-seed">Mask seed</label>
                  <input id="og-seed" type="number" className="input" min={0} max={999999} value={seed} disabled={!useXWrapping} onChange={(e) => setSeed(Number(e.target.value) || 0)} />
                </div>
                <label style={{ display: "flex", gap: "0.45rem", fontSize: "0.82rem", color: "var(--ink-secondary)", marginBottom: "1rem", cursor: "pointer" }}>
                  <input type="checkbox" checked={useXWrapping} onChange={(e) => setUseXWrapping(e.target.checked)} />
                  <span>Enable nonzero mask X-wrapping</span>
                </label>
              </>
            ) : null}
          </>
        ) : (
          <div className="field-group">
            <label className="field-label" htmlFor="og-secret">Secret string (2–12 bits)</label>
            <input id="og-secret" className="input" maxLength={12} value={secretS} onChange={(e) => setSecretS(e.target.value)} />
          </div>
        )}

        <button type="button" className="btn btn-primary" style={{ width: "100%" }} disabled={loading} onClick={() => void loadPreview()}>
          {loading ? "Building..." : "Rebuild oracle"}
        </button>
      </aside>

      <section className="lab-workspace">
        {error ? <div className="alert alert-error">{error}</div> : null}
        {loading ? <div className="alert alert-info">Building oracle preview...</div> : null}

        {preview ? (
          <>
            <KpiStrip
              items={[
                {
                  label: preview.algorithm === "Deutsch-Jozsa" ? "Oracle type" : "Secret string",
                  value: preview.algorithm === "Deutsch-Jozsa" ? (preview.oracle_type ?? "") : (preview.secret_s ?? ""),
                  sub: preview.algorithm === "Bernstein-Vazirani" ? `Reversed: ${preview.reversed_secret}` : `${preview.n_qubits} input qubits`,
                },
                { label: "Gate count", value: String(preview.gate_count), sub: `CX: ${preview.cx_count}` },
                { label: "Oracle depth", value: String(preview.depth), sub: `Total qubits: ${preview.total_qubits}` },
                {
                  label: preview.algorithm === "Deutsch-Jozsa" ? "Mask" : "CX gates",
                  value: preview.algorithm === "Deutsch-Jozsa" ? (preview.mask ?? "N/A") : String(preview.cx_count),
                },
              ]}
            />

            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.75rem" }}>
              <h3 style={{ margin: 0, fontSize: "1.02rem" }}>Oracle subcircuit</h3>
              <button type="button" className="btn btn-secondary" onClick={() => downloadBase64Png(preview.oracle_png_base64, `oracle_${algorithm.toLowerCase()}.png`)}>
                <Download size={14} /> PNG
              </button>
            </div>

            <InteractiveCircuitSvg ops={preview.circuit_ops} totalQubits={preview.total_qubits} />

            <div className="grid-2" style={{ marginTop: "1.15rem" }}>
              <div>
                <h4 style={{ margin: "0 0 0.5rem" }}>ASCII circuit</h4>
                <pre className="pre-box mono" style={{ margin: 0 }}>{preview.ascii_circuit}</pre>
              </div>
              <div>
                <h4 style={{ margin: "0 0 0.5rem" }}>Reversible truth table</h4>
                {preview.truth_table ? (
                  <div className="table-wrap" style={{ maxHeight: 300, overflowY: "auto" }}>
                    <table>
                      <thead>
                        <tr>
                          {Object.keys(preview.truth_table[0]).map((col) => (
                            <th key={col}>{col}</th>
                          ))}
                        </tr>
                      </thead>
                      <tbody>
                        {preview.truth_table.map((row, idx) => (
                          <tr key={idx}>
                            {Object.values(row).map((val, j) => (
                              <td key={j} className="mono">{String(val)}</td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <div className="alert alert-info">Truth-table preview is shown for n &le; 4 (up to 16 rows).</div>
                )}
              </div>
            </div>
          </>
        ) : null}
      </section>
    </div>
  );
};
