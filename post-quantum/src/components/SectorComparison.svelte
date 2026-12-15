<script lang="ts">
  import type { Lang } from "../lib/data/types";
  import { MOSCA_PRESETS } from "../lib/domain/mosca";

  let { lang }: { lang: Lang } = $props();
  const es = $derived(lang === "es");
  const years = (n: number) => n + " " + (es ? n === 1 ? "año" : "años" : n === 1 ? "year" : "years");

  // Only the example values are shared with the Mosca chapter.
  const initialTimes = () => MOSCA_PRESETS.map(p => ({ privacy: p.secrecyYears, migration: p.migrationYears }));
  let times = $state(initialTimes());
  let selected = $state(0);
  let attack = $state(MOSCA_PRESETS[0].horizonYears);
  const sector = $derived(MOSCA_PRESETS[selected]);
  const total = $derived(times[selected].privacy + times[selected].migration);
  const overlapCount = $derived(times.filter(row => row.privacy + row.migration > attack).length);

  function reset() {
    times = initialTimes();
    selected = 0;
    attack = MOSCA_PRESETS[0].horizonYears;
  }
</script>

<div class="assumptions">
  <strong id="compare-title">{es ? "Compara los cuatro sectores" : "Compare all four sectors"}</strong>
  <button class="btn btn-chip" type="button" onclick={reset}>{es ? "Restablecer ejemplos" : "Reset examples"}</button>
</div>
<p class="scope" id="timing-hint">{es
  ? "Elige una tarjeta para ajustar la confidencialidad y la migración. El modelo de Mosca suma ambos plazos y compara el resultado con el mismo ataque hipotético para los cuatro sectores."
  : "Select a card to adjust its privacy and migration times. Mosca’s model adds them together. Compare all four totals against the same hypothetical attack date."}</p>

<div class="cases" role="group" aria-labelledby="compare-title">
  {#each MOSCA_PRESETS as p, i}
    {@const row = times[i]}
    {@const end = row.privacy + row.migration}
    {@const delta = end - attack}
    <button type="button" class="case" aria-pressed={selected === i} onclick={() => selected = i}>
      <b><span aria-hidden="true">{p.icon}</span> {p.label[lang]}</b>
      <span class="tagline">{p.tagline[lang]}</span>
      <span class="mono">{row.privacy} + {row.migration} = {years(end)}</span>
      <strong class:over={delta > 0}>
        {#if delta > 0}
          {years(delta)} {es ? "de solapamiento" : "of overlap"}
        {:else if delta < 0}
          {years(-delta)} {es ? "de margen" : "to spare"}
        {:else}
          {es ? "Justo en el límite" : "Exactly at the boundary"}
        {/if}
      </strong>
    </button>
  {/each}
</div>

<div class="timing">
  <fieldset>
    <legend>{sector.icon} {sector.label[lang]}</legend>
    <label>
      <span>{es ? "Confidencialidad" : "Time data stays private"}</span>
      <b aria-hidden="true">{years(times[selected].privacy)}</b>
      <input type="range" min="1" max="30" bind:value={times[selected].privacy}
        aria-valuetext={years(times[selected].privacy)} aria-describedby="timing-hint" />
    </label>
    <label>
      <span>{es ? "Tiempo para migrar" : "Time to migrate"}</span>
      <b aria-hidden="true">{years(times[selected].migration)}</b>
      <input type="range" min="1" max="12" bind:value={times[selected].migration}
        aria-valuetext={years(times[selected].migration)} aria-describedby="timing-hint" />
    </label>
  </fieldset>
  <fieldset>
    <legend>{es ? "Todos los sectores" : "All sectors"}</legend>
    <label>
      <span>{es ? "Tiempo hasta poder romper RSA" : "Time until RSA could be broken"}</span>
      <b aria-hidden="true">{years(attack)}</b>
      <input type="range" min="5" max="30" bind:value={attack}
        aria-valuetext={years(attack)} aria-describedby="timing-hint" />
    </label>
  </fieldset>
</div>

<div class="reading" role="status" aria-atomic="true">
  <strong>{es ? `Solapamiento en ${overlapCount} de ${times.length} sectores` : `Overlap in ${overlapCount} of ${times.length} sectors`}</strong>
  <span>{sector.label[lang]} · {es
    ? `Los datos enviados justo antes de terminar la migración necesitarían protección hasta el año ${total}. En este ejemplo, el ataque sería posible en el año ${attack}.`
    : `Data sent just before migration ends would need protection through year ${total}. The assumed attack is in year ${attack}.`}</span>
</div>

<style>
  .assumptions { display:flex; align-items:center; flex-wrap:wrap; gap:8px; justify-content:space-between; border-top:1px solid var(--line); padding-top:16px; font-size:.92rem; }
  .scope { margin:6px 0 14px; font-size:.9rem; color:var(--muted); }
  .cases { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:10px; }
  .case { display:flex; flex-direction:column; align-items:start; text-align:left; gap:6px; padding:12px; border:1px solid var(--line-strong); border-radius:9px; background:var(--surface); color:var(--muted); font-size:.83rem; line-height:1.4; cursor:pointer; }
  .case:hover { border-color:var(--teal); }
  .case b { color:var(--ink); font-size:.96rem; }
  .case b span { font-size:1.2rem; }
  .case .mono { margin-top:auto; font-size:.8rem; font-weight:650; }
  .case strong { color:var(--teal); }
  .case strong.over { color:var(--capture); }
  .case[aria-pressed=true] { background:var(--topbar-bg); color:#dbeafe; border-color:var(--topbar-bg); }
  .case[aria-pressed=true] b { color:white; }
  .case[aria-pressed=true] strong { color:var(--cyan); }
  .timing { display:grid; grid-template-columns:2fr 1fr; gap:18px; margin:16px 0 8px; }
  fieldset { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:18px; margin:0; padding:0; min-width:0; border:0; }
  fieldset:last-child { grid-template-columns:minmax(0,1fr); }
  legend { padding:0; margin-bottom:5px; font-size:.86rem; font-weight:700; color:var(--muted); }
  label { display:grid; grid-template-columns:1fr auto; gap:0 8px; align-items:end; font-size:.86rem; font-weight:600; }
  label b { color:var(--teal); font-variant-numeric:tabular-nums; }
  input { grid-column:1/-1; width:100%; min-width:0; margin:0; height:32px; cursor:pointer; accent-color:var(--teal); }
  :focus-visible { outline:2px solid var(--teal); outline-offset:2px; }
  .reading { display:grid; gap:3px; background:var(--surface-tint); padding:12px 14px; border-radius:8px; font-size:.88rem; }
  .reading span { color:var(--muted); }
  @media(max-width:900px) {
    .cases { grid-template-columns:repeat(2,minmax(0,1fr)); gap:8px; }
    .timing { grid-template-columns:1fr; gap:6px; }
    .case { padding:9px; gap:4px; }
  }
  @media(max-width:540px) {
    fieldset { grid-template-columns:1fr; gap:2px; }
    .case b { font-size:.86rem; }
    .case,.case .mono { font-size:.76rem; }
  }
</style>
