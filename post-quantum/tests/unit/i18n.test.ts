import { describe, expect, it } from "vitest";
import { en } from "../../src/lib/i18n/en";
import { es } from "../../src/lib/i18n/es";

function collectShapeKeys(obj: unknown, prefix = ""): string[] {
  if (Array.isArray(obj)) {
    return [
      `${prefix}.length=${obj.length}`,
      ...obj.flatMap((item, idx) => collectShapeKeys(item, `${prefix}[${idx}]`)),
    ];
  }
  if (obj && typeof obj === "object") {
    return Object.keys(obj as Record<string, unknown>)
      .sort()
      .flatMap((k) => collectShapeKeys((obj as Record<string, unknown>)[k], prefix ? `${prefix}.${k}` : k));
  }
  return [prefix];
}

describe("Bilingual EN/ES dictionary parity", () => {
  it("has identical keys and array lengths across EN and ES", () => {
    expect(collectShapeKeys(es)).toEqual(collectShapeKeys(en));
  });
});
