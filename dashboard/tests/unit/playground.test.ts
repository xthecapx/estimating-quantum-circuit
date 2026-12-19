import { describe, expect, it } from "vitest";
import parity from "./playground_parity.json";
import {
  calculateBraketCost,
  evalModel,
  predictIbmCost,
  type CostModelArtifact,
  type JsStep,
} from "../../src/views/playground/infer";

describe("playground JS inference parity against Python", () => {
  for (const tc of parity.qualityCases) {
    it(`matches Python within 1e-4 for ${tc.estimatorKind} (${tc.name})`, () => {
      const raw = evalModel(tc.model as JsStep, tc.input);
      const [lo, hi] = tc.clipBounds;
      const clipped = Math.max(lo, Math.min(hi, raw));
      expect(Math.abs(clipped - tc.expected)).toBeLessThan(1e-4);
    });
  }

  it("matches IBM HybridCostModel at 1,024 shots (physical + GBR residual)", () => {
    const model = parity.costCase.model as CostModelArtifact;
    const res = predictIbmCost(model, parity.costCase.input1024);
    expect(res.residualApplied).toBe(true);
    expect(Math.abs(res.predictedSeconds - parity.costCase.expected1024)).toBeLessThan(1e-5);
  });

  it("matches IBM HybridCostModel at 4,096 shots (physical scaling only)", () => {
    const model = parity.costCase.model as CostModelArtifact;
    const res = predictIbmCost(model, parity.costCase.input4096);
    expect(res.residualApplied).toBe(false);
    expect(res.residualSeconds).toBe(0);
    expect(Math.abs(res.predictedSeconds - parity.costCase.expected4096)).toBeLessThan(1e-5);
  });

  it("calculates exact AWS Braket prices for Rigetti and IonQ", () => {
    const model = parity.costCase.model as CostModelArtifact;
    const rigetti = model.braket.devices.find((d) => d.id === "Cepheus-1-108Q")!;
    const ionq = model.braket.devices.find((d) => d.id === "Forte-Enterprise-1")!;

    const rig = calculateBraketCost(rigetti, 1024, 2);
    expect(rig.perTaskUsd).toBeCloseTo(0.7352, 6);
    expect(rig.totalUsd).toBeCloseTo(1.4704, 6);

    const iq = calculateBraketCost(ionq, 100, 3);
    expect(iq.perTaskUsd).toBeCloseTo(8.3, 6);
    expect(iq.totalUsd).toBeCloseTo(24.9, 6);
  });
});
