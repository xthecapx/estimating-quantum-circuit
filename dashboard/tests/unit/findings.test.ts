import { errorText, evidence, interval } from "../../src/lib/domain/evidence";
import { describe, expect, it } from "vitest";
import {
  accuracyVerdict,
  gainVerdict,
  contrast,
  orderChips,
  reading,
  recommendedValidationRow,
  row,
  type ComparisonSnapshot,
} from "../../src/views/findings/model";
import type { ChipRun, ScoreRow } from "../../src/views/prospective/model";

const data = {
  rows: [
    { target: "success", model: "per_chip", chip: "a", group: "all", r2: 0.94, mae: 0.054 },
    { target: "success", model: "pooled", chip: "a", group: "all", r2: 0.9, mae: 0.07 },
    { target: "success", model: "per_chip", chip: "a", group: "new", r2: 0.9, mae: 0.05 },
  ],
  contrasts: [
    { target: "success", against: "pooled", diff: 0.04, ciLow: 0.01, ciHigh: 0.08 },
    { target: "success", against: "size", diff: 0.01, ciLow: -0.02, ciHigh: 0.03 },
    { target: "success", against: "mixed", diff: -0.03, ciLow: -0.06, ciHigh: -0.01 },
  ],
} as unknown as ComparisonSnapshot;

describe("findings model", () => {
  it("distinguishes a supported answer from missing and inconclusive tests", () => {
    const pass = {r2:0.91,r2CiLow:0.8,r2CiHigh:0.96,mae:0.05};
    expect(accuracyVerdict([pass,pass])).toBe("Supported");
    expect(accuracyVerdict([pass,{...pass,r2CiLow:0.79}])).toBe("Inconclusive");
    expect(accuracyVerdict([pass,{...pass,r2:0.6,r2CiLow:0.4,r2CiHigh:0.73}])).toBe("Not supported");
    expect(accuracyVerdict([pass,undefined])).toBe("Limited data");
    expect(accuracyVerdict([])).toBe("Limited data");
    expect(gainVerdict({ciLow:0,ciHigh:0.6})).toBe("Inconclusive");
    expect(gainVerdict({ciLow:0.1,ciHigh:0.6})).toBe("Supported");
    expect(gainVerdict({ciLow:-0.4,ciHigh:-0.1})).toBe("Not supported");
    expect(gainVerdict()).toBe("Limited data");
  });
  it("finds the all-circuits row by default", () => {
    expect(row(data, "per_chip", "success", "a")?.r2).toBe(0.94);
    expect(row(data, "per_chip", "success", "a", "new")?.r2).toBe(0.9);
    expect(row(data, "size", "success", "a")).toBeUndefined();
  });
  it("calls a difference only when its range excludes zero", () => {
    expect(reading(contrast(data, "success", "pooled"))).toBe("better");
    expect(reading(contrast(data, "success", "size"))).toBe("same");
    expect(reading(contrast(data, "success", "mixed"))).toBe("worse");
    expect(reading(undefined)).toBe("unavailable");
  });
  it("uses percentage points only for success rate", () => {
    expect(errorText("success", 0.054)).toBe("5.4 pp");
    expect(errorText("tvd", 0.054)).toBe("0.054");
    expect(errorText("success", null)).toBe("—");
  });
  it("uses unrounded interval endpoints and separates missing evidence", () => {
    const score = {r2: 0.77, mae: 0.12, r2CiLow: 0.65, r2CiHigh: 0.7993};
    expect(evidence(score)).toBe("Below target");
    expect(interval(score)).toBe("[0.65, 0.7993]");
    expect(evidence({...score, r2CiHigh: 0.8})).toBe("Inconclusive");
    expect(evidence({...score, r2:0.9, r2CiLow:0.8, r2CiHigh:0.99})).toBe("Meets target");
    expect(evidence({...score, r2CiHigh: null})).toBe("Limited data");
  });
  it("selects per-chip for trained chips, shared IBM for unseen IBM, and Enterprise model for unseen Forte-1", () => {
    const scores = [
      { backend: "ibm_fez", scope: "ibm_fez", target: "success", regime: "circuit_only", group: "all", mae: 0.054 },
      { backend: "ibm_fez", scope: "pooled", target: "success", regime: "circuit_only", group: "all", mae: 0.049 },
      { backend: "ibm_marrakesh", scope: "provider_ibm", target: "success", regime: "circuit_only", group: "all", mae: 0.079 },
      { backend: "Cepheus-1-108Q", scope: "Cepheus-1-108Q", target: "success", regime: "circuit_only", group: "all", mae: 0.119 },
      { backend: "Cepheus-1-108Q", scope: "pooled", target: "success", regime: "circuit_chip", group: "all", mae: 0.163 },
      { backend: "Forte-Enterprise-1", scope: "Forte-Enterprise-1", target: "success", regime: "circuit_only", group: "all", mae: 0.044 },
      { backend: "Forte-1", scope: "Forte-Enterprise-1", transfer: "same_provider", target: "success", regime: "circuit_only", group: "all", mae: 0.055 },
      { backend: "Forte-1", scope: "pooled", transfer: "pooled", target: "success", regime: "circuit_chip", group: "all", mae: 0.266 },
    ] as unknown as ScoreRow[];
    expect(recommendedValidationRow(scores, "ibm_fez", "success")?.row.scope).toBe("ibm_fez");
    expect(recommendedValidationRow(scores, "ibm_marrakesh", "success")?.row.scope).toBe("provider_ibm");
    expect(recommendedValidationRow(scores, "Cepheus-1-108Q", "success")?.row.scope).toBe("Cepheus-1-108Q");
    expect(recommendedValidationRow(scores, "Forte-Enterprise-1", "success")?.row.scope).toBe("Forte-Enterprise-1");
    expect(recommendedValidationRow(scores, "Forte-1", "success")?.row.scope).toBe("Forte-Enterprise-1");
  });
  it("orders IBM chips before Braket chips", () => {
    const chips = [
      { backend: "Forte-1" },
      { backend: "Forte-Enterprise-1" },
      { backend: "ibm_marrakesh" },
      { backend: "Cepheus-1-108Q" },
      { backend: "ibm_fez" },
    ] as unknown as ChipRun[];
    expect(orderChips(chips).map((c) => c.backend)).toEqual([
      "ibm_fez",
      "ibm_marrakesh",
      "Cepheus-1-108Q",
      "Forte-Enterprise-1",
      "Forte-1",
    ]);
  });
});
