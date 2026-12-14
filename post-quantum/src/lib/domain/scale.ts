import type { PublishedStudy } from "../data/types";

// Search both translations so switching language keeps the same studies open.
function normalize(text: string): string {
  return text.normalize("NFKD").replace(/\p{M}/gu, "").toLowerCase()
    .replace(/(?<=\d)[.,](?=\d)/g, "").replace(/[^a-z0-9]+/g, " ").trim();
}

export function matchesStudy(study: PublishedStudy, query: string): boolean {
  const words = normalize(query);
  if (!words) return true;
  const fields = [study.processor, study.question, study.technique, study.result, study.meaning];
  const text = normalize([
    study.algorithm, study.authors, study.year, study.reference,
    study.algorithm === "Phase Estimation" ? "estimación de fase QPE" : "",
    study.preprint ? "preprint prepublicación" : "",
    ...fields.flatMap(field => [field.en, field.es]),
  ].join(" "));
  return words.split(" ").every(word => word.length <= 2 ? text.split(" ").includes(word) : text.includes(word));
}

export type ScaleView = "runs" | "ecc" | "all";

export function qubitAxis(view: ScaleView) {
  const linear = view === "runs";
  const steps = view === "ecc" ? 5 : 6;
  return {
    ticks: Array.from({ length: steps + 1 }, (_, i) => linear ? i * 2 : 10 ** i),
    percent: (count: number) => 100 * (linear ? count / 2 : Math.log10(count)) / steps,
  };
}
