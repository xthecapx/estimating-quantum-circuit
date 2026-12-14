<script lang="ts">
  import type { FtqcEstimate, Lang } from "../lib/data/types";
  import { FTQC_ESTIMATES, FTQC_MILESTONES } from "../lib/data/curated";
  import { qubitAxis, type ScaleView } from "../lib/domain/scale";
  import { dict } from "../lib/i18n";

  let { lang }: { lang: Lang } = $props();
  const t = $derived(dict(lang).ch4);
  const es = $derived(lang === "es");
  const views: ScaleView[] = ["runs", "ecc", "all"];
  let view = $state<ScaleView>("all");
  const axis = $derived(qubitAxis(view));
  const runs = FTQC_ESTIMATES.filter(row => row.kind === "empirical");
  const models = $derived(FTQC_ESTIMATES.filter(row =>
    row.kind === "ftqc" && (view === "all" || (view === "ecc" && row.target === "ECC-256"))));
  let selected = $derived<FtqcEstimate>(models[0] ?? runs[0]);

  function countLabel(item: FtqcEstimate) {
    if (item.kind === "empirical") return item.min + "–" + item.max;
    return (item.qualifier === "upperBound" ? "<" : "≈") + item.count.toLocaleString(lang);
  }

  function tickLabel(n: number) {
    if (n >= 1000000) return "1M";
    if (n >= 1000) return n / 1000 + "k";
    return String(n);
  }
</script>

<div class="qubit-intro">
  <div class="encoding">
    <svg viewBox="0 0 170 80" aria-hidden="true">
      <g stroke="var(--teal)" stroke-width="1.3" fill="white">
        <path d="M15 19h42v42H15zM36 19v42M15 40h42" stroke="var(--line-strong)" />
        {#each Array(9) as _, i}
          <circle cx={15 + 21 * (i % 3)} cy={19 + 21 * Math.floor(i / 3)} r="5" />
        {/each}
        <path d="M76 40h24m-6 -6 6 6-6 6" fill="none" stroke="var(--muted)" stroke-width="2" />
        <circle cx="137" cy="40" r="26" fill="var(--teal-soft)" />
        <circle cx="137" cy="40" r="18" stroke-dasharray="3 3" />
        <circle cx="137" cy="40" r="7" fill="var(--teal)" />
      </g>
    </svg>
    <span>{es ? "Esquema sin escala" : "Illustration only"}</span>
  </div>
  <div>
    <h4>{t.physVsLogTitle}</h4>
    <p>{t.physVsLogDesc}</p>
  </div>
</div>

<div class="views btn-row" role="group" aria-label={es ? "Escala del gráfico" : "Chart scale"}>
  {#each views as key, i}
    <button type="button" class="btn btn-chip" aria-pressed={key === view} class:active={key === view}
      onclick={() => view = key}>{t.scaleViews[i]}</button>
  {/each}
</div>

{#snippet rows(items: FtqcEstimate[], heading: string)}
  <div class="group" role="group" aria-label={heading}>
    <strong>{heading}</strong>
    {#each items as row (row.id)}
      <button type="button" class="row" aria-pressed={row.id === selected.id}
        aria-controls="scale-reading" onclick={() => selected = row}>
        <span class="label">{row.label[lang]}</span>
        <span class="track" aria-hidden="true">
          {#each axis.ticks as tick}
            <i class="tick" style:left={axis.percent(tick) + "%"}></i>
          {/each}
          {#if row.kind === "empirical"}
            <i class="interval" style:left={axis.percent(row.min) + "%"}
              style:width={axis.percent(row.max) - axis.percent(row.min) + "%"}></i>
          {:else if row.qualifier === "upperBound"}
            <i class="limit" style:left={axis.percent(row.count) + "%"}></i>
          {:else}
            <i class="estimate" style:left={axis.percent(row.count) + "%"}></i>
          {/if}
        </span>
        <b class="mono">{countLabel(row)}</b>
      </button>
    {/each}
  </div>
{/snippet}

<div class="explorer">
  <div class="plot">
    <div class="caption">
      <strong>{t.scaleTitle}</strong>
      <span>{view === "runs" ? t.linear : t.log}</span>
    </div>
    <div class="axis mono" aria-hidden="true">
      <div>
        {#each axis.ticks as tick}
          <span style:left={axis.percent(tick) + "%"}>{tickLabel(tick)}</span>
        {/each}
      </div>
    </div>
    {@render rows(runs, t.measured)}
    {#if models.length}
      <div class="models">{@render rows(models, t.estimated)}</div>
    {/if}
    <p class="hint">{t.guide}</p>
  </div>

  <div class="reading" id="scale-reading" class:model={selected.kind === "ftqc"} role="status" aria-atomic="true">
    <span class="kind">{selected.kind === "ftqc" ? t.estimated : t.measured} · {t.scaleTitle}</span>
    <b class="value mono">{countLabel(selected)}</b>
    <h4>{selected.label[lang]}</h4>
    <p>{selected.summary[lang]}</p>
    <p class="lesson">{selected.interpretation[lang]}</p>
    {#if selected.kind === "ftqc"}
      <a target="_blank" rel="noreferrer" href={selected.url}>{selected.source} · {t.preprint} ↗</a>
    {:else}
      <a href="#ch{selected.chapter}" onclick={(event) => {
        event.preventDefault();
        document.querySelector(event.currentTarget.hash)?.scrollIntoView();
      }}>{es ? "Volver al capítulo" : "Revisit Chapter"} {selected.chapter} ↑</a>
    {/if}
  </div>
</div>

<p class="symmetric"><strong>AES-128 / SHA-2</strong> {t.aesFootnote}</p>
<div class="milestones">
  <h4>{t.milestonesTitle}</h4>
  <ol>
    {#each FTQC_MILESTONES as item, index}
      <li>
        <span class="mono" aria-hidden="true">0{index + 1}</span>
        <div><strong>{item.title[lang]}</strong><p>{item.detail[lang]}</p></div>
      </li>
    {/each}
  </ol>
</div>
<p class="callout">{t.takeaway}</p>

<style>
  p, h4 { margin:0; }
  h4 { color:var(--ink-strong); font:700 1.12rem/1.25 Georgia,serif; }
  .qubit-intro { display:flex; gap:22px; align-items:center; padding:16px 0; border-block:1px solid var(--line); margin:0 0 18px; }
  .encoding { flex:none; text-align:center; color:var(--muted); font-size:.73rem; }
  .qubit-intro svg { display:block; width:155px; }
  .qubit-intro p, .symmetric, li p { font-size:.88rem; line-height:1.54; color:var(--muted); margin-top:5px; }
  .views { margin-bottom:16px; }
  .explorer { display:grid; grid-template-columns:minmax(0,1.85fr) minmax(295px,1fr); gap:20px; align-items:start; }
  .caption { display:flex; flex-wrap:wrap; align-items:baseline; justify-content:space-between; gap:2px 8px; font-size:.86rem; }
  .caption span, .hint { font-size:.79rem; color:var(--muted); }
  .axis, .row { display:grid; grid-template-columns: minmax(125px,29%) 1fr 98px; padding:0 9px; column-gap:16px; }
  .axis { font-size:.72rem; height:23px; margin-top:9px; color:var(--muted); }
  .axis div { position:relative; grid-column:2; border-bottom:1px solid var(--line-strong); }
  .axis span { white-space:nowrap; position:absolute; transform:translateX(-50%); }
  .plot { --accent:var(--teal); --tint:var(--teal-soft); }
  .models { --accent:var(--capture); --tint:var(--capture-soft); border-top:1px solid var(--line); margin-top:6px; padding-top:6px; }
  .group > strong { display:block; margin:0 0 3px 9px; color:var(--accent); font-size:.75rem; text-transform:uppercase; letter-spacing:.06em; }
  .row { width:100%; min-height:47px; align-items:center; text-align:left; border:0; border-radius:6px; background:none; color:var(--ink); font-size:.81rem; line-height:1.3; padding-block:6px; cursor:pointer; }
  .row:hover, .row[aria-pressed=true] { background:var(--tint); }
  .row[aria-pressed=true] { box-shadow:inset 3px 0 var(--accent); font-weight:650; }
  .row b { color:var(--accent); text-align:right; white-space:nowrap; }
  .track { position:relative; height:20px; background:linear-gradient(transparent 47%,var(--line-strong) 47% 53%,transparent 53%); }
  .track i { position:absolute; top:50%; transform:translate(-50%,-50%); }
  .tick { height:11px; width:1px; background:var(--line-strong); }
  .track .interval { height:5px; background:var(--accent); transform:translateY(-50%); }
  .interval::before, .interval::after { content:""; position:absolute; background:var(--accent); border-radius:50%; width:8px; height:8px; top:50%; transform:translate(-50%,-50%); }
  .interval::after { left:100%; }
  .track .estimate { background:var(--accent); height:11px; width:11px; transform:translate(-50%,-50%) rotate(45deg); }
  .track .limit { width:19px; height:16px; transform:translate(-100%,-50%); border-right:2px solid var(--accent); }
  .limit::before { content:""; position:absolute; top:7px; width:100%; border-top:2px solid var(--accent); }
  .limit::after { content:""; position:absolute; top:4px; width:6px; height:6px; border-left:2px solid var(--accent); border-bottom:2px solid var(--accent); transform:rotate(45deg); }
  .hint { margin-top:8px; text-align:center; }
  .reading { border-radius:8px; padding:17px; background:var(--teal-soft); --color:var(--teal); font-size:.86rem; line-height:1.5; }
  .reading.model { background:var(--capture-soft); --color:var(--capture); }
  .kind, .value { color:var(--color); display:block; font-weight:700; }
  .kind { font-size:.78rem; }
  .value { font-size:clamp(1.45rem,2.35vw,1.88rem); line-height:1.3; margin:5px 0; }
  .reading p { margin:10px 0; }
  .lesson { padding-top:10px; border-top:1px solid #0f172a26; }
  .reading a { font-size:.8rem; font-weight:650; }
  .symmetric { margin:18px 0; }
  .symmetric strong { margin-right:5px; color:var(--ink); }
  .milestones { border-top:1px solid var(--line); padding-top:18px; }
  ol { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:14px 28px; list-style:none; padding:0; margin:14px 0 18px; }
  li { display:flex; align-items:flex-start; gap:12px; font-size:.91rem; }
  li span { flex:none; white-space:nowrap; color:var(--teal); font-weight:700; }
  li p { margin-top:2px; }
  @media(max-width:970px) {
    .explorer { grid-template-columns:1fr; gap:14px; }
  }
  @media(max-width:720px) {
    .qubit-intro { flex-direction:column; gap:10px; }
    .qubit-intro svg { width:132px; }
    ol { grid-template-columns:1fr; }
    .axis, .row { grid-template-columns:1fr auto; padding-inline:10px; column-gap:6px; }
    .row { font-size:.78rem; }
    .axis div, .track { grid-column:1/-1; }
    .row b { grid-column:2; grid-row:1; }
    .group > strong { margin-top:8px; }
    .axis { font-size:.65rem; }
    .views { gap:5px; display:grid; grid-template-columns:repeat(3,1fr); align-items:stretch; }
    .views .btn { font-size:.78rem; padding:5px; line-height:1.3; }
    .reading { padding:13px; }
  }
</style>
