<script lang="ts">
  import EChart from "../lib/charts/EChart.svelte";
  import { palette, type EChartsCoreOption } from "../lib/charts/echarts";
  import { PUBLICATION } from "../lib/data/publication";
  import type { Lang, PaperData } from "../lib/data/types";
  import {
    ALGORITHM_LABELS,
    BACKEND_LABELS,
    cohortIntervalPct,
    cohortMetricPct,
    type MetricMode,
  } from "../lib/domain/benchmarks";
  import { dict, pick } from "../lib/i18n";

  interface Props {
    data: PaperData;
    lang: Lang;
  }

  let { data, lang }: Props = $props();
  const t = $derived(dict(lang));

  // Interactive 1: Wide vs Deep Race
  let racePick = $state<"ghz" | "bv" | "grover" | null>(null);
  let raceRevealed = $state(false);

  const raceLanes = [
    {
      id: "ghz" as const,
      qubits: 20,
      gates: 19,
      depth: 64,
      successPct: 81.8,
      gateDots: 6,
      color: palette.green,
      label: { en: "GHZ state (ibm_fez)", es: "Estado GHZ (ibm_fez)" },
    },
    {
      id: "bv" as const,
      qubits: 15,
      gates: 32,
      depth: 89,
      successPct: 76.4,
      gateDots: 10,
      color: palette.blue,
      label: { en: "Bernstein–Vazirani (ibm_fez)", es: "Bernstein–Vazirani (ibm_fez)" },
    },
    {
      id: "grover" as const,
      qubits: 5,
      gates: 517,
      depth: 1442,
      successPct: 9.6,
      gateDots: 42,
      color: palette.vermilion,
      label: { en: "5-qubit Grover (ibm_fez)", es: "Grover 5 cúbits (ibm_fez)" },
    },
  ];

  // Interactive 2: 100-dot Guessing Floor visualizer (3-qubit Phase Estimation: raw 96.0%, p_U 75%, adj 83.9%)
  let peelChance = $state(false);
  const floorDots = Array.from({ length: 100 }, (_, i) => {
    if (i < 75) return "chance";
    if (i < 96) return "gain";
    return "miss";
  });

  // Interactive 3: ECharts Explorer
  let activeTab = $state<"stack" | "providers" | "cohorts">("stack");
  let metricMode = $state<MetricMode>("raw");
  let showBands = $state(true);
  let providerFilter = $state<"all" | "ibm" | "rigetti" | "ionq">("all");

  const filteredCohorts = $derived(
    data.cohorts.filter((c) => providerFilter === "all" || c.provider === providerFilter),
  );

  // Fig. 2a Option: Order-finding stack on IBM Heron r2
  const stackOption = $derived.by<EChartsCoreOption>(() => {
    const pe = data.ibmOrderFindingCurves.phaseEstimation.map((p) => [
      p.qubits,
      Number(((metricMode === "raw" ? p.rawMean : p.chanceCorrMean) * 100).toFixed(1)),
    ]);
    const qft = data.ibmOrderFindingCurves.qftSr.map((p) => {
      const pU = 1 / Math.pow(2, p.qubits);
      const val = metricMode === "raw" ? p.mean : (p.mean - pU) / (1 - pU);
      return [p.qubits, Number((val * 100).toFixed(1))];
    });
    const shorA4 = data.ibmOrderFindingCurves.shorA4.map((p) => [
      p.qubits,
      Number((p.rawMean * 100).toFixed(1)),
    ]);
    const shorGen = data.ibmOrderFindingCurves.shorOrder4.map((p) => [
      p.qubits,
      Number((p.rawMean * 100).toFixed(1)),
    ]);

    return {
      tooltip: {
        trigger: "axis",
        valueFormatter: (v: unknown) => `${v}%`,
      },
      legend: { bottom: 2, textStyle: { fontSize: 12 } },
      grid: { top: 28, left: 56, right: 24, bottom: 82 },
      xAxis: {
        type: "value",
        min: 2,
        max: 11,
        interval: 1,
        name: lang === "es" ? "Ancho del circuito (cúbits)" : "Circuit width (qubits)",
        nameLocation: "middle",
        nameGap: 25,
      },
      yAxis: {
        type: "value",
        min: 0,
        max: 100,
        name:
          metricMode === "raw"
            ? lang === "es"
              ? "Éxito (%)"
              : "Success (%)"
            : lang === "es"
              ? "Éxito corregido (%)"
              : "Chance-corrected (%)",
      },
      series: [
        {
          name: lang === "es" ? "Estimación de fase" : "Phase estimation",
          type: "line",
          data: pe,
          symbolSize: 7,
          lineStyle: { width: 2.6, color: palette.blue },
          itemStyle: { color: palette.blue },
        },
        {
          name: "QFT (SR)",
          type: "line",
          data: qft,
          symbolSize: 7,
          lineStyle: { width: 2.6, color: palette.green },
          itemStyle: { color: palette.green },
        },
        {
          name: "Shor N=15 (a = 4)",
          type: "line",
          data: shorA4,
          symbolSize: 7,
          lineStyle: { width: 2.3, type: "dashed", color: palette.amber },
          itemStyle: { color: palette.amber },
        },
        {
          name: "Shor N=15 (a = 2, 7)",
          type: "line",
          data: shorGen,
          symbolSize: 7,
          lineStyle: { width: 2.6, color: palette.vermilion },
          itemStyle: { color: palette.vermilion },
        },
      ],
    };
  });

  // Fig. 2b Option: Cross-provider QFT SR with optional observed min-max envelopes
  const providersOption = $derived.by<EChartsCoreOption>(() => {
    const byProv = (prov: "ibm" | "rigetti" | "ionq") =>
      data.qftSrProviders.filter((r) => r.provider === prov).sort((a, b) => a.qubits - b.qubits);

    const ibm = byProv("ibm");
    const rig = byProv("rigetti");
    const ionq = byProv("ionq");

    const series: unknown[] = [];

    if (showBands) {
      const bandSeries = (
        rows: typeof ibm,
        name: string,
        color: string,
      ) => ({
        name,
        type: "custom",
        silent: true,
        z: 1,
        renderItem: (_params: unknown, api: { coord: (pt: number[]) => number[] }) => {
          const upper = rows.map((r) => api.coord([r.qubits, r.max * 100]));
          const lower = [...rows].reverse().map((r) => api.coord([r.qubits, r.min * 100]));
          return {
            type: "polygon",
            shape: { points: [...upper, ...lower] },
            style: { fill: color, opacity: 0.16, stroke: color, strokeOpacity: 0.35, lineWidth: 1 },
          };
        },
        data: [0],
      });
      series.push(bandSeries(ibm, "IBM min–max", palette.green));
      series.push(bandSeries(rig, "Rigetti min–max", palette.vermilion));
    }

    series.push(
      {
        name: "IonQ Forte-1 (n=1, 100 shots)",
        type: "line",
        z: 5,
        data: ionq.map((r) => [r.qubits, Number((r.mean * 100).toFixed(2))]),
        symbolSize: 9,
        lineStyle: { width: 2.6, color: palette.purple },
        itemStyle: { color: palette.purple },
      },
      {
        name: "IBM Heron r2",
        type: "line",
        z: 4,
        data: ibm.map((r) => [r.qubits, Number((r.mean * 100).toFixed(2))]),
        symbolSize: 7,
        lineStyle: { width: 2.8, color: palette.green },
        itemStyle: { color: palette.green },
      },
      {
        name: "Rigetti Cepheus-1-108Q",
        type: "line",
        z: 4,
        data: rig.map((r) => [r.qubits, Number((r.mean * 100).toFixed(2))]),
        symbolSize: 7,
        lineStyle: { width: 2.6, color: palette.vermilion },
        itemStyle: { color: palette.vermilion },
      },
    );

    return {
      tooltip: {
        trigger: "axis",
        valueFormatter: (v: unknown) => (typeof v === "number" ? `${v}%` : String(v)),
      },
      legend: {
        bottom: 2,
        data: ["IonQ Forte-1 (n=1, 100 shots)", "IBM Heron r2", "Rigetti Cepheus-1-108Q"],
        textStyle: { fontSize: 12 },
      },
      grid: { top: 28, left: 56, right: 24, bottom: 82 },
      xAxis: {
        type: "value",
        min: 2,
        max: 10,
        interval: 1,
        name: lang === "es" ? "Ancho del circuito QFT SR (cúbits)" : "Round-trip QFT (SR) width (qubits)",
        nameLocation: "middle",
        nameGap: 25,
      },
      yAxis: {
        type: "value",
        min: 0,
        max: 102,
        name: lang === "es" ? "Éxito (%)" : "Success (%)",
      },
      series: series as EChartsCoreOption["series"],
    };
  });
</script>

<section id="ch2" class="chapter">
  <div class="chapter-sticky-bar">
    <div class="sticky-inner">
      <div class="sticky-left">
        <span class="sticky-num mono">{t.nav.chapters[2].num}</span>
        <span class="sticky-title">{t.nav.chapters[2].title}</span>
      </div>
      <a class="paper-ref-pill mono" href={PUBLICATION.pdfPath} target="_blank" rel="noreferrer">
        📄 {t.nav.paperBadgePrefix} {t.nav.chapters[2].paperRef} ↗
      </a>
    </div>
  </div>
  <div class="chapter-body">
  <span class="eyebrow">{t.ch2.eyebrow}</span>
  <h2 class="chapter-title">{t.ch2.title}</h2>
  <p class="chapter-lead">{t.ch2.lead}</p>

  <!-- Visual 1: Wide & Shallow vs Narrow & Deep Race -->
  <div class="panel">
    <h3 class="panel-heading">{t.ch2.raceTitle}</h3>
    <p class="panel-sub">{t.ch2.racePrompt}</p>

    <div class="btn-row" style="margin-bottom: 14px;">
      {#each t.ch2.raceChoices as choice}
        <button
          type="button"
          class="btn btn-chip"
          class:active={racePick === choice.id}
          onclick={() => (racePick = choice.id as "ghz" | "bv" | "grover")}
        >
          {choice.label}
        </button>
      {/each}
      <button
        type="button"
        class="btn btn-primary"
        onclick={() => {
          if (!racePick) racePick = "grover";
          raceRevealed = true;
        }}
      >
        ▶ {t.ch2.raceReveal}
      </button>
      {#if raceRevealed}
        <button
          type="button"
          class="btn btn-chip"
          onclick={() => {
            raceRevealed = false;
            racePick = null;
          }}
        >
          ↺ {lang === "es" ? "Reiniciar" : "Reset"}
        </button>
      {/if}
    </div>

    <div class="race-lanes">
      {#each raceLanes as lane}
        <div class="lane-card" class:winner={raceRevealed && lane.id === "ghz"} class:shredded={raceRevealed && lane.id === "grover"}>
          <div class="lane-head">
            <strong>{pick(lane.label, lang)}</strong>
            <span class="mono lane-specs">
              {lane.qubits} {t.ch2.raceLaneMeta.qubits} · {lane.gates} {t.ch2.raceLaneMeta.gates} · {t.ch2.raceLaneMeta.depth} {lane.depth}
            </span>
          </div>

          <!-- Visual gate-forest density strip -->
          <div class="gate-forest" aria-hidden="true">
            {#each Array.from({ length: lane.gateDots }) as _, idx}
              <span
                class="gate-pillar"
                style="background: {lane.color}; opacity: {raceRevealed ? Math.max(0.22, 1 - idx / (lane.gateDots * 1.15)) : 0.45};"
              ></span>
            {/each}
          </div>

          <!-- Surviving signal bar -->
          <div class="signal-track">
            <div
              class="signal-fill"
              style="width: {raceRevealed ? lane.successPct : 0}%; background: {lane.color};"
            ></div>
          </div>
          <div class="signal-caption mono">
            {raceRevealed ? `${lane.successPct}% ${t.ch2.raceLaneMeta.success}` : "— ? %"}
          </div>
        </div>
      {/each}
    </div>

    {#if raceRevealed}
      <div class="callout" class:capture={racePick === "grover"}>
        {racePick === "ghz" ? `✓ ${t.ch2.raceCorrect}` : t.ch2.raceSurprise}
      </div>
    {/if}
  </div>

  <!-- Visual 2: 100-Dot Guessing Floor Peeler -->
  <div class="panel">
    <div class="floor-grid-layout">
      <div>
        <h3 class="panel-heading">{t.ch2.floorTitle}</h3>
        <p class="panel-sub">{t.ch2.floorLead}</p>

        <div class="btn-row" style="margin-bottom: 12px;">
          <button type="button" class="btn btn-primary" onclick={() => (peelChance = !peelChance)}>
            {peelChance ? t.ch2.floorBtnRestore : t.ch2.floorBtnPeel}
          </button>
          <span class="badge review mono">
            {peelChance ? t.ch2.floorToggleAdj : t.ch2.floorToggleRaw}
          </span>
        </div>

        <ul class="floor-legend">
          <li><span class="dot-swatch chance"></span> {t.ch2.floorLegendChance}</li>
          <li><span class="dot-swatch gain"></span> {t.ch2.floorLegendGain}</li>
          <li><span class="dot-swatch miss"></span> {t.ch2.floorLegendMiss}</li>
        </ul>
      </div>

      <div class="dot-matrix-card">
        <div class="dot-matrix" role="img" aria-label={peelChance ? t.ch2.floorToggleAdj : t.ch2.floorToggleRaw}>
          {#each floorDots as kind}
            <span class="dot {kind}" class:peeled={peelChance && kind === "chance"}></span>
          {/each}
        </div>
        <div class="dot-formula mono">
          {#if !peelChance}
            p̂ = 96 / 100 = <strong>96.0%</strong>
          {:else}
            p̂_adj = (96 − 75) / (100 − 75) = 21 / 25 = <strong>83.9%</strong>
          {/if}
        </div>
      </div>
    </div>
  </div>

  <!-- Visual 3: Real 2,919-Job ECharts Decay Explorer -->
  <div class="panel">
    <h3 class="panel-heading">{t.ch2.explorerTitle}</h3>

    <div class="btn-row" style="margin-bottom: 14px;">
      <button type="button" class="btn btn-chip" class:active={activeTab === "stack"} onclick={() => (activeTab = "stack")}>
        {t.ch2.tabs.stack}
      </button>
      <button type="button" class="btn btn-chip" class:active={activeTab === "providers"} onclick={() => (activeTab = "providers")}>
        {t.ch2.tabs.providers}
      </button>
      <button type="button" class="btn btn-chip" class:active={activeTab === "cohorts"} onclick={() => (activeTab = "cohorts")}>
        {t.ch2.tabs.cohorts}
      </button>
    </div>

    {#if activeTab === "stack"}
      <div class="btn-row" style="margin-bottom: 10px;">
        <button type="button" class="btn btn-chip" class:active={metricMode === "raw"} onclick={() => (metricMode = "raw")}>
          {t.ch2.metricRaw}
        </button>
        <button
          type="button"
          class="btn btn-chip"
          class:active={metricMode === "chanceCorrected"}
          onclick={() => (metricMode = "chanceCorrected")}
        >
          {t.ch2.metricAdj}
        </button>
      </div>
      {#if metricMode === "chanceCorrected"}
        <p class="panel-sub" style="margin-bottom: 8px; font-size: 0.84rem;">
          {lang === "es"
            ? "Estimación de fase y QFT (SR) restan su piso de azar (p_U). Para Shor N=15 normalizado contra su techo ideal p_I = 0.5, explora el Capítulo 3."
            : "Phase estimation and QFT (SR) subtract their random guessing floor (p_U). For Shor N=15 normalized against its p_I = 0.5 ceiling, see Chapter 3."}
        </p>
      {/if}
      <EChart option={stackOption} class="chart-box" label={t.ch2.tabs.stack} />
    {:else if activeTab === "providers"}
      <label class="inline-check">
        <input type="checkbox" bind:checked={showBands} />
        <span>{t.ch2.showBands}</span>
      </label>
      <EChart option={providersOption} class="chart-box" label={t.ch2.tabs.providers} />
      <div class="callout warn">{t.ch2.ionqCaveat}</div>
    {:else}
      <div class="btn-row" style="margin-bottom: 12px;">
        <button type="button" class="btn btn-chip" class:active={providerFilter === "all"} onclick={() => (providerFilter = "all")}>
          {t.ch2.cohortFilterAll} (34)
        </button>
        <button type="button" class="btn btn-chip" class:active={providerFilter === "ibm"} onclick={() => (providerFilter = "ibm")}>
          IBM (24)
        </button>
        <button type="button" class="btn btn-chip" class:active={providerFilter === "rigetti"} onclick={() => (providerFilter = "rigetti")}>
          Rigetti (6)
        </button>
        <button type="button" class="btn btn-chip" class:active={providerFilter === "ionq"} onclick={() => (providerFilter = "ionq")}>
          IonQ (4)
        </button>
        <span style="margin-left: auto;" class="btn-row">
          <button type="button" class="btn btn-chip" class:active={metricMode === "raw"} onclick={() => (metricMode = "raw")}>
            {t.ch2.metricRaw}
          </button>
          <button
            type="button"
            class="btn btn-chip"
            class:active={metricMode === "chanceCorrected"}
            onclick={() => (metricMode = "chanceCorrected")}
          >
            {t.ch2.metricAdj}
          </button>
        </span>
      </div>

      <div class="table-scroll">
        <table class="data-table">
          <thead>
            <tr>
              <th>{t.ch2.cohortTableCols.backend}</th>
              <th>{t.ch2.cohortTableCols.workload}</th>
              <th>{t.ch2.cohortTableCols.width}</th>
              <th>{t.ch2.cohortTableCols.twoQ}</th>
              <th>{t.ch2.cohortTableCols.jobs}</th>
              <th>{t.ch2.cohortTableCols.score}</th>
            </tr>
          </thead>
          <tbody>
            {#each filteredCohorts as row}
              {@const ci = cohortIntervalPct(row, metricMode)}
              <tr>
                <td>{BACKEND_LABELS[row.backend] ?? row.backend}</td>
                <td>{pick(ALGORITHM_LABELS[row.algorithm] ?? { en: row.algorithm, es: row.algorithm }, lang)}</td>
                <td class="mono">{row.qubitsMin}–{row.qubitsMax}</td>
                <td class="mono">{row.twoQMin}–{row.twoQMax}</td>
                <td class="mono">{row.jobs} ({row.configs})</td>
                <td class="mono">
                  <strong>{cohortMetricPct(row, metricMode)}%</strong>
                  {#if row.provider === "ionq"}
                    <span class="muted-ci">({lang === "es" ? "descriptivo" : "descriptive"})</span>
                  {:else if ci}
                    <span class="muted-ci">[{ci[0]}, {ci[1]}]</span>
                  {/if}
                </td>
              </tr>
            {/each}
          </tbody>
        </table>
      </div>
    {/if}
  </div>
  </div>
</section>

<style>
  .race-lanes {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .lane-card {
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: var(--radius-sm);
    padding: 13px 15px;
    transition: border-color 200ms ease;
  }

  .lane-card.winner {
    border-color: var(--teal);
    background: #f1faf7;
  }

  .lane-card.shredded {
    border-color: var(--capture);
    background: #fff7f4;
  }

  .lane-head {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 10px;
    flex-wrap: wrap;
    margin-bottom: 8px;
  }

  .lane-specs {
    font-size: 0.8rem;
    color: var(--muted);
  }

  .gate-forest {
    display: flex;
    align-items: center;
    gap: 3px;
    height: 16px;
    margin-bottom: 8px;
    overflow: hidden;
  }

  .gate-pillar {
    width: 6px;
    height: 14px;
    border-radius: 2px;
    transition: opacity 400ms ease;
  }

  .signal-track {
    height: 12px;
    background: #dde6df;
    border-radius: 999px;
    overflow: hidden;
  }

  .signal-fill {
    height: 100%;
    border-radius: 999px;
    transition: width 700ms cubic-bezier(0.22, 1, 0.36, 1);
  }

  .signal-caption {
    margin-top: 5px;
    font-size: 0.83rem;
    font-weight: 700;
    color: var(--ink-strong);
  }

  .floor-grid-layout {
    display: grid;
    grid-template-columns: 1.25fr 1fr;
    gap: 20px;
    align-items: center;
  }

  @media (max-width: 820px) {
    .floor-grid-layout {
      grid-template-columns: 1fr;
    }
  }

  .floor-legend {
    list-style: none;
    padding: 0;
    margin: 0;
    display: flex;
    flex-direction: column;
    gap: 6px;
    font-size: 0.86rem;
    color: var(--muted);
  }

  .floor-legend li {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .dot-swatch {
    width: 12px;
    height: 12px;
    border-radius: 3px;
    flex: none;
  }

  .dot-swatch.chance {
    background: #b7c8be;
  }

  .dot-swatch.gain {
    background: var(--teal);
  }

  .dot-swatch.miss {
    background: var(--capture);
  }

  .dot-matrix-card {
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: var(--radius-sm);
    padding: 16px;
    text-align: center;
  }

  .dot-matrix {
    display: grid;
    grid-template-columns: repeat(10, 1fr);
    gap: 5px;
    max-width: 240px;
    margin: 0 auto 12px;
  }

  .dot {
    aspect-ratio: 1;
    border-radius: 4px;
    transition: opacity 320ms ease, transform 320ms ease;
  }

  .dot.chance {
    background: #9fb7ab;
  }

  .dot.chance.peeled {
    opacity: 0.14;
    transform: scale(0.65);
  }

  .dot.gain {
    background: var(--teal);
  }

  .dot.miss {
    background: var(--capture);
  }

  .dot-formula {
    font-size: 0.84rem;
    color: var(--ink);
  }

  .inline-check {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-size: 0.86rem;
    font-weight: 600;
    margin-bottom: 10px;
    cursor: pointer;
  }

  .inline-check input {
    accent-color: var(--teal);
  }

  .muted-ci {
    color: var(--muted);
    font-size: 0.78rem;
    margin-left: 4px;
  }
</style>
