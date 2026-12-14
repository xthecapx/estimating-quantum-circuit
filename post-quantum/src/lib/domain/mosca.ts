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
  id: "healthcare" | "fintech" | "iot" | "saas" | "custom";
  label: LocalizedText;
  tagline: LocalizedText;
  secrecyYears: number;
  migrationYears: number;
  horizonYears: number;
}

export const MOSCA_PRESETS: MoscaPreset[] = [
  {
    id: "healthcare",
    label: { en: "Healthcare & Regulated Records", es: "Salud y registros regulados" },
    tagline: {
      en: "Patient records stay confidential for 20+ years; hospital & vendor transitions take ~5 years.",
      es: "Los historiales médicos exigen 20+ años de secreto; migrar hospitales y proveedores toma ~5 años.",
    },
    secrecyYears: 20,
    migrationYears: 5,
    horizonYears: 15,
  },
  {
    id: "fintech",
    label: { en: "Banking & Payments API", es: "Banca y API de pagos" },
    tagline: {
      en: "10-year financial secrecy paired with HSMs, PKI chains, and partner settlement networks (~6 yr).",
      es: "10 años de confidencialidad junto a HSM, cadenas PKI y redes interbancarias (~6 años).",
    },
    secrecyYears: 10,
    migrationYears: 6,
    horizonYears: 15,
  },
  {
    id: "iot",
    label: { en: "Industrial & IoT Hardware Fleet", es: "Flota industrial e IoT" },
    tagline: {
      en: "Moderate data secrecy (7 yr), but fielded firmware roots take ~8 years to cycle out.",
      es: "Confidencialidad moderada (7 años), pero renovar raíces de firmware en campo toma ~8 años.",
    },
    secrecyYears: 7,
    migrationYears: 8,
    horizonYears: 15,
  },
  {
    id: "saas",
    label: { en: "Cloud SaaS Web App", es: "App web SaaS en la nube" },
    tagline: {
      en: "Shorter operational secrecy (3 yr) and agile cloud TLS/PKI upgrades (~2 yr).",
      es: "Menor horizonte de secreto (3 años) y actualizaciones ágiles de TLS/PKI en la nube (~2 años).",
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
      effectiveAtRisk: res.atRisk,
      overlapYears: res.overlapYears,
    };
  });
}

export function buildMigrationMarkdownBrief(c: MoscaControls, lang: Lang): string {
  const ev = evaluateMosca(c);
  const sweep = runHorizonSweep(c);
  if (lang === "es") {
    return [
      "# Resumen de prioridades de migración post-cuántica (Modelo Mosca X + Y > Z)",
      "",
      `- **Vida de confidencialidad (X):** ${c.secrecyYears} años`,
      `- **Tiempo de migración estimado (Y):** ${c.migrationYears} años (efectivo: ${ev.effectiveMigrationYears} años)`,
      `- **Horizonte hipotético evaluado (Z, solo prueba de sensibilidad):** ${c.horizonYears} años`,
      `- **Ventana de exposición efectiva:** ${ev.effectiveTotal} años (${ev.atRisk ? `solapamiento de ${ev.overlapYears} años` : "sin solapamiento bajo este Z"})`,
      "",
      `- **Escenario base:** ${ev.baselineTotal} años. Transporte: ${ev.transportExposureEnd}. Archivos: ${ev.archiveExposureEnd}. Se usa el mayor plazo.`,
      "_Supuestos ilustrativos al activar cada medida: transporte de un año, archivos con el 40% de X más el tiempo de migración (redondeado al año), despliegue en el 65% de Y (mínimo un año). La auditoría solo cambia el estado. Las copias ya capturadas quedan fuera del modelo._",
      "",
      "## Controles seleccionados",
      `- [${c.hybridTlsM1 ? "x" : " "}] **M1 (Transporte):** Desplegar TLS 1.3 híbrido con ML-KEM (RFC 10024 / NIST FIPS 203)`,
      `- [${c.rewrapArchivesM2M5 ? "x" : " "}] **M2 / M5 (Archivos y KMS/HSM):** Inventariar y reenvolver claves protegidas por RSA/ECC`,
      `- [${c.stagePkiSigningM3M4 ? "x" : " "}] **M3 / M4 (PKI y firma de software):** Iniciar CBOM y pruebas escalonadas con ML-DSA / SLH-DSA (FIPS 204/205)`,
      `- [${c.auditSymmetricM6M8 ? "x" : " "}] **M6–M8 (Simétrico y sesiones):** Confirmar claves AES-256, Argon2id y dependencias aguas arriba`,
      "",
      "## Barrido de sensibilidad sobre horizontes inciertos (Z)",
      ...sweep.map(
        (s) =>
          `- Z = ${s.z} años: base ${s.baselineAtRisk ? "en riesgo" : "sin solapamiento"} -> con defensas ${s.effectiveAtRisk ? `solapamiento ${s.overlapYears} a` : "sin solapamiento"}`,
      ),
      "",
      "_Generado desde la versión interactiva ligera de \"Measuring the scalability of cryptanalytic algorithm components for risk assessment\" (no pronostica una fecha de ataque)._",
    ].join("\n");
  }

  return [
    "# Post-Quantum Migration Priority Brief (Mosca X + Y > Z Sensitivity Model)",
    "",
    `- **Data secrecy lifetime (X):** ${c.secrecyYears} years`,
    `- **Estimated migration lead time (Y):** ${c.migrationYears} years (effective: ${ev.effectiveMigrationYears} years)`,
    `- **Hypothetical stress-test horizon (Z, sensitivity check only):** ${c.horizonYears} years`,
    `- **Effective exposure horizon:** ${ev.effectiveTotal} years (${ev.atRisk ? `${ev.overlapYears} yr overlap` : "no overlap under tested Z"})`,
    "",
    `- **Baseline:** ${ev.baselineTotal} years. Transport: ${ev.transportExposureEnd}. Archives: ${ev.archiveExposureEnd}. The latest endpoint determines overlap.`,
    "_Illustrative assumptions when selected: one year for transport, 40% of X plus rollout for archives (rounded to years), 65% of Y for staged rollout (one year minimum). Auditing changes status only. Previously captured copies are outside this model._",
    "",
    "## Selected Engineering Defenses",
    `- [${c.hybridTlsM1 ? "x" : " "}] **M1 (Transport):** Deploy hybrid TLS 1.3 with ML-KEM (IETF RFC 10024 / NIST FIPS 203)`,
    `- [${c.rewrapArchivesM2M5 ? "x" : " "}] **M2 / M5 (Archives & KMS/HSM):** Inventory and rewrap RSA/ECC-wrapped data encryption keys`,
    `- [${c.stagePkiSigningM3M4 ? "x" : " "}] **M3 / M4 (PKI & Software Signing):** Start CBOM discovery and stage ML-DSA / SLH-DSA (FIPS 204/205)`,
    `- [${c.auditSymmetricM6M8 ? "x" : " "}] **M6–M8 (Symmetric & Sessions):** Confirm 256-bit keys, Argon2id parameters, and upstream M1/M3/M5 links`,
    "",
    "## Sensitivity Sweep Across Uncertain Horizons (Z)",
    ...sweep.map(
      (s) =>
        `- Z = ${s.z} yr: baseline ${s.baselineAtRisk ? "exposed" : "no overlap"} -> with defenses ${s.effectiveAtRisk ? `${s.overlapYears} yr overlap` : "no overlap"}`,
    ),
    "",
    '_Generated from the interactive light companion to "Measuring the scalability of cryptanalytic algorithm components for risk assessment" (not an attack timeline forecast)._',
  ].join("\n");
}
