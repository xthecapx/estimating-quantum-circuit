import type { Lang, LocalizedText, ModuleId } from "../data/types";

export interface MoscaControls {
  /** Data secrecy lifetime X in years (1..30) */
  secrecyYears: number;
  /** Infrastructure migration lead time Y in years (1..12) */
  migrationYears: number;
  /** Hypothetical sensitivity test horizon Z in years (5..30) — NOT a forecast */
  horizonYears: number;
  /** Defense toggles */
  hybridTlsM1: boolean;
  rewrapArchivesM2M5: boolean;
  stagePkiSigningM3M4: boolean;
  auditSymmetricM6M8: boolean;
}

export interface MoscaPreset {
  id: "healthcare" | "fintech" | "iot" | "saas";
  icon: string;
  label: LocalizedText;
  tagline: LocalizedText;
  secrecyYears: number;
  migrationYears: number;
  horizonYears: number;
}

export const MOSCA_PRESETS: MoscaPreset[] = [
  {
    id: "healthcare",
    icon: "🏥",
    label: { en: "Healthcare", es: "Salud" },
    tagline: {
      en: "Patient records shared across hospitals",
      es: "Historias clínicas entre hospitales",
    },
    secrecyYears: 20,
    migrationYears: 5,
    horizonYears: 15,
  },
  {
    id: "fintech",
    icon: "🏦",
    label: { en: "Banking", es: "Banca" },
    tagline: {
      en: "Payments across partner networks",
      es: "Pagos entre bancos asociados",
    },
    secrecyYears: 10,
    migrationYears: 6,
    horizonYears: 15,
  },
  {
    id: "iot",
    icon: "🏭",
    label: { en: "Industry & IoT", es: "Industria e IoT" },
    tagline: {
      en: "Factory devices with long service lives",
      es: "Dispositivos industriales de larga vida útil",
    },
    secrecyYears: 7,
    migrationYears: 8,
    horizonYears: 15,
  },
  {
    id: "saas",
    icon: "☁️",
    label: { en: "Cloud software", es: "Software en la nube" },
    tagline: {
      en: "Short-lived data in a web app",
      es: "Datos de corta duración en una app web",
    },
    secrecyYears: 3,
    migrationYears: 2,
    horizonYears: 15,
  },
];

export type ModuleDefenseState = "exposed" | "bottleneck" | "mitigated" | "review";

export interface MoscaEvaluation {
  /** Effective Y after staging M3/M4 CBOM/PKI early */
  effectiveMigrationYears: number;
  /** Effective X+Y for new transport capture (drops when M1 hybrid TLS is active) */
  transportExposureEnd: number;
  /** Effective X+Y for archived/wrapped data (improves when M2/M5 rewrapping is active) */
  archiveExposureEnd: number;
  /** Overall baseline Mosca sum X + Y before defenses */
  baselineTotal: number;
  /** Overall effective exposure horizon after selected defenses */
  effectiveTotal: number;
  /** Years of retroactive exposure overlap (max(0, effectiveTotal - Z)) */
  overlapYears: number;
  /** Whether Mosca inequality X + Y > Z triggers under the tested Z */
  atRisk: boolean;
  /** Per-module status for live M1–M8 status board */
  moduleStates: Record<ModuleId, ModuleDefenseState>;
}

/**
 * Evaluate Mosca's exposure criterion (X + Y > Z) under interactive sensitivity testing.
 * Strictly a planning sensitivity model — never predicts an actual arrival year Z.
 */
export function evaluateMosca(c: MoscaControls): MoscaEvaluation {
  const baselineTotal = c.secrecyYears + c.migrationYears;

  // Starting CBOM & M3/M4 staging early trims effective migration rollout lead time (Y)
  const effectiveMigrationYears = c.stagePkiSigningM3M4
    ? Math.max(1, Math.round(c.migrationYears * 0.65 * 10) / 10)
    : c.migrationYears;

  // Deploying hybrid ML-KEM in M1 closes new transport capture quickly (~1 yr rollout)
  const transportExposureEnd = c.hybridTlsM1
    ? Math.min(c.secrecyYears, 1)
    : c.secrecyYears + effectiveMigrationYears;

  // Rewrapping M2/M5 keys reduces ongoing wrapper exposure on future/rotatable archives,
  // while honestly noting already-exfiltrated historical copies cannot be retroactively undone.
  const archiveExposureEnd = c.rewrapArchivesM2M5
    ? Math.max(effectiveMigrationYears, Math.round(c.secrecyYears * 0.4 + effectiveMigrationYears))
    : c.secrecyYears + effectiveMigrationYears;

  // All modeled exposures must end within Z. Use the same endpoints as
  // the timeline, including when both transport and archives are selected.
  const effectiveTotal = Math.max(transportExposureEnd, archiveExposureEnd, effectiveMigrationYears);

  const overlapYears = Math.max(0, Number((effectiveTotal - c.horizonYears).toFixed(1)));
  const atRisk = effectiveTotal > c.horizonYears;

  const moduleStates: Record<ModuleId, ModuleDefenseState> = {
    M1: c.hybridTlsM1 ? "mitigated" : transportExposureEnd > c.horizonYears ? "exposed" : "review",
    M2: c.rewrapArchivesM2M5 ? "mitigated" : archiveExposureEnd > c.horizonYears ? "exposed" : "review",
    M3: c.stagePkiSigningM3M4 ? "mitigated" : c.migrationYears >= 4 ? "bottleneck" : "review",
    M4: c.stagePkiSigningM3M4 ? "mitigated" : c.migrationYears >= 4 ? "bottleneck" : "review",
    M5: c.rewrapArchivesM2M5 ? "mitigated" : archiveExposureEnd > c.horizonYears ? "exposed" : "bottleneck",
    M6: c.auditSymmetricM6M8 && c.rewrapArchivesM2M5 ? "mitigated" : "review",
    M7: c.auditSymmetricM6M8 ? "mitigated" : "review",
    M8: c.auditSymmetricM6M8 && c.hybridTlsM1 ? "mitigated" : "review",
  };

  return {
    effectiveMigrationYears,
    transportExposureEnd,
    archiveExposureEnd,
    baselineTotal,
    effectiveTotal,
    overlapYears,
    atRisk,
    moduleStates,
  };
}

export const SWEEP_HORIZONS = [8, 12, 18, 25] as const;

export function runHorizonSweep(c: MoscaControls) {
  return SWEEP_HORIZONS.map((z) => {
    const res = evaluateMosca({ ...c, horizonYears: z });
    return {
      z,
      baselineAtRisk: res.baselineTotal > z,
      baselineOverlap: Math.max(0, res.baselineTotal - z),
      effectiveAtRisk: res.atRisk,
      overlapYears: res.overlapYears,
    };
  });
}

export function buildMigrationMarkdownBrief(c: MoscaControls, lang: Lang): string {
  const ev = evaluateMosca(c);
  const sweep = runHorizonSweep(c);
  const years = (n: number) => {
    const unit = lang === "es" ? (n === 1 ? "año" : "años") : (n === 1 ? "year" : "years");
    return n.toLocaleString(lang) + " " + unit;
  };
  if (lang === "es") {
    return [
      "# Resumen de prioridades de migración post-cuántica (Modelo Mosca X + Y > Z)",
      "",
      `- **Vida de confidencialidad (X):** ${years(c.secrecyYears)}`,
      `- **Tiempo de migración estimado (Y):** ${years(c.migrationYears)} (efectivo: ${years(ev.effectiveMigrationYears)})`,
      `- **Z, tiempo supuesto hasta que un computador cuántico pueda romper el cifrado:** ${years(c.horizonYears)} desde hoy. Es un supuesto, no una predicción.`,
      `- **Ventana de exposición efectiva:** ${years(ev.effectiveTotal)} (${ev.atRisk ? `solapamiento de ${years(ev.overlapYears)}` : "sin solapamiento bajo este Z"})`,
      "",
      `- **Escenario base:** ${years(ev.baselineTotal)}. Transporte: ${years(ev.transportExposureEnd)}. Archivos: ${years(ev.archiveExposureEnd)}. Se usa el mayor plazo.`,
      "_Supuestos ilustrativos al activar cada medida: transporte de un año, archivos con el 40% de X más el tiempo de migración (redondeado al año), despliegue en el 65% de Y (mínimo un año). La auditoría solo cambia el estado. Las copias ya capturadas quedan fuera del modelo._",
      "",
      "## Controles seleccionados",
      `- [${c.hybridTlsM1 ? "x" : " "}] **M1 (Transporte):** Desplegar TLS 1.3 híbrido con ML-KEM (RFC 10024 / NIST FIPS 203)`,
      `- [${c.rewrapArchivesM2M5 ? "x" : " "}] **M2 / M5 (Archivos y KMS/HSM):** Inventariar y reenvolver claves protegidas por RSA/ECC`,
      `- [${c.stagePkiSigningM3M4 ? "x" : " "}] **M3 / M4 (PKI y firma de software):** Iniciar CBOM y pruebas escalonadas con ML-DSA / SLH-DSA (FIPS 204/205)`,
      `- [${c.auditSymmetricM6M8 ? "x" : " "}] **M6–M8 (Simétrico y sesiones):** Confirmar claves AES-256, Argon2id y dependencias aguas arriba`,
      "",
      "## ¿Y si el cifrado se pudiera romper antes o después?",
      ...sweep.map(
        (s) =>
          `- Z = ${years(s.z)} desde hoy · Solapamiento inicial de ${years(s.baselineOverlap)} · Con el plan, ${years(s.overlapYears)}`,
      ),
      "",
      "_Generado desde la versión interactiva ligera de \"Measuring the scalability of cryptanalytic algorithm components for risk assessment\" (no pronostica una fecha de ataque)._",
    ].join("\n");
  }

  return [
    "# Post-Quantum Migration Priority Brief (Mosca X + Y > Z Sensitivity Model)",
    "",
    `- **Data secrecy lifetime (X):** ${years(c.secrecyYears)}`,
    `- **Estimated migration lead time (Y):** ${years(c.migrationYears)} (effective: ${years(ev.effectiveMigrationYears)})`,
    `- **Z, assumed time until a quantum computer could break this encryption:** ${years(c.horizonYears)} from today. The paper does not predict this date.`,
    `- **Effective exposure horizon:** ${years(ev.effectiveTotal)} (${ev.atRisk ? `${ev.overlapYears} yr overlap` : "no overlap under tested Z"})`,
    "",
    `- **Baseline:** ${years(ev.baselineTotal)}. Transport: ${ev.transportExposureEnd}. Archives: ${ev.archiveExposureEnd}. The latest endpoint determines overlap.`,
    "_Illustrative assumptions when selected: one year for transport, 40% of X plus rollout for archives (rounded to years), 65% of Y for staged rollout (one year minimum). Auditing changes status only. Previously captured copies are outside this model._",
    "",
    "## Selected Engineering Defenses",
    `- [${c.hybridTlsM1 ? "x" : " "}] **M1 (Transport):** Deploy hybrid TLS 1.3 with ML-KEM (IETF RFC 10024 / NIST FIPS 203)`,
    `- [${c.rewrapArchivesM2M5 ? "x" : " "}] **M2 / M5 (Archives & KMS/HSM):** Inventory and rewrap RSA/ECC-wrapped data encryption keys`,
    `- [${c.stagePkiSigningM3M4 ? "x" : " "}] **M3 / M4 (PKI & Software Signing):** Start CBOM discovery and stage ML-DSA / SLH-DSA (FIPS 204/205)`,
    `- [${c.auditSymmetricM6M8 ? "x" : " "}] **M6–M8 (Symmetric & Sessions):** Confirm 256-bit keys, Argon2id parameters, and upstream M1/M3/M5 links`,
    "",
    "## What if quantum computers could break the encryption sooner or later?",
    ...sweep.map(
      (s) =>
        `- Z = ${years(s.z)} from today · Baseline overlap ${s.baselineOverlap} yr · Plan overlap ${s.overlapYears} yr`,
    ),
    "",
    '_Generated from the interactive light companion to "Measuring the scalability of cryptanalytic algorithm components for risk assessment" (not an attack timeline forecast)._',
  ].join("\n");
}
