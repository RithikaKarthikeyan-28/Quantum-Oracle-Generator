import React from "react";
import type { BenchmarkRow } from "../types/quantum";

interface ComplexityChartsProps {
  rows: BenchmarkRow[];
  chartKey:
    | "dj_exponential_growth.png"
    | "bv_linear_growth.png"
    | "classical_vs_quantum_comparison.png"
    | "quantum_query_constancy.png"
    | "combined_complexity_comparison.png";
}

export const InteractiveComplexityChart: React.FC<ComplexityChartsProps> = ({ rows, chartKey }) => {
  const w = 720;
  const h = 320;
  const padL = 64;
  const padR = 28;
  const padT = 30;
  const padB = 46;
  const innerW = w - padL - padR;
  const innerH = h - padT - padB;
  const baseLine = padT + innerH;

  const nVals = rows.map((r) => r.n_qubits);
  const xForIndex = (i: number) =>
    rows.length <= 1 ? padL + innerW / 2 : padL + (i / (rows.length - 1)) * innerW;

  const isLog =
    chartKey === "dj_exponential_growth.png" ||
    chartKey === "classical_vs_quantum_comparison.png" ||
    chartKey === "combined_complexity_comparison.png";

  const maxClassical = Math.max(...rows.map((r) => r.dj_classical_queries), 2);
  const maxBv = Math.max(...rows.map((r) => r.bv_classical_queries), 2);

  const yPos = (val: number, maxVal: number, useLog: boolean) => {
    if (useLog) {
      const logMax = Math.log10(Math.max(10, maxVal * 1.4));
      const logVal = Math.log10(Math.max(1, val));
      return padT + innerH - (logVal / logMax) * innerH;
    }
    return padT + innerH - (val / Math.max(2, maxVal * 1.15)) * innerH;
  };

  const buildPath = (vals: number[], maxVal: number, useLog: boolean) =>
    vals.map((v, i) => `${i === 0 ? "M" : "L"} ${xForIndex(i).toFixed(1)} ${yPos(v, maxVal, useLog).toFixed(1)}`).join(" ");

  const buildAreaPath = (vals: number[], maxVal: number, useLog: boolean) => {
    if (vals.length === 0) return "";
    const line = buildPath(vals, maxVal, useLog);
    const lastX = xForIndex(vals.length - 1).toFixed(1);
    const firstX = xForIndex(0).toFixed(1);
    return `${line} L ${lastX} ${baseLine.toFixed(1)} L ${firstX} ${baseLine.toFixed(1)} Z`;
  };

  const djMax = maxClassical;
  const linearMax = chartKey === "quantum_query_constancy.png" ? 2 : maxBv;

  const gridTicks = isLog
    ? [1, 10, 100, 1000, 2049].filter((t) => t <= djMax * 1.4)
    : chartKey === "quantum_query_constancy.png"
      ? [0, 1, 2]
      : [0, Math.round(linearMax * 0.25), Math.round(linearMax * 0.5), Math.round(linearMax * 0.75), linearMax];

  return (
    <div className="paper-box" style={{ padding: "1rem" }}>
      <svg viewBox={`0 0 ${w} ${h}`} width="100%" role="img" aria-label={`Complexity chart ${chartKey}`}>
        <defs>
          <linearGradient id="area-coral" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="rgba(248, 113, 113, 0.26)" />
            <stop offset="100%" stopColor="rgba(248, 113, 113, 0.0)" />
          </linearGradient>
          <linearGradient id="area-blue" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="rgba(56, 189, 248, 0.22)" />
            <stop offset="100%" stopColor="rgba(56, 189, 248, 0.0)" />
          </linearGradient>
          <linearGradient id="area-emerald" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="rgba(16, 224, 168, 0.2)" />
            <stop offset="100%" stopColor="rgba(16, 224, 168, 0.0)" />
          </linearGradient>
        </defs>

        {gridTicks.map((tick) => {
          const y = yPos(tick, isLog ? djMax : linearMax, isLog);
          return (
            <g key={tick}>
              <line x1={padL} y1={y} x2={w - padR} y2={y} stroke="rgba(56, 189, 248, 0.12)" strokeDasharray="4 4" />
              <text x={padL - 8} y={y + 4} textAnchor="end" fill="#6E94AB" fontSize="10.5" fontFamily="IBM Plex Mono, monospace">
                {tick}
              </text>
            </g>
          );
        })}

        {nVals.map((n, i) => (
          <text
            key={n}
            x={xForIndex(i)}
            y={h - 14}
            textAnchor="middle"
            fill="#95B8CC"
            fontSize="11"
            fontFamily="IBM Plex Mono, monospace"
          >
            n={n}
          </text>
        ))}

        {chartKey === "dj_exponential_growth.png" ? (
          <>
            <path d={buildAreaPath(rows.map((r) => r.dj_classical_queries), djMax, true)} fill="url(#area-coral)" />
            <path d={buildPath(rows.map((r) => r.dj_classical_queries), djMax, true)} fill="none" stroke="#F87171" strokeWidth="2.5" />
            <path d={buildPath(rows.map((r) => r.dj_quantum_queries), djMax, true)} fill="none" stroke="#10E0A8" strokeWidth="2.5" />
            {rows.map((r, i) => (
              <g key={r.n_qubits}>
                <circle cx={xForIndex(i)} cy={yPos(r.dj_classical_queries, djMax, true)} r="4.8" fill="#F87171" stroke="#06131F" strokeWidth="1.5">
                  <title>{`n=${r.n_qubits}: Classical DJ = ${r.dj_classical_queries}`}</title>
                </circle>
                <text x={xForIndex(i)} y={yPos(r.dj_classical_queries, djMax, true) - 10} textAnchor="middle" fill="#EAF5FC" fontSize="10" fontFamily="IBM Plex Mono, monospace">
                  {r.dj_classical_queries}
                </text>
                <rect x={xForIndex(i) - 4} y={yPos(r.dj_quantum_queries, djMax, true) - 4} width="8" height="8" rx="1.5" fill="#10E0A8" />
              </g>
            ))}
          </>
        ) : null}

        {chartKey === "bv_linear_growth.png" ? (
          <>
            <path d={buildAreaPath(rows.map((r) => r.bv_classical_queries), linearMax, false)} fill="url(#area-blue)" />
            <path d={buildPath(rows.map((r) => r.bv_classical_queries), linearMax, false)} fill="none" stroke="#38BDF8" strokeWidth="2.5" />
            <path d={buildPath(rows.map((r) => r.bv_quantum_queries), linearMax, false)} fill="none" stroke="#10E0A8" strokeWidth="2.5" />
            {rows.map((r, i) => (
              <g key={r.n_qubits}>
                <circle cx={xForIndex(i)} cy={yPos(r.bv_classical_queries, linearMax, false)} r="4.8" fill="#38BDF8" stroke="#06131F" strokeWidth="1.5">
                  <title>{`n=${r.n_qubits}: Classical BV = ${r.bv_classical_queries}`}</title>
                </circle>
                <text x={xForIndex(i)} y={yPos(r.bv_classical_queries, linearMax, false) - 10} textAnchor="middle" fill="#EAF5FC" fontSize="10" fontFamily="IBM Plex Mono, monospace">
                  {r.bv_classical_queries}
                </text>
                <rect x={xForIndex(i) - 4} y={yPos(r.bv_quantum_queries, linearMax, false) - 4} width="8" height="8" rx="1.5" fill="#10E0A8" />
              </g>
            ))}
          </>
        ) : null}

        {(chartKey === "classical_vs_quantum_comparison.png" || chartKey === "combined_complexity_comparison.png") ? (
          <>
            <path d={buildAreaPath(rows.map((r) => r.dj_classical_queries), djMax, true)} fill="url(#area-coral)" />
            <path d={buildPath(rows.map((r) => r.dj_classical_queries), djMax, true)} fill="none" stroke="#F87171" strokeWidth="2.4" />
            <path d={buildPath(rows.map((r) => r.bv_classical_queries), djMax, true)} fill="none" stroke="#38BDF8" strokeWidth="2.4" />
            <path d={buildPath(rows.map((r) => r.dj_quantum_queries), djMax, true)} fill="none" stroke="#10E0A8" strokeWidth="2.4" />
            {rows.map((r, i) => (
              <g key={r.n_qubits}>
                <circle cx={xForIndex(i)} cy={yPos(r.dj_classical_queries, djMax, true)} r="4.5" fill="#F87171" stroke="#06131F" strokeWidth="1.3" />
                <circle cx={xForIndex(i)} cy={yPos(r.bv_classical_queries, djMax, true)} r="4.5" fill="#38BDF8" stroke="#06131F" strokeWidth="1.3" />
                <rect x={xForIndex(i) - 4} y={yPos(r.dj_quantum_queries, djMax, true) - 4} width="8" height="8" rx="1.5" fill="#10E0A8" />
              </g>
            ))}
          </>
        ) : null}

        {chartKey === "quantum_query_constancy.png" ? (
          <>
            <line x1={padL} y1={yPos(1, 2, false)} x2={w - padR} y2={yPos(1, 2, false)} stroke="rgba(34, 211, 238, 0.45)" strokeDasharray="6 4" strokeWidth="1.3" />
            {rows.map((r, i) => {
              const cx = xForIndex(i);
              const y1 = yPos(1, 2, false);
              const base = yPos(0, 2, false);
              return (
                <g key={r.n_qubits}>
                  <rect x={cx - 18} y={y1} width={16} height={base - y1} rx="3" fill="#10E0A8" />
                  <rect x={cx + 2} y={y1} width={16} height={base - y1} rx="3" fill="#38BDF8" />
                </g>
              );
            })}
          </>
        ) : null}
      </svg>

      <div style={{ display: "flex", gap: "1.35rem", flexWrap: "wrap", fontSize: "0.78rem", color: "var(--ink-secondary)", marginTop: "0.5rem" }}>
        <span><span style={{ color: "#F87171" }}>●</span> Classical DJ O(2^(n-1))</span>
        <span><span style={{ color: "#38BDF8" }}>●</span> Classical BV O(n)</span>
        <span><span style={{ color: "#10E0A8" }}>■</span> Quantum DJ &amp; BV O(1) = 1 Query</span>
      </div>
    </div>
  );
};
