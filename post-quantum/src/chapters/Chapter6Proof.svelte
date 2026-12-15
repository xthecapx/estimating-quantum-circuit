<script lang="ts">
  import CiteModal from "../components/CiteModal.svelte";
  import CheckCalculation from "../components/CheckCalculation.svelte";
  import StudyData from "../components/StudyData.svelte";
  import SectorComparison from "../components/SectorComparison.svelte";
  import StudyFindings from "../components/StudyFindings.svelte";
  import { PUBLICATION } from "../lib/data/publication";
  import type { Lang, PaperData, ShorDetailRow } from "../lib/data/types";
  import { dict } from "../lib/i18n";

  let { data, lang }: { data: PaperData; lang: Lang } = $props();
  const t = $derived(dict(lang));
  const es = $derived(lang === "es");
  let citeOpen = $state(false);
  let calculator: CheckCalculation;

  export function inspect(row: ShorDetailRow) {
    return calculator.inspect(row);
  }
</script>

<section id="ch6" class="chapter">
  <div class="chapter-sticky-bar">
    <div class="sticky-inner">
      <div class="sticky-left">
        <span class="sticky-num mono">{t.nav.chapters[6].num}</span>
        <span class="sticky-title">{t.nav.chapters[6].title}</span>
      </div>
      <a class="paper-ref-pill mono" href="{PUBLICATION.pdfPath}#page=16" target="_blank" rel="noreferrer">
        📄 {t.nav.paperBadgePrefix} {t.nav.chapters[6].paperRef} ↗
      </a>
    </div>
  </div>
  <div class="chapter-body">
  <span class="eyebrow">{t.ch6.eyebrow}</span>
  <h2 class="chapter-title">{t.ch6.title}</h2>
  <p class="chapter-lead">{t.ch6.lead}</p>

  <StudyFindings {data} {lang} />

  <section class="panel risk" aria-labelledby="risk-title">
    <h3 class="panel-heading" id="risk-title">{t.ch6.riskTitle}</h3>
    <p class="panel-sub">{t.ch6.riskLead} {t.ch6.bridge}</p>
    <SectorComparison {lang} />
    <div class="conclusion">
      <h4>{es ? "¿Qué determina la prioridad?" : "What sets the priority?"}</h4>
      <p>{es
        ? "Cuanto más tiempo deban protegerse los datos o más tarde la migración, mayor será la urgencia. Si hay solapamiento, los datos podrían seguir siendo sensibles cuando un atacante logre leerlos. En sistemas de firma, la urgencia puede venir de los años necesarios para actualizar los dispositivos que verifican las firmas."
        : "Longer privacy requirements and slower migrations both increase urgency. An overlap means the data could still be sensitive when an attacker can read it. For digital signatures, urgency can come from the years needed to update devices that verify them."}</p>
      <p>{es
        ? "Los experimentos ayudan a evaluar qué capacidad ha demostrado un procesador. La exposición de cada sistema depende de sus claves, del tiempo que debe proteger los datos y de lo que tarda en cambiar."
        : "Use the experiments to judge what a processor has demonstrated. Assess exposure using the keys a system depends on, how long its data must stay private and how long it takes to change."}</p>
      <a href="{PUBLICATION.pdfPath}#page=13" target="_blank" rel="noreferrer">{es ? "Discusión · pág. 13" : "Discussion · p. 13"} ↗</a>
    </div>
  </section>

  <section class="panel evidence" aria-labelledby="evidence-title">
    <h3 class="panel-heading" id="evidence-title">{t.ch6.evidence}</h3>
    <div class="stats">
      <span><b>{data.provenance.jobs.toLocaleString(lang)}</b> {es ? "trabajos completados" : "completed jobs"}</span>
      <span><b>{Object.keys(data.provenance.jobs_by_backend).length}</b> {es ? "procesadores" : "processors"}</span>
      <span><b>{new Set(data.cohorts.map(c => c.algorithm)).size}</b> {es ? "familias de circuitos" : "circuit families"}</span>
    </div>
    <details class="lab-details limits">
      <summary>{t.ch6.limits}</summary>
      <ul>
        {#each t.ch6.limitations as item}<li>{item}</li>{/each}
      </ul>
      <a href="{PUBLICATION.pdfPath}#page=15" target="_blank" rel="noreferrer">{es ? "Discusión" : "Discussion"} · pp. 15–16 ↗</a>
    </details>
    <CheckCalculation bind:this={calculator} {data} {lang} />
    <StudyData {data} {lang} />
  </section>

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
        {es ? "Código en GitHub" : "Source on GitHub"} ↗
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
  .chapter-title { max-width:36ch; text-wrap:balance; }
  .panel-sub { max-width:90ch; }
  .stats { display:flex; align-items:center; flex-wrap:wrap; gap:8px 22px; }
  h4 { margin:0 0 4px; font:700 1.15rem/1.25 Georgia,serif; }
  .conclusion { background:var(--topbar-bg); color:white; padding:20px; border-radius:9px; margin-top:16px; }
  .conclusion h4 { font-size:1.25rem; }
  .conclusion p { margin:8px 0; font-size:.92rem; color:#e2e8f0; }
  .conclusion a { color:var(--cyan); font-size:.83rem; font-weight:650; }
  .stats { color:var(--muted); font-size:.89rem; margin-bottom:16px; }
  .stats b { color:var(--ink); font-size:1.1rem; }
  .evidence :global(.lab-details) { margin-top:0; }
  .evidence :global(.lab-details[open]) { padding-bottom:14px; }
  .evidence :global(summary:focus-visible) { outline:2px solid var(--teal); }
  .limits ul { color:var(--muted); margin:0 0 12px; padding-left:20px; }
  .limits li + li { margin-top:6px; }
  @media(max-width:660px) {
    .conclusion { padding:13px; }
    .stats { gap:3px 14px; }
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
