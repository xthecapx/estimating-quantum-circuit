<script lang="ts">
  import { tick } from "svelte";
  import type { Lang, PaperData, ShorDetailRow } from "../lib/data/types";
  import { PUBLICATION } from "../lib/data/publication";
  import { chanceCorrectedSuccess, SHOR_IDEAL_CEILING, shorNormalizedSignalPct } from "../lib/domain/shor";
  import { dict } from "../lib/i18n";

  let { data, lang }: { data: PaperData; lang: Lang } = $props();
  const t = $derived(dict(lang).ch6);
  const es = $derived(lang === "es");
  let open = $state(false);
  let heading: HTMLElement;
  let selected = $state<ShorDetailRow>();
  let index = $state(0);
  export async function inspect(row: ShorDetailRow) {
    selected = row;
    index = -1;
    open = true;
    await tick();
    heading.focus({ preventScroll:true });
    heading.scrollIntoView({ block:"start" });
  }

  const phase = $derived(data.qftQpeScaling.find(r =>
    r.algorithm === "PHASE-ESTIMATION" && r.backend === "ibm_fez" && r.qubits === 3)!);
  const grover = $derived(data.groverScaling.find(r => r.backend === "ibm_kingston" && r.qubits === 5)!);
  const shorRows = $derived(data.shorDetail.filter(r => r.backend === "ibm_fez" &&
    ((r.baseA === 4 && r.countingM === 3) || (r.baseA === 7 && r.countingM === 6))));
  const samples = $derived([
    { label: es ? "Estimación de fase" : "Phase estimation", row: phase, chance: 3/4 },
    ...shorRows.map(row => ({
      label: "Shor · a=" + row.baseA + ", M=" + row.countingM, row, chance: row.uniformBaseline,
    })),
    { label: "Grover", row: grover, chance: 1/32 },
  ]);
  const active = $derived(index === -1 && selected
    ? { row: selected, chance: selected.uniformBaseline } : samples[index]);
  const shor = $derived("baseA" in active.row);
  const raw = $derived(active.row.rawSuccessMean);
  const reference = $derived(shor ? SHOR_IDEAL_CEILING : 1);
  const result = $derived(shor ? shorNormalizedSignalPct(raw, active.chance) / 100
    : chanceCorrectedSuccess(raw, active.chance));
  const pct = (v: number, digits = 3) => v.toLocaleString(lang, { style:"percent", maximumFractionDigits:digits });
  const chip = (backend: string) => "IBM " + backend.slice(4,5).toUpperCase() + backend.slice(5);
</script>

<details class="lab-details" bind:open>
  <summary bind:this={heading}>{t.formulaTitle}</summary>
  <p>{t.formulaLead}</p>
  <div class="btn-row" role="group" aria-label={t.formulaTitle}>
    {#if selected}
      <button type="button" class="btn btn-chip" class:active={index === -1} aria-pressed={index === -1} onclick={() => index = -1}>
        {es ? "Cap. 3" : "Ch. 3"} · {chip(selected.backend)} · a={selected.baseA}, M={selected.countingM}
      </button>
    {/if}
    {#each samples as sample, i}
      <button type="button" class="btn btn-chip" class:active={index === i} aria-pressed={index === i}
        onclick={() => index = i}>{sample.label}</button>
    {/each}
  </div>
  <div class="reading" role="status" aria-atomic="true">
    <strong>{chip(active.row.backend)} · {"totalQubits" in active.row ? active.row.totalQubits : active.row.qubits}
      {es ? "cúbits" : "qubits"} · {active.row.jobs} {es ? "trabajos" : "jobs"}</strong>
    <div class="rates">
      <span>{es ? "Azar" : "Guessing"}<b>{pct(active.chance)}</b></span>
      <span>{es ? "Medición" : "Measured"}<b>{pct(raw)}</b></span>
      <span>{es ? "Referencia" : "Reference"}<b>{pct(reference)}</b></span>
    </div>
    <p>
      {#if shor}
        {es ? "En esta prueba con el número 15, incluso un circuito ideal recupera el orden en la mitad de los intentos. Por eso usamos el 50 % como referencia."
          : "In this test with the number 15, even an ideal circuit recovers the order in half the attempts. That makes 50% the reference."}
      {:else if active.row === phase}
        {es ? "La prueba acepta tres de cuatro respuestas posibles. Adivinar ya da un 75 % de aciertos."
          : "The test accepts three of four possible answers, so even guessing succeeds 75% of the time."}
      {:else}
        {es ? "En esta búsqueda hay una respuesta marcada entre 32 posibilidades."
          : "This search has one marked answer among 32 possibilities."}
      {/if}
    </p>
    <strong class="score">{pct(result, 1)}</strong>
    {#if result < 0}
      {es ? "La señal es negativa porque el promedio medido quedó por debajo del azar."
        : "The score is negative because the measured average fell below guessing."}
    {:else}
      {es ? "Es la fracción de la distancia entre el azar y la referencia que cubrió el procesador."
        : "That’s the share of the gap from guessing to the reference that the processor covered."}
    {/if}
  </div>
  <details class="math">
    <summary>{es ? "Ver la operación" : "Show the arithmetic"}</summary>
    <p>{es ? "Restamos el azar a la medición y dividimos por la distancia entre el azar y la referencia."
      : "Subtract the guessing rate from the measured rate. Divide by the gap between guessing and the reference."}</p>
    <p class="mono">({pct(raw)} − {pct(active.chance)}) ÷ ({pct(reference)} − {pct(active.chance)}) ≈ {pct(result, 1)}</p>
    <p>{es ? "Usamos las tasas redondeadas del archivo. La última cifra puede variar frente al artículo." :
      "This example uses the rounded rates in the data file. The last digit can differ from the paper."}</p>
    <a href="{PUBLICATION.pdfPath}#page={shor ? 19 : 18}" target="_blank" rel="noreferrer">
      {es ? "Métodos" : "Methods"} · {shor ? "p. 19" : "p. 18"} ↗
    </a>
  </details>
</details>

<style>
  summary { scroll-margin-top:80px; }
  .btn-row { margin:14px 0; }
  .reading { background:var(--teal-soft); padding:16px; border-radius:8px; }
  .rates { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:8px; margin:12px 0; }
  .rates span { color:var(--muted); font-size:.85rem; }
  .rates b { display:block; font-size:1.25rem; color:var(--ink); font-variant-numeric:tabular-nums; }
  .score { color:var(--teal); font-size:1.1rem; margin-right:4px; }
  .math { font-size:.86rem; }
  @media(max-width:540px) {
    .rates { grid-template-columns:1fr; }
    .rates span { display:flex; align-items:center; justify-content:space-between; }
    .rates b { font-size:1rem; }
  }
</style>
