import type {
  BVRunResponse,
  BenchmarkResponse,
  CircuitTraceResponse,
  DJRunResponse,
  ExplorerResponse,
  HealthResponse,
  NoiseRunResponse,
  OraclePreviewResponse,
} from "../types/quantum";

async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!response.ok) {
    let detail = `Request failed with status ${response.status}`;
    try {
      const payload = (await response.json()) as { detail?: string };
      if (payload.detail) {
        detail = payload.detail;
      }
    } catch {
      // Ignore JSON parse fallback
    }
    throw new Error(detail);
  }
  return (await response.json()) as T;
}

export const apiClient = {
  getHealth: () => requestJson<HealthResponse>("/api/health"),

  runDeutschJozsa: (body: {
    case: string;
    n: number;
    shots: number;
    seed: number | null;
    use_x_wrapping: boolean;
    mask?: string | null;
  }) =>
    requestJson<DJRunResponse>("/api/dj/run", {
      method: "POST",
      body: JSON.stringify(body),
    }),

  runBernsteinVazirani: (body: { secret_s: string; shots: number; seed?: number | null }) =>
    requestJson<BVRunResponse>("/api/bv/run", {
      method: "POST",
      body: JSON.stringify(body),
    }),

  getRandomSecret: (n: number) =>
    requestJson<{ secret_s: string }>(`/api/bv/random-secret?n=${n}`),

  previewOracle: (body: {
    algorithm: string;
    n: number;
    dj_case: string;
    use_x_wrapping: boolean;
    seed: number | null;
    secret_s: string;
  }) =>
    requestJson<OraclePreviewResponse>("/api/oracle/preview", {
      method: "POST",
      body: JSON.stringify(body),
    }),

  runBenchmark: (body: {
    qubit_sizes: number[];
    include_empirical: boolean;
    shots: number;
    seed?: number;
  }) =>
    requestJson<BenchmarkResponse>("/api/benchmark", {
      method: "POST",
      body: JSON.stringify(body),
    }),

  runNoiseExperiment: (body: {
    secret_s: string;
    cx_error_rate: number;
    shots: number;
    seed: number | null;
    run_batch_mv: boolean;
  }) =>
    requestJson<NoiseRunResponse>("/api/noise/run", {
      method: "POST",
      body: JSON.stringify(body),
    }),

  exploreCircuit: (body: {
    algorithm: string;
    n: number;
    dj_case: string;
    secret_s: string;
  }) =>
    requestJson<ExplorerResponse>("/api/explorer", {
      method: "POST",
      body: JSON.stringify(body),
    }),

  getCircuitTrace: (body: {
    algorithm: string;
    n: number;
    dj_case: string;
    secret_s: string;
  }) =>
    requestJson<CircuitTraceResponse>("/api/explorer/trace", {
      method: "POST",
      body: JSON.stringify(body),
    }),
};

export function downloadTextFile(content: string, filename: string, mimeType = "text/csv"): void {
  const blob = new Blob([content], { type: `${mimeType};charset=utf-8;` });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  document.body.removeChild(anchor);
  URL.revokeObjectURL(url);
}

export function downloadBase64Png(base64Data: string, filename: string): void {
  const anchor = document.createElement("a");
  anchor.href = `data:image/png;base64,${base64Data}`;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  document.body.removeChild(anchor);
}
