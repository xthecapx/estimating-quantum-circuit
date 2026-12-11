<script lang="ts">
  import { PUBLICATION } from "../lib/data/publication";
  import type { Lang, PaperData } from "../lib/data/types";
  import { dict } from "../lib/i18n";

  interface Props {
    data: PaperData;
    lang: Lang;
  }

  let { data, lang }: Props = $props();
  const t = $derived(dict(lang));

  let trapIndex = $state(1); // Start centered on Ground-Truth Assessment
  let answers = $state<Record<string, "true" | "misleading" | "missing">>({});

  const activeTrap = $derived(t.hero.traps[trapIndex]);
  const testedCount = $derived(Object.keys(answers).length);

  function chooseVerdict(mythId: string, verdict: "true" | "misleading" | "missing") {
    answers = { ...answers, [mythId]: verdict };
  }

  function resetMyth(mythId: string) {
    const next = { ...answers };
    delete next[mythId];
    answers = next;
  }
</script>

<section id="ch0" class="chapter hero-chapter">
  <span class="eyebrow">{t.hero.kicker}</span>
  <h1 class="hero-title">{data.paper.title}</h1>
  <p class="hero-authors">
    {data.paper.authors.map((a) => a.name).join(", ")}
    <span class="sep">·</span>
    {#if PUBLICATION.status === "published" && PUBLICATION.journalUrl}
      <a href={PUBLICATION.journalUrl} target="_blank" rel="noreferrer">
        {t.nav.readJournal} <em>{PUBLICATION.targetJournal}</em>
      </a>
    {:else}
      <span>{t.nav.targetJournal} <em>{PUBLICATION.targetJournal}</em></span>
    {/if}
  </p>

  <p class="chapter-lead">{t.hero.subtitle}</p>

  <div class="btn-row hero-actions">
    <a class="btn btn-primary" href={PUBLICATION.pdfPath} download={data.paper.pdfFilename}>
      ↓ {t.nav.downloadPdf}
    </a>
    <a class="btn" href={PUBLICATION.zenodoUrl} target="_blank" rel="noreferrer">
      {t.nav.zenodo} (DOI)
    </a>
    {#if PUBLICATION.status === "published" && PUBLICATION.journalUrl}
      <a class="btn" href={PUBLICATION.journalUrl} target="_blank" rel="noreferrer">
        {t.nav.readJournal} {PUBLICATION.targetJournal} ↗
      </a>
    {/if}
    <a class="btn" href="#ch1">
      {lang === "es" ? "Comenzar simulación ↓" : "Start live simulation ↓"}
    </a>
  </div>

  <p class="source-note">{t.hero.sourceNote}</p>

  <div class="grid-4 stat-strip">
    {#each t.hero.stats as stat}
      <div class="stat-card">
        <div class="stat-val mono">{stat.value}</div>
        <div class="stat-lbl">{stat.label}</div>
      </div>
    {/each}
  </div>

  <!-- Interactive Two Traps Balance Lever -->
  <div class="panel traps-panel">
    <h2 class="panel-heading">{t.hero.trapsHeading}</h2>
    <p class="panel-sub">{t.hero.trapsLead}</p>

    <div class="trap-tabs" role="tablist" aria-label={t.hero.trapsHeading}>
      {#each t.hero.traps as trap, idx}
        <button
          type="button"
          role="tab"
          aria-selected={trapIndex === idx}
          class="trap-tab"
          class:active={trapIndex === idx}
          class:panic={idx === 0}
          class:balanced={idx === 1}
          class:complacency={idx === 2}
          onclick={() => (trapIndex = idx)}
        >
          {trap.label}
        </button>
      {/each}
    </div>

    <div class="trap-stage" data-trap={activeTrap.id}>
      <div class="trap-quote-col">
        <span class="badge" class:capture={trapIndex === 0} class:review={trapIndex === 1} class:trust={trapIndex === 2}>
          {activeTrap.visualBadge}
        </span>
        <blockquote class="trap-quote">{activeTrap.claim}</blockquote>
        <p class="trap-takeaway">{activeTrap.takeaway}</p>
      </div>
      <div class="trap-metric-col">
        <div class="trap-big mono">{activeTrap.metric}</div>
        <p class="trap-metric-lbl">{activeTrap.metricLabel}</p>
      </div>
    </div>
  </div>

  <!-- Interactive Headline Intuition Check -->
  <div class="panel">
    <div class="myth-head-row">
      <div>
        <h2 class="panel-heading">{t.hero.mythsHeading}</h2>
        <p class="panel-sub">{t.hero.mythsLead}</p>
      </div>
      <span class="badge review mono">{testedCount} / {t.hero.myths.length} {t.hero.testedCounter}</span>
    </div>

    <div class="grid-2">
      {#each t.hero.myths as myth}
        {@const picked = answers[myth.id]}
        <article class="myth-card" class:revealed={Boolean(picked)}>
          <p class="myth-headline">{myth.headline}</p>

          {#if !picked}
            <div class="btn-row">
              <button type="button" class="btn btn-chip" onclick={() => chooseVerdict(myth.id, "true")}>
                {t.hero.verdictButtons.true}
              </button>
              <button type="button" class="btn btn-chip" onclick={() => chooseVerdict(myth.id, "misleading")}>
                {t.hero.verdictButtons.misleading}
              </button>
              <button type="button" class="btn btn-chip" onclick={() => chooseVerdict(myth.id, "missing")}>
                {t.hero.verdictButtons.missing}
              </button>
            </div>
          {:else}
            <div class="myth-reveal">
              <div class="myth-verdict-row">
                <span class="badge" class:review={picked === myth.expected} class:capture={picked !== myth.expected}>
                  {picked === myth.expected ? "✓" : "→"} {myth.verdictLabel}
                </span>
                <button type="button" class="reset-link" onclick={() => resetMyth(myth.id)}>
                  ↺ {lang === "es" ? "Volver" : "Flip back"}
                </button>
              </div>
              <p class="myth-evidence">{myth.evidence}</p>
              <div class="mini-bars" aria-hidden="true">
                {#each myth.miniBar as bar}
                  <div class="mini-bar-row">
                    <span class="mini-bar-lbl">{bar.label}</span>
                    <div class="mini-bar-track">
                      <div class="mini-bar-fill" style="width: {Math.max(4, Math.min(100, bar.value))}%"></div>
                    </div>
                    <span class="mini-bar-val mono">{bar.display}</span>
                  </div>
                {/each}
              </div>
            </div>
          {/if}
        </article>
      {/each}
    </div>
  </div>
</section>

<style>
  .hero-chapter {
    padding-top: clamp(28px, 4vw, 48px);
  }

  .hero-title {
    font-size: clamp(1.95rem, 4.1vw, 3rem);
    max-width: 24ch;
    margin-bottom: 10px;
  }

  .hero-authors {
    font-size: 0.94rem;
    color: var(--muted);
    margin: 0 0 18px;
  }

  .sep {
    margin: 0 8px;
  }

  .hero-actions {
    margin-bottom: 12px;
  }

  .source-note {
    font-size: 0.82rem;
    color: var(--muted);
    margin: 0 0 24px;
  }

  .stat-strip {
    margin-bottom: 24px;
  }

  .stat-card {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: var(--radius-sm);
    padding: 14px 16px;
    box-shadow: var(--shadow);
  }

  .stat-val {
    font-size: 1.55rem;
    font-weight: 800;
    color: var(--ink-strong);
    line-height: 1.1;
  }

  .stat-lbl {
    font-size: 0.8rem;
    color: var(--muted);
    margin-top: 4px;
  }

  .trap-tabs {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 8px;
    margin-bottom: 16px;
  }

  @media (max-width: 720px) {
    .trap-tabs {
      grid-template-columns: 1fr;
    }
  }

  .trap-tab {
    border: 1.5px solid var(--line-strong);
    background: var(--paper);
    color: var(--ink);
    border-radius: var(--radius-sm);
    padding: 10px 12px;
    font-weight: 700;
    font-size: 0.88rem;
    cursor: pointer;
    transition: all 140ms ease;
  }

  .trap-tab.active.panic {
    background: var(--capture);
    border-color: var(--capture);
    color: #fff;
  }

  .trap-tab.active.balanced {
    background: var(--teal);
    border-color: var(--teal);
    color: #fff;
  }

  .trap-tab.active.complacency {
    background: var(--trust);
    border-color: var(--trust);
    color: #fff;
  }

  .trap-stage {
    display: grid;
    grid-template-columns: 1.45fr 1fr;
    gap: 18px;
    align-items: center;
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: var(--radius-sm);
    padding: 18px;
  }

  @media (max-width: 760px) {
    .trap-stage {
      grid-template-columns: 1fr;
    }
  }

  .trap-quote {
    margin: 10px 0 8px;
    font-family: Georgia, serif;
    font-size: 1.18rem;
    color: var(--ink-strong);
  }

  .trap-takeaway {
    margin: 0;
    font-size: 0.92rem;
    color: var(--muted);
  }

  .trap-metric-col {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: var(--radius-sm);
    padding: 16px;
    text-align: center;
  }

  .trap-big {
    font-size: clamp(1.7rem, 3vw, 2.3rem);
    font-weight: 800;
    color: var(--ink-strong);
    line-height: 1.15;
  }

  .trap-metric-lbl {
    margin: 8px 0 0;
    font-size: 0.82rem;
    color: var(--muted);
  }

  .myth-head-row {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 12px;
    flex-wrap: wrap;
  }

  .myth-card {
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: var(--radius-sm);
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    transition: border-color 150ms ease, background 150ms ease;
  }

  .myth-card.revealed {
    background: var(--surface);
    border-color: var(--teal);
  }

  .myth-headline {
    margin: 0;
    font-family: Georgia, serif;
    font-size: 1.02rem;
    color: var(--ink-strong);
  }

  .myth-reveal {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .myth-evidence {
    margin: 0;
    font-size: 0.87rem;
    color: var(--muted);
  }

  .mini-bars {
    display: flex;
    flex-direction: column;
    gap: 5px;
    margin-top: 4px;
  }

  .mini-bar-row {
    display: grid;
    grid-template-columns: 112px 1fr 58px;
    gap: 8px;
    align-items: center;
    font-size: 0.76rem;
  }

  .myth-verdict-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }

  .reset-link {
    border: 0;
    background: transparent;
    color: var(--muted);
    font-size: 0.76rem;
    font-weight: 600;
    cursor: pointer;
    padding: 2px 6px;
  }

  .reset-link:hover {
    color: var(--ink-strong);
  }

  .mini-bar-lbl {
    color: var(--muted);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .mini-bar-track {
    height: 8px;
    background: var(--surface-tint);
    border-radius: 999px;
    overflow: hidden;
  }

  .mini-bar-fill {
    height: 100%;
    background: var(--teal);
    border-radius: 999px;
  }

  .mini-bar-val {
    text-align: right;
    font-weight: 700;
    color: var(--ink);
  }
</style>
