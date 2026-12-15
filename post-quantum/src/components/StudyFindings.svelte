<script lang="ts">
  import type { Lang, PaperData } from "../lib/data/types";
  import { dict } from "../lib/i18n";
  import { PUBLICATION } from "../lib/data/publication";

  let { data, lang }: { data: PaperData; lang: Lang } = $props();
  const t = $derived(dict(lang).ch6);
  const es = $derived(lang === "es");
  let example = $state(0);
  const current = $derived(t.examples[example]);
  const arms = $derived(data.summary.shor_control_comparison.arms);
  const shor = $derived(example === 1);
  const pct = $derived(new Intl.NumberFormat(lang, {
    style: "percent", minimumFractionDigits: 1, maximumFractionDigits: 1,
  }));
  const comparisons = $derived([
    data.qftSrProviders.filter(r => r.provider === "ibm" && [2, 10].includes(r.qubits))
      .map(r => ({ label: r.qubits + (es ? " cúbits" : " qubits"), value: r.mean })),
    [
      { label: es ? "Controles de ruido activos" : "Noise controls on", value: arms.twdd.mean_signal },
      { label: es ? "Controles desactivados" : "Noise controls off", value: arms.none.mean_signal },
    ],
    data.groverScaling.filter(r => r.backend === "ibm_kingston" && [2, 5].includes(r.qubits))
      .map(r => ({ label: r.qubits + (es ? " cúbits" : " qubits"), value: r.rawSuccessMean })),
  ]);
  // Leave space for below-chance signal on the left of zero.
  const position = (v: number) => shor ? (v + 0.1) / 1.1 * 100 : v * 100;
</script>

<section class="panel" aria-labelledby="findings">
  <h3 class="panel-heading" id="findings">{t.findings}</h3>
  <p class="panel-sub">{t.findingLead}</p>
  <div class="btn-row" role="group" aria-label={t.findings}>
    {#each t.examples as item, i}
      <button type="button" class="btn btn-chip" aria-pressed={i === example}
        class:chosen={i === example} onclick={() => example = i}>{item.label}</button>
    {/each}
  </div>

  <div class="comparison" role="status" aria-atomic="true">
    <div class="plot">
      <div class="metric">{example === 0 ? "IBM" : "IBM Kingston"} · {shor ? t.signal : t.success}</div>
      {#each comparisons[example] as row}
        <div class="label"><span>{row.label}</span><b class="mono">{pct.format(row.value)}</b></div>
        <div class="track" aria-hidden="true">
          <div class="bar" class:negative={row.value < 0}
            style:left={position(Math.min(row.value, 0)) + "%"}
            style:width={position(Math.abs(row.value)) - position(0) + "%"}></div>
          {#if shor}<i style:left={position(0) + "%"}></i>{/if}
        </div>
      {/each}
      <div class="axis mono" aria-hidden="true" style:margin-left={position(0) + "%"}>
        <span>0%</span><span>50%</span><span>100%</span>
      </div>
    </div>
    <div class="result">
      <h4>{current.question}</h4>
      <p>{current.explanation}</p>
      <a href="{PUBLICATION.pdfPath}#page={shor ? 8 : 7}" target="_blank" rel="noreferrer">
        {es ? "Ver resultados" : "See results"} · PDF ↗
      </a>
    </div>
  </div>
</section>

<style>
  .panel-sub { max-width:90ch; }
  .chosen { background:var(--topbar-bg); border-color:var(--topbar-bg); color:white; }
  .comparison { display:grid; grid-template-columns:1fr 1.12fr; align-items:center; gap:26px; margin-top:16px; }
  .plot { font-size:.87rem; }
  .metric,.axis { font-size:.79rem; color:var(--muted); }
  .label,.axis { display:flex; justify-content:space-between; gap:8px; }
  .label { margin:12px 0 4px; }
  .label b { white-space:nowrap; }
  .track { height:14px; background:var(--surface-tint); position:relative; border-radius:3px; }
  .bar { position:absolute; background:var(--teal); height:100%; border-radius:3px; }
  .negative { background:var(--capture); }
  i { position:absolute; top:-3px; bottom:-3px; border-left:1px dashed var(--ink); }
  .axis { margin-top:8px; border-top:1px solid var(--line-strong); padding-top:3px; }
  .result { background:var(--teal-soft); border-left:4px solid var(--teal); padding:16px; border-radius:8px; font-size:.89rem; line-height:1.5; }
  h4 { margin:0; font:700 1.12rem/1.25 Georgia,serif; }
  .result p { margin:7px 0; }
  a { font-size:.8rem; font-weight:650; }
  @media(max-width:820px) {
    .comparison { grid-template-columns:minmax(0,1fr); gap:14px; }
    .btn-row { gap:5px; }
    .btn { font-size:.8rem; padding:6px 9px; }
  }
</style>
