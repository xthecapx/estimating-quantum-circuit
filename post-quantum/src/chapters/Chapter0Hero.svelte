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
  <!-- Distinctive Observatory Indigo Monograph Hero Band -->
  <div class="hero-monograph">
    <span class="hero-kicker">{t.hero.kicker}</span>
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

    <p class="hero-lead">{t.hero.subtitle}</p>

    <div class="btn-row hero-actions">
      <a class="hero-btn primary" href={PUBLICATION.pdfPath} download={data.paper.pdfFilename}>
        ↓ {t.nav.downloadPdf}
      </a>
      <a class="hero-btn" href={PUBLICATION.zenodoUrl} target="_blank" rel="noreferrer">
        {t.nav.zenodo} (DOI)
      </a>
      {#if PUBLICATION.status === "published" && PUBLICATION.journalUrl}
        <a class="hero-btn" href={PUBLICATION.journalUrl} target="_blank" rel="noreferrer">
          {t.nav.readJournal} {PUBLICATION.targetJournal} ↗
        </a>
      {/if}
      <a class="hero-btn accent" href="#ch1">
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
    padding-top: clamp(20px, 3vw, 34px);
  }

  .hero-monograph {
    background:
      radial-gradient(circle at 88% 12%, rgba(56, 189, 248, 0.18), transparent 42%),
      radial-gradient(circle at 12% 90%, rgba(99, 102, 241, 0.2), transparent 46%),
      linear-gradient(150deg, #0b1220 0%, #0f172a 58%, #16213e 100%);
    color: #f8fafc;
    border-radius: 16px;
    padding: clamp(24px, 4vw, 44px);
    margin-bottom: 26px;
    border: 1px solid rgba(148, 163, 184, 0.22);
    box-shadow: var(--shadow-lg);
  }

  .hero-kicker {
    display: inline-block;
    font-family: ui-monospace, "SFMono-Regular", Menlo, monospace;
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: #38bdf8;
    margin-bottom: 12px;
  }

  .hero-title {
    font-size: clamp(1.95rem, 4.1vw, 2.95rem);
    max-width: 24ch;
    margin-bottom: 12px;
    color: #ffffff;
  }

  .hero-authors {
    font-size: 0.94rem;
    color: #cbd5e1;
    margin: 0 0 18px;
  }

  .hero-authors a {
    color: #7dd3fc;
  }

  .hero-lead {
    font-size: clamp(1rem, 1.35vw, 1.12rem);
    color: #cbd5e1;
    max-width: 70ch;
    margin: 0 0 22px;
  }

  .sep {
    margin: 0 8px;
    opacity: 0.55;
  }

  .hero-actions {
    margin-bottom: 14px;
  }

  .hero-btn {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 9px 15px;
    border-radius: 8px;
    font-size: 0.88rem;
    font-weight: 600;
    text-decoration: none;
    color: #f8fafc;
    background: rgba(255, 255, 255, 0.09);
    border: 1px solid rgba(148, 163, 184, 0.34);
    transition: background 140ms ease, border-color 140ms ease;
  }

  .hero-btn:hover {
    background: rgba(255, 255, 255, 0.17);
    color: #ffffff;
  }

  .hero-btn.primary {
    background: #2546d8;
    border-color: #4f6ef5;
  }

  .hero-btn.primary:hover {
    background: #1d39b8;
  }

  .hero-btn.accent {
    background: rgba(56, 189, 248, 0.16);
    border-color: rgba(56, 189, 248, 0.55);
    color: #e0f2fe;
  }

  .source-note {
    font-size: 0.8rem;
    color: #94a3b8;
    margin: 0 0 22px;
  }

  .stat-strip {
    margin-bottom: 0;
  }

  .stat-card {
    background: rgba(255, 255, 255, 0.07);
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 10px;
    padding: 14px 16px;
  }

  .stat-val {
    font-size: 1.55rem;
    font-weight: 800;
    color: #ffffff;
    line-height: 1.1;
  }

  .stat-lbl {
    font-size: 0.79rem;
    color: #cbd5e1;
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
