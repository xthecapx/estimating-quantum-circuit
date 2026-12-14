export const SCHEMA_VERSION = "1.0.0";

export type Lang = "en" | "es";

export interface LocalizedText {
  en: string;
  es: string;
}

export interface PaperAuthor {
  name: string;
  affiliation: string;
  corresponding: boolean;
}

export interface PaperMetadata {
  title: string;
  shortTitle: string;
  targetJournal: string;
  authors: PaperAuthor[];
  zenodoDoi: string;
  zenodoUrl: string;
  pdfFilename: string;
}

export interface CalibrationMedian {
  jobs: number;
  configs: number;
  median_2q_error: number;
  median_1q_error: number;
  median_readout_error: number;
  median_t1_us: number;
  median_t2_us: number;
}

export interface ShorControlArm {
  jobs: number;
  mean_signal: number;
  min_signal: number;
  max_signal: number;
}

export interface SummaryMetrics {
  total_jobs: number;
  ibm_jobs: number;
  braket_jobs: number;
  jobs_by_provider: Record<string, number>;
  jobs_by_backend: Record<string, number>;
  ibm_calibration_medians: Record<string, CalibrationMedian>;
  ibm_qpu_usage_seconds: {
    unit: string;
    jobs_with_ru: number;
    total_s: number;
    median_s: number;
    mean_s: number;
    min_s: number;
    max_s: number;
    median_circuit_execution_s: number;
    median_active_run_s: number;
    all_ibm_median_queue_s: number;
    older_whole_second_jobs: number;
    older_whole_second_total_s: number;
    older_whole_second_median_s: number;
    older_whole_second_median_active_run_s: number;
  };
  braket_telemetry: {
    rigetti_jobs: number;
    rigetti_total_shots: number;
    rigetti_median_elapsed_s: number;
    ionq_jobs: number;
    ionq_total_shots: number;
    ionq_median_elapsed_s: number;
  };
  shor_control_comparison: {
    campaign_id: string;
    backend: string;
    config_id: string;
    arms: Record<"twdd" | "tw" | "dd" | "none", ShorControlArm>;
  };
  bootstrap_config: {
    draws: number;
    seed: number;
  };
}

export interface ProvenanceData {
  snapshot_date: string;
  jobs: number;
  reproduction_software: Record<string, string>;
  jobs_by_backend: Record<string, number>;
  runtime_cohorts: Record<string, number>;
  bootstrap: {
    draws: number;
    seed: number;
    family_unit: string;
    shor_interval_unit: string;
  };
  input_sha256: Record<string, string>;
}

export interface CohortRow {
  provider: "ibm" | "rigetti" | "ionq";
  backend: string;
  algorithm: string;
  configs: number;
  jobs: number;
  qubitsMin: number;
  qubitsMax: number;
  twoQMin: number;
  twoQMax: number;
  depthMax: number;
  successMean: number;
  successCiLo: number | null;
  successCiHi: number | null;
  chanceCorrMean: number;
  chanceCorrCiLo: number | null;
  chanceCorrCiHi: number | null;
  hellingerMean: number;
}

export interface QftSrRow {
  provider: "ibm" | "rigetti" | "ionq";
  qubits: number;
  mean: number;
  min: number;
  max: number;
  jobs: number;
}

export interface ScalingRow {
  provider: "ibm" | "rigetti" | "ionq";
  backend: string;
  algorithm: string;
  qubits: number;
  configs: number;
  jobs: number;
  twoQMedian: number;
  depthMedian: number;
  rawSuccessMean: number;
  chanceCorrMean: number;
  chanceCorrCiLo: number | null;
  chanceCorrCiHi: number | null;
  dsrMean: number;
}

export interface ShorDetailRow {
  backend: string;
  baseA: 2 | 4 | 7;
  configId: string;
  countingM: number;
  totalQubits: number;
  jobs: number;
  twoQGates: number;
  depth: number;
  uniformBaseline: number;
  rawSuccessMean: number;
  rawSuccessCiLo: number | null;
  rawSuccessCiHi: number | null;
  normSignalMean: number;
  normSignalCiLo: number | null;
  normSignalCiHi: number | null;
  hellingerMean: number;
}

export interface ShorProtocolRow {
  backend: string;
  configId: string;
  cohort: "historical" | "control";
  suppression: "twdd" | "tw" | "dd" | "none";
  jobs: number;
  signalMean: number;
  signalMin: number;
  signalMax: number;
}

export interface RuntimeCohortRow {
  cohortId: string;
  cohort: string;
  provider: "ibm" | "rigetti" | "ionq";
  jobs: number;
  shotsPerJob: number;
  totalShots: number;
  qpuUsageUnit: string;
  totalQpuUsageS: number | null;
  medianQpuUsageS: number | null;
  minQpuUsageS: number | null;
  maxQpuUsageS: number | null;
  medianCircuitExecS: number | null;
  medianActiveRunS: number | null;
  medianQueueWaitS: number | null;
  medianElapsedS: number | null;
  telemetryNote: string;
}

export interface PaperData {
  schemaVersion: string;
  paper: PaperMetadata;
  summary: SummaryMetrics;
  provenance: ProvenanceData;
  cohorts: CohortRow[];
  qftSrProviders: QftSrRow[];
  ibmOrderFindingCurves: {
    phaseEstimation: Array<{ qubits: number; rawMean: number; chanceCorrMean: number }>;
    qftSr: QftSrRow[];
    shorA4: Array<{ qubits: number; rawMean: number }>;
    shorOrder4: Array<{ qubits: number; rawMean: number }>;
  };
  qftQpeScaling: ScalingRow[];
  groverScaling: ScalingRow[];
  shorDetail: ShorDetailRow[];
  shorByProtocol: ShorProtocolRow[];
  runtimeCohorts: RuntimeCohortRow[];
}

export type ModuleId = "M1" | "M2" | "M3" | "M4" | "M5" | "M6" | "M7" | "M8";
export type ModuleCategory = "capture" | "trust" | "review";

export interface SecurityModule {
  id: ModuleId;
  category: ModuleCategory;
  shortEverydayName: LocalizedText;
  everydayName: LocalizedText;
  formalName: LocalizedText;
  everydayRole: LocalizedText;
  primitives: string;
  quantumThreat: LocalizedText;
  retroactiveCapture: LocalizedText;
  retroactiveRisk: "yes" | "conditional" | "no";
  shorExposure: "direct" | "inherited" | "none";
  groverExposure: "direct" | "none";
  migrationPriority: LocalizedText;
  pqcTarget: LocalizedText;
  bottleneckNote: LocalizedText;
}

export interface PublishedStudy {
  id: string;
  algorithm: "QFT" | "Phase Estimation" | "Shor" | "Grover";
  authors: string;
  year: number;
  preprint: boolean;
  reference: number;
  url: string;
  processor: LocalizedText;
  question: LocalizedText;
  technique: LocalizedText;
  result: LocalizedText;
  meaning: LocalizedText;
}

interface ScaleRow {
  id: string;
  label: LocalizedText;
  summary: LocalizedText;
  interpretation: LocalizedText;
}

export type FtqcEstimate = ScaleRow & (
  | { kind: "empirical"; min: number; max: number; chapter: 2 | 3 }
  | {
      kind: "ftqc";
      target: "ECC-256" | "RSA-2048";
      count: number;
      qualifier: "approximate" | "upperBound";
      source: string;
      url: string;
    }
);
