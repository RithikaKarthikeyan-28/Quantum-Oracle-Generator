import React, { useEffect, useMemo, useState } from "react";
import { Pause, Play, RotateCcw, SkipBack, SkipForward } from "lucide-react";
import type { CircuitOp, CircuitTraceResponse } from "../types/quantum";
import { BlochSphere } from "./BlochSphere";

interface CircuitStepperProps {
  trace: CircuitTraceResponse;
}

function layoutOps(ops: CircuitOp[], totalQubits: number) {
  const nextCol = new Array<number>(totalQubits).fill(0);
  const placed: Array<{ op: CircuitOp; col: number; opIdx: number }> = [];
  let maxCol = 0;

  ops.forEach((op, opIdx) => {
    const minQ = Math.min(...op.qubits);
    const maxQ = Math.max(...op.qubits);
    let col = 0;
    for (let q = minQ; q <= maxQ; q++) {
      col = Math.max(col, nextCol[q] ?? 0);
    }
    placed.push({ op, col, opIdx });
    for (let q = minQ; q <= maxQ; q++) {
      nextCol[q] = col + 1;
    }
    maxCol = Math.max(maxCol, col + 1);
  });

  return { placed, numCols: Math.max(1, maxCol) };
}

export const CircuitStepper: React.FC<CircuitStepperProps> = ({ trace }) => {
  const [stepIndex, setStepIndex] = useState<number>(0);
  const [selectedQubit, setSelectedQubit] = useState<number>(0);
  const [playing, setPlaying] = useState<boolean>(false);

  const totalSteps = trace.steps.length;
  const maxStep = Math.max(0, totalSteps - 1);

  useEffect(() => {
    setStepIndex(0);
    setPlaying(false);
    setSelectedQubit((prev) => (prev < trace.total_qubits ? prev : 0));
  }, [trace]);

  useEffect(() => {
    if (!playing) return;
    if (stepIndex >= maxStep) {
      setPlaying(false);
      return;
    }
    const timer = window.setInterval(() => {
      setStepIndex((prev) => {
        if (prev >= maxStep) {
          setPlaying(false);
          return prev;
        }
        return prev + 1;
      });
    }, 950);
    return () => window.clearInterval(timer);
  }, [playing, stepIndex, maxStep]);

  const currentStep = trace.steps[stepIndex] ?? trace.steps[0];
  const activeBloch = currentStep.bloch_vectors[selectedQubit] ?? currentStep.bloch_vectors[0];

  const { placed, numCols } = useMemo(
    () => layoutOps(trace.circuit_ops, trace.total_qubits),
    [trace.circuit_ops, trace.total_qubits]
  );

  const leftPad = 58;
  const colW = 58;
  const rowH = trace.total_qubits > 9 ? 34 : 42;
  const topPad = 24;
  const width = Math.max(660, leftPad + numCols * colW + 24);
  const height = topPad + trace.total_qubits * rowH + 14;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
      {/* Playback Controls */}
      <div
        className="paper-box"
        style={{
          display: "flex",
          flexWrap: "wrap",
          alignItems: "center",
          justifyContent: "space-between",
          gap: "0.75rem",
          padding: "0.85rem 1.1rem",
        }}
      >
        <div style={{ display: "flex", flexWrap: "wrap", gap: "0.45rem" }}>
          <button
            type="button"
            className="btn btn-secondary"
            style={{ padding: "0.46rem 0.78rem" }}
            disabled={stepIndex === 0}
            onClick={() => {
              setPlaying(false);
              setStepIndex(0);
            }}
          >
            <RotateCcw size={14} />
            <span>Reset</span>
          </button>
          <button
            type="button"
            className="btn btn-secondary"
            style={{ padding: "0.46rem 0.78rem" }}
            disabled={stepIndex === 0}
            onClick={() => {
              setPlaying(false);
              setStepIndex((s) => Math.max(0, s - 1));
            }}
          >
            <SkipBack size={14} />
            <span>Previous</span>
          </button>
          <button
            type="button"
            className="btn btn-primary"
            style={{ padding: "0.46rem 0.92rem" }}
            onClick={() => {
              if (!playing && stepIndex >= maxStep) {
                setStepIndex(0);
              }
              setPlaying((p) => !p);
            }}
          >
            {playing ? <Pause size={14} /> : <Play size={14} />}
            <span>{playing ? "Pause" : "Play"}</span>
          </button>
          <button
            type="button"
            className="btn btn-secondary"
            style={{ padding: "0.46rem 0.78rem" }}
            disabled={stepIndex >= maxStep}
            onClick={() => {
              setPlaying(false);
              setStepIndex((s) => Math.min(maxStep, s + 1));
            }}
          >
            <span>Next</span>
            <SkipForward size={14} />
          </button>
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: "0.75rem", minWidth: 210, flex: "0 1 280px" }}>
          <span className="mono" style={{ fontSize: "0.78rem", color: "var(--cyan)", whiteSpace: "nowrap" }}>
            Step {stepIndex} / {maxStep}
          </span>
          <input
            type="range"
            min={0}
            max={maxStep}
            value={stepIndex}
            aria-label="Execution step scrubber"
            onChange={(e) => {
              setPlaying(false);
              setStepIndex(Number(e.target.value));
            }}
          />
        </div>
      </div>

      {/* Interactive Highlighted Circuit Diagram */}
      <div className="circuit-stage">
        <svg
          width="100%"
          viewBox={`0 0 ${width} ${height}`}
          style={{ minWidth: Math.min(width, 620), display: "block" }}
          role="img"
          aria-label="Step-by-step circuit execution diagram"
        >
          {Array.from({ length: trace.total_qubits }).map((_, q) => {
            const y = topPad + q * rowH + 10;
            const isAnc = q >= trace.n_input_qubits;
            const isSelected = q === selectedQubit;
            return (
              <g key={q}>
                {isSelected ? (
                  <rect
                    x={0}
                    y={y - 19}
                    width={width}
                    height={38}
                    fill="rgba(34, 211, 238, 0.06)"
                  />
                ) : null}
                <text
                  x={12}
                  y={y + 4.5}
                  fill={isSelected ? "#22D3EE" : isAnc ? "#38BDF8" : "#8FB0C4"}
                  fontSize="12"
                  fontFamily="IBM Plex Mono, monospace"
                  fontWeight={isSelected ? "700" : "500"}
                  style={{ cursor: "pointer" }}
                  onClick={() => setSelectedQubit(q)}
                >
                  {isAnc ? "anc" : `q${q}`}
                </text>
                <line
                  x1={leftPad - 6}
                  y1={y}
                  x2={width - 12}
                  y2={y}
                  stroke={isSelected ? "rgba(34, 211, 238, 0.6)" : isAnc ? "rgba(56, 189, 248, 0.35)" : "rgba(125, 178, 209, 0.38)"}
                  strokeWidth={isSelected ? "1.6" : "1.2"}
                  strokeDasharray={isAnc ? "6 5" : undefined}
                />
              </g>
            );
          })}

          {placed.map(({ op, col, opIdx }) => {
            const cx = leftPad + col * colW + colW / 2;
            const isActive = currentStep.op_index === opIdx;
            const isDone = currentStep.op_index !== null && opIdx < currentStep.op_index;

            if (op.name === "cx" && op.qubits.length === 2) {
              const yCtrl = topPad + op.qubits[0] * rowH + 10;
              const yTgt = topPad + op.qubits[1] * rowH + 10;
              const stroke = isActive ? "#22D3EE" : isDone ? "#10E0A8" : "#4A6F85";
              return (
                <g
                  key={opIdx}
                  style={{ cursor: "pointer" }}
                  onClick={() => {
                    setPlaying(false);
                    setStepIndex(opIdx + 1);
                  }}
                >
                  {isActive ? (
                    <rect
                      x={cx - 19}
                      y={Math.min(yCtrl, yTgt) - 17}
                      width={38}
                      height={Math.abs(yTgt - yCtrl) + 34}
                      rx="8"
                      fill="rgba(34, 211, 238, 0.14)"
                      stroke="rgba(34, 211, 238, 0.6)"
                      strokeDasharray="3 3"
                    />
                  ) : null}
                  <line x1={cx} y1={yCtrl} x2={cx} y2={yTgt} stroke={stroke} strokeWidth={isActive ? "2.4" : "1.7"} />
                  <circle cx={cx} cy={yCtrl} r={isActive ? 5.8 : 4.5} fill={stroke} />
                  <circle cx={cx} cy={yTgt} r="10" fill="#061726" stroke={stroke} strokeWidth={isActive ? "2.2" : "1.6"} />
                  <line x1={cx - 5.5} y1={yTgt} x2={cx + 5.5} y2={yTgt} stroke={stroke} strokeWidth="1.7" />
                  <line x1={cx} y1={yTgt - 5.5} x2={cx} y2={yTgt + 5.5} stroke={stroke} strokeWidth="1.7" />
                </g>
              );
            }

            const q = op.qubits[0];
            const y = topPad + q * rowH + 10;
            const label = op.name === "measure" ? "M" : op.name.toUpperCase();
            const stroke = isActive ? "#22D3EE" : isDone ? "#10E0A8" : "#4A6F85";
            const fill = isActive ? "rgba(14, 116, 144, 0.65)" : "#071928";

            return (
              <g
                key={opIdx}
                style={{ cursor: "pointer" }}
                onClick={() => {
                  setPlaying(false);
                  setStepIndex(opIdx + 1);
                }}
              >
                <rect
                  x={cx - 15}
                  y={y - 14}
                  width={30}
                  height={28}
                  rx="5"
                  fill={fill}
                  stroke={stroke}
                  strokeWidth={isActive ? "2.2" : "1.25"}
                />
                <text
                  x={cx}
                  y={y + 4.5}
                  textAnchor="middle"
                  fill={isActive ? "#FFFFFF" : isDone ? "#9FFCE1" : "#9CC0D4"}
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

      {/* Step Explanation + Qubit Selector */}
      <div className="paper-box">
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: "0.75rem", marginBottom: "0.55rem" }}>
          <div style={{ display: "flex", alignItems: "center", gap: "0.55rem" }}>
            <span className="module-tag">{currentStep.gate_label}</span>
            <strong style={{ fontSize: "0.95rem" }}>
              {currentStep.qubits.length > 0
                ? `Target: ${currentStep.qubits.map((q) => (q >= trace.n_input_qubits ? "anc" : `q${q}`)).join(" → ")}`
                : "All qubits initialized"}
            </strong>
          </div>

          <div style={{ display: "flex", alignItems: "center", gap: "0.35rem", flexWrap: "wrap" }}>
            <span style={{ fontSize: "0.74rem", color: "var(--ink-muted)", marginRight: "0.2rem" }}>Inspect qubit:</span>
            {currentStep.bloch_vectors.map((bv) => (
              <button
                key={bv.qubit}
                type="button"
                className={`subtab-btn ${selectedQubit === bv.qubit ? "active" : ""}`}
                style={{ padding: "0.28rem 0.6rem", fontSize: "0.74rem" }}
                onClick={() => setSelectedQubit(bv.qubit)}
              >
                {bv.label}
              </button>
            ))}
          </div>
        </div>
        <p style={{ margin: 0, fontSize: "0.89rem", color: "var(--ink-secondary)", lineHeight: 1.55 }}>
          {currentStep.description}
        </p>
      </div>

      {/* Side-by-side 3D Bloch Sphere + Live Input Probability Distribution */}
      <div className="grid-2" style={{ alignItems: "start" }}>
        <BlochSphere bloch={activeBloch} />

        <div className="paper-box">
          <div className="eyebrow" style={{ marginBottom: "0.25rem" }}>Input Register State</div>
          <h3 style={{ margin: "0 0 0.85rem", fontSize: "1.02rem" }}>
            Measurement Probabilities
          </h3>
          <div style={{ maxHeight: 330, overflowY: "auto", paddingRight: "0.25rem" }}>
            {currentStep.input_probabilities.map(({ bitstring, probability }) => {
              const pct = probability * 100;
              return (
                <div key={bitstring} className="hbar-row">
                  <span className="hbar-label">|{bitstring}⟩</span>
                  <div className="hbar-track">
                    <div
                      className="hbar-fill-pine"
                      style={{ width: `${Math.max(1.5, pct)}%`, transition: "width 240ms ease" }}
                    />
                  </div>
                  <span className="hbar-pct">{pct >= 10 ? `${pct.toFixed(0)}%` : `${pct.toFixed(1)}%`}</span>
                </div>
              );
            })}
          </div>
          <p style={{ marginTop: "0.9rem", marginBottom: 0, fontSize: "0.78rem", color: "var(--ink-muted)", lineHeight: 1.5 }}>
            Exact Born-rule probabilities marginalized over the ancilla qubit ({trace.n_input_qubits} input qubits,
            showing up to top 16 nonzero states).
          </p>
        </div>
      </div>
    </div>
  );
};
