<script lang="ts">
  import { SECURITY_MODULES } from "../lib/data/curated";
  import { PUBLICATION } from "../lib/data/publication";
  import type { Lang } from "../lib/data/types";
  import {
    buildMigrationMarkdownBrief,
    evaluateMosca,
    runHorizonSweep,
    type MoscaControls,
  } from "../lib/domain/mosca";
  import MoscaScenario from "../components/MoscaScenario.svelte";
  import { dict } from "../lib/i18n";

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

  type DefenseKey = keyof Pick<MoscaControls, "hybridTlsM1" | "rewrapArchivesM2M5" | "stagePkiSigningM3M4" | "auditSymmetricM6M8">;
  const group = { M1: 0, M2: 1, M3: 2, M4: 2, M5: 1, M6: 3, M7: 3, M8: 3 };
  const selectedCount = $derived(t.ch5.defenses.filter(d => controls[d.key as DefenseKey]).length);
  const number = (n: number) => n.toLocaleString(lang, { maximumFractionDigits: 1 });
  const years = (n: number) => number(n) + " " + (es && n === 1 ? "año" : t.ch5.yearsUnit);
  const es = $derived(lang === "es");
  function jump(id: string) {
    const heading = document.getElementById(id);
    heading?.focus({ preventScroll: true });
    heading?.scrollIntoView();
  }

  const axisMax = $derived(Math.max(controls.horizonYears, evaluation.baselineTotal) + 2);
  const timeline = $derived([
    { name: es ? "Transporte · M1" : "Transport · M1", end: evaluation.transportExposureEnd },
    { name: es ? "Archivos · M2 / M5" : "Archives · M2 / M5", end: evaluation.archiveExposureEnd },
    { name: es ? "Despliegue · M3 / M4" : "Rollout · M3 / M4", end: evaluation.effectiveMigrationYears },
  ]);
  const longest = $derived(timeline.filter(row => row.end === evaluation.effectiveTotal)
    .map(row => row.name.split(" · ")[0]).join(" + "));
</script>

<section id="ch5" class="chapter">
  <div class="chapter-sticky-bar">
    <div class="sticky-inner">
      <div class="sticky-left">
        <span class="sticky-num mono">{t.nav.chapters[5].num}</span>
        <span class="sticky-title">{t.nav.chapters[5].title}</span>
      </div>
      <a class="paper-ref-pill mono" href="{PUBLICATION.pdfPath}#page=2" target="_blank" rel="noreferrer">
        📄 {t.nav.paperBadgePrefix} {t.nav.chapters[5].paperRef} ↗
      </a>
    </div>
  </div>
  <div class="chapter-body">
    <span class="eyebrow">{t.ch5.eyebrow}</span>
    <h2 class="chapter-title">{t.ch5.title}</h2>
    <p class="chapter-lead">{t.ch5.lead}</p>

    <nav aria-label={t.ch5.title}>
      <button type="button" onclick={() => jump("scenario")}>{es ? "Escenarios" : "Scenarios"} ↓</button>
      <button type="button" onclick={() => jump("plan")}>{es ? "Medidas" : "Measures"} ↓</button>
      <button type="button" onclick={() => jump("compare-horizons")}>{es ? "Comparar plazos" : "Compare times"} ↓</button>
    </nav>

    <MoscaScenario {lang} {preset} {controls} {onApplyPreset} {onUpdateControls} />

    <section class="panel" aria-labelledby="plan">
      <h3 class="panel-heading" id="plan" tabindex="-1">{t.ch5.defensesHeading}</h3>
      <p class="panel-sub">{t.ch5.defensesIntro}</p>
      <div class="sandbox-grid">
        <div class="verdict-banner" class:at-risk={evaluation.atRisk} class:safe={!evaluation.atRisk} role="status">
          <div class="verdict-title">
            {#if evaluation.atRisk}
              {years(evaluation.overlapYears)} {t.ch5.verdictAtRisk}
            {:else}
              {t.ch5.verdictSafe}
            {/if}
          </div>
          <div class="verdict-nums">
            {t.ch5.sweepBaseline} <strong>{evaluation.baselineTotal}</strong> →
            Plan <strong>{number(evaluation.effectiveTotal)}</strong> ·
            Z <strong>{years(controls.horizonYears)}</strong>
          </div>
        </div>
        <div class="defenses-box">
          <div class="actions">
            <strong>{es ? "Medidas de ejemplo" : "Example measures"} · {selectedCount}/4</strong>
            <button type="button" class="btn btn-chip" disabled={!selectedCount}
              onclick={() => onUpdateControls({hybridTlsM1:false, rewrapArchivesM2M5:false, stagePkiSigningM3M4:false, auditSymmetricM6M8:false})}>
              {es ? "Quitar todas" : "Clear measures"}
            </button>
          </div>
          {#each t.ch5.defenses as def}
            {@const key = def.key as DefenseKey}
            <label class="defense-item" class:checked={controls[key]}>
              <input type="checkbox" checked={controls[key]} onchange={(e) => onUpdateControls({ [key]: e.currentTarget.checked })} />
              <span>
                <strong>{def.label}</strong>
                <span class="defense-eff">{def.effect}</span>
                <span class="code mono">{def.badge}</span>
              </span>
            </label>
          {/each}
        </div>

        <div class="results-col">
          <div class="timeline" style:--horizon={controls.horizonYears / axisMax * 100 + "%"}>
            <div class="axis">
              <span>{es ? "Hoy" : "Today"}</span>
              <strong>{es ? "Ataque posible" : "Possible attack"} · Z = {years(controls.horizonYears)}</strong>
            </div>
            {#each timeline as row}
              <div class="axis" class:longest={row.end === evaluation.effectiveTotal}>
                <span>{row.name}</span><b>{years(row.end)}</b>
              </div>
              <div class="track" aria-hidden="true">
                <div class="bar" style:width={row.end / axisMax * 100 + "%"}
                  style:--cutoff={controls.horizonYears / row.end * 100 + "%"}></div>
              </div>
            {/each}
          </div>
          <div class="limiter" role="status">
            <strong>{es ? "El plazo más largo" : "Longest timeline"} · {longest}</strong>
            {#if !controls.rewrapArchivesM2M5 && controls.hybridTlsM1}
              {es ? "El tráfico nuevo ya tiene una medida. Prueba a renovar también las claves de archivo." : "You’ve covered new traffic. Try rewrapping archive keys as well."}
            {:else if controls.rewrapArchivesM2M5 && !controls.hybridTlsM1}
              {es ? "Las conexiones nuevas aún usan el cifrado anterior. Prueba también TLS híbrido." : "New connections still use the old encryption. Try hybrid TLS as well."}
            {:else}
              {es ? "Compara el final de esta barra con la línea de puntos. El tramo naranja indica cuánto se supera Z." : "Compare the end of the longest bar with the dashed line. Orange shows how far it extends past Z."}
            {/if}
          </div>
          <details class="lab-details">
            <summary>{es ? "¿Cómo se calcula el plan?" : "How is the plan calculated?"}</summary>
            <p>{es
              ? "La regla de Mosca compara X + Y con Z. En este ejemplo usamos el mayor plazo entre transporte, archivos y despliegue. Restamos Z y contamos solo la diferencia positiva."
              : "Mosca’s rule compares X + Y with Z. For this example we take the longest of the transport, archive and rollout times. We subtract Z and count only a positive difference."}</p>
            <p>{es
              ? "El ejemplo redondea el plazo de archivos al año y el despliegue por etapas a una décima, con un mínimo de un año. Las medidas no recuperan copias que alguien ya haya capturado."
              : "The example rounds the archive estimate to whole years and staged rollout to tenths, with a one-year minimum. These measures cannot retrieve copies someone already captured."}</p>
            <a href="{PUBLICATION.pdfPath}#page=13" target="_blank" rel="noreferrer">{es ? "Discusión · pág. 13" : "Discussion · p. 13"} ↗</a>
          </details>
        </div>
      </div>

      <div class="mini-board">
        <h4>{t.ch5.boardTitle}</h4>
        <p>{es
          ? "Son los ocho módulos del capítulo 1. Pulsa un módulo para activar o desactivar la medida de su grupo."
          : "These are the eight modules from Chapter 1. Select a module to switch its group’s measure on or off."}</p>
        <div class="mini-m-grid">
          {#each SECURITY_MODULES as m}
            {@const state = evaluation.moduleStates[m.id]}
            {@const def = t.ch5.defenses[group[m.id]]}
            {@const key = def.key as DefenseKey}
            <button type="button" class="mini-m-chip state-{state}" aria-pressed={controls[key]}
              aria-label={m.id + " · " + m.formalName[lang] + " · " + t.ch5.boardStates[state] + " · " + def.label}
              onclick={() => onUpdateControls({ [key]: !controls[key] })}>
              <strong>{m.id} · {m.shortEverydayName[lang]}</strong>
              <span>{t.ch5.boardStates[state]}</span>
              <span class="group-code">{controls[key] ? "✓" : "+"} {def.badge.split(" · ")[0]}</span>
            </button>
          {/each}
        </div>
      </div>
    </section>

    <section class="panel" aria-labelledby="compare-horizons">
      <h3 class="panel-heading" id="compare-horizons" tabindex="-1">{t.ch5.sweepTitle}</h3>
      <p class="panel-sub">{t.ch5.sweepIntro}</p>
      <div class="sweep-grid" role="group" aria-label={t.ch5.sweepTitle}>
        {#each sweep as row}
          <button type="button" class="sweep-cell" aria-pressed={row.z === controls.horizonYears}
            onclick={() => onUpdateControls({horizonYears: row.z})}>
            <strong>{es ? "En" : "In"} {years(row.z)}
              <span aria-hidden="true">{row.z === controls.horizonYears ? "✓" : "→"}</span>
            </strong>
            <span>{es ? "Solapamiento" : "Overlap"}</span>
            <span class="sweep-row">{t.ch5.sweepBaseline}<b>{years(row.baselineOverlap)}</b></span>
            <span class="sweep-row">{t.ch5.sweepWithDefenses}<b class:risk={row.effectiveAtRisk}>{years(row.overlapYears)}</b></span>
          </button>
        {/each}
      </div>
      <div class="choice" role="status">
        <strong>Z = {years(controls.horizonYears)} {es ? "desde hoy" : "from today"}</strong>
        {#if evaluation.atRisk}
          {es ? `La exposición duraría ${years(evaluation.effectiveTotal)} con este plan. El cifrado podría romperse ${years(evaluation.overlapYears)} antes de que termine ese plazo.`
            : `Under your plan, exposure lasts ${years(evaluation.effectiveTotal)}. An attack could become possible ${years(evaluation.overlapYears)} before that period ends.`}
        {:else if evaluation.effectiveTotal === controls.horizonYears}
          {es ? "El plan llega justo al límite. No queda margen para retrasos." : "Your plan meets the boundary exactly. There is no room for delay."}
        {:else}
          {es ? `El plan deja un margen de ${years(controls.horizonYears - evaluation.effectiveTotal)} bajo este supuesto.`
            : `Your plan leaves ${years(controls.horizonYears - evaluation.effectiveTotal)} to spare under this assumption.`}
        {/if}
      </div>
      <nav aria-label={es ? "Revisar el plan" : "Review the plan"}>
        <button type="button" onclick={() => jump("scenario")}>{es ? "Ajustar X, Y y Z" : "Adjust X, Y and Z"} ↑</button>
        <button type="button" onclick={() => jump("plan")}>{es ? "Cambiar medidas" : "Change measures"} ↑</button>
      </nav>
      <p class="takeaway">
        <strong>{es ? "¿Por dónde empezar?" : "Where should you start?"}</strong>
        {es
          ? "El artículo recomienda identificar desde ahora qué claves protegen los datos de larga duración. Un archivo cifrado con AES puede seguir expuesto si alguien guardó una copia de su clave protegida con RSA. Incluso si el plan deja margen, Z sigue siendo incierto."
          : "The paper recommends identifying the keys that protect long-lived data now. Even an AES-encrypted archive can remain exposed if someone copied its RSA-wrapped key. A margin in one scenario gives no guarantee about the actual timing of an attack."}
        <a href="{PUBLICATION.pdfPath}#page=13" target="_blank" rel="noreferrer">{es ? "Ver pág. 13" : "Read p. 13"} ↗</a>
      </p>
      <div class="brief">
        <h4>{es ? "Guarda el plan y sus supuestos" : "Save your plan and assumptions"}</h4>
        <div class="btn-row">
          <button type="button" class="btn btn-chip" aria-expanded={showBriefPreview} aria-controls="brief"
            onclick={() => showBriefPreview = !showBriefPreview}>
            {showBriefPreview ? es ? "Ocultar resumen" : "Hide preview" : es ? "Ver resumen" : "Preview brief"}
          </button>
          <button type="button" class="btn btn-primary" onclick={copyBrief}>{copied ? t.ch5.copiedBrief : t.ch5.copyBrief}</button>
        </div>
      </div>
      <textarea id="brief" class="brief-preview mono" hidden={!showBriefPreview} readonly rows="10"
        aria-label={es ? "Resumen del plan" : "Migration brief"} value={briefText}></textarea>
      <div class="callout warn">{t.ch5.disclaimer}</div>
    </section>
  </div>
</section>

<style>
  .chapter-title { max-width:36ch; text-wrap:balance; }
  .panel-sub { max-width:90ch; }
  .chapter-lead { margin-bottom:6px; }
  nav { display:flex; flex-wrap:wrap; gap:0 20px; margin-bottom:14px; }
  nav button { background:none; color:var(--teal); font-size:.86rem; font-weight:650; text-decoration:underline; text-underline-offset:3px; border:0; padding:9px 0; }
  .chapter :global(.panel-heading) { scroll-margin-top:84px; }
  .chapter :global(input), .chapter button { scroll-margin-top:130px; }
  h4 { margin:0; font:700 1.1rem/1.3 Georgia,serif; }
  button { color:var(--ink); cursor:pointer; }
  .btn-primary { color:white; }
  button:disabled { opacity:.55; cursor:default; }
  .sandbox-grid { display:grid; grid-template-columns:1fr 1.08fr; grid-template-rows:auto 1fr; align-items:start; gap:18px 26px; }
  .sandbox-grid > * { min-width:0; }
  .defenses-box { grid-area:1/1/3/2; display:grid; gap:9px; }
  .actions,.axis,.brief,.sweep-row,.sweep-cell strong { display:flex; align-items:center; justify-content:space-between; gap:6px; }
  .actions,.brief { flex-wrap:wrap; font-size:.9rem; }
  .defense-item,.mini-m-chip,.sweep-cell { background:var(--surface); border:1px solid var(--line-strong); border-radius:8px; padding:12px; cursor:pointer; font-size:.88rem; line-height:1.42; text-align:left; }
  .defense-item { display:flex; gap:10px; }
  .defense-item:hover,.mini-m-chip:hover,.sweep-cell:hover { border-color:var(--teal); }
  .defense-item.checked,.sweep-cell[aria-pressed=true] { background:var(--teal-soft); border-color:var(--teal); box-shadow:inset 0 0 0 1px var(--teal); }
  .defense-item input { flex:none; width:18px; height:18px; accent-color:var(--teal); margin:1px 0 0; }
  .defense-eff,.code { display:block; margin-top:4px; font-size:.82rem; color:var(--muted); }
  .code { font-size:.74rem; color:var(--teal); }
  .verdict-banner { padding:15px; border-radius:8px; border-left:4px solid; }
  .verdict-banner.at-risk { background:var(--capture-soft); color:#8f2d07; }
  .verdict-banner.safe { background:var(--review-soft); color:#064f43; }
  .verdict-title { font:700 1.25rem/1.2 Georgia,serif; }
  .verdict-nums { font-size:.87rem; margin-top:5px; }
  .timeline { font-size:.86rem; font-variant-numeric:tabular-nums; }
  .axis { margin:15px 0 5px; }
  .longest { font-weight:700; }
  .axis:first-child { flex-wrap:wrap; margin-top:0; color:var(--muted); }
  .axis strong { padding-left:8px; border-left:2px dashed var(--ink); }
  .axis b { white-space:nowrap; }
  .track { height:14px; background:var(--surface-tint); position:relative; border-radius:3px; }
  .track::after { content:""; position:absolute; left:var(--horizon); top:-4px; bottom:-4px; border-left:2px dashed var(--ink); }
  .bar { height:100%; background:linear-gradient(to right,var(--teal) var(--cutoff),var(--capture) var(--cutoff)); border-radius:3px; }
  .limiter,.choice { background:var(--surface-tint); padding:12px 15px; font-size:.87rem; line-height:1.5; border-radius:8px; margin-top:18px; }
  .limiter strong,.choice strong { display:block; margin-bottom:4px; }
  .mini-board,.brief { border-top:1px solid var(--line); padding-top:18px; margin-top:20px; }
  .mini-board p { font-size:.87rem; color:var(--muted); margin:6px 0 12px; }
  .mini-m-grid,.sweep-grid { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:9px; }
  .mini-m-chip,.sweep-cell { display:flex; flex-direction:column; gap:4px; font-size:.8rem; color:var(--muted); }
  .mini-m-chip strong,.sweep-cell strong { color:var(--ink); font-size:.87rem; }
  .mini-m-chip[aria-pressed=true] { box-shadow:inset 3px 0 var(--teal); }
  .state-exposed { background:var(--capture-soft); border-color:#ecac91; }
  .state-bottleneck { background:var(--trust-soft); border-color:#ebd09d; }
  .state-mitigated { background:var(--teal-soft); border-color:#bcc8ff; }
  .group-code { font-size:.74rem; font-weight:650; margin-top:auto; }
  .sweep-cell strong { font-size:1rem; padding-bottom:8px; border-bottom:1px solid var(--line); margin-bottom:5px; }
  .sweep-cell strong span { color:var(--teal); }
  .sweep-row { flex-wrap:wrap; gap:0 5px; font-variant-numeric:tabular-nums; }
  .sweep-row b { white-space:nowrap; }
  .sweep-row:last-child { font-weight:700; color:var(--ink); }
  .sweep-row:last-child b { color:var(--review); }
  .sweep-row:last-child b.risk { color:var(--capture); }
  .takeaway { font-size:.9rem; color:var(--muted); }
  .takeaway strong { color:var(--ink); margin-right:4px; }
  .brief-preview { width:100%; padding:12px; margin-top:14px; border:1px solid var(--line-strong); border-radius:8px; font-size:.83rem; resize:vertical; }
  @media(max-width:880px) {
    .sandbox-grid { grid-template-columns:minmax(0,1fr); grid-template-rows:auto; gap:14px; }
    .defenses-box { grid-area:auto; }
    .verdict-banner { position:sticky; top:49px; z-index:2; box-shadow:var(--shadow); padding:10px 12px; }
    .mini-m-grid,.sweep-grid { grid-template-columns:repeat(2,minmax(0,1fr)); }
    .verdict-title { font-size:1.05rem; }
    .verdict-nums { font-size:.8rem; }
  }
  @media(max-width:540px) {
    nav { gap:0 12px; }
    nav button { font-size:.8rem; }
    .mini-m-grid,.sweep-grid { gap:6px; }
    .mini-m-chip,.sweep-cell { padding:9px; }
    .sweep-cell strong { font-size:.9rem; }
    .sweep-row { flex-direction:column; align-items:start; }
    .brief { gap:12px; }
  }
</style>
