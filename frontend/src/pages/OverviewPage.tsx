import React from "react";
import {
  ArrowRight,
  Binary,
  Box,
  Compass,
  Cpu,
  KeyRound,
  TrendingUp,
  Waves,
  type LucideIcon,
} from "lucide-react";
import type { ExperimentHistoryItem, HealthResponse, PageId } from "../types/quantum";

interface OverviewPageProps {
  onNavigate: (page: PageId) => void;
  history: ExperimentHistoryItem[];
  health: HealthResponse | null;
}

const QuantumLatticeVisual: React.FC = () => (
  <svg
    className="lattice-svg lattice-float"
    viewBox="0 0 460 300"
    fill="none"
    role="img"
    aria-label="Quantum oracle interference lattice"
  >
    <defs>
      <radialGradient id="ovCoreGlow" cx="50%" cy="50%" r="50%">
        <stop offset="0%" stopColor="#00E5D1" stopOpacity="0.42" />
        <stop offset="42%" stopColor="#0EA5E9" stopOpacity="0.2" />
        <stop offset="100%" stopColor="#02080E" stopOpacity="0" />
      </radialGradient>
      <linearGradient id="ovMeshLine" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stopColor="#38BDF8" />
        <stop offset="50%" stopColor="#22D3EE" />
        <stop offset="100%" stopColor="#00D4B8" />
      </linearGradient>
    </defs>

    <ellipse cx="230" cy="150" rx="172" ry="118" fill="url(#ovCoreGlow)" />

    <g stroke="url(#ovMeshLine)" strokeWidth="1.25" strokeOpacity="0.72">
      <polygon points="100,115 168,52 292,46 364,108 358,196 286,252 164,248 92,188" fill="rgba(14,116,144,0.06)" />
      <polygon points="134,132 192,82 276,80 330,130 326,184 268,220 186,218 128,176" fill="rgba(0,212,184,0.05)" />
      <line x1="100" y1="115" x2="134" y2="132" />
      <line x1="168" y1="52" x2="192" y2="82" />
      <line x1="292" y1="46" x2="276" y2="80" />
      <line x1="364" y1="108" x2="330" y2="130" />
      <line x1="358" y1="196" x2="326" y2="184" />
      <line x1="286" y1="252" x2="268" y2="220" />
      <line x1="164" y1="248" x2="186" y2="218" />
      <line x1="92" y1="188" x2="128" y2="176" />
      <line x1="168" y1="52" x2="276" y2="80" strokeOpacity="0.45" />
      <line x1="292" y1="46" x2="192" y2="82" strokeOpacity="0.45" />
      <line x1="164" y1="248" x2="268" y2="220" strokeOpacity="0.45" />
      <line x1="286" y1="252" x2="186" y2="218" strokeOpacity="0.45" />
      <line x1="100" y1="115" x2="128" y2="176" strokeOpacity="0.4" />
      <line x1="92" y1="188" x2="134" y2="132" strokeOpacity="0.4" />
      <line x1="364" y1="108" x2="326" y2="184" strokeOpacity="0.4" />
      <line x1="358" y1="196" x2="330" y2="130" strokeOpacity="0.4" />
    </g>

    <ellipse cx="230" cy="150" rx="112" ry="44" stroke="#22D3EE" strokeWidth="1.35" strokeOpacity="0.65" transform="rotate(-14 230 150)" />
    <ellipse cx="230" cy="150" rx="108" ry="40" stroke="#38BDF8" strokeWidth="1.15" strokeOpacity="0.52" transform="rotate(18 230 150)" />
    <ellipse cx="230" cy="150" rx="58" ry="58" stroke="#00D4B8" strokeWidth="1.2" strokeOpacity="0.5" strokeDasharray="5 5" />
    <path
      d="M 118 150 C 148 92, 186 204, 230 150 C 274 96, 312 208, 342 150"
      stroke="#7CF7D5"
      strokeWidth="2"
      strokeOpacity="0.9"
    />

    {[
      [100, 115, 3.6, "#38BDF8"],
      [168, 52, 4.2, "#22D3EE"],
      [292, 46, 4.2, "#00D4B8"],
      [364, 108, 3.8, "#38BDF8"],
      [358, 196, 4.0, "#22D3EE"],
      [286, 252, 4.2, "#00D4B8"],
      [164, 248, 3.8, "#38BDF8"],
      [92, 188, 3.6, "#22D3EE"],
      [192, 82, 3.0, "#7CEEFF"],
      [276, 80, 3.2, "#10E0A8"],
      [330, 130, 3.0, "#38BDF8"],
      [268, 220, 3.0, "#22D3EE"],
      [186, 218, 3.0, "#10E0A8"],
      [128, 176, 2.8, "#38BDF8"],
      [230, 150, 5.2, "#EAF8FF"],
    ].map(([cx, cy, r, fill], idx) => (
      <circle key={idx} cx={cx as number} cy={cy as number} r={r as number} fill={fill as string} />
    ))}
  </svg>
);

const CAPABILITIES: Array<{ title: string; desc: string; icon: LucideIcon }> = [
  {
    title: "Dynamic Oracle Generation",
    desc: "Construct reversible constant, balanced, and dot-product oracle gates across configurable qubit sizes.",
    icon: Box,
  },
  {
    title: "Quantum Circuit Visualization",
    desc: "Inspect high-level phase layouts and decomposed gate diagrams alongside ASCII and PNG renders.",
    icon: Cpu,
  },
  {
    title: "Query Complexity Analysis",
    desc: "Compare classical worst-case query scaling directly against constant single-query quantum execution.",
    icon: TrendingUp,
  },
  {
    title: "Noise Simulation",
    desc: "Introduce controlled two-qubit gate error rates to observe how noise affects measurement fidelity.",
    icon: Waves,
  },
];

const STEPS: Array<{ num: string; title: string; desc: string }> = [
  {
    num: "01",
    title: "Select an algorithm",
    desc: "Choose Deutsch–Jozsa or Bernstein–Vazirani from the navigation bar or showcase cards.",
  },
  {
    num: "02",
    title: "Configure the oracle",
    desc: "Set qubit count, oracle type, secret string, mask seed, and shot parameters.",
  },
  {
    num: "03",
    title: "Run the quantum simulation",
    desc: "Execute the circuit to generate live statevector or noisy simulator outcomes.",
  },
  {
    num: "04",
    title: "Analyze the results",
    desc: "Review classifications, circuits, measurement histograms, and exportable reports.",
  },
];

export const OverviewPage: React.FC<OverviewPageProps> = ({ onNavigate }) => {
  const scrollToAlgorithms = () => {
    document.getElementById("algorithms")?.scrollIntoView({ behavior: "smooth" });
  };

  return (
    <div className="ov-page">
      {/* 1. HERO SECTION */}
      <section className="ov-hero">
        <div>
          <span className="hero-badge">Quantum Oracle Generator &amp; Solver</span>
          <h1 className="ov-hero-title">
            <span className="ov-hero-title-accent">Explore the Power of Quantum Algorithms</span>
          </h1>
          <p className="ov-hero-desc">
            Generate reversible quantum oracles, simulate foundational oracle algorithms interactively,
            and analyze classical versus quantum query complexity inside one clean workspace.
          </p>
          <button type="button" className="btn btn-primary" onClick={scrollToAlgorithms}>
            <span>Explore Algorithms</span>
            <ArrowRight size={16} />
          </button>
        </div>

        <div className="ov-hero-viz">
          <QuantumLatticeVisual />
        </div>
      </section>

      {/* 2. ABOUT THE PLATFORM */}
      <section>
        <div className="ov-about-card">
          <span className="ov-about-icon">
            <Compass size={22} />
          </span>
          <div>
            <div className="eyebrow">About the Platform</div>
            <h2 className="ov-section-title">Built for clarity in quantum problem solving</h2>
            <p className="ov-about-text">
              The Quantum Oracle Solver makes abstract oracle-based quantum algorithms concrete and
              approachable. Instead of reading static equations, you can construct real unitary oracles,
              run live quantum simulations, inspect circuit layers, and visually verify why quantum
              interference reduces query requirements compared to classical search strategies.
            </p>
          </div>
        </div>
      </section>

      {/* 3. ALGORITHM SHOWCASE */}
      <section id="algorithms">
        <div className="ov-section-head">
          <div className="eyebrow">Algorithm Showcase</div>
          <h2 className="ov-section-title">Core Quantum Oracle Algorithms</h2>
        </div>

        <div className="ov-algo-grid">
          <article className="ov-algo-card">
            <div>
              <span className="module-icon">
                <Binary size={18} />
              </span>
              <h3 className="ov-algo-title">Deutsch–Jozsa Algorithm</h3>
              <p className="ov-algo-desc">
                Identifies whether a black-box Boolean function is guaranteed to be constant (returning
                the same output on every input) or balanced (returning 0 on half of all inputs and 1 on
                the other half) using a single coherent oracle query.
              </p>
            </div>
            <div>
              <button
                type="button"
                className="btn btn-primary"
                onClick={() => onNavigate("deutsch-jozsa")}
              >
                <span>Open Deutsch–Jozsa</span>
                <ArrowRight size={15} />
              </button>
            </div>
          </article>

          <article className="ov-algo-card">
            <div>
              <span className="module-icon">
                <KeyRound size={18} />
              </span>
              <h3 className="ov-algo-title">Bernstein–Vazirani Algorithm</h3>
              <p className="ov-algo-desc">
                Discovers a hidden binary secret string encoded inside a linear oracle function using
                quantum superposition and interference, recovering every bit simultaneously instead of
                probing one bit at a time.
              </p>
            </div>
            <div>
              <button
                type="button"
                className="btn btn-primary"
                onClick={() => onNavigate("bernstein-vazirani")}
              >
                <span>Open Bernstein–Vazirani</span>
                <ArrowRight size={15} />
              </button>
            </div>
          </article>
        </div>
      </section>

      {/* 4. PLATFORM CAPABILITIES */}
      <section>
        <div className="ov-section-head">
          <div className="eyebrow">Platform Capabilities</div>
          <h2 className="ov-section-title">Everything you need to experiment and analyze</h2>
        </div>

        <div className="ov-cap-grid">
          {CAPABILITIES.map(({ title, desc, icon: Icon }) => (
            <div key={title} className="ov-cap-card">
              <span className="module-icon">
                <Icon size={17} />
              </span>
              <h3 className="ov-cap-title">{title}</h3>
              <p className="ov-cap-desc">{desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* 5. HOW IT WORKS */}
      <section>
        <div className="ov-section-head">
          <div className="eyebrow">How It Works</div>
          <h2 className="ov-section-title">Four steps from setup to insight</h2>
        </div>

        <div className="ov-steps-grid">
          {STEPS.map(({ num, title, desc }) => (
            <div key={num} className="ov-step-card">
              <span className="ov-step-num">{num}</span>
              <h3 className="ov-step-title">{title}</h3>
              <p className="ov-step-desc">{desc}</p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
};
