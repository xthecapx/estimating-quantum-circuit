<script lang="ts">
  import EChart from "../lib/charts/EChart.svelte";
  import { palette, type EChartsCoreOption } from "../lib/charts/echarts";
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

  const timelineOption = $derived.by<EChartsCoreOption>(() => {
    const maxAxis = Math.max(32, evaluation.baselineTotal + 2, controls.horizonYears + 4);
    const categories =
      lang === "es"
        ? ["Base sin defensas (X+Y)", "Transporte activo (M1)", "Archivos y bóvedas (M2/M5)", "Migración PKI/firma (Y)"]
        : ["Baseline (no defenses, X+Y)", "Live Transport (M1)", "Archives & Vaults (M2/M5)", "PKI / Signing Rollout (Y)"];

    return {
      tooltip: {
        trigger: "axis",
        axisPointer: { type: "shadow" },
        valueFormatter: (v: unknown) => `${v} ${t.ch5.yearsUnit}`,
      },
      grid: { top: 38, left: 196, right: 26, bottom: 42 },
      xAxis: {
        type: "value",
        min: 0,
        max: maxAxis,
        name: lang === "es" ? "Años desde hoy" : "Years from today",
        nameLocation: "middle",
        nameGap: 26,
      },
      yAxis: {
        type: "category",
        inverse: true,
        data: categories,
        axisLabel: { width: 184, overflow: "truncate", fontSize: 11.5 },
      },
      series: [
        {
          type: "bar",
          barWidth: 22,
          data: [
            {
              value: evaluation.baselineTotal,
              itemStyle: { color: "#9eb2aa", borderRadius: [0, 6, 6, 0] },
            },
            {
              value: evaluation.transportExposureEnd,
              itemStyle: {
                color: controls.hybridTlsM1 ? palette.teal : palette.vermilion,
                borderRadius: [0, 6, 6, 0],
              },
            },
            {
              value: evaluation.archiveExposureEnd,
              itemStyle: {
                color: controls.rewrapArchivesM2M5 ? palette.teal : palette.vermilion,
                borderRadius: [0, 6, 6, 0],
              },
            },
            {
              value: evaluation.effectiveMigrationYears,
              itemStyle: {
                color: controls.stagePkiSigningM3M4 ? palette.teal : palette.amber,
                borderRadius: [0, 6, 6, 0],
              },
            },
          ],
          markLine: {
            silent: true,
            symbol: "none",
            lineStyle: { color: "#b42318", type: "dashed", width: 2.2 },
            data: [{ xAxis: controls.horizonYears }],
            label: {
              position: "start",
              distance: 6,
              formatter: `Z = ${controls.horizonYears} ${t.ch5.yearsUnit}`,
              color: "#b42318",
              fontWeight: 700,
              backgroundColor: "#ffffff",
              padding: [2, 5],
              borderRadius: 4,
            },
          },
          markArea: {
            silent: true,
            itemStyle: { color: "rgba(196, 77, 22, 0.11)" },
            data:
              evaluation.atRisk
                ? [[{ xAxis: controls.horizonYears }, { xAxis: evaluation.effectiveTotal }]]
                : [],
          },
        },
      ],
    };
  });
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
          class:active={preset === p.id}
          onclick={() => onApplyPreset(p.id as "healthcare" | "fintech" | "iot" | "saas")}
        >
          <strong>{pick(p.label, lang)}</strong>
          <span>{pick(p.tagline, lang)}</span>
        </button>
      {/each}
    </div>

    <!-- Sliders + Live Verdict -->
    <div class="sandbox-grid">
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
        <!-- Verdict Banner -->
        <div class="verdict-banner" class:at-risk={evaluation.atRisk} class:safe={!evaluation.atRisk}>
          <div class="verdict-title">
            {evaluation.atRisk ? `⚠ ${t.ch5.verdictAtRisk}` : `✓ ${t.ch5.verdictSafe}`}
          </div>
          <div class="verdict-nums mono">
            {#if evaluation.atRisk}
              <strong>+{evaluation.overlapYears} {t.ch5.yearsUnit}</strong> — {t.ch5.overlapDesc}
            {:else}
              X + Y<sub>eff</sub> = <strong>{evaluation.effectiveTotal} {t.ch5.yearsUnit}</strong> ≤ Z ({controls.horizonYears} {t.ch5.yearsUnit})
            {/if}
          </div>
        </div>

        <!-- Swimlane ECharts Timeline -->
        <EChart option={timelineOption} class="chart-box-sm" label="Mosca X + Y vs hypothetical Z sensitivity timeline" />

        <!-- Live Mini M1-M8 Defense Board (interactive: click any chip to toggle its matching defense) -->
        <div class="mini-board">
          <span class="ctrl-lbl">
            {t.ch5.boardTitle}
            <span class="board-hint">({lang === "es" ? "clic para activar defensa" : "click any chip to toggle defense"})</span>
          </span>
          <div class="mini-m-grid">
            {#each SECURITY_MODULES as m}
              {@const state = evaluation.moduleStates[m.id]}
              <button
                type="button"
                class="mini-m-chip state-{state}"
                onclick={() => toggleDefenseForModule(m.id)}
              >
                <strong class="mono">{m.id}</strong>
                <span class="mini-m-name">{pick(m.formalName, lang)}</span>
                <span class="mini-m-state">{t.ch5.boardStates[state]}</span>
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
    grid-template-columns: 1fr 1.25fr;
    gap: 20px;
    align-items: start;
  }

  @media (max-width: 900px) {
    .sandbox-grid {
      grid-template-columns: 1fr;
    }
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
    margin-bottom: 12px;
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

  .sweep-row strong {
    color: var(--ink-strong);
  }
</style>
