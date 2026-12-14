<script lang="ts">
  import ShorSettings from "../components/ShorSettings.svelte";
  import ShorPrimer from "../components/ShorPrimer.svelte";
  import EChart from "../lib/charts/EChart.svelte";
  import { palette, type EChartsCoreOption, type EChartsType } from "../lib/charts/echarts";
  import { PUBLICATION } from "../lib/data/publication";
  import type { Lang, PaperData, ShorDetailRow } from "../lib/data/types";
  import { availableCountingWidths, findShorRow, shorSeriesByBase, shorBases, shorCycle, type ShorBase } from "../lib/domain/shor";
  import { dict } from "../lib/i18n";

  interface Props {
    data: PaperData;
    lang: Lang;
    onInspect: (row: ShorDetailRow) => void;
  }

  let { data, lang, onInspect }: Props = $props();
  const t = $derived(dict(lang));

  // Historical runs, Fig. 3a
  let selectedBase = $state<ShorBase>(4);
  let selectedBackend = $state<"ibm_fez" | "ibm_kingston">("ibm_fez");
  let selectedM = $state(3);

  const validM = $derived(availableCountingWidths(data.shorDetail, selectedBackend, selectedBase));

  const activeRow = $derived(findShorRow(data.shorDetail, selectedBackend, selectedBase, selectedM));

  const es = $derived(lang === "es");
  const chip = $derived(selectedBackend === "ibm_fez" ? "IBM Fez" : "IBM Kingston");
  let pooled = $state(false);
  const above = $derived(activeRow?.normSignalCiLo != null && activeRow.normSignalCiLo > 0);
  const below = $derived(activeRow?.normSignalCiHi != null && activeRow.normSignalCiHi < 0);
  const conclusion = $derived(above
    ? es ? "El circuito superó al azar." : "The circuit beat random guessing."
    : below ? es ? "El circuito quedó por debajo del azar." : "The circuit scored below guessing."
    : es ? "No hay una ventaja clara frente al azar." : "No clear advantage over guessing.");

  const backends = ["ibm_fez", "ibm_kingston"] as const;
  const colors = { 4: palette.green, 2: palette.blue, 7: palette.vermilion };
  const shapes = { 4: "circle", 2: "rect", 7: "diamond" };
  const lines = $derived(shorBases.map(base => ({
    base,
    order: shorCycle(base).order,
    points: shorSeriesByBase(pooled ? data.shorDetail : data.shorDetail.filter(row => row.backend === selectedBackend), base),
    gates: findShorRow(data.shorDetail, selectedBackend, base, Math.max(selectedM, base === 4 ? 2 : 3))?.twoQGates,
  })));
  const contributors = $derived(data.shorDetail.filter(row => row.baseA === selectedBase && row.countingM === selectedM));
  const selectedPoint = $derived(lines.find(line => line.base === selectedBase)?.points.find(point => point.m === selectedM));

  function chooseBase(base: ShorBase) {
    selectedBase = base;
    if (!validM.includes(selectedM)) selectedM = validM[0];
  }

  function bindLineClick(chart: EChartsType) {
    chart.on("click", (params: { seriesName?: string; value?: unknown }) => {
      const base = shorBases.find(a => params.seriesName === `a = ${a}`);
      if (!base || !Array.isArray(params.value)) return;
      chooseBase(base);
      selectedM = params.value[0];
    });
  }

  const formatPct = (pct: number) => `${pct > 0 ? "+" : ""}${pct.toFixed(1)}%`;

  const fig3aOption = $derived.by<EChartsCoreOption>(() => ({
    tooltip: {
      trigger: "axis",
      confine: true,
      formatter: (params: unknown) => {
        const points = params as Array<{ marker: string; seriesName: string; value: number[] }>;
        return [`<b>M = ${points[0]?.value[0]}</b>`, ...points.map(p =>
          `${p.marker} ${p.seriesName} &nbsp; <strong>${formatPct(p.value[1])}</strong>`
        )].join("<br/>");
      },
    },
    grid: { top: 16, left: 45, right: 18, bottom: 56 },
    xAxis: {
      type: "value", min: 2, max: 6, interval: 1,
      axisLine: { onZero: false },
      name: t.ch3.registerLabel, nameLocation: "middle", nameGap: 30,
    },
    yAxis: {
      type: "value", min: -10, max: 50, interval: 10,
      axisLabel: { formatter: "{value}%" },
    },
    series: [
      ...lines.map(({ base, points }) => ({
        type: "line", name: `a = ${base}`, symbol: shapes[base],
        z: base === selectedBase ? 5 : 3,
        itemStyle: { color: colors[base] },
        lineStyle: { width: base === selectedBase ? 3.5 : 2, color: colors[base] },
        data: points.map(p => {
          const active = base === selectedBase && selectedM === p.m;
          return {
            value: [p.m, p.meanPct],
            symbolSize: active ? 16 : 9,
            itemStyle: active ? { borderColor: palette.ink, borderWidth: 2 } : {},
          };
        }),
        markLine: base === 4 ? {
          silent: true, symbol: "none", label: { show: false },
          lineStyle: { type: "dashed", color: palette.muted, width: 1.4 },
          data: [{ yAxis: 0 }, { xAxis: selectedM, lineStyle: { type: "dotted", color: palette.gray } }],
        } : undefined,
      })),
      ...(pooled ? lines.map(({ base, points }) => ({
        type: "custom", silent: true, z: 1, tooltip: { show: false },
        data: [0],
        renderItem: (_: unknown, api: { coord: (p: number[]) => number[] }) => ({
          type: "polygon",
          shape: { points: [
            ...points.map(p => api.coord([p.m, p.maxPct])),
            ...[...points].reverse().map(p => api.coord([p.m, p.minPct])),
          ] },
          style: { fill: colors[base], opacity: 0.14 },
        }),
      })) : []),
    ],
  }));

</script>

<section id="ch3" class="chapter">
  <div class="chapter-sticky-bar">
    <div class="sticky-inner">
      <div class="sticky-left">
        <span class="sticky-num mono">{t.nav.chapters[3].num}</span>
        <span class="sticky-title">{t.nav.chapters[3].title}</span>
      </div>
      <a class="paper-ref-pill mono" href={PUBLICATION.pdfPath} target="_blank" rel="noreferrer">
        📄 {t.nav.paperBadgePrefix} {t.nav.chapters[3].paperRef} ↗
      </a>
    </div>
  </div>
  <div class="chapter-body">
  <span class="eyebrow">{t.ch3.eyebrow}</span>
  <h2 class="chapter-title">{t.ch3.title}</h2>
  <p class="chapter-lead">{t.ch3.lead}</p>

  <div class="panel">
    <ShorPrimer {lang} base={selectedBase} width={selectedM} />

    <div class="compare">
      <h3 class="panel-heading">{t.ch3.rangeTitle}</h3>
      <p class="panel-sub">{es
        ? "Una base puede dar un orden que no sirva para factorizar. Aquí las tres funcionan, pero requieren circuitos distintos. Compara 2 y 7. Tienen el mismo orden y usan cantidades muy distintas de compuertas."
        : "Some bases give an order that cannot split the number. All three work here, but each needs a different circuit. Compare 2 and 7. They have the same order yet use very different numbers of gates."}</p>
      <div class="base-grid" role="group" aria-label={t.ch3.baseLabel}>
        {#each lines as line}
          <button type="button" class="base-card" class:active={selectedBase === line.base}
            aria-pressed={selectedBase === line.base} onclick={() => chooseBase(line.base)}>
            <strong>
              <i class="swatch" class:square={line.base === 2} class:diamond={line.base === 7}
                style:background={colors[line.base]}></i>
              a = {line.base}
            </strong>
            <span>r = {line.order}</span>
            <small>
              {line.gates} {es ? "compuertas de dos cúbits" : "two-qubit gates"}
              {#if selectedM === 2 && line.base !== 4} (M = 3){/if}
            </small>
          </button>
        {/each}
      </div>
      <div class="sub-controls">
        <div>
          <span class="ctrl-label">{t.ch3.registerLabel}</span>
          <div class="btn-row" role="group" aria-label={t.ch3.registerLabel}>
            {#each validM as m}
              <button type="button" class="btn btn-chip" aria-pressed={selectedM === m}
                class:active={selectedM === m} onclick={() => selectedM = m}>M = {m}</button>
            {/each}
          </div>
        </div>
        <div>
          <span class="ctrl-label">{t.ch3.backendLabel}</span>
          <div class="btn-row" role="group" aria-label={t.ch3.backendLabel}>
            {#each backends as backend}
              <button type="button" class="btn btn-chip" aria-pressed={!pooled && selectedBackend === backend}
                class:active={!pooled && selectedBackend === backend}
                onclick={() => { pooled = false; selectedBackend = backend; }}>
                {backend === "ibm_fez" ? "IBM Fez" : "IBM Kingston"}
              </button>
            {/each}
            <button type="button" class="btn btn-chip" aria-pressed={pooled} class:active={pooled} onclick={() => pooled = true}>
              {es ? "Media · Fig. 3a" : "Mean · Fig. 3a"}
            </button>
          </div>
        </div>
      </div>
      <p class="precision">
        <strong>{selectedM} {es ? "de conteo + 4 de trabajo" : "counting + 4 work"} = {selectedM + 4} {es ? "cúbits" : "qubits"}</strong>
        {es
          ? `Con M = ${selectedM} hay ${2 ** selectedM} resultados posibles. Al subir M aumenta la precisión de la medida. N sigue siendo 15.`
          : `With M = ${selectedM} there are ${2 ** selectedM} possible readings. Increasing M gives finer precision while N stays 15.`}
      </p>
    </div>

    <h3 class="panel-heading">{t.ch3.signalCard} · {pooled ? (es ? "Media de procesadores" : "Mean across chips") : chip}</h3>
    <p class="chart-guide">{es
      ? "Cada línea sigue una base. El 0% marca el azar y el 100% sería el circuito ideal. Selecciona un punto o usa los controles para ver el resultado."
      : "Each line follows one base. The dashed 0% line marks guessing. An ideal circuit would reach 100%. Select a point or use the controls to inspect a result."}</p>
    <div class="line-key" aria-label={t.ch3.baseLabel} role="group">
      {#each lines as line}
        <button type="button" aria-pressed={selectedBase === line.base} onclick={() => chooseBase(line.base)}>
          <i class="swatch" class:square={line.base === 2} class:diamond={line.base === 7}
            style:background={colors[line.base]}></i>Base {line.base}
        </button>
      {/each}
    </div>
    <div class="plot-grid">
      <div>
        <EChart option={fig3aOption} class="chart-box-sm" onready={bindLineClick}
          label={`${t.ch3.signalCard} · ${pooled ? "IBM" : chip} · a = ${selectedBase}, M = ${selectedM}, ${selectedPoint?.meanPct}%`} />
        <p class="chart-hint">{pooled
          ? es ? "Las bandas cubren las medias mínima y máxima de los chips disponibles." : "Bands span the lowest and highest available chip means."
          : es ? "Las bases 2 y 7 empiezan en M = 3. Solo se probó M = 2 con la base 4." : "Bases 2 and 7 start at M = 3. Only base 4 was tested at M = 2."}</p>
      </div>
      {#if activeRow && selectedPoint}
        <div class="finding" class:above={!pooled && above} class:below={!pooled && below} role="status">
          <span class="mono">a = {selectedBase} · r = {shorCycle(selectedBase).order} · M = {selectedM}</span>
          <div class="signal mono">{formatPct(selectedPoint.meanPct)}</div>
          {#if pooled}
            <strong>{es ? "Media de" : "Mean across"} {contributors.length} chips</strong>
            {#each contributors as row}
              <div class="metric"><span>IBM {row.backend.slice(4,5).toUpperCase() + row.backend.slice(5)}</span>
                <b>{formatPct(row.normSignalMean * 100)}</b></div>
            {/each}
            <small>{es ? "Cada chip tiene el mismo peso. Marrakesh solo aporta datos para a = 4 y M = 3." : "Each chip counts equally. Marrakesh contributes only at a = 4 and M = 3."}</small>
          {:else}
            <strong>{conclusion}</strong>
            {#if activeRow.normSignalCiLo !== null && activeRow.normSignalCiHi !== null}
              <small>{es ? "IC del 95%" : "95% CI"} [{(activeRow.normSignalCiLo * 100).toFixed(1)}%, {(activeRow.normSignalCiHi * 100).toFixed(1)}%] · {activeRow.jobs} {es ? "ejecuciones" : "jobs"}</small>
            {/if}
            <div class="metric"><span>{t.ch3.blindfoldCard}</span><b>{(activeRow.uniformBaseline * 100).toFixed(2)}%</b></div>
            <div class="metric"><span>{t.ch3.hardwareCard}</span><b>{(activeRow.rawSuccessMean * 100).toFixed(2)}%</b></div>
            <small>{es ? "Aciertos posibles al azar" : "Random strings that recover the order"} · {Math.round(activeRow.uniformBaseline * 2 ** selectedM)}/{2 ** selectedM}</small>
            <small>{es ? "Profundidad" : "Circuit depth"} {activeRow.depth} · {activeRow.totalQubits} {es ? "cúbits" : "qubits"}</small>
          {/if}
        </div>
      {/if}
    </div>
    {#if activeRow}
      <details class="lab-details">
        <summary>{es ? "Cómo interpretar la señal" : "How to read the signal"}</summary>
        <p>{es
          ? "Un acierto al azar ocurre cuando una cadena de M bits elegida uniformemente permite recuperar r. La tasa cambia con M y con la base. La señal mide qué fracción de la distancia entre el azar y el 50% ideal cubre el procesador."
          : "A random hit occurs when a uniformly chosen M-bit string recovers r. That rate varies by width and base. Signal measures how much of the gap from guessing to the ideal 50% success rate the chip closes."}</p>
        <p>{es
          ? "¿Por qué el 50%? Incluso sin ruido, solo la mitad de los resultados ideales permite recuperar el orden completo en una medición."
          : "Why 50%? Even without noise, only half the ideal outcomes give the full order in one measurement."}
          {#if selectedBase === 4}
            {es ? "De 0 y 1/2, solo 1/2 revela el orden 2." : "Of the phases 0 and 1/2, only 1/2 reveals order 2."}
          {:else}
            {es ? "De 0, 1/4, 1/2 y 3/4, solo 1/4 y 3/4 revelan el orden 4." : "Of the phases 0, 1/4, 1/2 and 3/4, only 1/4 and 3/4 reveal order 4."}
          {/if}
        </p>
        <p class="mono">{es ? "Señal = (éxito medido − azar) / (50% − azar) × 100%" : "Signal = (measured success − guessing) / (50% − guessing) × 100%"}</p>
        {#if pooled}
          <p>{es ? "Elige un procesador para ver sus tasas y comprobar el cálculo." : "Choose a chip to see its success rates and check the calculation."}</p>
        {:else}
          <p>{es ? "Si el intervalo de confianza del 95% incluye el cero, la ventaja es incierta." : "If the 95% confidence interval includes zero, the advantage is uncertain."}</p>
          {#if activeRow.normSignalMean < 0}
            <p><strong>{t.ch3.t1MagnetTitle}</strong> {t.ch3.t1MagnetDesc}</p>
          {:else if selectedBase === 4}
            <p>{t.ch3.smolinNote}</p>
          {/if}
          <button type="button" class="btn btn-chip" onclick={() => activeRow && onInspect(activeRow)}>
            {es ? "Ver el cálculo en el capítulo 6" : "See this calculation in Chapter 6"} ↓
          </button>
        {/if}
      </details>
    {/if}
  </div>

  <ShorSettings {lang} arms={data.summary.shor_control_comparison.arms} />
  </div>
</section>

<style>
  .chapter-title { max-width:36ch; text-wrap:balance; }
  .line-key { display:flex; justify-content:center; padding-top:8px; gap:4px; }
  .line-key button { display:flex; gap:7px; align-items:center; font-size:.8rem; color:var(--muted); border:0; background:transparent; cursor:pointer; padding:8px; border-radius:6px; }
  .line-key button[aria-pressed=true] { background:var(--surface-tint); color:var(--ink); font-weight:700; }
  .line-key button:hover { text-decoration:underline; }
  .compare { border-block:1px solid var(--line); padding:20px 0; margin:22px 0; }
  .panel-sub { max-width:88ch; }
  .base-grid { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:10px; }
  .base-card { background:white; border:1px solid var(--line-strong); border-radius:9px; color:var(--ink); display:flex; align-items:center; flex-wrap:wrap; gap:4px 12px; padding:12px 14px; text-align:left; cursor:pointer; }
  .base-card:hover { border-color:var(--teal); }
  .base-card.active { background:var(--teal-soft); border-color:var(--teal); box-shadow:inset 0 0 0 1px var(--teal); }
  .base-card strong { display:flex; align-items:center; gap:8px; }
  .swatch { width:11px; height:11px; border-radius:50%; }
  .square, .diamond { border-radius:1px; }
  .diamond { transform:rotate(45deg); }
  .base-card small { width:100%; color:var(--muted); font-size:.81rem; }
  .sub-controls { display:flex; flex-wrap:wrap; gap:14px; justify-content:space-between; margin:16px 0 10px; }
  .ctrl-label { display:block; font-size:.78rem; font-weight:700; margin-bottom:6px; color:var(--muted); }
  .precision, .chart-guide { color:var(--muted); margin:0; font-size:.87rem; line-height:1.5; }
  .precision strong { display:inline-block; color:var(--ink); margin-right:8px; }
  .plot-grid { display:grid; grid-template-columns:minmax(0,1.8fr) minmax(255px,1fr); gap:18px; align-items:center; margin-top:12px; }
  .plot-grid > * { min-width:0; }
  .finding { display:grid; gap:8px; padding:18px; background:var(--teal-soft); border-left:4px solid var(--teal); border-radius:8px; }
  .finding.above { background:var(--review-soft); border-color:var(--review); }
  .finding.below { background:var(--capture-soft); border-color:var(--capture); }
  .finding strong { font:700 1.2rem/1.15 Georgia,serif; }
  .finding span, .finding small { font-size:.83rem; color:var(--muted); }
  .signal { font-size:2rem; line-height:1.1; font-weight:750; }
  .metric { display:flex; align-items:baseline; justify-content:space-between; gap:5px; font-size:.93rem; border-top:1px solid #0f172a24; padding-top:5px; }
  @media(max-width:800px) {
    .plot-grid { grid-template-columns:1fr; }
    .base-card { padding:9px 6px; flex-direction:column; align-items:flex-start; font-size:.9rem; }
    .base-card small { font-size:.73rem; }
    .base-grid { gap:6px; }
    .sub-controls .btn-row { gap:5px; }
    .sub-controls .btn { padding:6px 8px; font-size:.8rem; }
    .finding { padding:13px; }
  }
  .chart-hint {
    margin: 6px 0 0;
    font-size: 0.78rem;
    color: var(--muted);
    text-align: center;
  }
</style>
