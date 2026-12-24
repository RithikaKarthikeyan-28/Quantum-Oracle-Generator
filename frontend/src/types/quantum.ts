export type PageId =
  | "overview"
  | "deutsch-jozsa"
  | "bernstein-vazirani"
  | "oracle-generator"
  | "query-benchmark"
  | "noise-lab"
  | "circuit-explorer"
  | "documentation";

export interface ExperimentHistoryItem {
  id: string;
  timestamp: string;
  module: string;
  configuration: string;
  outcome: string;
  oracleQueries: number;
}

export interface CircuitOp {
  name: string;
  label: string;
  qubits: number[];
  clbits: number[];
}

export interface CircuitMetrics {
  n_input_qubits: number;
  n_ancilla_qubits: number;
  total_qubits: number;
  classical_bits: number;
  oracle_queries: number;
  high_level_depth: number;
  decomposed_depth: number;
  high_level_gate_count: number;
  decomposed_gate_count: number;
  cx_count: number;
  h_count: number;
  x_count: number;
  measure_count: number;
  gate_counts_by_op: Record<string, number>;
}

export interface HealthResponse {
  status: string;
  qiskit_version: string;
  aer_version: string;
  min_qubits: number;
  max_qubits: number;
  benchmark_sizes: number[];
  noise_preset: {
    n_qubits: number;
    secret_s: string;
    cx_error_rate: number;
    shots: number;
  };
}

export interface DJRunResponse {
  timestamp: string;
  oracle: {
    oracle_type: string;
    n_qubits: number;
    total_qubits: number;
    gate_count: number;
    cx_count: number;
    x_count: number;
    depth: number;
    mask: string | null;
    use_x_wrapping: boolean;
    gate_counts_by_op: Record<string, number>;
  };
  quantum: {
    n_qubits: number;
    shots: number;
    classification: "Constant" | "Balanced";
    all_zero_probability: number;
    counts: Record<string, number>;
    oracle_queries: number;
    metrics: CircuitMetrics;
    circuit_ops_high: CircuitOp[];
    circuit_ops_decomposed: CircuitOp[];
    ascii_high: string;
    ascii_decomposed: string;
    circuit_png_base64: string;
    decomposed_circuit_png_base64: string;
    histogram_png_base64: string;
    counts_csv: string;
  };
  classical: {
    classification: string;
    inferred_constant_value: number | null;
    queries_used: number;
    worst_case_queries: number;
  };
}

export interface BVRunResponse {
  timestamp: string;
  entered_secret: string;
  recovered_secret: string;
  exact_match: boolean;
  recovery_probability: number;
  n_qubits: number;
  shots: number;
  counts: Record<string, number>;
  oracle_queries: number;
  depth: number;
  gate_stats: Record<string, number>;
  oracle: {
    secret_s: string;
    reversed_secret: string;
    n_qubits: number;
    total_qubits: number;
    cx_count: number;
    gate_count: number;
    depth: number;
  };
  metrics: CircuitMetrics;
  circuit_ops_high: CircuitOp[];
  circuit_ops_decomposed: CircuitOp[];
  ascii_high: string;
  ascii_decomposed: string;
  circuit_png_base64: string;
  decomposed_circuit_png_base64: string;
  histogram_png_base64: string;
  counts_csv: string;
  classical: {
    recovered_secret: string;
    queries_used: number;
    theoretical_queries: number;
  };
}

export interface OraclePreviewResponse {
  algorithm: "Deutsch-Jozsa" | "Bernstein-Vazirani";
  n_qubits: number;
  total_qubits: number;
  gate_count: number;
  cx_count: number;
  depth: number;
  gate_counts_by_op: Record<string, number>;
  circuit_ops: CircuitOp[];
  ascii_circuit: string;
  oracle_png_base64: string;
  truth_table: Array<Record<string, string | number>> | null;
  oracle_type?: string;
  x_count?: number;
  mask?: string | null;
  use_x_wrapping?: boolean;
  secret_s?: string;
  reversed_secret?: string;
}

export interface BenchmarkRow {
  n_qubits: number;
  dj_classical_queries: number;
  dj_quantum_queries: number;
  dj_query_reduction: number;
  dj_speedup_factor: number;
  bv_classical_queries: number;
  bv_quantum_queries: number;
  bv_query_reduction: number;
  bv_speedup_factor: number;
  dj_classical_notation: string;
  dj_quantum_notation: string;
  bv_classical_notation: string;
  bv_quantum_notation: string;
  empirical_dj_classical_queries?: number;
  empirical_dj_quantum_queries?: number;
  dj_quantum_classified?: string;
  empirical_bv_classical_queries?: number;
  empirical_bv_quantum_queries?: number;
  bv_quantum_exact_match?: boolean;
  simulation_shots?: number;
  dj_classical_wall_ms?: number;
  dj_quantum_sim_wall_ms?: number;
  bv_classical_wall_ms?: number;
  bv_quantum_sim_wall_ms?: number;
}

export interface BenchmarkResponse {
  include_empirical: boolean;
  rows: BenchmarkRow[];
  csv_content: string;
  charts_png_base64: Record<string, string>;
}

export interface NoiseNeighbourError {
  bitstring: string;
  count: number;
  probability: number;
  hamming_distance: number;
}

export interface NoiseRunResponse {
  secret_s: string;
  n_qubits: number;
  cx_error_rate: number;
  shots: number;
  circuit_depth: number;
  cx_gate_count: number;
  ideal_counts: Record<string, number>;
  noisy_counts: Record<string, number>;
  exact_recovery_count: number;
  exact_recovery_probability: number;
  incorrect_measurement_probability: number;
  most_frequent_noisy_bitstring: string;
  most_frequent_noisy_count: number;
  hamming_distribution: Record<string, number>;
  hamming_probabilities: Record<string, number>;
  mean_hamming_distance: number;
  neighbour_errors: NoiseNeighbourError[];
  majority_vote: {
    recovered_secret: string;
    matches_secret: boolean;
    per_bit_correct_fraction: number[];
    per_bit_one_fraction: number[];
    tied_bit_positions: number[];
  };
  batch_majority_vote: {
    num_runs: number;
    shots_per_run: number;
    run_modal_secrets: string[];
    run_bitwise_secrets: string[];
    modal_majority_secret: string;
    modal_majority_matches: boolean;
    bitwise_majority_secret: string;
    bitwise_majority_matches: boolean;
    single_run_exact_match_rate: number;
  } | null;
  comparison_png_base64: string;
  hamming_png_base64: string;
  csv_content: string;
}

export interface ExplorerResponse {
  algorithm: "Deutsch-Jozsa" | "Bernstein-Vazirani";
  oracle_gate_count: number;
  metrics: CircuitMetrics;
  circuit_ops_high: CircuitOp[];
  circuit_ops_decomposed: CircuitOp[];
  ascii_high: string;
  ascii_decomposed: string;
  circuit_png_base64: string;
  decomposed_circuit_png_base64: string;
}

export interface QubitBlochState {
  qubit: number;
  label: string;
  rx: number;
  ry: number;
  rz: number;
  radius: number;
  purity: number;
  p0: number;
  p1: number;
  is_mixed: boolean;
  state_label: string;
}

export interface StepProbability {
  bitstring: string;
  probability: number;
}

export interface ExecutionStep {
  step_index: number;
  op_index: number | null;
  gate_name: string;
  gate_label: string;
  qubits: number[];
  clbits: number[];
  is_measurement: boolean;
  description: string;
  bloch_vectors: QubitBlochState[];
  input_probabilities: StepProbability[];
}

export interface CircuitTraceResponse {
  algorithm: "Deutsch-Jozsa" | "Bernstein-Vazirani";
  n_input_qubits: number;
  total_qubits: number;
  classical_bits: number;
  circuit_ops: CircuitOp[];
  steps: ExecutionStep[];
}
