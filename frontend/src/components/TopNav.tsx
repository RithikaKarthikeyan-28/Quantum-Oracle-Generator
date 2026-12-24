import React, { useState } from "react";
import {
  Activity,
  Binary,
  BookOpen,
  Box,
  Cpu,
  KeyRound,
  Menu,
  TrendingUp,
  Waves,
  X,
  type LucideIcon,
} from "lucide-react";
import type { HealthResponse, PageId } from "../types/quantum";

interface TopNavProps {
  activePage: PageId;
  onSelectPage: (page: PageId) => void;
  health: HealthResponse | null;
}

const NAV_ITEMS: Array<{ id: PageId; label: string; icon: LucideIcon }> = [
  { id: "overview", label: "Overview", icon: Activity },
  { id: "deutsch-jozsa", label: "Deutsch–Jozsa", icon: Binary },
  { id: "bernstein-vazirani", label: "Bernstein–Vazirani", icon: KeyRound },
  { id: "oracle-generator", label: "Oracles", icon: Box },
  { id: "query-benchmark", label: "Benchmarks", icon: TrendingUp },
  { id: "noise-lab", label: "Noise", icon: Waves },
  { id: "circuit-explorer", label: "Circuits", icon: Cpu },
  { id: "documentation", label: "Docs", icon: BookOpen },
];

export const TopNav: React.FC<TopNavProps> = ({ activePage, onSelectPage, health }) => {
  const [menuOpen, setMenuOpen] = useState<boolean>(false);

  const handleNavigate = (page: PageId) => {
    onSelectPage(page);
    setMenuOpen(false);
  };

  return (
    <header className="topnav">
      <div className="topnav-inner">
        <button type="button" className="topnav-brand" onClick={() => handleNavigate("overview")}>
          <span className="brand-mark" aria-hidden="true">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
              <circle cx="12" cy="12" r="9" stroke="#22D3EE" strokeWidth="1.5" strokeOpacity="0.85" />
              <ellipse cx="12" cy="12" rx="9" ry="4" stroke="#38BDF8" strokeWidth="1.2" strokeOpacity="0.7" transform="rotate(-35 12 12)" />
              <ellipse cx="12" cy="12" rx="9" ry="4" stroke="#00D4B8" strokeWidth="1.2" strokeOpacity="0.7" transform="rotate(35 12 12)" />
              <circle cx="12" cy="12" r="2.2" fill="#22D3EE" />
            </svg>
          </span>
          <span className="brand-text">
            <span className="brand-title">Quantum Oracle Lab</span>
            <span className="brand-sub">
              {health ? `Qiskit ${health.qiskit_version} · Aer ${health.aer_version}` : "Oracle & Complexity Solver"}
            </span>
          </span>
        </button>

        <nav className="topnav-links" aria-label="Primary Navigation">
          {NAV_ITEMS.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              type="button"
              onClick={() => handleNavigate(id)}
              className={`topnav-link ${activePage === id ? "active" : ""}`}
            >
              <Icon size={14} />
              <span>{label}</span>
            </button>
          ))}
        </nav>

        <div className="engine-status" title="Live backend status from /api/health">
          <span className={`status-dot ${health ? "" : "offline"}`} />
          <span>{health ? `LIVE · ${health.min_qubits}–${health.max_qubits}Q` : "CONNECTING"}</span>
        </div>

        <button
          type="button"
          className="mobile-menu-btn"
          aria-expanded={menuOpen}
          onClick={() => setMenuOpen((prev) => !prev)}
        >
          {menuOpen ? <X size={16} /> : <Menu size={16} />}
          <span>{menuOpen ? "Close" : "Menu"}</span>
        </button>
      </div>

      {menuOpen ? (
        <div className="mobile-drawer">
          {NAV_ITEMS.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              type="button"
              onClick={() => handleNavigate(id)}
              className={`mobile-drawer-link ${activePage === id ? "active" : ""}`}
            >
              <Icon size={15} />
              <span>{label}</span>
            </button>
          ))}
        </div>
      ) : null}
    </header>
  );
};
