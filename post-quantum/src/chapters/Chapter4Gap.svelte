<script lang="ts">
  import EChart from "../lib/charts/EChart.svelte";
  import { palette, type EChartsCoreOption } from "../lib/charts/echarts";
  import { FTQC_ESTIMATES, FTQC_MILESTONES, PUBLISHED_STUDIES } from "../lib/data/curated";
  import { PUBLICATION } from "../lib/data/publication";
  import type { Lang, PaperData, PublishedStudy } from "../lib/data/types";
  import { dict, pick } from "../lib/i18n";

  interface Props {
    data: PaperData;
    lang: Lang;
  }

  let { data, lang }: Props = $props();
  const t = $derived(dict(lang));

  // Part A: Zoomable cloud turnaround bar
  let zoomedIn = $state(false);
  const ibmRu = $derived(data.summary.ibm_qpu_usage_seconds);
  const braket = $derived(data.summary.braket_telemetry);

  // Part B: Table 5 Headline X-Ray
  let studyFilter = $state<"ALL" | PublishedStudy["algorithm"]>("ALL");
  let xrayOpen = $state<Record<string, boolean>>({ [PUBLISHED_STUDIES[0].id]: true });

  const visibleStudies = $derived(
    PUBLISHED_STUDIES.filter((s) => studyFilter === "ALL" || s.algorithm === studyFilter),
  );

  function toggleXray(id: string) {
    xrayOpen = { ...xrayOpen, [id]: !xrayOpen[id] };
  }

  const allXrayOpen = $derived(
    visibleStudies.length > 0 && visibleStudies.every((s) => Boolean(xrayOpen[s.id])),
  );

  function toggleAllXray() {
    const next = { ...xrayOpen };
    const target = !allXrayOpen;
    for (const s of visibleStudies) {
      next[s.id] = target;
    }
    xrayOpen = next;
  }

  // Part C: Table 6 Multi-Zoom Scale Bridge
  let zoomIdx = $state(2); // 0 = empirical, 1 = ECC-256, 2 = RSA-2048

  const visible = $derived(
      zoomIdx === 0
        ? FTQC_ESTIMATES.filter((e) => e.kind === "empirical")
        : zoomIdx === 1
          ? FTQC_ESTIMATES.filter((e) => e.qubitsNumeric <= 25000)
          : FTQC_ESTIMATES,
  );
  let scaleWidth = $state(0);
  const scaleOption = $derived.by<EChartsCoreOption>(() => {


    return {
      tooltip: {
        trigger: "axis",
        axisPointer: { type: "shadow" },
        formatter: (params: unknown) => {
          const arr = params as Array<{ dataIndex: number }>;
          const row = visible[arr[0]?.dataIndex ?? 0];
          if (!row) return "";
          return `<strong>${pick(row.label, lang)}</strong><br/>${row.qubitsDisplay}<br/><em>${row.source}</em>`;
        },
      },
      grid: { top: 10, left: 210, right: 200, bottom: 45 },
      xAxis: {
        type: zoomIdx === 0 ? "value" : "log",
        min: zoomIdx === 0 ? 0 : 1,
        max: zoomIdx === 0 ? 15 : zoomIdx === 1 ? 40000 : 1500000,
        name:
          zoomIdx === 0
            ? lang === "es"
              ? "Cúbits físicos (lineal)"
              : "Physical qubits (linear)"
            : lang === "es"
              ? "Cúbits físicos (escala log)"
              : "Physical qubits (log scale)",
        axisLabel: { hideOverlap:true, fontSize:11 },
        nameLocation: "middle",
        nameGap: 26,
      },
      yAxis: {
        type: "category",
        inverse: true,
        data: visible.map((e) => pick(e.label, lang)),
        axisLabel: { width: 195, overflow: "truncate", fontSize: 11.5 },
      },
      series: [
        {
          type: "bar",
          barWidth: 22,
          data: visible.map((e) => ({
            value: e.qubitsNumeric,
            itemStyle: {
              color: e.kind === "empirical" ? palette.teal : palette.vermilion,
              borderRadius: [0, 6, 6, 0],
            },
          })),
          label: {
            show: true,
            position: "right",
            align: "left",
            fontSize: 11,
            formatter: (p: { dataIndex: number }) => {
              const row = visible[p.dataIndex];
              return row.qubitsDisplay;
            },
          },
        },
      ],
    };
  });
</script>

<section id="ch4" class="chapter">
  <div class="chapter-sticky-bar">
    <div class="sticky-inner">
      <div class="sticky-left">
        <span class="sticky-num mono">{t.nav.chapters[4].num}</span>
        <span class="sticky-title">{t.nav.chapters[4].title}</span>
      </div>
      <a class="paper-ref-pill mono" href={PUBLICATION.pdfPath} target="_blank" rel="noreferrer">
        📄 {t.nav.paperBadgePrefix} {t.nav.chapters[4].paperRef} ↗
      </a>
    </div>
  </div>
  <div class="chapter-body">
  <span class="eyebrow">{t.ch4.eyebrow}</span>
  <h2 class="chapter-title">{t.ch4.title}</h2>
  <p class="chapter-lead">{t.ch4.lead}</p>

  <!-- PART A: Zoomable 9-Minute Cloud Turnaround -->
  <div class="panel">
    <h3 class="panel-heading">{t.ch4.partATitle}</h3>
    <p class="panel-sub">{t.ch4.partALead}</p>

    <div class="btn-row" style="margin-bottom: 14px;">
      <button type="button" class="btn btn-chip" aria-pressed={!zoomedIn} class:active={!zoomedIn} onclick={() => (zoomedIn = false)}>
        {t.ch4.zoomOutBtn}
      </button>
      <button type="button" class="btn btn-chip" aria-pressed={zoomedIn} class:active={zoomedIn} onclick={() => (zoomedIn = true)}>
        🔍 {t.ch4.zoomInBtn}
      </button>
    </div>

    {#if !zoomedIn}
      <div class="time-visual">
        <div class="time-bar-label mono">
          <span>{lang === "es" ? "Mediana de cola en IBM" : "IBM median queue wait"}: <strong>{ibmRu.all_ibm_median_queue_s} s</strong> (~8.8 min)</span>
          <span>{lang === "es" ? "Ejecución del circuito" : "Circuit exec"}: <strong>{ibmRu.median_circuit_execution_s} s</strong> (0.05%)</span>
        </div>
        <div class="time-bar-outer" role="img" aria-label="Proportional IBM cloud queue wait vs active run">
          <div class="seg-queue" style="width: 99.07%">
            <span>{lang === "es" ? "Esperando en cola (526.4 s)" : "Waiting in provider queue (526.4 s)"}</span>
          </div>
          <div class="seg-active" style="width: 0.93%" title="Active run 4.92 s"></div>
        </div>
      </div>
    {:else}
      <div class="time-visual zoomed">
        <div class="time-bar-label mono">
          <span>{lang === "es" ? "Zoom en ventana activa de 4.92 s" : "Zoomed into the 4.92 s active job window"}</span>
          <span><strong>{ibmRu.median_circuit_execution_s} s</strong> {lang === "es" ? "circuito" : "circuit"} · <strong>{ibmRu.median_s} s</strong> {lang === "es" ? "uso QPU (RU)" : "QPU usage (RU)"}</span>
        </div>
        <div class="time-bar-outer" role="img" aria-label="Zoomed IBM active job breakdown">
          <div class="seg-circuit" style="width: 5.5%"></div>
          <div class="seg-overhead" style="width: 34.6%">
            <span>~1.70 s {lang === "es" ? "sobrecarga QPU" : "QPU overhead"}</span>
          </div>
          <div class="seg-active-rest" style="width: 59.9%">
            <span>{lang === "es" ? "Resto tiempo activo (hasta 4.92 s)" : "Remaining active job window (to 4.92 s)"}</span>
          </div>
        </div>
        <div class="zoom-legend mono">
          <span><i class="sw sw-c"></i> {ibmRu.median_circuit_execution_s} s {lang === "es" ? "ejecución cuántica" : "circuit execution"}</span>
          <span><i class="sw sw-o"></i> {ibmRu.median_s} s {lang === "es" ? "uso QPU reportado" : "reported QPU usage"}</span>
          <span><i class="sw sw-a"></i> {ibmRu.median_active_run_s} s {lang === "es" ? "tiempo activo" : "active runtime"}</span>
        </div>
      </div>
    {/if}

    <p class="small-summary">{t.ch4.ibmTotalSummary}</p>

    <div class="braket-row">
      <div class="braket-card">
        <span class="badge capture">Amazon Braket · Rigetti Cepheus-1-108Q</span>
        <div class="braket-val mono">{braket.rigetti_median_elapsed_s} s</div>
        <span class="braket-meta mono">{braket.rigetti_jobs} jobs · {braket.rigetti_total_shots.toLocaleString()} shots</span>
      </div>
      <div class="braket-card">
        <span class="badge">Amazon Braket · IonQ Forte-1 (exploratory)</span>
        <div class="braket-val mono">{braket.ionq_median_elapsed_s} s</div>
        <span class="braket-meta mono">{braket.ionq_jobs} jobs · {braket.ionq_total_shots.toLocaleString()} shots (100/job)</span>
      </div>
    </div>
    <p class="small-note">{t.ch4.braketSeparateNote}</p>
  </div>

  <!-- PART B: Table 5 Headline X-Ray Cards -->
  <div class="panel">
    <h3 class="panel-heading">{t.ch4.partBTitle}</h3>
    <p class="panel-sub">{t.ch4.partBLead}</p>

    <div class="btn-row" style="margin-bottom: 14px;">
      {#each ["ALL", "QFT", "Phase Estimation", "Shor", "Grover"] as alg}
        <button
          type="button"
          class="btn btn-chip"
          aria-pressed={studyFilter === alg}          class:active={studyFilter === alg}
          onclick={() => (studyFilter = alg as "ALL" | PublishedStudy["algorithm"])}
        >
          {alg === "ALL" ? t.ch4.filterAll : alg}
        </button>
      {/each}
      <button type="button" class="btn btn-chip" style="margin-left: auto;" onclick={toggleAllXray}>
        {allXrayOpen
          ? lang === "es"
            ? "Ocultar todos"
            : "Collapse all"
          : lang === "es"
            ? "Ver todos los detalles"
            : "Expand all"}
      </button>
    </div>

    <div class="study-list">
      {#each visibleStudies as study}
        {@const open = Boolean(xrayOpen[study.id])}
        <article class="study-card" class:xray-active={open}>
          <div class="study-summary">
          <div class="study-top">
            <span class="badge review">{study.algorithm}</span>
            {#if study.preprint}
              <span class="badge trust">{t.ch4.preprintBadge}</span>
            {/if}
          </div>
          <h4 class="study-headline">{pick(study.headline, lang)}</h4>
          <p class="study-meta">{study.authors} ({study.year}) · {study.processor}</p>
          </div>

          <button type="button" class="btn btn-chip" aria-expanded={open} onclick={() => toggleXray(study.id)}>
            {open ? t.ch4.xrayClose : t.ch4.xrayOpen}
          </button>

          {#if open}
            <p class="study-result">{pick(study.result, lang)}</p>
            <div class="xray-box">
              <p><strong>{t.ch4.xrayHiddenLabel}</strong> · {pick(study.xrayCondition, lang)}</p>
              <p><strong>{t.ch4.xrayGapLabel}</strong> · {pick(study.whyNotGeneral, lang)}</p>
            </div>
          {/if}
        </article>
      {/each}
    </div>
  </div>

  <!-- PART C: Multi-Zoom Scale Bridge (Table 6) -->
  <div class="panel">
    <h3 class="panel-heading">{t.ch4.partCTitle}</h3>
    <p class="panel-sub">{t.ch4.partCLead}</p>

    <div class="btn-row" style="margin-bottom: 12px;">
      {#each t.ch4.zoomLevels as zl, idx}
        <button
          type="button"
          class="btn btn-chip"
          aria-pressed={zoomIdx === idx}          class:active={zoomIdx === idx}
          onclick={() => (zoomIdx = idx)}
        >
          {zl.label}
        </button>
      {/each}
    </div>

    <div bind:clientWidth={scaleWidth}>
      {#if scaleWidth < 720}
        <div class="scale-list">
          {#each visible as item}
            <div>
              <strong>{pick(item.label, lang)}</strong>
              <span>{lang === "es" ? item.qubitsDisplay.replace("physical","físicos").replace("logical","lógicos").replace("unencoded","sin codificación") : item.qubitsDisplay}</span>
              <div class="scale-track"><div class:estimate={item.kind !== "empirical"}
                style:width={(zoomIdx === 0 ? item.qubitsNumeric / 15 : Math.log(item.qubitsNumeric) / Math.log(zoomIdx === 1 ? 40000 : 1500000)) * 100 + "%"}></div></div>
              <small>{item.source}</small>
            </div>
          {/each}
          <small>{lang === "es" ? "Cúbits físicos" : "Physical qubits"} · {zoomIdx === 0 ? "linear" : "log"}</small>
        </div>
      {:else}
        <EChart option={scaleOption} class="chart-box-sm" label={lang === "es" ? "Cúbits medidos y estimaciones" : "Measured circuits and conditional qubit estimates"} />
      {/if}
    </div>

    <div class="scale-extras">
      <div class="packaging-card">
        <h4>{t.ch4.physVsLogTitle}</h4>
        <svg viewBox="0 0 280 110" class="pack-svg" role="img" aria-label={t.ch4.physVsLogTitle}>
          {#each Array.from({ length: 35 }) as _, i}
            {@const col = i % 7}
            {@const row = Math.floor(i / 7)}
            <circle cx={22 + col * 14} cy={18 + row * 18} r="4.8" fill="#c44d16" opacity="0.72" />
          {/each}
          <text x="148" y="59" text-anchor="middle" font-size="22" font-weight="800" fill="#173631">→</text>
          <rect x="178" y="20" width="84" height="70" rx="14" fill="#e3f2ee" stroke="#087363" stroke-width="2.5" />
          <text x="220" y="51" text-anchor="middle" font-size="13" font-weight="800" fill="#087363">
            {lang === "es" ? "1 Lógico" : "1 Logical"}
          </text>
          <text x="220" y="69" text-anchor="middle" font-size="10" fill="#4b655f">
            {lang === "es" ? "Corregido" : "Error-corrected"}
          </text>
        </svg>
        <p>{t.ch4.physVsLogDesc}</p>
      </div>

      <div class="milestones-card">
        <h4>{t.ch4.milestonesTitle}</h4>
        <div class="milestone-list">
          {#each FTQC_MILESTONES as m, idx}
            <div class="milestone-item">
              <span class="m-num mono">{idx + 1}</span>
              <div>
                <strong>{pick(m.title, lang)}</strong>
                <p>{pick(m.detail, lang)}</p>
              </div>
            </div>
          {/each}
        </div>
      </div>
    </div>

    <div class="callout">{t.ch4.aesFootnote}</div>
  </div>
  </div>
</section>

<style>
  .time-visual {
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: var(--radius-sm);
    padding: 14px;
    margin-bottom: 12px;
  }

  .time-visual.zoomed {
    background: #eef6f3;
    border-color: var(--teal);
  }

  .time-bar-label {
    display: flex;
    justify-content: space-between;
    gap: 10px;
    flex-wrap: wrap;
    font-size: 0.82rem;
    margin-bottom: 8px;
  }

  .time-bar-outer {
    display: flex;
    height: 36px;
    border-radius: 8px;
    overflow: hidden;
    border: 1px solid var(--line-strong);
    font-size: 0.78rem;
    font-weight: 700;
  }

  .seg-queue {
    background: #d8e1dc;
    color: var(--ink-strong);
    display: flex;
    align-items: center;
    padding: 0 12px;
    white-space: nowrap;
    overflow: hidden;
  }

  .seg-active {
    background: var(--capture);
    min-width: 5px;
  }

  .seg-circuit {
    background: var(--teal);
    min-width: 10px;
  }

  .seg-overhead {
    background: #e69f00;
    color: #2b1a00;
    display: flex;
    align-items: center;
    padding: 0 8px;
    white-space: nowrap;
    overflow: hidden;
  }

  .seg-active-rest {
    background: #cfe0da;
    color: var(--ink);
    display: flex;
    align-items: center;
    padding: 0 10px;
    white-space: nowrap;
    overflow: hidden;
  }

  .zoom-legend {
    display: flex;
    flex-wrap: wrap;
    gap: 14px;
    margin-top: 9px;
    font-size: 0.78rem;
  }

  .sw {
    display: inline-block;
    width: 10px;
    height: 10px;
    border-radius: 2px;
    margin-right: 4px;
  }

  .sw-c {
    background: var(--teal);
  }

  .sw-o {
    background: #e69f00;
  }

  .sw-a {
    background: #cfe0da;
  }

  .small-summary {
    font-size: 0.86rem;
    color: var(--muted);
    margin: 0 0 14px;
  }

  .braket-row {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
  }

  @media (max-width: 680px) {
    .braket-row {
      grid-template-columns: 1fr;
    }
  }

  .braket-card {
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: var(--radius-sm);
    padding: 12px 14px;
    display: flex;
    flex-direction: column;
    gap: 5px;
  }

  .braket-val {
    font-size: 1.45rem;
    font-weight: 800;
    color: var(--ink-strong);
  }

  .braket-meta,
  .small-note {
    font-size: 0.8rem;
    color: var(--muted);
  }

  .small-note {
    margin: 10px 0 0;
  }

  .scale-list { display:grid; gap:14px; font-size:.87rem; }
  .scale-list span { display:block; color:var(--muted); }
  .scale-track { background:var(--surface-tint); margin:5px 0; border-radius:3px; }
  .scale-track div { height:9px; background:var(--teal); border-radius:3px; }
  .scale-track .estimate { background:var(--capture); }
  .study-list { display:grid; gap:8px; }
  .study-summary { display:grid; gap:4px; }
  .study-card {
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: var(--radius-sm);
    padding: 12px 14px;
    display:grid;
    grid-template-columns:minmax(0,1fr) auto;
    align-items:center;
    gap:10px;
  }
  .study-result,.xray-box { grid-column:1/-1; }
  @media(max-width:640px){
    .study-card { grid-template-columns:minmax(0,1fr); }
    .seg-overhead span, .seg-active-rest span { display:none; }
  }
  .study-card.xray-active {
    background: var(--surface);
    border-color: var(--teal);
  }

  .study-top {
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
  }

  .study-headline {
    margin: 0;
    font-family: Georgia, serif;
    font-size: 0.98rem;
    color: var(--ink-strong);
    line-height: 1.3;
  }

  .study-meta {
    margin: 0;
    font-size: 0.78rem;
    font-weight: 700;
    color: var(--muted);
  }

  .study-result {
    margin: 0;
    font-size: 0.83rem;
    color: var(--ink);
    flex: 1;
  }

  .xray-box {
    background: #0f172a;
    color: #e2e8f0;
    border-radius: 8px;
    padding: 10px 12px;
    font-size: 0.81rem;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .xray-box p {
    margin: 0;
  }

  .xray-box strong {
    color: #38bdf8;
  }

  .scale-extras {
    display: grid;
    grid-template-columns: 0.9fr 1.3fr;
    gap: 16px;
    margin-top: 16px;
  }

  @media (max-width: 820px) {
    .scale-extras {
      grid-template-columns: 1fr;
    }
  }

  .packaging-card,
  .milestones-card {
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: var(--radius-sm);
    padding: 14px;
  }

  .packaging-card h4,
  .milestones-card h4 {
    margin: 0 0 8px;
    font-size: 0.96rem;
    color: var(--ink-strong);
  }

  .packaging-card p {
    margin: 8px 0 0;
    font-size: 0.84rem;
    color: var(--muted);
  }

  .pack-svg {
    width: 100%;
    max-width: 280px;
    height: auto;
    display: block;
    margin: 0 auto;
  }

  .milestone-list {
    display: flex;
    flex-direction: column;
    gap: 9px;
  }

  .milestone-item {
    display: flex;
    gap: 10px;
    align-items: flex-start;
  }

  .milestone-item strong {
    font-size: 0.86rem;
    display: block;
  }

  .milestone-item p {
    margin: 2px 0 0;
    font-size: 0.8rem;
    color: var(--muted);
  }

  .m-num {
    width: 22px;
    height: 22px;
    border-radius: 50%;
    background: var(--teal);
    color: #fff;
    display: grid;
    place-items: center;
    font-size: 0.76rem;
    font-weight: 800;
    flex: none;
    margin-top: 2px;
  }
</style>
