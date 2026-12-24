import React, { useEffect, useState } from "react";
import { apiClient } from "./api/client";
import { TopNav } from "./components/TopNav";
import { BernsteinVaziraniPage } from "./pages/BernsteinVaziraniPage";
import { CircuitExplorerPage } from "./pages/CircuitExplorerPage";
import { DeutschJozsaPage } from "./pages/DeutschJozsaPage";
import { DocumentationPage } from "./pages/DocumentationPage";
import { NoiseLabPage } from "./pages/NoiseLabPage";
import { OracleGeneratorPage } from "./pages/OracleGeneratorPage";
import { OverviewPage } from "./pages/OverviewPage";
import { QueryBenchmarkPage } from "./pages/QueryBenchmarkPage";
import type { ExperimentHistoryItem, HealthResponse, PageId } from "./types/quantum";

export const App: React.FC = () => {
  const [activePage, setActivePage] = useState<PageId>("overview");
  const [history, setHistory] = useState<ExperimentHistoryItem[]>([]);
  const [health, setHealth] = useState<HealthResponse | null>(null);

  useEffect(() => {
    let active = true;
    apiClient
      .getHealth()
      .then((res) => {
        if (active) setHealth(res);
      })
      .catch(() => {
        if (active) setHealth(null);
      });
    return () => {
      active = false;
    };
  }, []);

  const recordHistory = (
    module: string,
    configuration: string,
    outcome: string,
    oracleQueries: number
  ) => {
    const item: ExperimentHistoryItem = {
      id: `${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
      timestamp: new Date().toLocaleTimeString([], { hour12: false }),
      module,
      configuration,
      outcome,
      oracleQueries,
    };
    setHistory((prev) => [item, ...prev].slice(0, 12));
  };

  return (
    <div className="app-frame">
      <TopNav activePage={activePage} onSelectPage={setActivePage} health={health} />
      <main className="page-container">
        {activePage === "overview" ? (
          <OverviewPage onNavigate={setActivePage} history={history} health={health} />
        ) : null}
        {activePage === "deutsch-jozsa" ? <DeutschJozsaPage onRecordHistory={recordHistory} /> : null}
        {activePage === "bernstein-vazirani" ? <BernsteinVaziraniPage onRecordHistory={recordHistory} /> : null}
        {activePage === "oracle-generator" ? <OracleGeneratorPage /> : null}
        {activePage === "query-benchmark" ? <QueryBenchmarkPage onRecordHistory={recordHistory} /> : null}
        {activePage === "noise-lab" ? <NoiseLabPage onRecordHistory={recordHistory} /> : null}
        {activePage === "circuit-explorer" ? <CircuitExplorerPage /> : null}
        {activePage === "documentation" ? <DocumentationPage /> : null}
      </main>
    </div>
  );
};

export default App;
