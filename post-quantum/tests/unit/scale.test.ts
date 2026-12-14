import { describe, expect, it } from "vitest";
import { FTQC_ESTIMATES, PUBLISHED_STUDIES } from "../../src/lib/data/curated";
import { matchesStudy, qubitAxis } from "../../src/lib/domain/scale";

describe("Table 5 search", () => {
  const find = (query: string) => PUBLISHED_STUDIES.filter(row => matchesStudy(row, query)).map(row => row.id);

  it("matches authors, processors, techniques and results in both languages", () => {
    expect(find("baumer")).toEqual(["baumer2024"]);
    expect(find("  VOTACIÓN   IonQ ")).toEqual(["chen2024"]);
    expect(find("DD")).toEqual(["baumer2024", "aumann2026", "coote2026", "pokharel2024", "tenev2026"]);
    expect(find("Parity twine")).toEqual(["aumann2026"]);
    expect(find("3,427")).toEqual(["abdelrehim2026"]);
    expect(find("0,78")).toEqual(["chen2024"]);
    expect(find("  ")).toHaveLength(9);
    expect(find("Rigetti Shor")).toEqual([]);
  });
});

describe("Table 6 physical qubits", () => {
  it("uses a linear scale for measured intervals and powers of ten for estimates", () => {
    expect(qubitAxis("runs").ticks).toEqual([0, 2, 4, 6, 8, 10, 12]);
    expect(qubitAxis("runs").percent(6)).toBe(50);
    expect(qubitAxis("ecc").percent(100000)).toBe(100);
    expect(qubitAxis("all").percent(1000)).toBe(50);
    expect(qubitAxis("all").percent(1000000)).toBe(100);
  });

  it("preserves ranges, approximate counts and the strict RSA bound from the manuscript", () => {
    const runs = FTQC_ESTIMATES.filter(row => row.kind === "empirical");
    expect(runs.map(row => [row.min, row.max])).toEqual([[8, 11], [7, 10], [4, 5]]);
    const models = FTQC_ESTIMATES.filter(row => row.kind === "ftqc");
    expect(models.map(row => [row.target, row.qualifier, row.count])).toEqual([
      ["ECC-256", "approximate", 20000],
      ["RSA-2048", "approximate", 100000],
      ["RSA-2048", "upperBound", 1000000],
    ]);
  });
});
