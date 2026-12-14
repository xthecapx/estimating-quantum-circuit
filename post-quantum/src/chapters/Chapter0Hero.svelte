<script lang="ts">
  import CiteModal from "../components/CiteModal.svelte";
  import { RESEARCHERS, researcherLinkedinHref, type ResearcherProfile } from "../lib/data/authors";
  import { PUBLICATION } from "../lib/data/publication";
  import type { Lang, PaperData } from "../lib/data/types";
  import { dict, pick } from "../lib/i18n";

  interface Props {
    data: PaperData;
    lang: Lang;
  }

  let { data, lang }: Props = $props();
  const t = $derived(dict(lang));

  let selectedAuthorId = $state<string | null>(null);
  let citeOpen = $state(false);
  let copiedEmail = $state<string | null>(null);
  let trapIndex = $state(1); // Start centered on Ground-Truth Assessment
  let answers = $state<Record<string, "true" | "misleading" | "missing">>({});

  const selectedAuthor = $derived<ResearcherProfile | null>(
    RESEARCHERS.find((r) => r.id === selectedAuthorId) ?? null,
  );
  const activeTrap = $derived(t.hero.traps[trapIndex]);
  const testedCount = $derived(Object.keys(answers).length);

  function toggleAuthor(e: MouseEvent, id: string) {
    e.preventDefault();
    selectedAuthorId = selectedAuthorId === id ? null : id;
    copiedEmail = null;
  }

  function handleWindowKeydown(e: KeyboardEvent) {
    if (e.key === "Escape" && selectedAuthorId) {
      selectedAuthorId = null;
    }
  }

  async function copyAuthorEmail(email: string) {
    try {
      await navigator.clipboard.writeText(email);
      copiedEmail = email;
      setTimeout(() => {
        if (copiedEmail === email) copiedEmail = null;
      }, 2000);
    } catch {
      copiedEmail = null;
    }
  }

  function chooseVerdict(mythId: string, verdict: "true" | "misleading" | "missing") {
    answers = { ...answers, [mythId]: verdict };
  }

  function resetMyth(mythId: string) {
    const next = { ...answers };
    delete next[mythId];
    answers = next;
  }
</script>

<svelte:window onkeydown={handleWindowKeydown} />

<section id="ch0" class="chapter hero-chapter">
  <div class="chapter-sticky-bar">
    <div class="sticky-inner">
      <div class="sticky-left">
        <span class="sticky-num mono">{t.nav.chapters[0].num}</span>
        <span class="sticky-title">{t.nav.chapters[0].title}</span>
      </div>
      <a class="paper-ref-pill mono" href={PUBLICATION.pdfPath} target="_blank" rel="noreferrer">
        📄 {t.nav.paperBadgePrefix} {t.nav.chapters[0].paperRef} ↗
      </a>
    </div>
  </div>

  <div class="chapter-body">
  <!-- Distinctive Observatory Indigo Monograph Hero Band -->
  <div class="hero-monograph">
    <span class="hero-kicker">{t.hero.kicker}</span>
    <h1 class="hero-title">{data.paper.title}</h1>

    <!-- Interactive Author Anchors + Floating Popover Card (zero layout shift!) -->
    <div class="author-wrap">
      <p class="hero-authors" aria-label={lang === "es" ? "Autores del estudio" : "Study authors"}>
        {#each RESEARCHERS as author, idx}
          <a
            href="#author-{author.id}"
            class="author-anchor"
            class:active={selectedAuthorId === author.id}
            aria-expanded={selectedAuthorId === author.id}
            onclick={(e) => toggleAuthor(e, author.id)}
          >{author.name}{#if author.corresponding}<sup>*</sup>{/if}</a>{#if idx < RESEARCHERS.length - 1}<span class="author-sep">, </span>{/if}
        {/each}
        <span class="sep">·</span>
        <span class="journal-meta">
          {#if PUBLICATION.status === "published" && PUBLICATION.journalUrl}
            <a href={PUBLICATION.journalUrl} target="_blank" rel="noreferrer">
              {t.nav.readJournal} <em>{PUBLICATION.targetJournal}</em>
            </a>
          {:else}
            {t.nav.targetJournal} <em>{PUBLICATION.targetJournal}</em>
          {/if}
        </span>
      </p>

      {#if selectedAuthor}
        <button
          type="button"
          class="author-backdrop"
          aria-label={lang === "es" ? "Cerrar ficha" : "Close researcher card"}
          tabindex="-1"
          onclick={() => (selectedAuthorId = null)}
        ></button>
        <div class="author-popover" role="dialog" aria-label={selectedAuthor.name}>
          <div class="author-card-head">
            <div>
              <strong>{selectedAuthor.name}</strong>
              {#if selectedAuthor.corresponding}
                <span class="corr-tag">{lang === "es" ? "Autor de correspondencia" : "Corresponding author"}</span>
              {/if}
              <div class="author-affil">
                {pick(selectedAuthor.department, lang)} · {selectedAuthor.institution} ({selectedAuthor.location})
              </div>
            </div>
            <button
              type="button"
              class="author-close"
              aria-label={lang === "es" ? "Cerrar ficha" : "Close researcher card"}
              onclick={() => (selectedAuthorId = null)}
            >
              ✕
            </button>
          </div>

          <p class="author-contrib">{pick(selectedAuthor.contribution, lang)}</p>

          <div class="author-links">
            <a class="author-link-btn" href="mailto:{selectedAuthor.email}">
              ✉ {selectedAuthor.email}
            </a>
            <button type="button" class="author-link-btn" onclick={() => copyAuthorEmail(selectedAuthor.email)}>
              {copiedEmail === selectedAuthor.email
                ? lang === "es"
                  ? "✓ Correo copiado"
                  : "✓ Email copied"
                : lang === "es"
                  ? "📋 Copiar correo"
                  : "📋 Copy email"}
            </button>
            <a class="author-link-btn orcid" href={selectedAuthor.orcidUrl} target="_blank" rel="noreferrer">
              <span class="orcid-dot">iD</span> ORCID {selectedAuthor.orcid} ↗
            </a>
            <a class="author-link-btn linkedin" href={researcherLinkedinHref(selectedAuthor)} target="_blank" rel="noreferrer">
              <span class="li-dot">in</span>
              {selectedAuthor.linkedinUrl
                ? "LinkedIn ↗"
                : lang === "es"
                  ? "Buscar en LinkedIn ↗"
                  : "Find on LinkedIn ↗"}
            </a>
          </div>
        </div>
      {/if}
    </div>

    <p class="hero-hook">{t.hero.headlineHook}</p>
    <p class="hero-lead">{t.hero.subtitle}</p>

    <div class="btn-row hero-actions">
      <a class="hero-btn primary" href={PUBLICATION.pdfPath} download={data.paper.pdfFilename}>
        ↓ {t.nav.downloadPdf}
      </a>
      <button type="button" class="hero-btn" onclick={() => (citeOpen = true)}>
        ❝ {t.nav.citeUs}
      </button>
      {#if PUBLICATION.status === "published" && PUBLICATION.journalUrl}
        <a class="hero-btn" href={PUBLICATION.journalUrl} target="_blank" rel="noreferrer">
          {t.nav.readJournal} {PUBLICATION.targetJournal} ↗
        </a>
      {/if}
      <a class="hero-btn accent" href="#ch1">
        {lang === "es" ? "Seguir una solicitud ↓" : "Follow a sample request ↓"}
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

  <!-- Paper-to-Interactive Connection Map ("Connect the Dots") -->
  <div class="panel map-panel">
    <h2 class="panel-heading">{t.hero.mapHeading}</h2>
    <p class="panel-sub">{t.hero.mapLead}</p>
    <div class="grid-3 map-grid">
      {#each t.hero.mapCards as card}
        <a class="map-card" href="#{card.id}">
          <div class="map-card-top">
            <span class="map-num mono">{card.num}</span>
            <span class="map-arrow" aria-hidden="true">→</span>
          </div>
          <strong class="map-title">{card.title}</strong>
          <p class="map-desc">{card.whatYouDo}</p>
          <span class="map-paper-tag mono">📄 {card.paperRef}</span>
        </a>
      {/each}
    </div>
  </div>

  <!-- Interactive Two Traps Balance Slider -->
  <div class="panel traps-panel" data-trap={activeTrap.id}>
    <div class="traps-head-row">
      <div>
        <h2 class="panel-heading">{t.hero.trapsHeading}</h2>
        <p class="panel-sub">{t.hero.trapsLead}</p>
      </div>
      <span class="trap-hint mono">{t.hero.trapsSliderHint}</span>
    </div>

    <div class="trap-slider-shell" data-trap={activeTrap.id}>
      <div class="trap-track-wrap">
        <div class="trap-gradient-bar" aria-hidden="true">
          <span class="trap-dot left" class:active={trapIndex === 0}></span>
          <span class="trap-dot center" class:active={trapIndex === 1}></span>
          <span class="trap-dot right" class:active={trapIndex === 2}></span>
        </div>
        <input
          type="range"
          min="0"
          max="2"
          step="1"
          bind:value={trapIndex}
          class="trap-range"
          aria-label={t.hero.trapsHeading}
          aria-valuetext={activeTrap.label}
        />
      </div>

      <div class="trap-stops" role="group" aria-label={t.hero.trapsHeading}>
        {#each t.hero.traps as trap, idx}
          <button
            type="button"
            class="trap-stop"
            class:active={trapIndex === idx}
            class:panic={idx === 0}
            class:balanced={idx === 1}
            class:complacency={idx === 2}
            aria-pressed={trapIndex === idx}
            onclick={() => (trapIndex = idx)}
          >
            <span class="stop-dot" aria-hidden="true"></span>
            <span>{trap.label}</span>
          </button>
        {/each}
      </div>
    </div>

    <div class="trap-stage" data-trap={activeTrap.id}>
      <div class="trap-quote-col">
        <span class="trap-badge" data-trap={activeTrap.id}>
          {activeTrap.visualBadge}
        </span>
        <blockquote class="trap-quote">{activeTrap.claim}</blockquote>
        <p class="trap-takeaway">{activeTrap.takeaway}</p>
      </div>
      <div class="trap-metric-col" data-trap={activeTrap.id}>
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
  </div>

  <CiteModal open={citeOpen} paper={data.paper} {lang} onClose={() => (citeOpen = false)} />
</section>

<style>
  .hero-chapter {
    padding-top: 0;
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

  .author-wrap {
    position: relative;
    margin-bottom: 18px;
  }

  .hero-authors {
    font-size: 0.95rem;
    color: #cbd5e1;
    margin: 0;
    line-height: 1.6;
  }

  .author-anchor {
    position: relative;
    z-index: 26;
    color: #e2e8f0;
    text-decoration: underline;
    text-decoration-color: rgba(56, 189, 248, 0.55);
    text-decoration-style: dotted;
    text-underline-offset: 4px;
    font-weight: 600;
    transition: color 140ms ease, text-decoration-color 140ms ease;
  }

  .author-anchor:hover,
  .author-anchor.active {
    color: #38bdf8;
    text-decoration-style: solid;
    text-decoration-color: #38bdf8;
  }

  .author-sep {
    margin-right: 4px;
  }

  .sep {
    margin: 0 8px;
    opacity: 0.55;
  }

  .journal-meta {
    color: #94a3b8;
  }

  .journal-meta a {
    color: #7dd3fc;
  }

  .author-backdrop {
    position: fixed;
    inset: 0;
    z-index: 25;
    border: 0;
    padding: 0;
    background: transparent;
    cursor: default;
  }

  .author-popover {
    position: absolute;
    left: 0;
    top: calc(100% + 10px);
    z-index: 30;
    width: min(560px, 100%);
    background: #0f172a;
    border: 1.5px solid rgba(56, 189, 248, 0.55);
    border-radius: 12px;
    padding: 15px 17px;
    box-shadow: 0 18px 42px rgba(2, 6, 23, 0.55);
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .author-card-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 10px;
  }

  .author-card-head strong {
    font-size: 1rem;
    color: #ffffff;
  }

  .corr-tag {
    display: inline-block;
    margin-left: 8px;
    padding: 2px 8px;
    border-radius: 999px;
    background: rgba(56, 189, 248, 0.2);
    color: #7dd3fc;
    font-size: 0.7rem;
    font-weight: 700;
  }

  .author-affil {
    font-size: 0.82rem;
    color: #cbd5e1;
    margin-top: 2px;
  }

  .author-close {
    border: 1px solid rgba(148, 163, 184, 0.35);
    background: transparent;
    color: #cbd5e1;
    border-radius: 6px;
    width: 28px;
    height: 28px;
    cursor: pointer;
  }

  .author-close:hover {
    background: rgba(255, 255, 255, 0.14);
    color: #ffffff;
  }

  .author-contrib {
    margin: 0;
    font-size: 0.85rem;
    color: #e2e8f0;
  }

  .author-links {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }

  .author-link-btn {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 11px;
    border-radius: 7px;
    border: 1px solid rgba(148, 163, 184, 0.34);
    background: rgba(15, 23, 42, 0.55);
    color: #f8fafc;
    font-size: 0.8rem;
    font-weight: 600;
    text-decoration: none;
    cursor: pointer;
  }

  .author-link-btn:hover {
    background: rgba(255, 255, 255, 0.16);
    color: #ffffff;
  }

  .orcid-dot {
    display: inline-grid;
    place-items: center;
    width: 18px;
    height: 18px;
    border-radius: 50%;
    background: #a6ce39;
    color: #0b1220;
    font-size: 0.68rem;
    font-weight: 900;
  }

  .li-dot {
    display: inline-grid;
    place-items: center;
    width: 18px;
    height: 18px;
    border-radius: 4px;
    background: #0a66c2;
    color: #ffffff;
    font-size: 0.7rem;
    font-weight: 900;
  }

  .hero-hook {
    font-size: clamp(1.08rem, 1.65vw, 1.28rem);
    font-weight: 700;
    color: #e0f2fe;
    max-width: 66ch;
    margin: 0 0 12px;
    line-height: 1.4;
  }

  .hero-lead {
    font-size: clamp(0.95rem, 1.25vw, 1.04rem);
    color: #cbd5e1;
    max-width: 70ch;
    margin: 0 0 22px;
  }

  .map-card {
    display: flex;
    flex-direction: column;
    gap: 7px;
    padding: 15px;
    border-radius: var(--radius-sm);
    background: var(--paper);
    border: 1px solid var(--line);
    text-decoration: none;
    color: var(--ink);
    transition: border-color 150ms ease, transform 130ms ease, background 150ms ease;
  }

  .map-card:hover {
    border-color: var(--teal);
    background: var(--surface);
    transform: translateY(-2px);
    color: var(--ink-strong);
  }

  .map-card-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .map-num {
    display: inline-grid;
    place-items: center;
    padding: 2px 8px;
    border-radius: 5px;
    background: var(--topbar-bg);
    color: #38bdf8;
    font-size: 0.74rem;
    font-weight: 800;
  }

  .map-arrow {
    color: var(--teal);
    font-weight: 800;
  }

  .map-title {
    font-family: "Iowan Old Style", Georgia, serif;
    font-size: 1.02rem;
    color: var(--ink-strong);
    line-height: 1.25;
  }

  .map-desc {
    margin: 0;
    font-size: 0.84rem;
    color: var(--muted);
    flex: 1;
  }

  .map-paper-tag {
    font-size: 0.72rem;
    color: var(--teal);
    background: var(--teal-soft);
    border: 1px solid #c7d2fe;
    border-radius: 5px;
    padding: 4px 8px;
    line-height: 1.3;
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

  .traps-head-row {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 12px;
    flex-wrap: wrap;
    margin-bottom: 14px;
  }

  .traps-head-row .panel-sub {
    margin-bottom: 0;
  }

  .trap-hint {
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.03em;
    color: var(--muted);
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: 999px;
    padding: 5px 11px;
    white-space: normal;
  }

  .trap-slider-shell {
    --zone-accent: #0f766e;
    --zone-ring: rgba(15, 118, 110, 0.25);
    padding: 14px 16px 12px;
    margin-bottom: 16px;
    border-radius: var(--radius-sm);
    background: var(--paper);
    border: 1px solid var(--line);
  }

  .trap-slider-shell[data-trap="panic"] {
    --zone-accent: #dc2626;
    --zone-ring: rgba(220, 38, 38, 0.28);
  }

  .trap-slider-shell[data-trap="balanced"] {
    --zone-accent: #0f766e;
    --zone-ring: rgba(15, 118, 110, 0.28);
  }

  .trap-slider-shell[data-trap="complacency"] {
    --zone-accent: #d97706;
    --zone-ring: rgba(217, 119, 6, 0.28);
  }

  .trap-track-wrap {
    position: relative;
    height: 36px;
    display: flex;
    align-items: center;
    margin: 0 10px 10px;
  }

  .trap-gradient-bar {
    position: relative;
    width: 100%;
    height: 10px;
    border-radius: 999px;
    background: linear-gradient(
      90deg,
      #dc2626 0%,
      #ef4444 18%,
      #0d9488 50%,
      #f59e0b 82%,
      #d97706 100%
    );
    box-shadow: inset 0 1px 2px rgba(15, 23, 42, 0.18);
  }

  .trap-dot {
    position: absolute;
    top: 50%;
    width: 14px;
    height: 14px;
    border-radius: 50%;
    background: #ffffff;
    border: 2.5px solid rgba(15, 23, 42, 0.35);
    transform: translate(-50%, -50%);
    transition: transform 160ms ease, border-color 160ms ease;
  }

  .trap-dot.left {
    left: 0%;
    border-color: #dc2626;
  }

  .trap-dot.center {
    left: 50%;
    border-color: #0f766e;
  }

  .trap-dot.right {
    left: 100%;
    border-color: #d97706;
  }

  .trap-dot.active {
    transform: translate(-50%, -50%) scale(1.15);
  }

  .trap-range {
    position: absolute;
    inset: 0;
    width: 100%;
    margin: 0;
    background: transparent;
    -webkit-appearance: none;
    appearance: none;
    cursor: grab;
    z-index: 2;
  }

  .trap-range:active {
    cursor: grabbing;
  }

  .trap-range::-webkit-slider-runnable-track {
    height: 10px;
    background: transparent;
  }

  .trap-range::-webkit-slider-thumb {
    -webkit-appearance: none;
    appearance: none;
    width: 30px;
    height: 30px;
    margin-top: -10px;
    border-radius: 50%;
    background: #ffffff;
    border: 4px solid var(--zone-accent);
    box-shadow:
      0 0 0 5px var(--zone-ring),
      0 4px 10px rgba(15, 23, 42, 0.25);
    transition: border-color 180ms ease, box-shadow 180ms ease, transform 140ms ease;
  }

  .trap-range::-webkit-slider-thumb:hover {
    transform: scale(1.08);
  }

  .trap-range::-moz-range-track {
    height: 10px;
    background: transparent;
  }

  .trap-range::-moz-range-thumb {
    width: 24px;
    height: 24px;
    border-radius: 50%;
    background: #ffffff;
    border: 4px solid var(--zone-accent);
    box-shadow:
      0 0 0 5px var(--zone-ring),
      0 4px 10px rgba(15, 23, 42, 0.25);
    transition: border-color 180ms ease, box-shadow 180ms ease, transform 140ms ease;
  }

  .trap-stops {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 8px;
  }

  @media (max-width: 680px) {
    .trap-stops {
      grid-template-columns: 1fr;
    }
  }

  .trap-stop {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 7px;
    border: 1.5px solid transparent;
    background: transparent;
    color: var(--muted);
    border-radius: 8px;
    padding: 7px 10px;
    font-weight: 700;
    font-size: 0.84rem;
    cursor: pointer;
    transition: background 150ms ease, color 150ms ease, border-color 150ms ease;
  }

  .trap-stop:hover {
    background: var(--surface);
    color: var(--ink-strong);
  }

  .stop-dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    flex-shrink: 0;
  }

  .trap-stop.panic .stop-dot {
    background: #dc2626;
  }

  .trap-stop.balanced .stop-dot {
    background: #0f766e;
  }

  .trap-stop.complacency .stop-dot {
    background: #d97706;
  }

  .trap-stop.active.panic {
    background: #fef2f2;
    border-color: #fca5a5;
    color: #991b1b;
  }

  .trap-stop.active.balanced {
    background: #f0fdfa;
    border-color: #5eead4;
    color: #115e59;
  }

  .trap-stop.active.complacency {
    background: #fffbeb;
    border-color: #fcd34d;
    color: #92400e;
  }

  .trap-stage {
    display: grid;
    grid-template-columns: 1.45fr 1fr;
    gap: 18px;
    align-items: center;
    background: var(--paper);
    border: 1.5px solid var(--line);
    border-left-width: 5px;
    border-radius: var(--radius-sm);
    padding: 18px;
    transition: background 220ms ease, border-color 220ms ease;
  }

  .trap-stage[data-trap="panic"] {
    background: linear-gradient(135deg, #fff5f5 0%, #ffffff 100%);
    border-color: #fecaca;
    border-left-color: #dc2626;
  }

  .trap-stage[data-trap="balanced"] {
    background: linear-gradient(135deg, #f0fdfa 0%, #ffffff 100%);
    border-color: #99f6e4;
    border-left-color: #0f766e;
  }

  .trap-stage[data-trap="complacency"] {
    background: linear-gradient(135deg, #fffbeb 0%, #ffffff 100%);
    border-color: #fde68a;
    border-left-color: #d97706;
  }

  .trap-badge {
    display: inline-block;
    padding: 4px 10px;
    border-radius: 999px;
    font-size: 0.74rem;
    font-weight: 800;
    letter-spacing: 0.02em;
  }

  .trap-badge[data-trap="panic"] {
    background: #fee2e2;
    color: #991b1b;
    border: 1px solid #fca5a5;
  }

  .trap-badge[data-trap="balanced"] {
    background: #ccfbf1;
    color: #115e59;
    border: 1px solid #5eead4;
  }

  .trap-badge[data-trap="complacency"] {
    background: #fef3c7;
    color: #92400e;
    border: 1px solid #fcd34d;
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
    border: 1.5px solid var(--line);
    border-radius: var(--radius-sm);
    padding: 16px;
    text-align: center;
    transition: border-color 220ms ease;
  }

  .trap-metric-col[data-trap="panic"] {
    border-color: #fca5a5;
  }

  .trap-metric-col[data-trap="panic"] .trap-big {
    color: #b91c1c;
  }

  .trap-metric-col[data-trap="balanced"] {
    border-color: #5eead4;
  }

  .trap-metric-col[data-trap="balanced"] .trap-big {
    color: #0f766e;
  }

  .trap-metric-col[data-trap="complacency"] {
    border-color: #fcd34d;
  }

  .trap-metric-col[data-trap="complacency"] .trap-big {
    color: #b45309;
  }

  .trap-big {
    font-size: clamp(1.45rem, 2.5vw, 2.05rem);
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
  @media(max-width:640px) {
    .trap-hint, .map-desc { display:none; }
    .map-card { padding:12px; display:grid; grid-template-columns:auto 1fr; gap:4px 10px; align-items:center; }
    .map-arrow { display:none; }
    .map-paper-tag { grid-column:2; }
    .map-card-top,.map-title,.map-paper-tag { margin:0; }
    .map-grid { gap:8px; }
  }
</style>
