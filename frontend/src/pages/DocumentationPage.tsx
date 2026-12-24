import React from "react";
import { SectionHeader } from "../components/KpiCard";

const listStyle: React.CSSProperties = {
  fontSize: "0.89rem",
  color: "var(--ink-secondary)",
  lineHeight: 1.65,
  paddingLeft: "1.2rem",
  marginBottom: 0,
};

const introStyle: React.CSSProperties = {
  fontSize: "0.89rem",
  color: "var(--ink-secondary)",
  lineHeight: 1.65,
  margin: "0 0 0.5rem",
};

export const DocumentationPage: React.FC = () => {
  return (
    <div>
      <SectionHeader
        title="User Guide"
        subtitle="A simple step-by-step guide to running quantum simulations, exploring oracles, and reading your results."
      />

      <div className="paper-box" style={{ marginBottom: "1.15rem" }}>
        <h3 style={{ marginTop: 0, display: "flex", alignItems: "center" }}>
          <span className="guide-badge">1</span>
          Introduction to the Quantum Oracle Lab
        </h3>
        <p style={{ ...introStyle, marginBottom: 0 }}>
          Quantum Oracle Lab lets you interactively explore two classic quantum algorithms—Deutsch–Jozsa and
          Bernstein–Vazirani—and compare how many oracle queries they need against classical methods. Use the top
          navigation bar to switch between simulators, oracle previews, benchmarks, noise experiments, and circuit views.
        </p>
      </div>

      <div className="grid-2" style={{ marginBottom: "1.35rem" }}>
        <div className="paper-box">
          <h3 style={{ marginTop: 0, display: "flex", alignItems: "center" }}>
            <span className="guide-badge">2</span>
            How to use the Deutsch–Jozsa simulator
          </h3>
          <p style={introStyle}>Find out whether a hidden function is constant or balanced in a single query.</p>
          <ol style={listStyle}>
            <li>Open <strong>Deutsch–Jozsa</strong> from the top navigation bar.</li>
            <li>Choose the number of input qubits (2–12), oracle type (Balanced, Constant 0, or Constant 1), and shots.</li>
            <li>For balanced oracles, adjust the mask seed or toggle X-wrapping if you want a different pattern.</li>
            <li>Click <strong>Run circuit</strong> to see the classification, query comparison, circuit diagram, and histogram.</li>
            <li>All zeros means <strong>Constant</strong>; any nonzero measurement means <strong>Balanced</strong>.</li>
          </ol>
        </div>

        <div className="paper-box">
          <h3 style={{ marginTop: 0, display: "flex", alignItems: "center" }}>
            <span className="guide-badge">3</span>
            How to use the Bernstein–Vazirani simulator
          </h3>
          <p style={introStyle}>Recover a hidden binary secret string in one quantum query.</p>
          <ol style={listStyle}>
            <li>Open <strong>Bernstein–Vazirani</strong> from the top navigation bar.</li>
            <li>Type a 2–12 bit binary secret string (using only <code>0</code> and <code>1</code>), or adjust the length slider and click <strong>Random secret</strong>.</li>
            <li>Select the number of shots (choose <strong>1 (single-shot)</strong> to see one-shot recovery).</li>
            <li>Click <strong>Run circuit</strong> to verify that the recovered string matches your secret.</li>
          </ol>
        </div>

        <div className="paper-box">
          <h3 style={{ marginTop: 0, display: "flex", alignItems: "center" }}>
            <span className="guide-badge">4</span>
            How to generate and explore quantum oracles
          </h3>
          <p style={introStyle}>Preview the black-box gate built for either algorithm.</p>
          <ol style={listStyle}>
            <li>Open <strong>Oracles</strong> from the top navigation bar.</li>
            <li>Select <strong>Deutsch–Jozsa</strong> or <strong>Bernstein–Vazirani</strong>.</li>
            <li>Change the qubit count, oracle type, seed, or secret string to rebuild the preview automatically (or click <strong>Rebuild oracle</strong>).</li>
            <li>Review the gate count, depth, circuit diagram, and truth table (shown for 2–4 input qubits).</li>
          </ol>
        </div>

        <div className="paper-box">
          <h3 style={{ marginTop: 0, display: "flex", alignItems: "center" }}>
            <span className="guide-badge">5</span>
            How to understand query complexity benchmarks
          </h3>
          <p style={introStyle}>Compare how fast classical queries grow versus constant single-query quantum algorithms.</p>
          <ol style={listStyle}>
            <li>Open <strong>Benchmarks</strong> from the top navigation bar.</li>
            <li>Click qubit count buttons (2–12) to include or exclude sizes from the comparison.</li>
            <li>Optionally enable the empirical check to run live simulations alongside the formulas.</li>
            <li>Click <strong>Run benchmark</strong>, then switch chart tabs to compare exponential, linear, and constant scaling.</li>
            <li>Check the table below the chart to see exact classical queries, quantum queries, and queries saved.</li>
          </ol>
        </div>

        <div className="paper-box">
          <h3 style={{ marginTop: 0, display: "flex", alignItems: "center" }}>
            <span className="guide-badge">6</span>
            How to experiment with quantum noise
          </h3>
          <p style={introStyle}>See how gate errors affect Bernstein–Vazirani accuracy.</p>
          <ol style={listStyle}>
            <li>Open <strong>Noise</strong> from the top navigation bar (or click <strong>Load official preset</strong> to start quickly).</li>
            <li>Enter a 2–12 bit secret string, CX error rate (%), shot count, and seed.</li>
            <li>Click <strong>Run noisy simulation</strong> to compare ideal results with noisy outcomes.</li>
            <li>Use the <strong>Ideal vs noise</strong>, <strong>Hamming errors</strong>, and <strong>Majority vote &amp; exports</strong> tabs to inspect error spread and recovery.</li>
          </ol>
        </div>

        <div className="paper-box">
          <h3 style={{ marginTop: 0, display: "flex", alignItems: "center" }}>
            <span className="guide-badge">7</span>
            How to view quantum circuits and measurement results
          </h3>
          <p style={introStyle}>Inspect circuit layers, gate details, and download outputs for reports.</p>
          <ol style={listStyle}>
            <li>Open <strong>Circuits</strong> (or the <strong>Gate details</strong> tab inside DJ/BV) to view the full circuit diagram.</li>
            <li>Switch between <strong>5-Phase Oracle View</strong> and <strong>Decomposed Gates</strong> to see either the high-level or expanded gates.</li>
            <li>Expand the diagram details section to view the text diagram, Matplotlib render, and gate counts.</li>
            <li>Check measurement histograms on the <strong>Results</strong> tab to see outcome probabilities and counts.</li>
            <li>Use the <strong>PNG</strong> and <strong>CSV</strong> buttons on charts, circuits, and tables to save your results.</li>
          </ol>
        </div>
      </div>
    </div>
  );
};
