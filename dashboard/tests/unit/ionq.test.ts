import { expect, it } from "vitest";
import type { IonqValidation } from "../../src/lib/data/types";
import { ionqGroups } from "../../src/lib/domain/ionq";

it("keeps incomplete prospective observations separate from both transfer groups", () => {
  const data: IonqValidation = { training: 25, planned: 4, points: [] };
  const base = { width: 4, config: "SR4", observed: { success: 1 }, predicted: { success: 0.5 }, successInterval: null };
  data.points.push({ ...base, group: "unseen_config" });
  expect(ionqGroups(data, "success").map(g => g.mae)).toEqual([null, null, 0.5]);
  data.points.push({ ...base, group: "extrapolation", config: "SR18", width: 18 },
    { ...base, group: "new", config: "BV11-ALT", width: 12, observed: { success: 0.5 } });
  const [prospective, seen, unseen] = ionqGroups(data, "success");
  expect(prospective.points.map(p => p.width)).toEqual([12, 18]);
  expect(prospective.mae).toBe(0.25);
  expect(seen.mae).toBeNull();
  expect(unseen.mae).toBe(0.5);
});
