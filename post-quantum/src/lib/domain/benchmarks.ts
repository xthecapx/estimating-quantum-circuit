import type { CohortRow, ScalingRow } from "../data/types";

export type MetricMode = "raw" | "chanceCorrected";

export const BACKEND_LABELS: Record<string, string> = {
  ibm_fez: "IBM Fez (156q Heron r2)",
  ibm_kingston: "IBM Kingston (156q Heron r2)",
  ibm_marrakesh: "IBM Marrakesh (156q Heron r2)",
  "Cepheus-1-108Q": "Rigetti Cepheus-1-108Q (108q)",
  "Forte-1": "IonQ Forte-1 (36q, n=10 expl.)",
};

export const ALGORITHM_LABELS: Record<string, { en: string; es: string }> = {
  "BERNSTEIN-VAZIRANI": { en: "Bernstein–Vazirani", es: "Bernstein–Vazirani" },
  GHZ: { en: "GHZ state", es: "Estado GHZ" },
  GROVER: { en: "Grover search", es: "Búsqueda de Grover" },
  "PHASE-ESTIMATION": { en: "Phase estimation", es: "Estimación de fase" },
  QFT: { en: "QFT", es: "QFT" },
  "RANDOM-VOLUMETRIC": { en: "Random volumetric", es: "Volumétrico aleatorio" },
  SHOR: { en: "Shor (N=15)", es: "Shor (N=15)" },
  VTP: { en: "Teleportation (vTP)", es: "Teletransportación (vTP)" },
};

export function cohortMetricPct(row: CohortRow, mode: MetricMode): number {
  const v = mode === "raw" ? row.successMean : row.chanceCorrMean;
  return Number((v * 100).toFixed(1));
}

export function cohortIntervalPct(row: CohortRow, mode: MetricMode): [number, number] | null {
  const lo = mode === "raw" ? row.successCiLo : row.chanceCorrCiLo;
  const hi = mode === "raw" ? row.successCiHi : row.chanceCorrCiHi;
  if (lo === null || hi === null) return null;
  return [Number((lo * 100).toFixed(1)), Number((hi * 100).toFixed(1))];
}

export function scalingMetricPct(row: ScalingRow, mode: MetricMode): number {
  const v = mode === "raw" ? row.rawSuccessMean : row.chanceCorrMean;
  return Number((v * 100).toFixed(1));
}

/**
 * Compute IBM 5-qubit Grover summary stats across available Heron r2 chips.
 */
export function ibmFiveQubitGrover(rows: ScalingRow[]) {
  return rows
    .filter((r) => r.provider === "ibm" && r.qubits === 5)
    .sort((a, b) => a.backend.localeCompare(b.backend));
}
