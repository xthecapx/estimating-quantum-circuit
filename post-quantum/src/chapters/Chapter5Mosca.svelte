<script lang="ts">
  import { SECURITY_MODULES } from "../lib/data/curated";
  import { PUBLICATION } from "../lib/data/publication";
  import type { Lang } from "../lib/data/types";
  import {
    buildMigrationMarkdownBrief,
    evaluateMosca,
    MOSCA_PRESETS,
    runHorizonSweep,
    type MoscaControls,
  } from "../lib/domain/mosca";
  import { dict, pick } from "../lib/i18n";

  interface Props {
    lang: Lang;
    preset: "healthcare" | "fintech" | "iot" | "saas" | "custom";
    controls: MoscaControls;
    onApplyPreset: (id: "healthcare" | "fintech" | "iot" | "saas") => void;
    onUpdateControls: (patch: Partial<MoscaControls>) => void;
  }

  let { lang, preset, controls, onApplyPreset, onUpdateControls }: Props = $props();
  const t = $derived(dict(lang));

  const evaluation = $derived(evaluateMosca(controls));
  const sweep = $derived(runHorizonSweep(controls));
  const briefText = $derived(buildMigrationMarkdownBrief(controls, lang));
  let copied = $state(false);
  let showBriefPreview = $state(false);

  async function copyBrief() {
    let ok = false;
    try {
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(briefText);
        ok = true;
      }
    } catch {
      ok = false;
    }
    if (!ok && typeof document !== "undefined") {
      try {
        const ta = document.createElement("textarea");
        ta.value = briefText;
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        ok = document.execCommand("copy");
        document.body.removeChild(ta);
      } catch {
        ok = false;
      }
    }
    copied = ok;
    if (!ok) showBriefPreview = true;
    if (ok) setTimeout(() => (copied = false), 2400);
  }

  function toggleDefenseForModule(id: string) {
    if (id === "M1") onUpdateControls({ hybridTlsM1: !controls.hybridTlsM1 });
    else if (id === "M2" || id === "M5") onUpdateControls({ rewrapArchivesM2M5: !controls.rewrapArchivesM2M5 });
    else if (id === "M3" || id === "M4") onUpdateControls({ stagePkiSigningM3M4: !controls.stagePkiSigningM3M4 });
    else onUpdateControls({ auditSymmetricM6M8: !controls.auditSymmetricM6M8 });
  }

  const es = $derived(lang === "es");
  const axisMax = $derived(Math.max(controls.horizonYears, evaluation.baselineTotal) + 2);
  const timeline = $derived([
    { name: es ? "Base sin medidas" : "Baseline", end: evaluation.baselineTotal },
    { name: es ? "Transporte · M1" : "Transport · M1", end: evaluation.transportExposureEnd },
    { name: es ? "Archivos · M2 / M5" : "Archives · M2 / M5", end: evaluation.archiveExposureEnd },
    { name: es ? "Despliegue · M3 / M4" : "Rollout · M3 / M4", end: evaluation.effectiveMigrationYears },
  ]);
  const defenseGroup = { M1: "M1", M2: "M2 / M5", M5: "M2 / M5", M3: "M3 / M4", M4: "M3 / M4",
    M6: "M6–M8", M7: "M6–M8", M8: "M6–M8" };
</script>

<section id="ch5" class="chapter">
  <div class="chapter-sticky-bar">
    <div class="sticky-inner">
      <div class="sticky-left">
        <span class="sticky-num mono">{t.nav.chapters[5].num}</span>
        <span class="sticky-title">{t.nav.chapters[5].title}</span>
      </div>
      <a class="paper-ref-pill mono" href={PUBLICATION.pdfPath} target="_blank" rel="noreferrer">
        📄 {t.nav.paperBadgePrefix} {t.nav.chapters[5].paperRef} ↗
      </a>
    </div>
  </div>
  <div class="chapter-body">
  <span class="eyebrow">{t.ch5.eyebrow}</span>
  <h2 class="chapter-title">{t.ch5.title}</h2>
  <p class="chapter-lead">{t.ch5.lead}</p>

  <div class="panel">
    <!-- Archetype Presets -->
    <span class="ctrl-lbl">{t.ch5.presetLabel}</span>
    <div class="preset-grid">
      {#each MOSCA_PRESETS as p}
        <button
          type="button"
          class="preset-card"
          class:active={preset === p.id} aria-pressed={preset === p.id}
          onclick={() => onApplyPreset(p.id as "healthcare" | "fintech" | "iot" | "saas")}
        >
          <strong>{pick(p.label, lang)}</strong>
          <span>{pick(p.tagline, lang)}</span>
        </button>
      {/each}
    </div>

    <p class="preset-help">{es ? "Al cambiar de escenario se conservan las medidas seleccionadas." : "Changing scenarios keeps your selected measures."}</p>
    <div class="sandbox-grid">
      <div class="verdict-banner" class:at-risk={evaluation.atRisk} class:safe={!evaluation.atRisk} role="status">
        <div class="verdict-title">
          {#if evaluation.atRisk}
            {evaluation.overlapYears} {t.ch5.yearsUnit} {t.ch5.verdictAtRisk}
          {:else}
            {t.ch5.verdictSafe}
          {/if}
        </div>
        <div class="verdict-nums">
          {es ? "Base" : "Baseline"} <strong>{evaluation.baselineTotal}</strong> →
          Plan <strong>{evaluation.effectiveTotal}</strong> ·
          {es ? "Horizonte" : "Horizon"} <strong>{controls.horizonYears} {t.ch5.yearsUnit}</strong>
        </div>
      </div>
      <div class="sliders-col">
        <label class="slider-row">
          <div class="slider-head">
            <span>{t.ch5.sliderX}</span>
            <strong class="mono">{controls.secrecyYears} {t.ch5.yearsUnit}</strong>
          </div>
          <input
            type="range"
            min="1"
            max="30"
            value={controls.secrecyYears}
            oninput={(e) => onUpdateControls({ secrecyYears: Number(e.currentTarget.value) })}
          />
        </label>

        <label class="slider-row">
          <div class="slider-head">
            <span>{t.ch5.sliderY}</span>
            <strong class="mono">{controls.migrationYears} {t.ch5.yearsUnit}</strong>
          </div>
          <input
            type="range"
            min="1"
            max="12"
            value={controls.migrationYears}
            oninput={(e) => onUpdateControls({ migrationYears: Number(e.currentTarget.value) })}
          />
        </label>

        <label class="slider-row z-slider">
          <div class="slider-head">
            <span>{t.ch5.sliderZ}</span>
            <strong class="mono">{controls.horizonYears} {t.ch5.yearsUnit}</strong>
          </div>
          <input
            type="range"
            min="5"
            max="30"
            value={controls.horizonYears}
            oninput={(e) => onUpdateControls({ horizonYears: Number(e.currentTarget.value) })}
          />
        </label>

        <!-- Defense Toggle Switches -->
        <div class="defenses-box">
          <span class="ctrl-lbl">{t.ch5.defensesHeading}</span>
          {#each t.ch5.defenses as def}
            {@const key = def.key as keyof Pick<MoscaControls, "hybridTlsM1" | "rewrapArchivesM2M5" | "stagePkiSigningM3M4" | "auditSymmetricM6M8">}
            <label class="defense-item" class:checked={controls[key]}>
              <input
                type="checkbox"
                checked={controls[key]}
                onchange={(e) => onUpdateControls({ [key]: e.currentTarget.checked })}
              />
              <div>
                <div class="defense-top">
                  <span class="badge review">{def.badge}</span>
                  <strong>{def.label}</strong>
                </div>
                <span class="defense-eff">{def.effect}</span>
              </div>
            </label>
          {/each}
        </div>
      </div>

      <div class="results-col">
        <div class="timeline" style:--horizon={controls.horizonYears / axisMax * 100 + "%"}>
          <div class="axis"><span>{es ? "Hoy" : "Today"}</span>
            <strong>Z = {controls.horizonYears} {t.ch5.yearsUnit}</strong>
            <span>{axisMax} {t.ch5.yearsUnit}</span>
          </div>
          {#each timeline as row, i}
            <div class="axis"><span>{row.name}</span><b>{row.end} {t.ch5.yearsUnit}</b></div>
            <div class="track" aria-hidden="true">
              <div class="bar" class:baseline={i === 0} style:width={row.end / axisMax * 100 + "%"} style:--axis-width={axisMax / row.end * 100 + "%"}></div>
            </div>
          {/each}
        </div>
        <details class="lab-details">
          <summary>{es ? "¿Cómo se calcula?" : "How is overlap calculated?"}</summary>
          <p>{es
            ? "La base suma los años de confidencialidad y migración. Comparamos el mayor de los tres plazos del plan con la línea de puntos (Z). El tramo naranja indica el exceso."
            : "The baseline adds secrecy and migration time. We compare the latest of the three plan endpoints with the dashed horizon (Z). Orange marks the excess."}</p>
          <p>{es
            ? "Son supuestos ilustrativos. Redondeamos el plazo de archivos al año y el despliegue a una décima, con un mínimo de un año. Las copias ya capturadas quedan fuera de este modelo."
            : "These are illustrative assumptions. Archive estimates round to whole years and staged rollout to tenths, with a one-year minimum. Previously captured copies are outside this model."}</p>
        </details>

        <!-- Live Mini M1-M8 Defense Board (interactive: click any chip to toggle its matching defense) -->
        <div class="mini-board">
          <span class="ctrl-lbl">
            {t.ch5.boardTitle}
            <span class="board-hint">({lang === "es" ? "cada botón cambia su grupo" : "each button toggles its group"})</span>
          </span>
          <div class="mini-m-grid">
            {#each SECURITY_MODULES as m}
              {@const state = evaluation.moduleStates[m.id]}
              <button
                type="button"
                class="mini-m-chip state-{state}"
                aria-label={m.id + " · " + pick(m.formalName, lang) + " · " + t.ch5.boardStates[state] + (es ? " · Cambiar " : " · Toggle ") + defenseGroup[m.id]}
                onclick={() => toggleDefenseForModule(m.id)}
              >
                <strong class="mono">{m.id}</strong>
                <span class="mini-m-name">{pick(m.formalName, lang)}</span>
                <span class="mini-m-state">{t.ch5.boardStates[state]}</span>
                <span class="group-code">↔ {defenseGroup[m.id]}</span>
              </button>
            {/each}
          </div>
        </div>
      </div>
    </div>

    <!-- 4-Horizon Uncertainty Sweep Matrix -->
    <div class="sweep-box">
      <div class="sweep-head">
        <h4>{t.ch5.sweepTitle}</h4>
        <div class="btn-row">
          <button type="button" class="btn btn-chip" onclick={() => (showBriefPreview = !showBriefPreview)}>
            {showBriefPreview
              ? lang === "es"
                ? "Ocultar resumen"
                : "Hide preview"
              : lang === "es"
                ? "Ver resumen"
                : "Preview brief"}
          </button>
          <button type="button" class="btn btn-primary" onclick={copyBrief}>
            📋 {copied ? t.ch5.copiedBrief : t.ch5.copyBrief}
          </button>
        </div>
      </div>
      {#if showBriefPreview}
        <textarea class="brief-preview mono" readonly rows="10" value={briefText}></textarea>
      {/if}
      <div class="sweep-grid">
        {#each sweep as row}
          <div class="sweep-cell" class:safe={!row.effectiveAtRisk} class:risk={row.effectiveAtRisk}>
            <div class="sweep-z mono">Z = {row.z} {t.ch5.yearsUnit}</div>
            <div class="sweep-row">
              <span>{t.ch5.sweepBaseline}:</span>
              <strong>{row.baselineAtRisk ? t.ch5.sweepRisk : t.ch5.sweepSafe}</strong>
            </div>
            <div class="sweep-row">
              <span>{t.ch5.sweepWithDefenses}:</span>
              <strong class="mono">
                {row.effectiveAtRisk ? `+${row.overlapYears} ${t.ch5.yearsUnit}` : `✓ ${t.ch5.sweepSafe}`}
              </strong>
            </div>
          </div>
        {/each}
      </div>
    </div>

    <div class="callout warn">{t.ch5.disclaimer}</div>
  </div>
  </div>
</section>

<style>
  .ctrl-lbl {
    display: block;
    font-size: 0.76rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--muted);
    margin-bottom: 8px;
  }

  .preset-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 10px;
    margin-bottom: 20px;
  }

  @media (max-width: 860px) {
    .preset-grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
  }

  @media (max-width: 520px) {
    .preset-grid {
      grid-template-columns: 1fr;
    }
  }

  .preset-card {
    text-align: left;
    border: 1.5px solid var(--line-strong);
    background: var(--paper);
    border-radius: var(--radius-sm);
    padding: 11px 12px;
    cursor: pointer;
    display: flex;
    flex-direction: column;
    gap: 4px;
    color: var(--ink);
  }

  .preset-card strong {
    font-size: 0.87rem;
  }

  .preset-card span {
    font-size: 0.77rem;
    color: var(--muted);
    line-height: 1.35;
  }

  .preset-card.active {
    background: var(--ink);
    border-color: var(--ink);
    color: #fff;
  }

  .preset-card.active span {
    color: #cfe0da;
  }

  .sandbox-grid {
    display: grid;
    grid-template-columns: minmax(0,1fr) minmax(0,1.25fr);
    grid-template-rows: auto 1fr;
    gap: 20px;
    align-items: start;
  }

  @media (max-width: 900px) {
    .sandbox-grid {
      grid-template-columns: minmax(0,1fr);
      grid-template-rows: auto;
    }
  }

  .preset-help { color:var(--muted); margin:-6px 0 14px; font-size:.83rem; }
  .sandbox-grid > * { min-width:0; }
  .timeline { font-size:.84rem; font-variant-numeric:tabular-nums; }
  .axis { display:flex; align-items:center; justify-content:space-between; gap:6px; margin:10px 0 4px; }
  .axis:first-child { margin-top:0; color:var(--muted); }
  .axis strong { color:var(--capture); }
  .axis strong::before { content:""; border-left:2px dashed; margin-right:6px; }
  .track { position:relative; background:var(--surface-tint); border-radius:4px; height:13px; }
  .track::after { content:""; position:absolute; left:var(--horizon); top:-3px; bottom:-3px; border-left:2px dashed var(--ink-strong); }
  .bar { height:100%; border-radius:4px; background:linear-gradient(to right,var(--teal) var(--horizon),var(--capture) var(--horizon)); background-size:var(--axis-width) 100%; }
  .bar.baseline { background:var(--line-strong); }
  .group-code { color:var(--muted); font-size:.7rem; margin-top:auto; }
  .slider-head strong { white-space:nowrap; }
  .mini-m-chip { overflow-wrap:anywhere; }
  @media(min-width:901px) {
    .sliders-col { grid-column:1; grid-row:1/3; }
    .verdict-banner, .results-col { grid-column:2; }
  }
  @media(max-width:900px) {
    .verdict-banner { position:sticky; top:49px; z-index:2; box-shadow:var(--shadow); }
    .sandbox-grid { gap:12px; }
  }
  .sliders-col {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .slider-row {
    display: flex;
    flex-direction: column;
    gap: 6px;
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: var(--radius-sm);
    padding: 10px 13px;
  }

  .slider-row.z-slider {
    border-style: dashed;
    border-color: #d9a188;
    background: #fff9f6;
  }

  .slider-head {
    display: flex;
    justify-content: space-between;
    gap: 10px;
    font-size: 0.86rem;
  }

  .slider-row input[type="range"] {
    width: 100%;
    accent-color: var(--teal);
  }

  .z-slider input[type="range"] {
    accent-color: var(--capture);
  }

  .defenses-box {
    display: flex;
    flex-direction: column;
    gap: 8px;
    margin-top: 4px;
  }

  .defense-item {
    display: flex;
    align-items: flex-start;
    gap: 10px;
    background: var(--paper);
    border: 1.5px solid var(--line);
    border-radius: var(--radius-sm);
    padding: 10px 12px;
    cursor: pointer;
    transition: border-color 140ms ease, background 140ms ease;
  }

  .defense-item.checked {
    background: var(--teal-soft);
    border-color: var(--teal);
  }

  .defense-item input {
    margin-top: 3px;
    width: 17px;
    height: 17px;
    accent-color: var(--teal);
  }

  .defense-top {
    display: flex;
    align-items: center;
    gap: 7px;
    flex-wrap: wrap;
    font-size: 0.86rem;
  }

  .defense-eff {
    display: block;
    font-size: 0.78rem;
    color: var(--muted);
    margin-top: 3px;
  }

  .verdict-banner {
    border-radius: var(--radius-sm);
    padding: 13px 16px;
    border: 1.5px solid;
  }

  .verdict-banner.at-risk {
    background: var(--capture-soft);
    border-color: #e9a98e;
    color: #8f2d07;
  }

  .verdict-banner.safe {
    background: var(--teal-soft);
    border-color: #9dd1c4;
    color: #064f43;
  }

  .verdict-title {
    font-weight: 800;
    font-size: 1rem;
  }

  .verdict-nums {
    font-size: 0.85rem;
    margin-top: 3px;
  }

  .mini-board {
    margin-top: 12px;
  }

  .mini-m-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 7px;
  }

  @media (max-width: 640px) {
    .mini-m-grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
  }

  .board-hint {
    text-transform: none;
    letter-spacing: 0;
    font-weight: 500;
    margin-left: 4px;
  }

  .mini-m-chip {
    text-align: left;
    border-radius: 8px;
    padding: 8px 9px;
    border: 1px solid var(--line);
    display: flex;
    flex-direction: column;
    gap: 2px;
    font-size: 0.75rem;
    cursor: pointer;
    transition: transform 110ms ease, border-color 140ms ease;
  }

  .mini-m-chip:hover {
    transform: translateY(-1px);
    border-color: var(--teal);
  }

  .mini-m-chip.state-exposed {
    background: var(--capture-soft);
    border-color: #ecac91;
  }

  .mini-m-chip.state-bottleneck {
    background: var(--trust-soft);
    border-color: #ebd09d;
  }

  .mini-m-chip.state-mitigated {
    background: var(--teal-soft);
    border-color: #9dd1c4;
  }

  .mini-m-chip.state-review {
    background: var(--paper);
  }

  .mini-m-name {
    font-weight: 600;
    color: var(--ink);
    line-height: 1.25;
  }

  .brief-preview {
    width: 100%;
    border: 1px solid var(--line-strong);
    border-radius: 8px;
    padding: 10px 12px;
    font-size: 0.78rem;
    background: var(--surface);
    color: var(--ink);
    margin-bottom: 12px;
    resize: vertical;
  }

  .mini-m-state {
    color: var(--muted);
    font-size: 0.7rem;
  }

  .sweep-box {
    margin-top: 20px;
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: var(--radius-sm);
    padding: 15px;
  }

  .sweep-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    flex-wrap: wrap;
    margin-bottom: 12px;
  }

  .sweep-head h4 {
    margin: 0;
    font-size: 0.98rem;
  }

  .sweep-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 10px;
  }

  @media (max-width: 720px) {
    .sweep-grid {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
  }

  .sweep-cell {
    background: var(--surface);
    border: 1.5px solid var(--line);
    border-radius: 8px;
    padding: 10px 12px;
    display: flex;
    flex-direction: column;
    gap: 4px;
    font-size: 0.8rem;
  }

  .sweep-cell.safe {
    border-color: var(--teal);
  }

  .sweep-cell.risk {
    border-color: var(--capture);
  }

  .sweep-z {
    font-weight: 800;
    font-size: 0.95rem;
    color: var(--ink-strong);
  }

  .sweep-row {
    display: flex;
    justify-content: space-between;
    gap: 6px;
    color: var(--muted);
  }

  @media(max-width:580px) {
    .sweep-grid { grid-template-columns: minmax(0,1fr); }
    .preset-grid { grid-template-columns: repeat(2,minmax(0,1fr)); }
    .preset-card span { display:none; }
    .preset-card { padding:9px; overflow-wrap:anywhere; }
    .verdict-banner { padding:9px 11px; }
    .verdict-nums { font-size:.78rem; }
  }
  .sweep-row strong {
    color: var(--ink-strong);
  }
</style>
