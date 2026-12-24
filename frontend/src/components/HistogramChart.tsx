import React, { useState } from "react";
import { Download } from "lucide-react";
import { downloadBase64Png, downloadTextFile } from "../api/client";

interface HistogramChartProps {
  counts: Record<string, number>;
  title: string;
  highlightBitstring?: string;
  pngBase64?: string;
  csvContent: string;
  filenamePrefix: string;
}

export const HistogramChart: React.FC<HistogramChartProps> = ({
  counts,
  title,
  highlightBitstring,
  pngBase64,
  csvContent,
  filenamePrefix,
}) => {
  const [hovered, setHovered] = useState<string | null>(null);
  const entries = Object.entries(counts)
    .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
    .slice(0, 16);
  const totalShots = Object.values(counts).reduce((acc, v) => acc + v, 0) || 1;
  const maxProb = Math.max(...entries.map(([, c]) => c / totalShots), 0.1);

  const svgWidth = 580;
  const svgHeight = 270;
  const padL = 52;
  const padR = 20;
  const padT = 26;
  const padB = 58;
  const chartW = svgWidth - padL - padR;
  const chartH = svgHeight - padT - padB;
  const barSlot = chartW / Math.max(1, entries.length);
  const barW = Math.min(50, barSlot * 0.58);

  return (
    <div style={{ marginTop: "0.35rem" }}>
      <div
        style={{
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "space-between",
          alignItems: "center",
          gap: "0.6rem",
          marginBottom: "0.75rem",
        }}
      >
        <h3 style={{ margin: 0, fontSize: "1rem", fontWeight: 600, color: "var(--ink-primary)" }}>{title}</h3>
        <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
          {pngBase64 ? (
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => downloadBase64Png(pngBase64, `${filenamePrefix}_histogram.png`)}
            >
              <Download size={14} />
              <span>Histogram PNG</span>
            </button>
          ) : null}
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => downloadTextFile(csvContent, `${filenamePrefix}_counts.csv`)}
          >
            <Download size={14} />
            <span>Counts CSV</span>
          </button>
        </div>
      </div>

      <div className="grid-2">
        <div className="paper-box" style={{ padding: "0.85rem" }}>
          <svg viewBox={`0 0 ${svgWidth} ${svgHeight}`} width="100%" role="img" aria-label={title}>
            <defs>
              <linearGradient id="hist-emerald" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#10E0A8" />
                <stop offset="100%" stopColor="#087E8B" />
              </linearGradient>
              <linearGradient id="hist-coral" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#FB7185" />
                <stop offset="100%" stopColor="#B43B4A" />
              </linearGradient>
            </defs>

            {[0, 0.25, 0.5, 0.75, 1.0].map((tick) => {
              const y = padT + chartH - (tick / Math.max(1, maxProb)) * chartH;
              if (y < padT - 4 || y > padT + chartH + 4) return null;
              return (
                <g key={tick}>
                  <line
                    x1={padL}
                    y1={y}
                    x2={svgWidth - padR}
                    y2={y}
                    stroke="rgba(56, 189, 248, 0.14)"
                    strokeDasharray="4 4"
                  />
                  <text
                    x={padL - 8}
                    y={y + 4}
                    textAnchor="end"
                    fill="#6E94AB"
                    fontSize="10"
                    fontFamily="IBM Plex Mono, monospace"
                  >
                    {Math.round(tick * 100)}%
                  </text>
                </g>
              );
            })}

            {entries.map(([bitstr, cnt], idx) => {
              const prob = cnt / totalShots;
              const h = (prob / Math.max(1, maxProb)) * chartH;
              const x = padL + idx * barSlot + (barSlot - barW) / 2;
              const y = padT + chartH - h;
              const isTarget = highlightBitstring !== undefined && bitstr === highlightBitstring;
              const isActive = hovered === bitstr;
              const fill = isTarget ? "url(#hist-emerald)" : highlightBitstring ? "url(#hist-coral)" : "url(#hist-emerald)";
              const stroke = isActive ? "#22D3EE" : isTarget ? "rgba(16,224,168,0.6)" : "rgba(248,113,113,0.45)";

              return (
                <g
                  key={bitstr}
                  onMouseEnter={() => setHovered(bitstr)}
                  onMouseLeave={() => setHovered(null)}
                  style={{ cursor: "pointer" }}
                >
                  <title>{`${bitstr}: ${(prob * 100).toFixed(2)}% (${cnt} shots)`}</title>
                  <rect
                    x={x}
                    y={y}
                    width={barW}
                    height={Math.max(3, h)}
                    rx="4"
                    fill={fill}
                    opacity={isActive ? 1 : 0.9}
                    stroke={stroke}
                    strokeWidth={isActive ? 1.6 : 0.9}
                  />
                  <text
                    x={x + barW / 2}
                    y={Math.max(14, y - 7)}
                    textAnchor="middle"
                    fill="#D7ECF7"
                    fontSize="10"
                    fontFamily="IBM Plex Mono, monospace"
                  >
                    {(prob * 100).toFixed(1)}%
                  </text>
                  <text
                    x={x + barW / 2}
                    y={padT + chartH + 17}
                    textAnchor={entries.length > 5 ? "end" : "middle"}
                    transform={entries.length > 5 ? `rotate(-28 ${x + barW / 2} ${padT + chartH + 17})` : undefined}
                    fill="#95B8CC"
                    fontSize="10.5"
                    fontFamily="IBM Plex Mono, monospace"
                  >
                    {bitstr}
                  </text>
                </g>
              );
            })}
          </svg>
        </div>

        <div className="table-wrap" style={{ maxHeight: 300, overflowY: "auto" }}>
          <table>
            <thead>
              <tr>
                <th>Bitstring</th>
                <th>Shots</th>
                <th>Probability</th>
              </tr>
            </thead>
            <tbody>
              {entries.map(([bitstr, cnt]) => (
                <tr key={bitstr}>
                  <td
                    className="mono"
                    style={{
                      fontWeight: bitstr === highlightBitstring ? 700 : 400,
                      color: bitstr === highlightBitstring ? "var(--emerald)" : "var(--ink-primary)",
                    }}
                  >
                    {bitstr}
                  </td>
                  <td className="mono">{cnt}</td>
                  <td className="mono">{((cnt / totalShots) * 100).toFixed(2)}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
