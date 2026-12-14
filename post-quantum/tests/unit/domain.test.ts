import fs from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";
import { SECURITY_MODULES, PUBLISHED_STUDIES, FTQC_ESTIMATES } from "../../src/lib/data/curated";
import type { PaperData } from "../../src/lib/data/types";
import { chanceCorrectedSuccess, shorNormalizedSignalPct, shorSeriesByBase, shorCycle } from "../../src/lib/domain/shor";
import { buildMigrationMarkdownBrief, evaluateMosca, runHorizonSweep } from "../../src/lib/domain/mosca";
import { cohortMetricPct, ibmFiveQubitGrover } from "../../src/lib/domain/benchmarks";
import { buildCitation } from "../../src/lib/domain/citation";

const dataPath = path.resolve(__dirname, "../../public/data/paper-data.json");
const paperData = JSON.parse(fs.readFileSync(dataPath, "utf-8")) as PaperData;

describe("Paper data invariants", () => {
  it("matches the updated manuscript title and 2,919-job frozen corpus", () => {
    expect(paperData.paper.title).toBe(
      "Measuring the scalability of cryptanalytic algorithm components for risk assessment",
    );
    expect(paperData.summary.total_jobs).toBe(2919);
    expect(paperData.summary.ibm_qpu_usage_seconds.total_s).toBe(4582);
    expect(paperData.cohorts).toHaveLength(34);
    expect(paperData.shorDetail).toHaveLength(27);
    expect(paperData.runtimeCohorts.reduce((s, r) => s + r.jobs, 0)).toBe(2919);
  });

  it("uses configuration-weighted phase estimates in the IBM explorer", () => {
    const point = paperData.ibmOrderFindingCurves.phaseEstimation[0];
    expect(point.qubits).toBe(3);
    expect(point.rawMean).toBeCloseTo(0.95961792, 4);
    expect(point.chanceCorrMean).toBeCloseTo(0.83847191, 4);
  });

  it("curated tables match paper structure (8 modules, 9 studies, 6 scale rows)", () => {
    expect(SECURITY_MODULES.map((m) => m.id)).toEqual(["M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8"]);
    expect(PUBLISHED_STUDIES).toHaveLength(9);
    expect(FTQC_ESTIMATES).toHaveLength(6);
  });
});

describe("Shor and chance-corrected metric math", () => {
  it("finds the first return to 1 and the halfway value for each base", () => {
    expect(shorCycle(4)).toEqual({ residues: [1, 4, 1], order: 2 });
    expect(shorCycle(2)).toEqual({ residues: [1, 2, 4, 8, 1], order: 4 });
    expect(shorCycle(7)).toEqual({ residues: [1, 7, 4, 13, 1], order: 4 });
    for (const row of paperData.shorDetail) {
      const { order, residues } = shorCycle(row.baseA);
      expect(residues[order / 2]).toBe(4);
      expect(2 ** row.countingM % order).toBe(0);
      expect(row.totalQubits).toBe(row.countingM + 4);
    }
  });

  it("reproduces 3-qubit Phase Estimation chance correction above 75% guessing floor", () => {
    const adj = chanceCorrectedSuccess(0.96, 0.75);
    expect(adj).toBeCloseTo(0.84, 3);
  });

  it("reproduces Shor N=15 normalized signal without clipping negative values", () => {
    // At M=3, p_U=0.25, p_I=0.5. Raw 0.241 -> negative signal (-3.6%)
    expect(shorNormalizedSignalPct(0.241, 0.25)).toBeCloseTo(-3.6, 1);
    // Ideal 0.5 -> +100%
    expect(shorNormalizedSignalPct(0.5, 0.25)).toBeCloseTo(100, 5);
    // Uniform 0.25 -> 0%
    expect(shorNormalizedSignalPct(0.25, 0.25)).toBeCloseTo(0, 5);
  });

  it("aggregates Shor series across bases cleanly", () => {
    const a4 = shorSeriesByBase(paperData.shorDetail, 4);
    const a2 = shorSeriesByBase(paperData.shorDetail, 2);
    expect(a4[0].m).toBe(2);
    expect(a4.every((pt) => pt.meanPct > 5)).toBe(true);
    expect(a2.every((pt) => Math.abs(pt.meanPct) < 5)).toBe(true);
  });

  it("extracts 5-qubit IBM Grover rows matching paper text (6.9%–19.3%)", () => {
    const g5 = ibmFiveQubitGrover(paperData.groverScaling);
    expect(g5).toHaveLength(3);
    const pcts = g5.map((r) => Number((r.rawSuccessMean * 100).toFixed(1)));
    expect(Math.min(...pcts)).toBeCloseTo(6.9, 1);
    expect(Math.max(...pcts)).toBeCloseTo(19.3, 1);
    expect(cohortMetricPct(paperData.cohorts[0], "raw")).toBeGreaterThan(70);
  });
});

describe("Mosca X + Y > Z sensitivity engine", () => {
  it("flags overlap when X + Y > Z and reduces exposure when defenses activate", () => {
    const baseline = evaluateMosca({
      secrecyYears: 20,
      migrationYears: 5,
      horizonYears: 15,
      hybridTlsM1: false,
      rewrapArchivesM2M5: false,
      stagePkiSigningM3M4: false,
      auditSymmetricM6M8: false,
    });
    expect(baseline.atRisk).toBe(true);
    expect(baseline.overlapYears).toBe(10);
    expect(baseline.moduleStates.M1).toBe("exposed");
    expect(baseline.moduleStates.M2).toBe("exposed");

    const defended = evaluateMosca({
      secrecyYears: 20,
      migrationYears: 5,
      horizonYears: 15,
      hybridTlsM1: true,
      rewrapArchivesM2M5: true,
      stagePkiSigningM3M4: true,
      auditSymmetricM6M8: true,
    });
    expect(defended.effectiveTotal).toBeLessThan(baseline.effectiveTotal);
    expect(defended.atRisk).toBe(false);
    expect(defended.moduleStates.M1).toBe("mitigated");
    expect(defended.moduleStates.M3).toBe("mitigated");
  });

  it("uses the last modeled exposure in the verdict, sweep and brief", () => {
    const scenario = {
      secrecyYears: 20, migrationYears: 5, horizonYears: 12,
      hybridTlsM1: true, rewrapArchivesM2M5: true, stagePkiSigningM3M4: false, auditSymmetricM6M8: false,
    };
    expect(evaluateMosca(scenario)).toMatchObject({
      archiveExposureEnd: 13, effectiveTotal: 13, atRisk: true, overlapYears: 1,
    });
    expect(runHorizonSweep(scenario).find(row => row.z === 12)?.overlapYears).toBe(1);
    expect(buildMigrationMarkdownBrief(scenario, "en")).toContain("13 years (1 yr overlap)");
    for (const horizonYears of [13, 14]) {
      expect(evaluateMosca({...scenario, horizonYears}).atRisk).toBe(false);
    }
  });

  it("sweeps all 4 horizons and builds bilingual Markdown briefs", () => {
    const controls = {
      secrecyYears: 10,
      migrationYears: 6,
      horizonYears: 15,
      hybridTlsM1: true,
      rewrapArchivesM2M5: false,
      stagePkiSigningM3M4: false,
      auditSymmetricM6M8: false,
    };
    const sweep = runHorizonSweep(controls);
    expect(sweep.map((s) => s.z)).toEqual([8, 12, 18, 25]);
    expect(buildMigrationMarkdownBrief(controls, "en")).toContain("Mosca X + Y > Z");
    expect(buildMigrationMarkdownBrief(controls, "es")).toContain("Modelo Mosca X + Y > Z");
  });
});

describe("Citation generator (BibTeX, APA 7, IEEE, Plain)", () => {
  const githubPdf =
    "https://github.com/xthecapx/estimating-quantum-circuit/blob/main/papers/quantum-security-ground-truth/main.pdf";

  it("generates all four formats referencing the GitHub PDF and full manuscript metadata", () => {
    const bib = buildCitation(paperData.paper, "bibtex");
    expect(bib).toContain("@unpublished{sierrasosa2026scalability,");
    expect(bib).toContain("Garc{\\'e}s, Kelly");
    expect(bib).toContain(paperData.paper.title);
    expect(bib).toContain(githubPdf);

    const apa = buildCitation(paperData.paper, "apa");
    expect(apa).toContain("Sierra-Sosa, D., Lalinde-Pulido, J. G., Garcés, K., & Marquez, C. (2026).");
    expect(apa).toContain(paperData.paper.title);
    expect(apa).toContain(githubPdf);

    const ieee = buildCitation(paperData.paper, "ieee");
    expect(ieee).toContain("D. Sierra-Sosa, J. G. Lalinde-Pulido, K. Garcés, and C. Marquez");
    expect(ieee).toContain(paperData.paper.title);
    expect(ieee).toContain(githubPdf);

    const plain = buildCitation(paperData.paper, "plain");
    expect(plain).toContain("Garcés, K., & Marquez, C. (2026).");
    expect(plain).toContain(`PDF: ${githubPdf}`);
  });
});
