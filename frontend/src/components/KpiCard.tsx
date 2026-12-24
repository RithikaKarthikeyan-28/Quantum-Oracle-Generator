import React from "react";

export interface KpiItem {
  label: string;
  value: string;
  sub?: string;
}

export const KpiStrip: React.FC<{ items: KpiItem[] }> = ({ items }) => (
  <div className="kpi-strip">
    {items.map((item) => (
      <div key={item.label} className="kpi-card">
        <div className="kpi-cell-label">{item.label}</div>
        <div className="kpi-cell-value">{item.value}</div>
        {item.sub ? <div className="kpi-cell-sub">{item.sub}</div> : null}
      </div>
    ))}
  </div>
);

export const SectionHeader: React.FC<{
  title: string;
  subtitle: string;
}> = ({ title, subtitle }) => (
  <div style={{ marginBottom: "1.25rem" }}>
    <div className="eyebrow" style={{ marginBottom: "0.35rem" }}>Quantum Oracle Lab</div>
    <h1 className="lab-title">{title}</h1>
    <p className="lab-desc" style={{ marginBottom: 0, maxWidth: "740px" }}>
      {subtitle}
    </p>
  </div>
);
