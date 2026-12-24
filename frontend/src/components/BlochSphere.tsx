import React, { useRef, useState } from "react";
import { RotateCcw } from "lucide-react";
import type { QubitBlochState } from "../types/quantum";

interface BlochSphereProps {
  bloch: QubitBlochState;
}

const DEFAULT_YAW = -0.62; // radians around Z axis (puts +X toward front-left, +Y toward front-right)
const DEFAULT_PITCH = 0.36; // tilt toward viewer

export const BlochSphere: React.FC<BlochSphereProps> = ({ bloch }) => {
  const [yaw, setYaw] = useState<number>(DEFAULT_YAW);
  const [pitch, setPitch] = useState<number>(DEFAULT_PITCH);
  const dragRef = useRef<{ x: number; y: number; yaw: number; pitch: number } | null>(null);

  const size = 310;
  const cx = size / 2;
  const cy = size / 2;
  const R = 104;

  // Standard physics projection: Z up, X toward viewer-left, Y toward viewer-right
  const project = (x: number, y: number, z: number) => {
    const cosY = Math.cos(yaw);
    const sinY = Math.sin(yaw);
    const rx = x * cosY - y * sinY;
    const ry = x * sinY + y * cosY;

    const cosP = Math.cos(pitch);
    const sinP = Math.sin(pitch);
    const screenX = cx + ry * R;
    const screenY = cy - (z * cosP - rx * sinP) * R;
    const depth = rx * cosP + z * sinP;
    return { x: screenX, y: screenY, depth };
  };

  const buildCirclePath = (
    sample: (t: number) => [number, number, number],
    frontOnly: boolean
  ) => {
    const steps = 64;
    let d = "";
    let penDown = false;
    for (let i = 0; i <= steps; i++) {
      const t = (i / steps) * Math.PI * 2;
      const [x, y, z] = sample(t);
      const p = project(x, y, z);
      const visible = frontOnly ? p.depth >= 0 : p.depth < 0;
      if (visible) {
        d += `${penDown ? "L" : "M"} ${p.x.toFixed(1)} ${p.y.toFixed(1)} `;
        penDown = true;
      } else {
        penDown = false;
      }
    }
    return d.trim();
  };

  const onPointerDown = (e: React.PointerEvent<SVGSVGElement>) => {
    e.currentTarget.setPointerCapture(e.pointerId);
    dragRef.current = { x: e.clientX, y: e.clientY, yaw, pitch };
  };

  const onPointerMove = (e: React.PointerEvent<SVGSVGElement>) => {
    if (!dragRef.current) return;
    const dx = e.clientX - dragRef.current.x;
    const dy = e.clientY - dragRef.current.y;
    setYaw(dragRef.current.yaw + dx * 0.01);
    setPitch(Math.max(-1.2, Math.min(1.2, dragRef.current.pitch + dy * 0.01)));
  };

  const onPointerUp = () => {
    dragRef.current = null;
  };

  const origin = project(0, 0, 0);
  const xPos = project(1.24, 0, 0);
  const xNeg = project(-1.24, 0, 0);
  const yPos = project(0, 1.24, 0);
  const yNeg = project(0, -1.24, 0);
  const zPos = project(0, 0, 1.24);
  const zNeg = project(0, 0, -1.24);

  const tip = project(bloch.rx, bloch.ry, bloch.rz);
  const eqProj = project(bloch.rx, bloch.ry, 0);
  const vecColor = bloch.is_mixed ? "#FBBF24" : "#22D3EE";

  return (
    <div className="paper-box" style={{ display: "flex", flexDirection: "column", gap: "0.9rem" }}>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: "0.6rem", flexWrap: "wrap" }}>
        <div>
          <div className="eyebrow">Reduced State · {bloch.label}</div>
          <div style={{ display: "flex", alignItems: "center", gap: "0.55rem", marginTop: "0.2rem" }}>
            <strong style={{ fontSize: "1.1rem" }} className="mono">{bloch.state_label}</strong>
            <span
              className="module-tag"
              style={
                bloch.is_mixed
                  ? { color: "#FBBF24", background: "rgba(251, 191, 36, 0.12)", borderColor: "rgba(251, 191, 36, 0.35)" }
                  : undefined
              }
            >
              {bloch.is_mixed ? "Mixed / Entangled" : "Pure State"}
            </span>
          </div>
        </div>
        <button
          type="button"
          className="btn btn-secondary"
          style={{ padding: "0.38rem 0.7rem", fontSize: "0.75rem" }}
          onClick={() => {
            setYaw(DEFAULT_YAW);
            setPitch(DEFAULT_PITCH);
          }}
        >
          <RotateCcw size={13} />
          <span>Reset view</span>
        </button>
      </div>

      <div style={{ display: "grid", placeItems: "center" }}>
        <svg
          width="100%"
          viewBox={`0 0 ${size} ${size}`}
          style={{ maxWidth: 300, cursor: "grab", userSelect: "none", touchAction: "none" }}
          role="img"
          aria-label={`Bloch sphere for ${bloch.label}`}
          onPointerDown={onPointerDown}
          onPointerMove={onPointerMove}
          onPointerUp={onPointerUp}
          onPointerCancel={onPointerUp}
        >
          <defs>
            <radialGradient id="blochShell" cx="38%" cy="32%" r="68%">
              <stop offset="0%" stopColor="rgba(56, 189, 248, 0.18)" />
              <stop offset="55%" stopColor="rgba(6, 26, 44, 0.25)" />
              <stop offset="100%" stopColor="rgba(2, 10, 18, 0.65)" />
            </radialGradient>
            <filter id="vecGlow" x="-40%" y="-40%" width="180%" height="180%">
              <feGaussianBlur stdDeviation="2.5" result="blur" />
              <feMerge>
                <feMergeNode in="blur" />
                <feMergeNode in="SourceGraphic" />
              </feMerge>
            </filter>
          </defs>

          {/* Outer sphere shell */}
          <circle cx={cx} cy={cy} r={R} fill="url(#blochShell)" stroke="rgba(56, 189, 248, 0.36)" strokeWidth="1.2" />

          {/* Back hemisphere wireframe arcs */}
          <g fill="none" stroke="rgba(56, 189, 248, 0.2)" strokeWidth="1" strokeDasharray="3 4">
            <path d={buildCirclePath((t) => [Math.cos(t), Math.sin(t), 0], false)} />
            <path d={buildCirclePath((t) => [Math.cos(t), 0, Math.sin(t)], false)} />
            <path d={buildCirclePath((t) => [0, Math.cos(t), Math.sin(t)], false)} />
          </g>

          {/* Front hemisphere wireframe arcs */}
          <g fill="none" stroke="rgba(56, 189, 248, 0.42)" strokeWidth="1.05">
            <path d={buildCirclePath((t) => [Math.cos(t), Math.sin(t), 0], true)} />
            <path d={buildCirclePath((t) => [Math.cos(t), 0, Math.sin(t)], true)} strokeOpacity="0.45" />
            <path d={buildCirclePath((t) => [0, Math.cos(t), Math.sin(t)], true)} strokeOpacity="0.45" />
          </g>

          {/* X, Y, Z Axes */}
          <line x1={xNeg.x} y1={xNeg.y} x2={xPos.x} y2={xPos.y} stroke="rgba(125, 211, 252, 0.45)" strokeWidth="1.15" />
          <line x1={yNeg.x} y1={yNeg.y} x2={yPos.x} y2={yPos.y} stroke="rgba(125, 211, 252, 0.45)" strokeWidth="1.15" />
          <line x1={zNeg.x} y1={zNeg.y} x2={zPos.x} y2={zPos.y} stroke="rgba(125, 211, 252, 0.52)" strokeWidth="1.15" />

          {/* Axis labels */}
          <g fontFamily="IBM Plex Mono, monospace" fontSize="10.5" fontWeight="600" textAnchor="middle">
            <text x={zPos.x} y={zPos.y - 6} fill="#10E0A8">Z |0⟩</text>
            <text x={zNeg.x} y={zNeg.y + 12} fill="#8FB0C4">−Z |1⟩</text>
            <text x={xPos.x - 4} y={xPos.y + 12} fill="#38BDF8">X |+⟩</text>
            <text x={xNeg.x + 8} y={xNeg.y - 8} fill="#7CA1B8">−X |−⟩</text>
            <text x={yPos.x + 6} y={yPos.y + 12} fill="#22D3EE">Y |+i⟩</text>
            <text x={yNeg.x - 6} y={yNeg.y - 6} fill="#7CA1B8">−Y |−i⟩</text>
          </g>

          {/* Origin marker */}
          <circle cx={origin.x} cy={origin.y} r="2.8" fill="#5D7F94" />

          {/* Equatorial projection drop-line when vector has nonzero radius */}
          {bloch.radius > 0.04 ? (
            <g stroke="rgba(34, 211, 238, 0.35)" strokeWidth="1" strokeDasharray="3 3">
              <line x1={tip.x} y1={tip.y} x2={eqProj.x} y2={eqProj.y} />
              <line x1={origin.x} y1={origin.y} x2={eqProj.x} y2={eqProj.y} />
            </g>
          ) : null}

          {/* Exact reduced Bloch state vector */}
          <g filter="url(#vecGlow)">
            {bloch.radius > 0.02 ? (
              <line
                x1={origin.x}
                y1={origin.y}
                x2={tip.x}
                y2={tip.y}
                stroke={vecColor}
                strokeWidth="3"
                strokeLinecap="round"
              />
            ) : null}
            <circle cx={tip.x} cy={tip.y} r={bloch.radius > 0.02 ? 5.5 : 7} fill={vecColor} stroke="#030B13" strokeWidth="1.6" />
          </g>
        </svg>
        <span style={{ fontSize: "0.73rem", color: "var(--ink-muted)" }}>Drag to rotate 3D sphere</span>
      </div>

      {/* Exact reduced-state coordinates and measurement probabilities */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(3, minmax(0, 1fr))", gap: "0.5rem" }}>
        {[
          { k: "X (⟨σₓ⟩)", v: bloch.rx.toFixed(2) },
          { k: "Y (⟨σᵧ⟩)", v: bloch.ry.toFixed(2) },
          { k: "Z (⟨σ_z⟩)", v: bloch.rz.toFixed(2) },
          { k: "Radius |r|", v: bloch.radius.toFixed(2) },
          { k: "Purity Tr(ρ²)", v: bloch.purity.toFixed(2) },
          { k: "P(|0⟩) / P(|1⟩)", v: `${Math.round(bloch.p0 * 100)}% / ${Math.round(bloch.p1 * 100)}%` },
        ].map(({ k, v }) => (
          <div
            key={k}
            style={{
              background: "rgba(3, 11, 19, 0.72)",
              border: "1px solid var(--hairline-subtle)",
              borderRadius: "7px",
              padding: "0.45rem 0.6rem",
            }}
          >
            <div style={{ fontSize: "0.65rem", color: "var(--ink-muted)", fontFamily: "IBM Plex Mono, monospace" }}>{k}</div>
            <div style={{ fontSize: "0.86rem", fontWeight: 700, color: "var(--ink-primary)", marginTop: "0.15rem" }} className="mono">{v}</div>
          </div>
        ))}
      </div>

      {bloch.is_mixed ? (
        <div className="alert alert-info" style={{ fontSize: "0.8rem", padding: "0.58rem 0.8rem" }}>
          This qubit is entangled with other qubits, so its reduced density matrix lies <strong>inside</strong> the Bloch sphere (|r| &lt; 1, purity &lt; 1).
        </div>
      ) : null}
    </div>
  );
};
