import React, { useMemo, useState } from "react";
import { Download } from "lucide-react";
import { downloadBase64Png } from "../api/client";
import type { CircuitMetrics, CircuitOp } from "../types/quantum";

interface CircuitViewerProps {
  opsHigh: CircuitOp[];
  opsDecomposed: CircuitOp[];
  totalQubits: number;
  metrics: CircuitMetrics;
  asciiHigh: string;
  asciiDecomposed: string;
  pngHighBase64: string;
  pngDecomposedBase64: string;
  filenamePrefix: string;
  showControlsToolbar?: boolean;
  forceDecomposed?: boolean;
}

interface PlacedOp {
  op: CircuitOp;
  col: number;
}

function layoutCircuitColumns(
  ops: CircuitOp[],
  numQubits: number,
  ignoreBarriers = false
): { placed: PlacedOp[]; numCols: number } {
  const nextColPerQubit = new Array<number>(numQubits).fill(0);
  const placed: PlacedOp[] = [];
  let maxCol = 0;

  for (const op of ops) {
    if (op.name === "barrier") {
      if (ignoreBarriers) {
        const col = Math.max(...nextColPerQubit);
        for (let q = 0; q < numQubits; q++) nextColPerQubit[q] = col;
        continue;
      }
      const col = Math.max(...nextColPerQubit);
      placed.push({ op, col });
      for (let q = 0; q < numQubits; q++) nextColPerQubit[q] = col + 1;
      maxCol = Math.max(maxCol, col + 1);
      continue;
    }

    const minQ = Math.min(...op.qubits);
    const maxQ = Math.max(...op.qubits);
    let col = 0;
    for (let q = minQ; q <= maxQ; q++) {
      col = Math.max(col, nextColPerQubit[q] ?? 0);
    }
    placed.push({ op, col });
    for (let q = minQ; q <= maxQ; q++) {
      nextColPerQubit[q] = col + 1;
    }
    maxCol = Math.max(maxCol, col + 1);
  }
  return { placed, numCols: Math.max(1, maxCol) };
}

export const InteractiveCircuitSvg: React.FC<{
  ops: CircuitOp[];
  totalQubits: number;
  hasAncilla?: boolean;
  showPhaseBands?: boolean;
}> = ({ ops, totalQubits, hasAncilla = true, showPhaseBands = false }) => {
  const { placed, numCols } = useMemo(
    () => layoutCircuitColumns(ops, totalQubits, showPhaseBands),
    [ops, totalQubits, showPhaseBands]
  );

  // Semantic 5-phase positions:
  // X(anc) centered in Prepare (0.45), H layer straddles Prepare|Superpose (1.0),
  // Uf straddles Superpose|Query once (2.0), final H straddles Query once|Interfere (3.0),
  // M straddles Interfere|Measure (4.0).
  const phasePlacements = useMemo(() => {
    if (!showPhaseBands) return null;
    let seenOracle = false;
    const out: Array<{ op: CircuitOp; phasePos: number }> = [];
    for (const op of ops) {
      if (op.name === "barrier") continue;
      if (op.qubits.length > 1) {
        seenOracle = true;
        out.push({ op, phasePos: 2.0 });
      } else if (op.name === "measure") {
        out.push({ op, phasePos: 4.0 });
      } else if (op.name === "x" && !seenOracle) {
        out.push({ op, phasePos: 0.45 });
      } else if (op.name === "h") {
        out.push({ op, phasePos: seenOracle ? 3.0 : 1.0 });
      } else {
        out.push({ op, phasePos: seenOracle ? 3.0 : 0.45 });
      }
    }
    return out;
  }, [ops, showPhaseBands]);

  const phaseLabels = ["Prepare", "Superpose", "Query once", "Interfere", "Measure"];
  const leftPad = showPhaseBands ? 58 : 78;
  const bandW = 148;
  const colWidth = showPhaseBands ? bandW : 62;
  const rowHeight = totalQubits > 9 ? 34 : 44;
  const topPad = showPhaseBands ? 46 : 26;
  const rightPad = showPhaseBands ? 0 : 28;
  const effectiveCols = showPhaseBands ? 5 : numCols;
  const width = showPhaseBands
    ? leftPad + 5 * bandW
    : Math.max(660, leftPad + effectiveCols * colWidth + rightPad);
  const height = topPad + totalQubits * rowHeight + 18;

  const renderedItems =
    showPhaseBands && phasePlacements
      ? phasePlacements.map(({ op, phasePos }) => ({ op, cx: leftPad + phasePos * bandW }))
      : placed.map(({ op, col }) => ({ op, cx: leftPad + col * colWidth + colWidth / 2 }));

  const gradId = `oracle-grad-${totalQubits}`;

  return (
    <div className="circuit-stage">
      <svg
        width="100%"
        viewBox={`0 0 ${width} ${height}`}
        style={{ minWidth: Math.min(width, 640), display: "block" }}
        role="img"
        aria-label="Quantum circuit diagram"
      >
        <defs>
          <linearGradient id={gradId} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#0E5A94" />
            <stop offset="52%" stopColor="#0A7080" />
            <stop offset="100%" stopColor="#0B4F78" />
          </linearGradient>
        </defs>

        {/* Alternating dark-navy 5-phase bands */}
        {showPhaseBands
          ? phaseLabels.map((label, bandIdx) => {
              const bandX = leftPad + bandIdx * bandW;
              const bg = bandIdx % 2 === 1 ? "rgba(14, 72, 108, 0.22)" : "rgba(7, 30, 50, 0.26)";
              return (
                <g key={label}>
                  <rect x={bandX} y={0} width={bandW} height={height} fill={bg} />
                  <line
                    x1={bandX}
                    y1={0}
                    x2={bandX}
                    y2={height}
                    stroke="rgba(56, 189, 248, 0.1)"
                    strokeWidth="1"
                  />
                  <text
                    x={bandX + bandW / 2}
                    y={24}
                    textAnchor="middle"
                    fill="#9CC6DC"
                    fontSize="11.5"
                    fontWeight="600"
                    letterSpacing="0.06em"
                    fontFamily="IBM Plex Mono, monospace"
                  >
                    {label.toUpperCase()}
                  </text>
                </g>
              );
            })
          : null}

        {/* Qubit labels and horizontal wires */}
        {Array.from({ length: totalQubits }).map((_, q) => {
          const y = topPad + q * rowHeight + 12;
          const isAncilla = hasAncilla && q === totalQubits - 1;
          return (
            <g key={q}>
              <text
                x={showPhaseBands ? 14 : 20}
                y={y + 4.5}
                fill={isAncilla ? "#22D3EE" : "#8FB0C4"}
                fontSize="12"
                fontFamily="IBM Plex Mono, monospace"
                fontWeight="600"
              >
                {isAncilla ? "anc" : `q${q}`}
              </text>
              <line
                x1={showPhaseBands ? leftPad - 4 : leftPad - 12}
                y1={y}
                x2={showPhaseBands ? width - 10 : width - 14}
                y2={y}
                stroke={isAncilla ? "rgba(34, 211, 238, 0.45)" : "rgba(125, 178, 209, 0.42)"}
                strokeWidth="1.4"
                strokeDasharray={isAncilla ? "6 5" : undefined}
              />
            </g>
          );
        })}

        {/* Gates */}
        {renderedItems.map(({ op, cx }, idx) => {
          if (op.name === "barrier") {
            return (
              <line
                key={idx}
                x1={cx}
                y1={topPad - 4}
                x2={cx}
                y2={topPad + (totalQubits - 1) * rowHeight + 24}
                stroke="rgba(56, 189, 248, 0.28)"
                strokeDasharray="4 4"
                strokeWidth="1.15"
              />
            );
          }

          if (op.name === "cx" && op.qubits.length === 2) {
            const yCtrl = topPad + op.qubits[0] * rowHeight + 12;
            const yTgt = topPad + op.qubits[1] * rowHeight + 12;
            return (
              <g key={idx}>
                <title>{`CX(q${op.qubits[0]} -> q${op.qubits[1]})`}</title>
                <line x1={cx} y1={yCtrl} x2={cx} y2={yTgt} stroke="#22D3EE" strokeWidth="1.8" />
                <circle cx={cx} cy={yCtrl} r="4.8" fill="#22D3EE" />
                <circle cx={cx} cy={yTgt} r="10.5" fill="#061726" stroke="#22D3EE" strokeWidth="1.8" />
                <line x1={cx - 6} y1={yTgt} x2={cx + 6} y2={yTgt} stroke="#22D3EE" strokeWidth="1.8" />
                <line x1={cx} y1={yTgt - 6} x2={cx} y2={yTgt + 6} stroke="#22D3EE" strokeWidth="1.8" />
              </g>
            );
          }

          if (op.qubits.length > 1) {
            const minQ = Math.min(...op.qubits);
            const maxQ = Math.max(...op.qubits);
            const yTop = topPad + minQ * rowHeight - 6;
            const boxHeight = (maxQ - minQ) * rowHeight + 36;
            const boxW = showPhaseBands ? 76 : 48;
            return (
              <g key={idx}>
                <title>{op.label}</title>
                <rect
                  x={cx - boxW / 2}
                  y={yTop}
                  width={boxW}
                  height={boxHeight}
                  rx="6"
                  fill={`url(#${gradId})`}
                  stroke="#22D3EE"
                  strokeWidth="1.3"
                />
                <text
                  x={cx}
                  y={yTop + boxHeight / 2 + 5}
                  textAnchor="middle"
                  fill="#F0FAFF"
                  fontSize="16"
                  fontFamily="IBM Plex Mono, monospace"
                  fontWeight="700"
                >
                  Uf
                </text>
              </g>
            );
          }

          const q = op.qubits[0];
          const y = topPad + q * rowHeight + 12;
          const isMeasure = op.name === "measure";
          const isX = op.name === "x";
          const label = isMeasure ? "M" : op.name.toUpperCase();
          const stroke = isMeasure ? "#10E0A8" : isX ? "#22D3EE" : "#38BDF8";
          const textFill = isMeasure ? "#7CF7D5" : isX ? "#7AEBFF" : "#EAF5FC";

          return (
            <g key={idx}>
              <title>{`${op.label} on q${q}`}</title>
              <rect
                x={cx - 15}
                y={y - 14}
                width={30}
                height={28}
                rx="5"
                fill="#071928"
                stroke={stroke}
                strokeWidth="1.35"
              />
              <text
                x={cx}
                y={y + 4.5}
                textAnchor="middle"
                fill={textFill}
                fontSize="12"
                fontFamily="IBM Plex Mono, monospace"
                fontWeight="700"
              >
                {label}
              </text>
            </g>
          );
        })}
      </svg>
    </div>
  );
};

export const CircuitViewer: React.FC<CircuitViewerProps> = ({
  opsHigh,
  opsDecomposed,
  totalQubits,
  metrics,
  asciiHigh,
  asciiDecomposed,
  pngHighBase64,
  pngDecomposedBase64,
  filenamePrefix,
  showControlsToolbar = true,
  forceDecomposed,
}) => {
  const [decomposedState, setDecomposedState] = useState<boolean>(false);
  const decomposed = forceDecomposed !== undefined ? forceDecomposed : decomposedState;

  const activeOps = decomposed ? opsDecomposed : opsHigh;
  const activeAscii = decomposed ? asciiDecomposed : asciiHigh;
  const activePng = decomposed ? pngDecomposedBase64 : pngHighBase64;

  return (
    <div>
      {showControlsToolbar ? (
        <div
          style={{
            display: "flex",
            flexWrap: "wrap",
            justifyContent: "space-between",
            alignItems: "center",
            gap: "0.75rem",
            marginBottom: "0.8rem",
          }}
        >
          <div style={{ display: "flex", gap: "0.45rem" }}>
            <button
              type="button"
              className={`subtab-btn ${!decomposed ? "active" : ""}`}
              onClick={() => setDecomposedState(false)}
            >
              5-Phase Oracle View
            </button>
            <button
              type="button"
              className={`subtab-btn ${decomposed ? "active" : ""}`}
              onClick={() => setDecomposedState(true)}
            >
              Decomposed Gates
            </button>
          </div>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => downloadBase64Png(activePng, `${filenamePrefix}_circuit.png`)}
          >
            <Download size={14} />
            <span>Download PNG</span>
          </button>
        </div>
      ) : null}

      <InteractiveCircuitSvg ops={activeOps} totalQubits={totalQubits} showPhaseBands={!decomposed} />

      {showControlsToolbar ? (
        <details className="accordion" style={{ marginTop: "0.9rem" }}>
          <summary>ASCII Diagram, Matplotlib Render &amp; Gate Counts</summary>
          <div className="accordion-body">
            <div className="mono" style={{ marginBottom: "0.65rem", fontSize: "0.8rem", color: "var(--teal)" }}>
              Depth: {metrics.decomposed_depth} (high-level: {metrics.high_level_depth}) &bull;{" "}
              {Object.entries(metrics.gate_counts_by_op)
                .map(([k, v]) => `${k}: ${v}`)
                .join(" • ")}
            </div>
            <pre className="pre-box mono">{activeAscii}</pre>
            <div className="mpl-frame" style={{ marginTop: "0.75rem" }}>
              <img
                src={`data:image/png;base64,${activePng}`}
                alt="Qiskit Matplotlib circuit render"
              />
            </div>
          </div>
        </details>
      ) : null}
    </div>
  );
};
