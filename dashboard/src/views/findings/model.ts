/**
 * Findings: the summary page. Everything is read from validated snapshots written by
 * the Python pipeline (multi-provider training scopes, current held-out validation,
 * paired IBM model comparison, and decay snapshots); nothing is estimated here beyond
 * selecting rows for display.
 */
import { evidence, type Estimate } from "../../lib/domain/evidence";
import { CHIP_ORDER, orderChips, type ScoreRow } from "../prospective/model";
export { CHIP_ORDER, orderChips };

export interface ComparisonRow {
  target: string;
  model: string;
  label: string;
  chip: string;
  seenChip: boolean;
  group: "all" | "new" | "anchor" | "extrapolation";
  jobs: number;
  configs: number;
  r2: number | null;
  r2CiLow: number | null;
  r2CiHigh: number | null;
  mae: number | null;
}
export interface Contrast {
  target: string;
  against: string;
  label: string;
  diff: number;
  ciLow: number;
  ciHigh: number;
}
export interface ComparisonPoint {
  target: string;
  chip: string;
  config: string;
  group: "new" | "anchor" | "extrapolation";
  algorithm: string;
  twoQubitGates: number | null;
  qubits?: number | null;
  jobs: number;
  observed: number;
  predicted: number;
}
export interface ComparisonSnapshot {
  schemaVersion: number;
  backend: string;
  manifestHash: string;
  inputs: Record<string, string>;
  status: string;
  best: string;
  labels: Record<string, string>;
  jobs: number;
  chips: string[];
  trainedChips: string[];
  rows: ComparisonRow[];
  contrasts: Contrast[];
  points: ComparisonPoint[];
}



/** Plain-language names. The professor reads these; keep them free of jargon. */
export const TARGETS: Record<string, { name: string; plain: string }> = {
  success: { name: "Success rate", plain: "the share of shots that returned an accepted answer" },
  hellinger: { name: "Hellinger fidelity", plain: "how close the measured results are to the ideal ones (1 = identical)" },
  tvd: { name: "Total variation distance", plain: "how far the measured results are from the ideal ones (0 = identical)" },
  success_adj: { name: "Chance-corrected success", plain: "how much of the gap between guessing and perfect success the circuit closes" },
  dsr: { name: "Differential success rate", plain: "how clearly the correct answer stands out from the strongest wrong one" },
};
export const TARGET_ORDER = ["success", "hellinger", "tvd", "dsr", "success_adj"] as const;

export const CHIPS: Record<string, string> = {
  ibm_fez: "IBM Fez",
  ibm_kingston: "IBM Kingston",
  ibm_marrakesh: "IBM Marrakesh",
  "Cepheus-1-108Q": "Rigetti Cepheus-1-108Q",
  "Forte-Enterprise-1": "IonQ Forte-Enterprise-1",
  "Forte-1": "IonQ Forte-1",
};
export const chipName = (id: string) => CHIPS[id] ?? id;

/**
 * Pick the recommended validation model for a chip based solely on training design:
 * 1. Trained chips with their own fitted model (IBM Fez, IBM Kingston, Rigetti Cepheus-1-108Q, IonQ Forte-Enterprise-1):
 *    chip-specific footprint model.
 * 2. Unseen IBM chip (IBM Marrakesh): shared IBM footprint model.
 * 3. Unseen chip from a single-training-chip provider (IonQ Forte-1): that provider's chip model (Forte-Enterprise-1).
 * 4. Fallback without a provider model: pooled + chip name or pooled model.
 */
export function recommendedValidationRow(
  scores: ScoreRow[],
  backend: string,
  target: string,
): { row: ScoreRow; modelLabel: string } | undefined {
  const pick = (scope: string, regime: ScoreRow["regime"] = "circuit_only") =>
    scores.find(
      (s) => s.backend === backend && s.scope === scope && s.target === target && s.regime === regime && s.group === "all",
    );

  const local = pick(backend, "circuit_only");
  if (local) return { row: local, modelLabel: "Chip-specific model" };
  if (backend.startsWith("ibm_")) {
    const ibmShared = pick("provider_ibm", "circuit_only");
    if (ibmShared) return { row: ibmShared, modelLabel: "IBM shared model" };
  }
  const sameProvider = scores.find(
    (s) => s.backend === backend && s.transfer === "same_provider" && s.target === target && s.regime === "circuit_only" && s.group === "all",
  );
  if (sameProvider) return { row: sameProvider, modelLabel: `${chipName(sameProvider.scope)} model` };
  const pooledChip = pick("pooled", "circuit_chip");
  if (pooledChip) return { row: pooledChip, modelLabel: "Pooled + chip name" };
  const pooled = pick("pooled", "circuit_only");
  if (pooled) return { row: pooled, modelLabel: "Pooled model" };
  return undefined;
}

export const MODELS: Record<string, { name: string; role: string; plain: string }> = {
  per_chip: {
    name: "One model per chip",
    role: "Reference",
    plain: "Trained only on that chip's own runs. For an unseen IBM chip it falls back to the shared IBM model.",
  },
  pooled: {
    name: "One shared model",
    role: "IBM pool",
    plain: "Trained on IBM chips together, without knowing which chip a circuit runs on.",
  },
  pooled_chip: {
    name: "Shared model + chip name",
    role: "Chip identity",
    plain: "Shares circuit structure across chips while letting each chip keep its own quality offset.",
  },
  size: {
    name: "Circuit size only",
    role: "Baseline",
    plain: "Four plain counts: two-qubit gates, depth, qubits, measurements. The bar a richer model has to beat.",
  },
  mixed: {
    name: "Per chip + calibration data",
    role: "Calibration",
    plain: "The per-chip model plus the chip's published error rates on the day.",
  },
};
export const MODEL_ORDER = ["per_chip", "pooled", "pooled_chip", "size", "mixed"] as const;

export const fmt = (v: number | null | undefined, digits = 2) =>
  v == null || !Number.isFinite(v) ? "—" : v.toFixed(digits);
export function row(data: ComparisonSnapshot, model: string, target: string, chip: string, group = "all") {
  return data.rows.find((r) => r.model === model && r.target === target && r.chip === chip && r.group === group);
}
export function contrast(data: ComparisonSnapshot, target: string, against: string) {
  return data.contrasts.find((c) => c.target === target && c.against === against);
}
export type Reading = "unavailable" | "better" | "worse" | "same";
/** Reads a paired difference "best minus alternative": does the best model really win? */
export function reading(c: Contrast | undefined): Reading {
  if (!c) return "unavailable";
  return c.ciLow > 0 ? "better" : c.ciHigh < 0 ? "worse" : "same";
}

export type Verdict = "Supported" | "Not supported" | "Inconclusive" | "Limited data";

/** A claim about every required test needs evidence from each of them. */
export function accuracyVerdict(tests: (Estimate | undefined)[]): Verdict {
  const states = tests.map(evidence);
  if (!states.length || states.includes("Limited data")) return "Limited data";
  if (states.includes("Below target")) return "Not supported";
  return states.includes("Inconclusive") ? "Inconclusive" : "Supported";
}

export function gainVerdict(pair?: { ciLow: number; ciHigh: number }): Verdict {
  if (pair?.ciLow == null || pair.ciHigh == null) return "Limited data";
  if (pair.ciLow > 0) return "Supported";
  return pair.ciHigh <= 0 ? "Not supported" : "Inconclusive";
}

export const HYPOTHESES = {
  h1: {
    id: "H1",
    question: "Can the footprint predict quality?",
    answers: {
      Supported: "Yes, on held-out jobs across all three IBM chips.",
      "Not supported": "No. At least one IBM chip fell below the accuracy target on held-out jobs.",
      Inconclusive: "The held-out jobs leave the result uncertain on at least one IBM chip.",
    },
    text: 'A compact "footprint," constructed from a quantum circuit\'s pre-runtime metrics, contains sufficient information to estimate the execution quality of a quantum algorithm on a quantum device, when validated against ground-truth data from hardware execution.',
    criterion: "For this summary, Fez, Kingston and Marrakesh must each reach R² ≥ 0.80 across the full 95% confidence interval on held-out jobs. Unseen-circuit validation is a separate test.",
  },
  h2: {
    id: "H2",
    question: "Does the model generalize to new circuits?",
    answers: {
      Supported: "Yes, within the sizes tested during training on Fez and Kingston.",
      "Not supported": "No. Predictions fell below target on at least one chip even within the training range.",
      Inconclusive: "The results for new configurations within the training range are inconclusive.",
    },
    text: "Models trained on instances of the selected algorithms (QFT, PE, GO, BV, vTP, GHZ) generalize to unobserved circuit configurations, given that the new jobs use circuits within the same QC paradigm.",
    criterion: "Both Fez and Kingston must reach R² ≥ 0.80 across the full 95% confidence interval on new configurations within the training range. Larger circuits test a separate limit.",
  },
  h3: {
    id: "H3",
    question: "Does the model transfer to a new chip?",
    answers: {
      Supported: "Yes. The model trained on Fez and Kingston met the target on Marrakesh without retraining.",
      "Not supported": "The model trained on Fez and Kingston fell below the target on Marrakesh.",
      Inconclusive: "The confidence interval on Marrakesh spans the accuracy target.",
    },
    text: "A single predictive model trained using the circuit footprint generalizes across different quantum providers.",
    criterion: "We trained the footprint model on IBM Fez and Kingston and tested it on IBM Marrakesh, a chip excluded from training. The full 95% confidence interval for R² must be at or above 0.80.",
  },
  h4: {
    id: "H4",
    question: "Do algorithm benchmarks improve predictions?",
    answers: {
      Supported: "Yes. Adding algorithm circuits improved predictions over random circuits alone.",
      "Not supported": "No. Adding algorithm circuits did not improve predictions over random circuits alone.",
      Inconclusive: "The data do not establish a gain from adding algorithm circuits.",
    },
    text: "Paradigm-specific circuit executions provide complementary information about algorithm execution quality that is not fully captured by random-circuit benchmarks alone.",
    criterion: "Use the all-provider pool. Compare combined training against random circuits alone on the same test jobs. The entire paired 95% confidence interval for the change in R² must be above zero. Equal training sizes provide a separate control.",
  },
} as const;
