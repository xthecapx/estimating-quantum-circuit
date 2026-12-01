import { describe, expect, it } from "vitest";
import {
  contrast,
  orderChips,
  points,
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
  it("finds the all-circuits row by default", () => {
    expect(row(data, "per_chip", "success", "a")?.r2).toBe(0.94);
    expect(row(data, "per_chip", "success", "a", "new")?.r2).toBe(0.9);
    expect(row(data, "size", "success", "a")).toBeUndefined();
  });
  it("calls a difference only when its range excludes zero", () => {
    expect(reading(contrast(data, "success", "pooled"))).toBe("better");
    expect(reading(contrast(data, "success", "size"))).toBe("same");
    expect(reading(contrast(data, "success", "mixed"))).toBe("worse");
    expect(reading(undefined)).toBe("same");
  });
  it("states an error as points on the 0-100 scale", () => {
    expect(points(0.054)).toBe("5.4 points");
    expect(points(null)).toBe("—");
  });
  it("selects per-chip for trained chips with their own model, shared IBM for unseen IBM, and pooled+chip for tiny chips", () => {
    const scores = [
      { backend: "ibm_fez", scope: "ibm_fez", target: "success", regime: "circuit_only", group: "all", mae: 0.054 },
      { backend: "ibm_fez", scope: "pooled", target: "success", regime: "circuit_only", group: "all", mae: 0.049 },
      { backend: "ibm_marrakesh", scope: "provider_ibm", target: "success", regime: "circuit_only", group: "all", mae: 0.079 },
      { backend: "Cepheus-1-108Q", scope: "Cepheus-1-108Q", target: "success", regime: "circuit_only", group: "all", mae: 0.119 },
      { backend: "Cepheus-1-108Q", scope: "pooled", target: "success", regime: "circuit_chip", group: "all", mae: 0.163 },
      { backend: "Forte-1", scope: "pooled", target: "success", regime: "circuit_chip", group: "all", mae: 0.266 },
    ] as unknown as ScoreRow[];
    expect(recommendedValidationRow(scores, "ibm_fez", "success")?.row.scope).toBe("ibm_fez");
    expect(recommendedValidationRow(scores, "ibm_marrakesh", "success")?.row.scope).toBe("provider_ibm");
    expect(recommendedValidationRow(scores, "Cepheus-1-108Q", "success")?.row.scope).toBe("Cepheus-1-108Q");
    expect(recommendedValidationRow(scores, "Forte-1", "success")?.row.regime).toBe("circuit_chip");
  });
  it("orders IBM chips before Braket chips", () => {
    const chips = [
      { backend: "Forte-1" },
      { backend: "ibm_marrakesh" },
      { backend: "Cepheus-1-108Q" },
      { backend: "ibm_fez" },
    ] as unknown as ChipRun[];
    expect(orderChips(chips).map((c) => c.backend)).toEqual([
      "ibm_fez",
      "ibm_marrakesh",
      "Cepheus-1-108Q",
      "Forte-1",
    ]);
  });
});
