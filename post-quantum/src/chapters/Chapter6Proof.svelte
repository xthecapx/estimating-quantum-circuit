<script lang="ts">
  import { tick } from "svelte";
  import CiteModal from "../components/CiteModal.svelte";
  import { PUBLICATION } from "../lib/data/publication";
  import type { Lang, PaperData, ShorDetailRow } from "../lib/data/types";
  import { chanceCorrectedSuccess, shorNormalizedSignalPct } from "../lib/domain/shor";
  import { dict } from "../lib/i18n";

  interface Props {
    data: PaperData;
    lang: Lang;
  }

  let { data, lang }: Props = $props();
  const t = $derived(dict(lang));

  let showProvenance = $state(false);
  let citeOpen = $state(false);
  let sampleIdx = $state(0);

  const formulaSamples = [
    {
      label: "Phase Estimation 3q (ibm_fez)",
      raw: 0.9519,
      pU: 0.75,
      isShor: false,
      note: {
        en: "Plain reading: random guessing already scores 75% (3 of 4 bins accepted), so 95.19% raw drops to 80.8% genuine signal above chance.",
        es: "Lectura simple: el azar ya acierta el 75% (3 de 4 salidas válidas), así que 95.19% crudo equivale a 80.8% de señal real sobre el azar.",
      },
    },
    {
      label: "Shor N=15 · a=4, M=3 (ibm_fez)",
      raw: 0.2653,
      pU: 0.125,
      isShor: true,
      note: {
        en: "Plain reading: the shallow order-2 shortcut clears its 12.5% uniform floor by +14.0 percentage points—37.4% of the way to the ideal 50% ceiling.",
        es: "Lectura simple: el atajo corto de orden 2 supera el piso uniforme de 12.5% y alcanza 37.4% del camino hacia el techo ideal de 50%.",
      },
    },
    {
      label: "Shor N=15 · a=7, M=6 (ibm_fez)",
      raw: 0.0278,
      pU: 0.03125,
      isShor: true,
      note: {
        en: "Plain reading: raw success (2.78%) sits slightly below pure uniform guessing (3.125%), yielding −0.7% normalized signal due to T₁ relaxation bias toward 000…0.",
        es: "Lectura simple: el éxito crudo (2.78%) queda levemente bajo el azar uniforme (3.125%), dando −0.7% de señal por el sesgo de relajación T₁ hacia 000…0.",
      },
    },
    {
      label: "Grover 5q (ibm_kingston)",
      raw: 0.193,
      pU: 0.03125,
      isShor: false,
      note: {
        en: "Plain reading: with 1 marked state in 32 (3.125% guessing floor), 19.3% raw success corresponds to 16.7% chance-corrected signal across 517 median 2Q gates.",
        es: "Lectura simple: con 1 estado marcado de 32 (piso 3.125%), el 19.3% crudo equivale a 16.7% corregido por azar tras 517 compuertas 2Q medianas.",
      },
    },
  ];

  let selected = $state<ShorDetailRow>();
  let inspector: HTMLHeadingElement;
  export async function inspect(row: ShorDetailRow) {
    selected = row;
    sampleIdx = -1;
    await tick();
    inspector.focus({ preventScroll:true });
    inspector.scrollIntoView({ block:"start" });
  }
  const activeSample = $derived(selected && sampleIdx === -1 ? {
    raw: selected.rawSuccessMean, pU: selected.uniformBaseline, isShor: true,
    note: {
      en: "This calculation uses the displayed rates rounded to four decimals. Chapter 3 uses the reported signal before rounding.",
      es: "El cálculo usa las tasas redondeadas a cuatro decimales. El capítulo 3 muestra la señal calculada antes del redondeo.",
    },
  } : formulaSamples[sampleIdx]);
  const computedAdj = $derived(chanceCorrectedSuccess(activeSample.raw, activeSample.pU) * 100);
  const computedShor = $derived(shorNormalizedSignalPct(activeSample.raw, activeSample.pU));

  const hardwareCohorts = [
    { backend: "IBM Fez (Heron r2, 156q)", window: "Oct 29 – Nov 23, 2026", configs: 215, jobs: 1340, shots: "1,024" },
    { backend: "IBM Kingston (Heron r2, 156q)", window: "Nov 10 – Dec 6, 2026", configs: 211, jobs: 1269, shots: "1,024" },
    { backend: "IBM Marrakesh (Heron r2, 156q)", window: "Nov 16, 2026", configs: 42, jobs: 84, shots: "1,024" },
    { backend: "Rigetti Cepheus-1-108Q (108q)", window: "Nov 25 – Dec 1, 2026", configs: 82, jobs: 216, shots: "1,024" },
    { backend: "IonQ Forte-1 (36q)", window: "Nov 25, 2026", configs: 10, jobs: 10, shots: "100" },
  ];

  const softwareRows = [
    { pkg: "Qiskit", ibm: "2.4.1, 2.6.2", braket: "2.6.2" },
    { pkg: "Qiskit IBM Runtime", ibm: "0.47.0, 0.51.0, 0.52.0", braket: "—" },
    { pkg: "qiskit-braket-provider / Braket SDK", ibm: "—", braket: "0.23.2 / 1.126.1" },
    { pkg: "qWard (execution / manifest)", ibm: "0.28.2–0.30.0 (env: 1.0.0)", braket: "0.30.0 (env: 1.0.0)" },
    { pkg: "Optimization level / Transpiler seed", ibm: "3 / 11", braket: "3 / 11" },
  ];
</script>

<section id="ch6" class="chapter">
  <div class="chapter-sticky-bar">
    <div class="sticky-inner">
      <div class="sticky-left">
        <span class="sticky-num mono">{t.nav.chapters[6].num}</span>
        <span class="sticky-title">{t.nav.chapters[6].title}</span>
      </div>
      <a class="paper-ref-pill mono" href={PUBLICATION.pdfPath} target="_blank" rel="noreferrer">
        📄 {t.nav.paperBadgePrefix} {t.nav.chapters[6].paperRef} ↗
      </a>
    </div>
  </div>
  <div class="chapter-body">
  <span class="eyebrow">{t.ch6.eyebrow}</span>
  <h2 class="chapter-title">{t.ch6.title}</h2>
  <p class="chapter-lead">{t.ch6.lead}</p>

  <!-- Two-Column Evidence Contract -->
  <div class="grid-2" style="margin-bottom: 22px;">
    <div class="contract-card supported">
      <h3>✓ {t.ch6.supportedTitle}</h3>
      <ul>
        {#each t.ch6.supportedItems as item}
          <li>{item}</li>
        {/each}
      </ul>
    </div>

    <div class="contract-card boundaries">
      <h3>✕ {t.ch6.notClaimedTitle}</h3>
      <ul>
        {#each t.ch6.notClaimedItems as item}
          <li>{item}</li>
        {/each}
      </ul>
    </div>
  </div>

  <!-- Live Formula Plug-In Inspector -->
  <div class="panel">
    <h3 bind:this={inspector} tabindex="-1" class="panel-heading" style="scroll-margin-top:80px">{t.ch6.formulaTitle}</h3>
    <p class="panel-sub">{t.ch6.formulaLead}</p>

    <div class="btn-row" style="margin-bottom: 14px;">
      {#if selected}
        <button type="button" class="btn btn-chip" class:active={sampleIdx === -1} aria-pressed={sampleIdx === -1} onclick={() => sampleIdx = -1}>
          {lang === "es" ? "Cap. 3" : "Ch. 3"} · {selected.backend === "ibm_fez" ? "IBM Fez" : "IBM Kingston"} · a={selected.baseA}, M={selected.countingM}
        </button>
      {/if}
      {#each formulaSamples as s, idx}
        <button
          type="button"
          class="btn btn-chip"
          class:active={sampleIdx === idx} aria-pressed={sampleIdx === idx}
          onclick={() => (sampleIdx = idx)}
        >
          {s.label}
        </button>
      {/each}
    </div>

    <div class={activeSample.isShor ? "grid-3" : "grid-2"}>
      <div class="formula-card">
        <span class="f-name">{lang === "es" ? "Éxito empírico" : "Empirical Success"} (p̂)</span>
        <div class="f-eq mono">p̂ = (1/n) Σ C(s)</div>
        <div class="f-val mono">{(activeSample.raw * 100).toFixed(2)}%</div>
        <span class="f-sub mono">p_U = {(activeSample.pU * 100).toFixed(3)}%</span>
      </div>

      <div class="formula-card" class:active-formula={!activeSample.isShor}>
        <span class="f-name">{lang === "es" ? "Corregido por azar" : "Chance-Corrected"} (p̂_adj)</span>
        <div class="f-eq mono">(p̂ − p_U) / (1 − p_U)</div>
        <div class="f-val mono">{computedAdj.toFixed(1)}%</div>
        <span class="f-sub mono">({activeSample.raw.toFixed(4)} − {activeSample.pU}) / {(1 - activeSample.pU).toFixed(4)}</span>
      </div>

      {#if activeSample.isShor}
      <div class="formula-card active-formula">
        <span class="f-name">{lang === "es" ? "Señal Shor normalizada" : "Shor Normalized Signal"} (100 · ŝ)</span>
        <div class="f-eq mono">100 · (p̂ − p_U) / (0.5 − p_U)</div>
        <div class="f-val mono">
          {`${computedShor >= 0 ? "+" : ""}${computedShor.toFixed(1)}%`}
        </div>
        <span class="f-sub mono">
          p_I = 0.50
        </span>
      </div>
      {/if}
    </div>

    <div class="callout" role="status">{activeSample.note[lang]}</div>
  </div>

  <!-- Collapsible Provenance Drawer -->
  <div class="panel">
    <div class="prov-head">
      <div>
        <h3 class="panel-heading">{t.ch6.provenanceTitle}</h3>
        <span class="mono prov-meta">
          Snapshot {data.provenance.snapshot_date} · {data.provenance.jobs.toLocaleString()} jobs · Bootstrap {data.provenance.bootstrap.draws} draws (seed {data.provenance.bootstrap.seed})
        </span>
      </div>
      <button type="button" class="btn" onclick={() => (showProvenance = !showProvenance)}>
        {showProvenance ? t.ch6.provenanceToggleHide : t.ch6.provenanceToggleShow}
      </button>
    </div>

    {#if showProvenance}
      <div class="prov-body">
        <h4>{t.ch6.cohortHeading}</h4>
        <div class="table-scroll" style="margin-bottom: 16px;">
          <table class="data-table">
            <thead>
              <tr>
                <th>{lang === "es" ? "Procesador" : "Backend"}</th>
                <th>{lang === "es" ? "Ventana" : "Window"}</th>
                <th>{lang === "es" ? "Configs." : "Configs"}</th>
                <th>{lang === "es" ? "Trabajos" : "Jobs"}</th>
                <th>{lang === "es" ? "Disparos/trabajo" : "Shots/job"}</th>
              </tr>
            </thead>
            <tbody>
              {#each hardwareCohorts as row}
                <tr>
                  <td>{row.backend}</td>
                  <td>{row.window}</td>
                  <td class="mono">{row.configs}</td>
                  <td class="mono">{row.jobs.toLocaleString()}</td>
                  <td class="mono">{row.shots}</td>
                </tr>
              {/each}
            </tbody>
          </table>
        </div>

        <h4>{t.ch6.softwareHeading}</h4>
        <div class="table-scroll" style="margin-bottom: 16px;">
          <table class="data-table">
            <thead>
              <tr>
                <th>{lang === "es" ? "Paquete / ajuste" : "Package / Setting"}</th>
                <th>{lang === "es" ? "Registros IBM" : "IBM Records"}</th>
                <th>{lang === "es" ? "Registros Braket" : "Braket Records"}</th>
              </tr>
            </thead>
            <tbody>
              {#each softwareRows as row}
                <tr>
                  <td>{row.pkg}</td>
                  <td class="mono">{row.ibm}</td>
                  <td class="mono">{row.braket}</td>
                </tr>
              {/each}
            </tbody>
          </table>
        </div>

        <h4>{t.ch6.shaHeading}</h4>
        <div class="sha-list mono">
          {#each Object.entries(data.provenance.input_sha256) as [file, hash]}
            <div class="sha-row">
              <span class="sha-file">{file}</span>
              <span class="sha-hash">{hash}</span>
            </div>
          {/each}
        </div>
      </div>
    {/if}
  </div>

  <!-- Companion Footer -->
  <footer class="site-footer">
    <p>{t.ch6.footerNote}</p>
    <div class="btn-row">
      <a class="btn btn-primary" href={PUBLICATION.pdfPath} download={data.paper.pdfFilename}>
        ↓ {t.nav.downloadPdf}
      </a>
      <button type="button" class="btn" onclick={() => (citeOpen = true)}>
        ❝ {t.nav.citeUs}
      </button>
      {#if PUBLICATION.status === "published" && PUBLICATION.journalUrl}
        <a class="btn" href={PUBLICATION.journalUrl} target="_blank" rel="noreferrer">
          {t.nav.readJournal} {PUBLICATION.targetJournal} ↗
        </a>
      {/if}
      <a class="btn" href={PUBLICATION.repoUrl} target="_blank" rel="noreferrer">
        GitHub Source ↗
      </a>
      <a class="btn" href={PUBLICATION.zenodoUrl} target="_blank" rel="noreferrer">
        {t.nav.zenodo} ↗
      </a>
      <a class="btn" href={PUBLICATION.dashboardUrl}>
        {t.nav.thesisDashboard} →
      </a>
    </div>
  </footer>
  </div>

  <CiteModal open={citeOpen} paper={data.paper} {lang} onClose={() => (citeOpen = false)} />
</section>

<style>
  .contract-card {
    border-radius: var(--radius);
    padding: 20px;
    border: 1.5px solid;
  }

  .contract-card.supported {
    background: #eef8f4;
    border-color: #9dd1c4;
  }

  .contract-card.boundaries {
    background: #fdf4ef;
    border-color: #f0bea8;
  }

  .contract-card h3 {
    font-size: 1.1rem;
    margin-bottom: 10px;
  }

  .contract-card ul {
    margin: 0;
    padding-left: 18px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    font-size: 0.9rem;
  }

  .formula-card {
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: var(--radius-sm);
    padding: 14px;
    display: flex;
    flex-direction: column;
    gap: 5px;
  }

  .formula-card.active-formula {
    background: var(--teal-soft);
    border-color: var(--teal);
  }

  .f-name {
    font-size: 0.8rem;
    font-weight: 700;
    color: var(--muted);
  }

  .f-eq {
    font-size: 0.82rem;
    color: var(--ink);
  }

  .f-val {
    font-size: 1.55rem;
    font-weight: 800;
    color: var(--ink-strong);
  }

  .f-sub {
    font-size: 0.74rem;
    color: var(--muted);
  }

  .prov-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    flex-wrap: wrap;
  }

  .prov-meta {
    font-size: 0.8rem;
    color: var(--muted);
  }

  .prov-body {
    margin-top: 16px;
  }

  .prov-body h4 {
    margin: 0 0 8px;
    font-size: 0.95rem;
  }

  .sha-list {
    max-height: 240px;
    overflow-y: auto;
    border: 1px solid var(--line);
    border-radius: var(--radius-sm);
    background: var(--paper);
    padding: 10px 12px;
    font-size: 0.73rem;
    display: flex;
    flex-direction: column;
    gap: 5px;
  }

  .sha-row {
    display: flex;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
    border-bottom: 1px solid var(--line);
    padding-bottom: 4px;
  }

  .sha-row:last-child {
    border-bottom: 0;
    padding-bottom: 0;
  }

  .sha-file {
    font-weight: 700;
    color: var(--ink);
  }

  .sha-hash {
    color: var(--muted);
    word-break: break-all;
  }

  .site-footer {
    margin-top: 28px;
    padding-top: 20px;
    border-top: 1px solid var(--line);
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .site-footer p {
    margin: 0;
    font-size: 0.9rem;
    color: var(--muted);
  }
</style>
