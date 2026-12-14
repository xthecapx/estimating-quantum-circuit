<script lang="ts">
  import EChart from "../lib/charts/EChart.svelte";
  import { palette, type EChartsCoreOption, type EChartsType } from "../lib/charts/echarts";
  import { PUBLICATION } from "../lib/data/publication";
  import type { Lang, PaperData, ShorDetailRow } from "../lib/data/types";
  import { availableCountingWidths, findShorRow, shorSeriesByBase } from "../lib/domain/shor";
  import { dict } from "../lib/i18n";

  interface Props {
    data: PaperData;
    lang: Lang;
    onInspect: (row: ShorDetailRow) => void;
  }

  let { data, lang, onInspect }: Props = $props();
  const t = $derived(dict(lang));

  // Part A: Blindfold test controls
  let selectedBase = $state<2 | 4 | 7>(4);
  let selectedBackend = $state<"ibm_fez" | "ibm_kingston">("ibm_fez");
  let selectedM = $state(3);

  const validM = $derived(availableCountingWidths(data.shorDetail, selectedBackend, selectedBase));

  $effect(() => {
    if (validM.length && !validM.includes(selectedM)) {
      selectedM = validM.includes(3) ? 3 : validM[0];
    }
  });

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

  // Part B: Kingston protocol control switches (Fig. 3b)
  let twirlingOn = $state(true);
  let ddOn = $state(true);

  const activeArmKey = $derived<"twdd" | "tw" | "dd" | "none">(
    twirlingOn && ddOn ? "twdd" : twirlingOn ? "tw" : ddOn ? "dd" : "none",
  );
  const activeArm = $derived(data.summary.shor_control_comparison.arms[activeArmKey]);

  function bindControlChartClick(chart: EChartsType) {
    chart.on("click", (params: { dataIndex?: number }) => {
      const idx = params.dataIndex;
      if (idx === 0) {
        twirlingOn = true;
        ddOn = true;
      } else if (idx === 1) {
        twirlingOn = true;
        ddOn = false;
      } else if (idx === 2) {
        twirlingOn = false;
        ddOn = true;
      } else if (idx === 3) {
        twirlingOn = false;
        ddOn = false;
      }
    });
  }

  // Fig. 3a ECharts option
  const fig3aOption = $derived.by<EChartsCoreOption>(() => {
    const rows = pooled ? data.shorDetail : data.shorDetail.filter(r => r.backend === selectedBackend);
    const a4 = shorSeriesByBase(rows, 4);
    const a2 = shorSeriesByBase(rows, 2);
    const a7 = shorSeriesByBase(rows, 7);

    return {
      tooltip: { trigger: "axis", valueFormatter: (v: unknown) => `${v}%` },
      legend: { type:"scroll", bottom: 2, textStyle: { fontSize: 12 } },
      grid: { top: 26, left: 42, right: 16, bottom: 78 },
      xAxis: {
        type: "value",
        min: 2,
        max: 6,
        interval: 1,
        name: lang === "es" ? "Registro contador (M cúbits)" : "Counting register (M qubits)",
        nameLocation: "middle",
        nameGap: 25,
      },
      yAxis: {
        type: "value",
        min: -10,
        max: 50,
        name: lang === "es" ? "Señal normalizada (%)" : "Normalized signal (%)",
      },
      series: [
        {
          name: "a = 4",
          emphasis: { focus: "series" },
          symbolSize: selectedBase === 4 ? 11 : 6,
          itemStyle: { opacity: selectedBase === 4 ? 1 : 0.6, color: palette.green },
          type: "line",
          data: a4.map((p) => [p.m, p.meanPct]),
          lineStyle: { width: 2.8, color: palette.green },
          markLine: {
            silent: true,
            symbol: "none",
            lineStyle: { type: "dotted", color: "#555", width: 1.5 },
            data: [{ yAxis: 0 }, { xAxis: selectedM, label: { show: false } }],
            label: {
              position: "insideEndTop",
              distance: 4,
              color: "#445c56",
              fontSize: 11,
              formatter: lang === "es" ? "Azar uniforme (0%)" : "Random baseline (0%)",
            },
          },
        },
        {
          name: "a = 2",
          emphasis: { focus: "series" },
          symbolSize: selectedBase === 2 ? 11 : 6,
          itemStyle: { opacity: selectedBase === 2 ? 1 : 0.6, color: palette.blue },
          type: "line",
          data: a2.map((p) => [p.m, p.meanPct]),
          lineStyle: { width: 2.6, color: palette.blue },
        },
        {
          name: "a = 7",
          emphasis: { focus: "series" },
          symbolSize: selectedBase === 7 ? 11 : 6,
          itemStyle: { opacity: selectedBase === 7 ? 1 : 0.6, color: palette.vermilion },
          type: "line",
          data: a7.map((p) => [p.m, p.meanPct]),
          lineStyle: { width: 2.6, color: palette.vermilion },
        },
      ],
    };
  });

  // Fig. 3b ECharts option (Kingston control arms with exact min-max range + mean)
  const fig3bOption = $derived.by<EChartsCoreOption>(() => {
    const arms = data.summary.shor_control_comparison.arms;
    const keys: Array<"twdd" | "tw" | "dd" | "none"> = ["twdd", "tw", "dd", "none"];
    const labels =
      lang === "es"
        ? ["Twirl + DD\n(n=2)", "Solo Twirl\n(n=2)", "Solo DD\n(n=2)", "Ambos OFF\n(n=4)"]
        : ["Twirl + DD\n(n=2)", "Twirl only\n(n=2)", "DD only\n(n=2)", "Both OFF\n(n=4)"];
    const colors = [palette.vermilion, palette.amber, palette.green, palette.blue];

    return {
      tooltip: {
        trigger: "axis",
        formatter: (params: unknown) => {
          const arr = params as Array<{ dataIndex: number }>;
          const idx = arr[0]?.dataIndex ?? 0;
          const k = keys[idx];
          const arm = arms[k];
          return `<strong>${labels[idx].replace("\n", " ")}</strong><br/>Mean: ${(arm.mean_signal * 100).toFixed(1)}%<br/>Range: [${(arm.min_signal * 100).toFixed(1)}%, ${(arm.max_signal * 100).toFixed(1)}%]`;
        },
      },
      grid: { top: 28, left: 38, right: 8, bottom: 68 },
      xAxis: { type: "category", data: labels, axisLabel: {interval: 0, fontSize: 11, rotate: 24} },
      yAxis: {
        type: "value",
        min: -12,
        max: 90,
        name: lang === "es" ? "Señal normalizada (%)" : "Normalized signal (%)",
      },
      series: [
        {
          type: "bar",
          barMaxWidth: 44,
          data: keys.map((k, idx) => ({
            value: Number((arms[k].mean_signal * 100).toFixed(1)),
            itemStyle: {
              color: colors[idx],
              opacity: activeArmKey === k ? 1 : 0.42,
              borderColor: activeArmKey === k ? "#102a26" : "transparent",
              borderWidth: activeArmKey === k ? 2.5 : 0,
              borderRadius: [6, 6, 0, 0],
            },
          })),
          markLine: {
            silent: true,
            symbol: "none",
            lineStyle: { type: "dotted", color: "#555", width: 1.5 },
            label: { show: false },
            data: [{ yAxis: 0 }],
          },
        },
        {
          // Observed min-max whisker overlay per arm
          type: "custom",
          silent: true,
          z: 6,
          renderItem: (
            _params: unknown,
            api: { value: (i: number) => number; coord: (pt: number[]) => number[] },
          ) => {
            const idx = api.value(0);
            const lo = api.coord([idx, api.value(1)]);
            const hi = api.coord([idx, api.value(2)]);
            const cap = 9;
            return {
              type: "group",
              children: [
                {
                  type: "line",
                  shape: { x1: lo[0], y1: lo[1], x2: hi[0], y2: hi[1] },
                  style: { stroke: "#102a26", lineWidth: 2 },
                },
                {
                  type: "line",
                  shape: { x1: lo[0] - cap, y1: lo[1], x2: lo[0] + cap, y2: lo[1] },
                  style: { stroke: "#102a26", lineWidth: 2 },
                },
                {
                  type: "line",
                  shape: { x1: hi[0] - cap, y1: hi[1], x2: hi[0] + cap, y2: hi[1] },
                  style: { stroke: "#102a26", lineWidth: 2 },
                },
              ],
            };
          },
          data: keys.map((k, idx) => [
            idx,
            Number((arms[k].min_signal * 100).toFixed(1)),
            Number((arms[k].max_signal * 100).toFixed(1)),
          ]),
        },
      ],
    };
  });

  // Deterministic shot dot visualization (60 dots representing 1,024-shot hit rate visually)
  function dotArray(prob: number): boolean[] {
    const hits = Math.round(Math.max(0, Math.min(1, prob)) * 60);
    return Array.from({ length: 60 }, (_, i) => i < hits);
  }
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

  <!-- Part A: Blindfold Firing Range + Circuit Controls -->
  <div class="panel">
    <h3 class="panel-heading">{t.ch3.rangeTitle}</h3>
    <p class="panel-sub">{es
      ? "Cambia la base de 4 a 7. Observa cómo varían el número de compuertas y la probabilidad de acertar por azar."
      : "Switch from base 4 to base 7. Watch how the gate count and the chance of guessing correctly both change."}</p>

    <div class="shor-controls">
      <div>
        <span class="ctrl-label">{t.ch3.baseLabel}</span>
        <div class="base-grid">
          {#each t.ch3.baseOptions as opt}
            <button
              type="button"
              class="base-card"
              aria-pressed={selectedBase === opt.a}              class:active={selectedBase === opt.a}
              onclick={() => (selectedBase = opt.a as 2 | 4 | 7)}
            >
              <strong>{opt.title}</strong>
              <span>{opt.note}</span>
            </button>
          {/each}
        </div>
      </div>

      <div class="sub-controls">
        <div>
          <span class="ctrl-label">{t.ch3.registerLabel}</span>
          <div class="btn-row">
            {#each validM as m}
              <button
                type="button"
                class="btn btn-chip"
                aria-pressed={selectedM === m}                class:active={selectedM === m}
                onclick={() => (selectedM = m)}
              >
                M = {m} ({m + 4}q)
              </button>
            {/each}
          </div>
        </div>

        <div>
          <span class="ctrl-label">{t.ch3.backendLabel}</span>
          <div class="btn-row">
            <button
              type="button"
              class="btn btn-chip"
              aria-pressed={selectedBackend === "ibm_fez"}              class:active={selectedBackend === "ibm_fez"}
              onclick={() => (selectedBackend = "ibm_fez")}
            >
              IBM Fez
            </button>
            <button
              type="button"
              class="btn btn-chip"
              aria-pressed={selectedBackend === "ibm_kingston"}              class:active={selectedBackend === "ibm_kingston"}
              onclick={() => (selectedBackend = "ibm_kingston")}
            >
              IBM Kingston
            </button>
          </div>
        </div>
      </div>
    </div>

    {#if activeRow}
      <div class="finding" class:above class:below role="status">
        <strong>{conclusion}</strong>
        <span>{chip} · {(activeRow.rawSuccessMean * 100).toFixed(2)}% {es ? "medido frente a" : "measured vs."}
          {(activeRow.uniformBaseline * 100).toFixed(2)}% {es ? "por azar" : "by chance"} · {activeRow.jobs} {es ? "ejecuciones" : "jobs"}</span>
      </div>

      <!-- Visual Circuit Gate-Count Bar -->
      <div class="depth-strip">
        <span class="mono">
          <strong>{activeRow.configId}</strong> · {activeRow.totalQubits}q · {activeRow.twoQGates} {es ? "compuertas 2Q" : "two-qubit gates"} · {es ? "profundidad" : "depth"} {activeRow.depth}
        </span>
        <div class="depth-bar-track" aria-hidden="true">
          <div
            class="depth-bar-fill"
            style="width: {Math.min(100, Math.max(5, (activeRow.twoQGates / 1167) * 100))}%; background: {selectedBase === 4 ? palette.green : selectedBase === 2 ? palette.blue : palette.vermilion};"
          ></div>
        </div>
      </div>

      <!-- Side-by-side Blindfold vs Real QPU Shot Ranges -->
      <div class="grid-3 firing-grid">
        <div class="range-card">
          <span class="range-lbl">{t.ch3.blindfoldCard}</span>
          <div class="range-val mono">{(activeRow.uniformBaseline * 100).toFixed(2)}%</div>
          <div class="shot-grid" aria-hidden="true">
            {#each dotArray(activeRow.uniformBaseline) as hit}
              <span class="shot-dot" class:hit-gray={hit}></span>
            {/each}
          </div>
        </div>

        <div class="range-card">
          <span class="range-lbl">{t.ch3.hardwareCard}</span>
          <div class="range-val mono">{(activeRow.rawSuccessMean * 100).toFixed(2)}%</div>
          <div class="shot-grid" aria-hidden="true">
            {#each dotArray(activeRow.rawSuccessMean) as hit}
              <span class="shot-dot" class:hit-qpu={hit}></span>
            {/each}
          </div>
        </div>

        <div class="range-card highlight" class:positive={above} class:flat={below}>
          <span class="range-lbl">{t.ch3.signalCard}</span>
          <div class="range-val big mono">
            {activeRow.normSignalMean >= 0 ? "+" : ""}{(activeRow.normSignalMean * 100).toFixed(1)}%
          </div>
          {#if activeRow.normSignalCiLo !== null && activeRow.normSignalCiHi !== null}
            <div class="ci-line mono">
              {es ? "IC 95%" : "95% CI"} [{(activeRow.normSignalCiLo * 100).toFixed(1)}%, {(activeRow.normSignalCiHi * 100).toFixed(1)}%]
            </div>
          {/if}
          <p class="signal-help">{t.ch3.signalHelp}</p>
        </div>
      </div>

      <details class="lab-details">
        <summary>{es ? "Cómo interpretar la señal" : "How to read the signal"}</summary>
        <p>{es
          ? "Comparamos la tasa medida con el azar y con el 50% del circuito ideal. Si el intervalo de la señal incluye cero, estas pruebas no demuestran una ventaja."
          : "We compare measured success with guessing and the ideal circuit’s 50% success rate. If the signal interval includes zero, these runs leave the advantage uncertain."}</p>
        {#if activeRow.normSignalMean < 0}
          <p><strong>{t.ch3.t1MagnetTitle}</strong> {t.ch3.t1MagnetDesc}</p>
        {:else if selectedBase === 4}
          <p>{t.ch3.smolinNote}</p>
        {/if}
        <button type="button" class="btn btn-chip" onclick={() => activeRow && onInspect(activeRow)}>
          {es ? "Ver el cálculo en el capítulo 6" : "See this calculation in Chapter 6"} ↓
        </button>
      </details>
    {/if}

    <div style="margin-top: 18px;">
      <div class="btn-row">
        <button type="button" class="btn btn-chip" aria-pressed={!pooled} class:active={!pooled} onclick={() => pooled = false}>{chip}</button>
        <button type="button" class="btn btn-chip" aria-pressed={pooled} class:active={pooled} onclick={() => pooled = true}>
          {es ? "Media de los chips disponibles" : "Mean across available chips"}
        </button>
      </div>
      <EChart option={fig3aOption} class="chart-box-sm" label={(es ? "Señal normalizada · " : "Normalized signal · ") + (pooled ? "IBM" : chip)} />
    </div>
  </div>

  <!-- Part B: Kingston Protocol Control Switchboard (Fig. 3b) -->
  <div class="panel">
    <h3 class="panel-heading">{t.ch3.controlTitle}</h3>
    <p class="panel-sub">{t.ch3.controlLead}</p>

    <div class="control-deck">
      <div class="switches-col">
        <div class="switch-row">
          <span class="switch-name">{t.ch3.switchTwirling}</span>
          <button
            type="button"
            class="toggle-switch"
            class:on={twirlingOn}
            aria-label={t.ch3.switchTwirling} aria-pressed={twirlingOn}
            onclick={() => (twirlingOn = !twirlingOn)}
          >
            <span class="knob"></span>
            <span class="toggle-text mono">{twirlingOn ? t.ch3.on : t.ch3.off}</span>
          </button>
        </div>

        <div class="switch-row">
          <span class="switch-name">{t.ch3.switchDd}</span>
          <button
            type="button"
            class="toggle-switch"
            class:on={ddOn}
            aria-label={t.ch3.switchDd} aria-pressed={ddOn}
            onclick={() => (ddOn = !ddOn)}
          >
            <span class="knob"></span>
            <span class="toggle-text mono">{ddOn ? t.ch3.on : t.ch3.off}</span>
          </button>
        </div>

        <div class="readout-box" role="status">
          <span>{t.ch3.signalCard}</span>
          <div class="readout-val mono">
            {activeArm.mean_signal >= 0 ? "+" : ""}{(activeArm.mean_signal * 100).toFixed(1)}%
          </div>
          <div class="readout-meta mono">
            n = {activeArm.jobs} · {es ? "rango" : "range"} [{(activeArm.min_signal * 100).toFixed(1)}%, {(activeArm.max_signal * 100).toFixed(1)}%]
          </div>
        </div>

        <div class="lamp" class:lit={twirlingOn}>
          <span class="lamp-dot"></span>
          <span>{twirlingOn ? t.ch3.samplerLampOn : t.ch3.samplerLampOff}</span>
        </div>
      </div>

      <div>
        <EChart
          option={fig3bOption}
          class="chart-box-sm"
          label="IBM Kingston SHOR-N15-A2-M3 execution protocol control"
          onready={bindControlChartClick}
        />
        <p class="chart-hint">
          {lang === "es"
            ? "Tip: también puedes hacer clic en cualquier barra para conmutar los interruptores. Los bigotes muestran el rango mín–máx observado."
            : "Tip: click any bar to flip the matching switches. Vertical whiskers show the exact observed min–max job range."}
        </p>
      </div>
    </div>

    <div class="callout warn">{t.ch3.controlCaveat}</div>
  </div>
  </div>
</section>

<style>
  .finding { display:grid; gap:3px; padding:14px 16px; background:var(--teal-soft); border-left:4px solid var(--teal); border-radius:6px; margin-bottom:12px; }
  .finding.above { background:var(--review-soft); border-color:var(--review); }
  .finding.below { background:var(--capture-soft); border-color:var(--capture); }
  .finding strong { font:700 1.22rem Georgia,serif; }
  .finding span { font-size:.87rem; color:var(--muted); }
  .control-deck > * { min-width:0; }
  .shor-controls {
    display: flex;
    flex-direction: column;
    gap: 14px;
    margin-bottom: 16px;
  }

  .ctrl-label {
    display: block;
    font-size: 0.78rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--muted);
    margin-bottom: 6px;
  }

  .base-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 10px;
  }

  @media (max-width: 760px) {
    .base-grid {
      grid-template-columns: 1fr;
    }
  }

  .base-card {
    text-align: left;
    border: 1.5px solid var(--line-strong);
    background: var(--paper);
    border-radius: var(--radius-sm);
    padding: 11px 13px;
    cursor: pointer;
    display: flex;
    flex-direction: column;
    gap: 3px;
    color: var(--ink);
    transition: all 140ms ease;
  }

  .base-card span {
    font-size: 0.78rem;
    color: var(--muted);
  }

  .base-card.active {
    background: var(--ink);
    border-color: var(--ink);
    color: #fff;
  }

  .base-card.active span {
    color: #cfe0da;
  }

  .sub-controls {
    display: flex;
    justify-content: space-between;
    gap: 14px;
    flex-wrap: wrap;
  }

  .depth-strip {
    background: var(--surface-tint);
    border: 1px solid var(--line);
    border-radius: var(--radius-sm);
    padding: 10px 13px;
    margin-bottom: 14px;
    font-size: 0.82rem;
  }

  .depth-bar-track {
    height: 8px;
    background: #d7e1da;
    border-radius: 999px;
    overflow: hidden;
    margin-top: 7px;
  }

  .depth-bar-fill {
    height: 100%;
    border-radius: 999px;
    transition: width 320ms ease;
  }

  .firing-grid {
    margin-bottom: 12px;
  }

  .range-card {
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: var(--radius-sm);
    padding: 14px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .range-card.highlight.positive {
    background: #e9f6f2;
    border-color: var(--teal);
  }

  .range-card.highlight.flat {
    background: #fdf2ec;
    border-color: var(--capture);
  }

  .range-lbl {
    font-size: 0.8rem;
    font-weight: 700;
    color: var(--muted);
  }

  .range-val {
    font-size: 1.55rem;
    font-weight: 800;
    color: var(--ink-strong);
  }

  .range-val.big {
    font-size: 2.15rem;
    line-height: 1.05;
  }

  .ci-line {
    font-size: 0.8rem;
    color: var(--muted);
  }

  .signal-help {
    margin: 0;
    font-size: 0.78rem;
    color: var(--muted);
  }

  .shot-grid {
    display: grid;
    grid-template-columns: repeat(12, 1fr);
    gap: 4px;
  }

  .shot-dot {
    aspect-ratio: 1;
    border-radius: 3px;
    background: #dfe7e1;
  }

  .shot-dot.hit-gray {
    background: #6c807a;
  }

  .shot-dot.hit-qpu {
    background: var(--teal);
  }

  .control-deck {
    display: grid;
    grid-template-columns: minmax(0,1fr) minmax(0,1.25fr);
    gap: 20px;
    align-items: center;
  }

  @media (max-width: 820px) {
    .control-deck {
      grid-template-columns: 1fr;
    }
  }

  .switches-col {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .switch-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: var(--radius-sm);
    padding: 10px 14px;
  }

  .switch-name {
    font-weight: 700;
    font-size: 0.92rem;
  }

  .toggle-switch {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    border: 1.5px solid var(--line-strong);
    background: #e6ede8;
    border-radius: 999px;
    padding: 4px 10px 4px 5px;
    cursor: pointer;
    color: var(--ink);
    font-size: 0.78rem;
    font-weight: 700;
  }

  .toggle-switch.on {
    background: var(--teal);
    border-color: var(--teal);
    color: #fff;
  }

  .toggle-switch .knob {
    width: 18px;
    height: 18px;
    border-radius: 50%;
    background: #fff;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.25);
  }

  .readout-box {
    background: #0f172a;
    color: #f8fafc;
    border-radius: var(--radius-sm);
    padding: 14px 16px;
  }

  .readout-val {
    font-size: 2rem;
    font-weight: 800;
    color: #38bdf8;
    line-height: 1.1;
  }

  .readout-meta {
    font-size: 0.8rem;
    color: #cbd5e1;
    margin-top: 4px;
  }

  .lamp {
    display: flex;
    align-items: flex-start;
    gap: 9px;
    font-size: 0.82rem;
    padding: 10px 12px;
    border-radius: var(--radius-sm);
    background: var(--surface-tint);
    border: 1px solid var(--line);
    color: var(--muted);
  }

  .lamp.lit {
    background: var(--trust-soft);
    border-color: #ebd09d;
    color: #6f4503;
  }

  .lamp-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #98aea7;
    margin-top: 5px;
    flex: none;
  }

  .lamp.lit .lamp-dot {
    background: #e69f00;
    box-shadow: 0 0 8px rgba(230, 159, 0, 0.8);
  }

  .chart-hint {
    margin: 6px 0 0;
    font-size: 0.78rem;
    color: var(--muted);
    text-align: center;
  }
  @media(max-width:760px){
    .base-card { padding:8px 10px; gap:1px; font-size:.87rem; }
    .base-card span { font-size:.75rem; }
    .switch-row { gap:7px; padding:10px; }
    .toggle-switch { flex-shrink:0; }
    .firing-grid { grid-template-columns:repeat(2,minmax(0,1fr)); gap:8px; }
    .range-card { padding:9px; min-width:0; }
    .range-card.highlight { grid-column:1/-1; }
    .range-val { font-size:1.15rem; }
    .shot-grid { grid-template-columns:repeat(10,minmax(0,1fr)); gap:2px; }
  }
</style>
