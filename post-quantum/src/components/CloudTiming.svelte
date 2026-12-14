<script lang="ts">
  import type { Lang, PaperData } from "../lib/data/types";
  import { dict } from "../lib/i18n";

  let { data, lang }: { data: PaperData; lang: Lang } = $props();
  const t = $derived(dict(lang).ch4);
  const es = $derived(lang === "es");
  const ibm = $derived(data.summary.ibm_qpu_usage_seconds);
  const wait = $derived(ibm.all_ibm_median_queue_s);
  const minutes = $derived(Math.ceil(wait / 60));
  const active = $derived(ibm.median_active_run_s);
  const jobs = $derived(es ? "trabajos" : "jobs");
  const format = (n: number, digits = 0) =>
    n.toLocaleString(lang, { minimumFractionDigits: digits, maximumFractionDigits: digits });

  let zoom = $state(true);
  const span = $derived(zoom ? active : 60 * minutes);
  const measures = $derived([
    { label: t.active, desc: t.activeDesc, value: active, digits: 2, color: "var(--muted)" },
    { label: t.usage, desc: t.usageDesc, value: ibm.median_s, digits: 3, color: "var(--blue)" },
    { label: t.circuit, desc: t.circuitDesc, value: ibm.median_circuit_execution_s, digits: 3, color: "var(--teal)" },
  ]);
</script>

<div class="timing">
  <div class="queue">
    <strong>{t.queue}</strong>
    <div class="dial">
      <svg viewBox="0 0 200 200" aria-hidden="true">
        <circle cx="100" cy="100" r="83" fill="none" stroke="#334155" stroke-width="10" />
        <circle cx="100" cy="100" r="83" fill="none" stroke="var(--cyan)" stroke-width="10"
          transform="rotate(-90 100 100)" pathLength={minutes * 60} stroke-dasharray="{wait} {minutes * 60}" />
        {#each Array(minutes * 6) as _, i}
          {@const minute = i % 6 === 0}
          <path transform="rotate({i * 60 / minutes} 100 100)" d={minute ? "M100 7v17" : "M100 7v3"}
            stroke={minute ? "var(--topbar-bg)" : "#94a3b8"} stroke-width={minute ? 3 : 1.3} />
        {/each}
      </svg>
      <div class="time mono">
        <b>{Math.floor(wait / 60)}<small>m</small> {format(wait % 60, 1)}<small>s</small></b>
        <span>{format(wait, 1)} s</span>
      </div>
    </div>
    <span>{es ? "Cada segmento representa un minuto" : "Each segment is one minute"}</span>
    <b>{format(data.summary.ibm_jobs)} {jobs} · IBM</b>
  </div>

  <div class="breakdown">
    <div class="legend">
      <strong>{es ? "Después de la espera" : "After the wait"}</strong>
      <span>{es ? "Medianas de" : "Medians for"} {format(ibm.jobs_with_ru)} {jobs} · IBM</span>
    </div>
    <div class="btn-row" role="group" aria-label={es ? "Escala de tiempo" : "Time scale"}>
      <button type="button" class="btn btn-chip" class:active={!zoom} aria-pressed={!zoom} onclick={() => zoom = false}>
        {es ? "Escala de" : "Full scale ·"} {minutes} min
      </button>
      <button type="button" class="btn btn-chip" class:active={zoom} aria-pressed={zoom} onclick={() => zoom = true}>
        <svg width="15" height="15" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true">
          <circle cx="6.5" cy="6.5" r="5" /><path d="M10 10l5 5M4 6.5h5M6.5 4v5" />
        </svg>
        {es ? "Ampliar a" : "Zoom to"} {format(active, 2)} s
      </button>
    </div>
    {#each measures as measure}
      <div class="measure">
        <div class="measure-title">
          <strong>{measure.label}</strong>
          <b class="mono" style:color={measure.color}>{format(measure.value, measure.digits)} s</b>
        </div>
        <div class="track" aria-hidden="true">
          <div style:width={measure.value / span * 100 + "%"} style:background={measure.color}></div>
        </div>
        <span>{measure.desc}</span>
      </div>
    {/each}
    <div class="scale mono" aria-hidden="true">
      {#if !zoom}
        <div class="queue-marker" style:width={wait / span * 100 + "%"}>
          <b>{es ? "Espera" : "Queue"} · {format(wait, 1)} s</b>
        </div>
      {/if}
      <span>0 s</span><span>{zoom ? format(span / 2, 2) + " s" : format(minutes / 2, 1) + " min"}</span>
      <span>{zoom ? format(span, 2) + " s" : minutes + " min"}</span>
    </div>
  </div>
</div>

<p class="interpretation" role="status">
  {#if zoom}
    {es
      ? "Los tres tiempos se solapan. Sumarlos contaría parte del trabajo varias veces."
      : "These three timings overlap. Adding them would count some of the same work twice."}
  {:else}
    {es
      ? "A escala de minutos, los tres tiempos casi desaparecen. Amplía la escala para compararlos."
      : "On a scale of minutes, all three bars nearly disappear. Zoom in to compare them."}
  {/if}
  {es
    ? "La espera incluye también los trabajos antiguos que no registraban el tiempo del circuito."
    : "The queue median also includes older jobs that did not record circuit time."}
</p>

<details class="lab-details">
  <summary>{t.timingDetails}</summary>
  <p>{es
    ? "IBM registró el uso del procesador cuántico (QPU) en unidades de recursos de 60 s. La diferencia entre las medianas de uso y de ejecución fue de unos"
    : "IBM recorded quantum processor (QPU) use in 60-second resource units. The difference between median usage and circuit time was about"}
    <strong>{format(ibm.median_s - ibm.median_circuit_execution_s, 2)} s</strong>
    {es ? "de sobrecarga en este grupo." : "of overhead in this group."}</p>
  <div class="cohorts">
    {#each data.runtimeCohorts as row}
      {@const whole = row.cohortId === "ibm_fez_whole_s"}
      <div>
        <strong>{#if row.provider === "ibm"}
          {whole ? (es ? "IBM Fez · segundos enteros" : "IBM Fez · whole seconds") : "IBM Heron r2 · RU"}
        {:else if row.provider === "rigetti"}
          Rigetti Cepheus-1-108Q
        {:else}
          IonQ Forte-1 · {es ? "exploratorio" : "exploratory"}
        {/if}</strong>
        <span>{format(row.jobs)} {jobs} × {format(row.shotsPerJob)} {es ? "mediciones" : "shots"} = {format(row.totalShots)}</span>
        {#if row.totalQpuUsageS != null && row.medianQpuUsageS != null && row.medianActiveRunS != null}
          <span>QPU · {format(row.totalQpuUsageS, whole ? 0 : 1)} s {es ? "en total" : "total"} · {format(row.medianQpuUsageS, whole ? 0 : 3)} s {es ? "de mediana" : "median"}</span>
          <span>{es ? "Mediana de tiempo activo" : "Median active time"} · {format(row.medianActiveRunS, 2)} s</span>
        {:else if row.medianElapsedS != null}
          <span>{es ? "Mediana de tiempo total" : "Median elapsed time"} · {format(row.medianElapsedS, 1)} s</span>
        {/if}
      </div>
    {/each}
  </div>
  <p>{t.braketNote}</p>
</details>

<style>
  .timing { display:grid; grid-template-columns:minmax(235px,1fr) minmax(0,2fr); gap:26px; }
  .queue { display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; padding:16px; background:var(--topbar-bg); color:white; border-radius:10px; line-height:1.4; }
  .queue > span { color:#cbd5e1; font-size:.8rem; }
  .queue > b { font-size:.83rem; margin-top:5px; }
  .dial { position:relative; width:min(100%,212px); margin:4px 0; }
  svg { display:block; }
  .time { position:absolute; inset:0; display:grid; place-content:center; gap:4px; }
  .time b { font-size:1.54rem; letter-spacing:-.06em; }
  .time small { font-size:.85rem; }
  .time span { color:var(--cyan); font-size:.9rem; }
  .breakdown { font-size:.82rem; line-height:1.4; color:var(--muted); }
  .legend, .measure-title, .scale { display:flex; align-items:baseline; justify-content:space-between; gap:3px 10px; }
  .legend { flex-wrap:wrap; margin-bottom:10px; }
  .legend strong { color:var(--ink); font-size:1rem; }
  .measure { margin-top:14px; }
  .measure-title { color:var(--ink); font-size:.9rem; }
  .measure b { white-space:nowrap; font-size:1rem; }
  .track { margin:5px 0; background:var(--surface-tint); border-radius:3px; position:relative; }
  .track::after { content:""; position:absolute; inset:0 50% 0 auto; border-left:1px solid #64748b55; }
  .track div { height:11px; border-radius:3px; }
  @media(prefers-reduced-motion:no-preference) { .track div { transition:width .35s ease; } }
  .scale { font-size:.74rem; margin-top:27px; border-top:1px solid var(--line-strong); padding-top:4px; position:relative; }
  .scale span:nth-last-child(2) { position:absolute; left:50%; transform:translateX(-50%); }
  .queue-marker { position:absolute; top:-2px; left:0; height:3px; background:var(--blue); text-align:right; }
  .queue-marker b { position:relative; top:-20px; color:var(--blue); }
  .interpretation { margin:16px 0 0; color:var(--muted); font-size:.88rem; }
  .cohorts { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); margin:12px 0; gap:10px; font-size:.85rem; }
  .cohorts div { background:var(--surface-tint); border-radius:8px; padding:10px 14px; display:grid; }
  .cohorts span { color:var(--muted); }
  @media(max-width:795px) {
    .timing, .cohorts { grid-template-columns:1fr; gap:14px; }
    .queue { padding:12px; }
    .dial { width:170px; }
    .time b { font-size:1.25rem; }
    .btn { font-size:.78rem; padding:6px 9px; }
    .measure-title, .measure b { font-size:.85rem; }
  }
</style>
