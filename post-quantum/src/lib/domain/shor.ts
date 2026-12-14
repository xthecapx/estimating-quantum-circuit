import type { ShorDetailRow } from "../data/types";

export const SHOR_IDEAL_CEILING = 0.5;

/**
 * Chance-corrected success probability: (p_hat - p_u) / (1 - p_u).
 * Matches Methods Eq. in main.tex.
 */
export function chanceCorrectedSuccess(rawSuccess: number, uniformFloor: number): number {
  if (uniformFloor >= 1) return 0;
  return (rawSuccess - uniformFloor) / (1 - uniformFloor);
}

/**
 * Shor N=15 normalized order-recovery signal s_hat = (p_hat - p_u) / (p_I - p_u),
 * expressed as a percentage (100 * s_hat) without clipping negative values.
 * 0% = uniform random guessing; 100% = ideal noiseless QPU (p_I = 0.5).
 */
export function shorNormalizedSignalPct(
  rawSuccess: number,
  uniformFloor: number,
  idealCeiling: number = SHOR_IDEAL_CEILING,
): number {
  if (idealCeiling === uniformFloor) return 0;
  return ((rawSuccess - uniformFloor) / (idealCeiling - uniformFloor)) * 100;
}

/**
 * Lookup the Shor detail row for a specific backend, base a, and counting width M.
 * Falls back cleanly if the requested M isn't available for that backend/base.
 */
export function findShorRow(
  rows: ShorDetailRow[],
  backend: string,
  baseA: 2 | 4 | 7,
  countingM: number,
): ShorDetailRow | undefined {
  return (
    rows.find((r) => r.backend === backend && r.baseA === baseA && r.countingM === countingM) ??
    rows.find((r) => r.backend === backend && r.baseA === baseA) ??
    rows.find((r) => r.baseA === baseA && r.countingM === countingM)
  );
}

/** Available counting register widths M for a given backend and base a. */
export function availableCountingWidths(
  rows: ShorDetailRow[],
  backend: string,
  baseA: 2 | 4 | 7,
): number[] {
  const widths = rows
    .filter((r) => r.backend === backend && r.baseA === baseA)
    .map((r) => r.countingM);
  return Array.from(new Set(widths)).sort((a, b) => a - b);
}

/** Average normalized signal across available backends per counting width M (Fig. 3a). */
export function shorSeriesByBase(rows: ShorDetailRow[], baseA: 2 | 4 | 7) {
  const byM = new Map<number, number[]>();
  for (const r of rows) {
    if (r.baseA !== baseA) continue;
    const list = byM.get(r.countingM) ?? [];
    list.push(r.normSignalMean * 100);
    byM.set(r.countingM, list);
  }
  return Array.from(byM.entries())
    .sort((a, b) => a[0] - b[0])
    .map(([m, vals]) => ({
      m,
      meanPct: Number((vals.reduce((s, v) => s + v, 0) / vals.length).toFixed(2)),
      minPct: Number(Math.min(...vals).toFixed(2)),
      maxPct: Number(Math.max(...vals).toFixed(2)),
    }));
}

export const shorBases = [4, 2, 7] as const;
export type ShorBase = (typeof shorBases)[number];

/** Powers modulo 15, including the first return to 1. All three bases are coprime to 15. */
export function shorCycle(base: ShorBase) {
  const residues = [1];
  let remainder = 1;
  do {
    remainder = (remainder * base) % 15;
    residues.push(remainder);
  } while (remainder !== 1);
  return { residues, order: residues.length - 1 };
}
