import { SCHEMA_VERSION, type PaperData } from "./types";

let cached: Promise<PaperData> | null = null;

export function loadPaperData(): Promise<PaperData> {
  if (!cached) {
    cached = fetch("./data/paper-data.json")
      .then(async (res) => {
        if (!res.ok) {
          throw new Error(`Failed to load paper-data.json (HTTP ${res.status})`);
        }
        const data = (await res.json()) as PaperData;
        if (data.schemaVersion !== SCHEMA_VERSION) {
          throw new Error(
            `Schema mismatch: expected ${SCHEMA_VERSION}, got ${data.schemaVersion}`,
          );
        }
        return data;
      })
      .catch((err) => {
        cached = null;
        throw err;
      });
  }
  return cached;
}
