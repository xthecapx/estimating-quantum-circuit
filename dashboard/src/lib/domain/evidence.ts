import type { ScoreRow } from "../../views/prospective/model";
import type { SplitMetrics } from "../../views/estimation/model";

export const threshold = 0.8;
export type Estimate = Pick<SplitMetrics, "r2" | "r2CiLow" | "r2CiHigh" | "mae">;
export interface Result {
  id: string;
  label: string;
  model: string;
  score: Estimate;
  jobs: number;
  configs?: number;
  held?: ScoreRow;
}

export function evidence(s?: Estimate) {
  if (s?.r2 == null || s.r2CiLow == null || s.r2CiHigh == null) return "Limited data";
  if (s.r2CiLow >= threshold) return "Meets target";
  if (s.r2CiHigh < threshold) return "Below target";
  return "Inconclusive";
}

export function interval(s: Estimate) {
  const endpoint = (n: number) => n.toFixed(Math.abs(n - threshold) < 0.005 ? 4 : 2);
  return s.r2CiLow == null || s.r2CiHigh == null ? "No interval" :
    "[" + endpoint(s.r2CiLow) + ", " + endpoint(s.r2CiHigh) + "]";
}

export function errorText(target: string, mae?: number | null) {
  if (mae == null || !Number.isFinite(mae)) return "—";
  return target === "success" ? (100 * mae).toFixed(1) + " pp" : mae.toFixed(3);
}

export function scaleFor(rows: Result[]) {
  const lows = rows.flatMap(({ score }) =>
    score.r2CiLow != null ? [score.r2CiLow, score.r2 ?? 0] : score.r2 != null ? [score.r2] : [],
  );
  const min = Math.floor(Math.min(0, ...lows) * 10) / 10;
  return { min, position: (v: number) => (v - min) / (1 - min) * 100 };
}

export function headline(rows: Result[], cv: boolean, measure: string) {
  if (!rows.length) return "No scores available for this measure";
  const passes = rows.filter(r => evidence(r.score) === "Meets target");
  const ibm = rows.filter(r => r.id.startsWith("ibm_"));
  const title = measure === "success rate" ? "Success-rate predictions" : "Predictions of " + measure;
  if (!cv && ibm.length > 1 && ibm.every(r => passes.includes(r)))
    return title + " met the accuracy target on all " + (ibm.length === 3 ? "three" : ibm.length) + " IBM chips.";
  if (passes.length === 1) return "Only " + passes[0].label + " met the target for " + measure + (cv ? " on unseen circuits." : " on held-out jobs.");
  if (passes.length) return passes.length + " of " + rows.length + " models met the target for " + measure + ".";
  if (rows.every(r => evidence(r.score) === "Inconclusive" || evidence(r.score) === "Limited data"))
    return "The evidence for predicting " + measure + " remains inconclusive.";
  return "No model clearly met the target for " + measure + (cv ? " on unseen circuits." : " on held-out jobs.");
}
