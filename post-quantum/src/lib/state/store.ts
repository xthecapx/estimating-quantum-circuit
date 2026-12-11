import { createStore } from "zustand/vanilla";
import type { Lang, ModuleId } from "../data/types";
import { MOSCA_PRESETS, type MoscaControls } from "../domain/mosca";

export interface AppState {
  lang: Lang;
  selectedModule: ModuleId;
  moscaPreset: "healthcare" | "fintech" | "iot" | "saas" | "custom";
  mosca: MoscaControls;
  setLang: (lang: Lang) => void;
  setSelectedModule: (id: ModuleId) => void;
  applyMoscaPreset: (presetId: "healthcare" | "fintech" | "iot" | "saas") => void;
  updateMosca: (patch: Partial<MoscaControls>) => void;
}

function parseInitialHash(): {
  lang: Lang;
  moscaPreset: "healthcare" | "fintech" | "iot" | "saas" | "custom";
  mosca: MoscaControls;
} {
  const fallbackPreset = MOSCA_PRESETS[0];
  const base: MoscaControls = {
    secrecyYears: fallbackPreset.secrecyYears,
    migrationYears: fallbackPreset.migrationYears,
    horizonYears: fallbackPreset.horizonYears,
    hybridTlsM1: false,
    rewrapArchivesM2M5: false,
    stagePkiSigningM3M4: false,
    auditSymmetricM6M8: false,
  };
  if (typeof window === "undefined") {
    return { lang: "en", moscaPreset: "healthcare", mosca: base };
  }
  const raw = window.location.hash.replace(/^#/, "");
  const params = new URLSearchParams(raw);
  const lang: Lang = params.get("lang") === "es" ? "es" : "en";
  const presetParam = params.get("preset");
  const matchedPreset = MOSCA_PRESETS.find((p) => p.id === presetParam);
  if (matchedPreset) {
    base.secrecyYears = matchedPreset.secrecyYears;
    base.migrationYears = matchedPreset.migrationYears;
    base.horizonYears = matchedPreset.horizonYears;
  }
  const num = (k: string, min: number, max: number, def: number) => {
    const v = Number(params.get(k));
    return Number.isFinite(v) && v >= min && v <= max ? Math.round(v) : def;
  };
  const hasCustom = params.has("x") || params.has("y") || params.has("z");
  base.secrecyYears = num("x", 1, 30, base.secrecyYears);
  base.migrationYears = num("y", 1, 12, base.migrationYears);
  base.horizonYears = num("z", 5, 30, base.horizonYears);
  base.hybridTlsM1 = params.get("m1") === "1";
  base.rewrapArchivesM2M5 = params.get("m2") === "1";
  base.stagePkiSigningM3M4 = params.get("m3") === "1";
  base.auditSymmetricM6M8 = params.get("m6") === "1";

  return {
    lang,
    moscaPreset: matchedPreset ? matchedPreset.id : hasCustom ? "custom" : "healthcare",
    mosca: base,
  };
}

function syncHash(state: AppState) {
  if (typeof window === "undefined") return;
  const params = new URLSearchParams();
  if (state.lang !== "en") params.set("lang", state.lang);
  if (state.moscaPreset !== "healthcare") params.set("preset", state.moscaPreset);
  params.set("x", String(state.mosca.secrecyYears));
  params.set("y", String(state.mosca.migrationYears));
  params.set("z", String(state.mosca.horizonYears));
  if (state.mosca.hybridTlsM1) params.set("m1", "1");
  if (state.mosca.rewrapArchivesM2M5) params.set("m2", "1");
  if (state.mosca.stagePkiSigningM3M4) params.set("m3", "1");
  if (state.mosca.auditSymmetricM6M8) params.set("m6", "1");
  const next = `#${params.toString()}`;
  if (window.location.hash !== next) {
    window.history.replaceState(null, "", next);
  }
}

const init = parseInitialHash();

export const appStore = createStore<AppState>((set, get) => ({
  lang: init.lang,
  selectedModule: "M1",
  moscaPreset: init.moscaPreset,
  mosca: init.mosca,
  setLang: (lang) => {
    set({ lang });
    if (typeof document !== "undefined") {
      document.documentElement.lang = lang;
    }
    syncHash(get());
  },
  setSelectedModule: (selectedModule) => set({ selectedModule }),
  applyMoscaPreset: (presetId) => {
    const p = MOSCA_PRESETS.find((item) => item.id === presetId);
    if (!p) return;
    set((s) => ({
      moscaPreset: presetId,
      mosca: {
        ...s.mosca,
        secrecyYears: p.secrecyYears,
        migrationYears: p.migrationYears,
        horizonYears: p.horizonYears,
      },
    }));
    syncHash(get());
  },
  updateMosca: (patch) => {
    set((s) => {
      const nextMosca = { ...s.mosca, ...patch };
      const sliderChanged =
        patch.secrecyYears !== undefined ||
        patch.migrationYears !== undefined ||
        patch.horizonYears !== undefined;
      return {
        moscaPreset: sliderChanged ? "custom" : s.moscaPreset,
        mosca: nextMosca,
      };
    });
    syncHash(get());
  },
}));
