<script lang="ts">
  import CloudTiming from "../components/CloudTiming.svelte";
  import StudyQuestions from "../components/StudyQuestions.svelte";
  import QubitScale from "../components/QubitScale.svelte";
  import { PUBLICATION } from "../lib/data/publication";
  import type { Lang, PaperData } from "../lib/data/types";
  import { dict } from "../lib/i18n";

  let { data, lang }: { data: PaperData; lang: Lang } = $props();
  const t = $derived(dict(lang));
</script>

{#snippet heading(title: string, lead: string, table: number, page: number)}
  <div class="heading">
    <h3 class="panel-heading" tabindex="-1" id="table-{table}">{title}</h3>
    <a class="mono" href="{PUBLICATION.pdfPath}#page={page}" target="_blank" rel="noreferrer">
      {lang === "es" ? "Tabla" : "Table"} {table} · PDF ↗
    </a>
  </div>
  <p class="panel-sub">{lead}</p>
{/snippet}

<section id="ch4" class="chapter">
  <div class="chapter-sticky-bar">
    <div class="sticky-inner">
      <div class="sticky-left">
        <span class="sticky-num mono">{t.nav.chapters[4].num}</span>
        <span class="sticky-title">{t.nav.chapters[4].title}</span>
      </div>
      <a class="paper-ref-pill mono" href="{PUBLICATION.pdfPath}#page=10" target="_blank" rel="noreferrer">
        📄 {t.nav.paperBadgePrefix} {t.nav.chapters[4].paperRef} ↗
      </a>
    </div>
  </div>
  <div class="chapter-body">
    <span class="eyebrow">{t.ch4.eyebrow}</span>
    <h2 class="chapter-title">{t.ch4.title}</h2>
    <p class="chapter-lead">{t.ch4.lead}</p>
    <nav aria-label={t.ch4.title}>
      {#each t.ch4.contents as label, index}
        <a href="#table-{index + 4}" onclick={(event) => {
          event.preventDefault();
          const heading = document.getElementById("table-" + (index + 4));
          heading?.focus({ preventScroll: true });
          heading?.scrollIntoView();
        }}>{label} ↓</a>
      {/each}
    </nav>

    <section class="panel" aria-labelledby="table-4">
      {@render heading(t.ch4.partATitle, t.ch4.partALead, 4, 10)}
      <CloudTiming {data} {lang} />
    </section>

    <section class="panel" aria-labelledby="table-5">
      {@render heading(t.ch4.partBTitle, t.ch4.partBLead, 5, 11)}
      <StudyQuestions {lang} />
    </section>

    <section class="panel" aria-labelledby="table-6">
      {@render heading(t.ch4.partCTitle, t.ch4.partCLead, 6, 15)}
      <QubitScale {lang} />
    </section>
  </div>
</section>

<style>
  .chapter-title { max-width:36ch; text-wrap:balance; }
  .chapter-lead { margin-bottom:6px; }
  nav { display:flex; flex-wrap:wrap; gap:0 22px; margin-bottom:16px; font-size:.86rem; font-weight:650; }
  nav a { padding:9px 0; }
  .heading { display:flex; flex-wrap:wrap; gap:6px 16px; align-items:baseline; justify-content:space-between; margin-bottom:8px; }
  .heading a { font-size:.78rem; font-weight:650; white-space:nowrap; }
  .panel-heading { margin:0; text-wrap:balance; scroll-margin-top:90px; }
  .panel-sub { max-width:86ch; }
</style>
