import React from "react";

interface HorizontalComparisonBarsProps {
  secretS: string;
  idealCounts: Record<string, number>;
  noisyCounts: Record<string, number>;
  totalShots: number;
}

export const HorizontalComparisonBars: React.FC<HorizontalComparisonBarsProps> = ({
  secretS,
  idealCounts,
  noisyCounts,
  totalShots,
}) => {
  const idealTotal = Object.values(idealCounts).reduce((a, b) => a + b, 0) || 1;
  const noisyTotal = totalShots || 1;

  const idealEntries = Object.entries(idealCounts)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 5);

  const sortedNoisy = Object.entries(noisyCounts).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
  const topFour = sortedNoisy.slice(0, 4);
  const otherShots = sortedNoisy.slice(4).reduce((acc, [, cnt]) => acc + cnt, 0);

  return (
    <div className="paper-box">
      <div className="grid-2" style={{ gap: "2rem" }}>
        <div>
          <div className="eyebrow" style={{ marginBottom: "0.3rem" }}>Statevector Baseline</div>
          <h3 style={{ margin: "0 0 0.9rem", fontSize: "1.02rem", fontWeight: 700 }}>Ideal</h3>
          {idealEntries.map(([bitstr, cnt]) => {
            const pct = (cnt / idealTotal) * 100;
            return (
              <div key={bitstr} className="hbar-row">
                <span className="hbar-label">{bitstr}</span>
                <div className="hbar-track">
                  <div className="hbar-fill-pine" style={{ width: `${pct}%` }} />
                </div>
                <span className="hbar-pct">{Math.round(pct)}%</span>
              </div>
            );
          })}
        </div>

        <div>
          <div className="eyebrow" style={{ marginBottom: "0.3rem", color: "var(--danger)" }}>AerSimulator Output</div>
          <h3 style={{ margin: "0 0 0.9rem", fontSize: "1.02rem", fontWeight: 700 }}>With noise</h3>
          {topFour.map(([bitstr, cnt]) => {
            const pct = (cnt / noisyTotal) * 100;
            const isExact = bitstr === secretS;
            return (
              <div key={bitstr} className="hbar-row" title={`${bitstr}: ${pct.toFixed(2)}% (${cnt} shots)`}>
                <span className="hbar-label">{bitstr}</span>
                <div className="hbar-track">
                  <div className={isExact ? "hbar-fill-pine" : "hbar-fill-rust"} style={{ width: `${Math.max(1.5, pct)}%` }} />
                </div>
                <span className="hbar-pct">{pct >= 1 ? `${Math.round(pct)}%` : `${pct.toFixed(1)}%`}</span>
              </div>
            );
          })}
          {otherShots > 0 ? (
            <div className="hbar-row" title={`All other error bitstrings: ${otherShots} shots`}>
              <span className="hbar-label">other</span>
              <div className="hbar-track">
                <div className="hbar-fill-rust" style={{ width: `${Math.max(1.5, (otherShots / noisyTotal) * 100)}%` }} />
              </div>
              <span className="hbar-pct">{((otherShots / noisyTotal) * 100).toFixed(1)}%</span>
            </div>
          ) : null}
        </div>
      </div>

      <p style={{ marginTop: "1rem", marginBottom: 0, fontSize: "0.84rem", color: "var(--ink-secondary)", lineHeight: 1.55, maxWidth: "680px" }}>
        Emerald-cyan marks the exact target string. Coral marks error states. Majority vote repairs isolated bit flips
        but can fail when errors are correlated through the shared ancilla.
      </p>
    </div>
  );
};
