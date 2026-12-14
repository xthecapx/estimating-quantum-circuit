<script lang="ts">
  import { onMount } from "svelte";
  import Chapter0Hero from "./chapters/Chapter0Hero.svelte";
  import Chapter1Simulator from "./chapters/Chapter1Simulator.svelte";
  import Chapter2Decay from "./chapters/Chapter2Decay.svelte";
  import Chapter3Shor from "./chapters/Chapter3Shor.svelte";
  import Chapter4Gap from "./chapters/Chapter4Gap.svelte";
  import Chapter5Mosca from "./chapters/Chapter5Mosca.svelte";
  import Chapter6Proof from "./chapters/Chapter6Proof.svelte";
  import { loadPaperData } from "./lib/data/load";
  import { PUBLICATION } from "./lib/data/publication";
  import type { PaperData } from "./lib/data/types";
  import { dict } from "./lib/i18n";
  import { appStore, type AppState } from "./lib/state/store";

  let appState = $state<AppState>(appStore.getState());
  let data = $state<PaperData | null>(null);
  let error = $state<string | null>(null);
  let scrollPct = $state(0);
  let proof = $state<Chapter6Proof>();
  let activeChapter = $state("ch0");
  let sectionProgress = $state<number[]>([0, 0, 0, 0, 0, 0, 0]);

  const t = $derived(dict(appState.lang));
  const chapterIds = ["ch0", "ch1", "ch2", "ch3", "ch4", "ch5", "ch6"];

  function jumpToChapter(id: string) {
    const el = document.getElementById(id);
    if (el) {
      el.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }

  function toggleLang() {
    appState.setLang(appState.lang === "en" ? "es" : "en");
  }

  onMount(() => {
    const unsub = appStore.subscribe((next) => {
      appState = next;
    });

    document.documentElement.lang = appState.lang;

    let onScroll = () => {};

    onScroll = () => {
      const doc = document.documentElement;
      const max = Math.max(0, doc.scrollHeight - window.innerHeight);
      const y = window.scrollY;
      const atBottom = max > 20 && y >= max - 2;
      scrollPct = atBottom ? 100 : max > 20 ? Math.min(100, Math.max(0, (y / max) * 100)) : 0;

      const nextProg = chapterIds.map((id, idx) => {
        const el = document.getElementById(id);
        if (!el) return 0;
        if (atBottom) return 1;
        const rect = el.getBoundingClientRect();
        const elTop = rect.top + y;
        if (idx === chapterIds.length - 1) {
          const startY = Math.max(0, Math.min(elTop - window.innerHeight * 0.4, max - 1));
          return Math.max(0, Math.min(1, (y - startY) / Math.max(1, max - startY)));
        }
        const elEnd = Math.min(elTop + rect.height, max);
        const span = Math.max(1, elEnd - elTop);
        return Math.max(0, Math.min(1, (y - elTop) / span));
      });
      sectionProgress = nextProg;

      if (atBottom) {
        activeChapter = chapterIds[chapterIds.length - 1];
      } else {
        let current = "ch0";
        for (const id of chapterIds) {
          const el = document.getElementById(id);
          if (el && el.getBoundingClientRect().top <= 72) {
            current = id;
          }
        }
        activeChapter = current;
      }
    };

    loadPaperData()
      .then((loaded) => {
        data = loaded;
        document.title = `${loaded.paper.shortTitle} · Post-Quantum Guide`;
        requestAnimationFrame(() => {
          // A link to a chapter or table can arrive before the paper data renders.
          const anchor = window.location.hash.slice(1);
          if (anchor) document.getElementById(anchor)?.scrollIntoView({ behavior: "instant" });
          onScroll();
        });
      })
      .catch((err) => {
        error = err instanceof Error ? err.message : String(err);
      });

    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll, { passive: true });
    onScroll();

    return () => {
      unsub();
      window.removeEventListener("scroll", onScroll);
      window.removeEventListener("resize", onScroll);
    };
  });
</script>

<div class="book-layout">
  <!-- Slim Left Rail: Top Action Icons + Segmented Vertical Scrollbar + Bottom % Progress -->
  <aside class="spine-rail" aria-label={t.nav.spineAria}>
    <div class="rail-top">
      <a
        class="rail-icon-btn pdf"
        href={PUBLICATION.pdfPath}
        download="quantum-security-ground-truth.pdf"
        title={t.nav.downloadPdf}
        aria-label={t.nav.downloadPdf}
      >
        <svg viewBox="0 0 20 20" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
          <path d="M10 3v10m0 0l-4-4m4 4l4-4M4 16h12" stroke-linecap="round" stroke-linejoin="round" />
        </svg>
        <span class="rail-micro">PDF</span>
      </a>

      <button
        type="button"
        class="rail-icon-btn lang"
        onclick={toggleLang}
        title={t.nav.langSwitchAria}
        aria-label={t.nav.langSwitchAria}
      >
        <span class="lang-code mono">{appState.lang.toUpperCase()}</span>
        <span class="rail-micro">{appState.lang === "en" ? "→ES" : "→EN"}</span>
      </button>
    </div>

    <!-- Single Vertical Segmented Section Scrollbar -->
    <nav class="rail-segments" aria-label="Chapters">
      {#each t.nav.chapters as ch, idx}
        {@const isCurrent = activeChapter === ch.id}
        {@const fill = Math.round((sectionProgress[idx] ?? 0) * 100)}
        <a
          href="#{ch.id}"
          class="rail-seg"
          class:current={isCurrent}
          class:done={fill >= 99 && !isCurrent}
          aria-label="{ch.num} · {ch.title}"
          aria-current={isCurrent ? "location" : undefined}
          onclick={(e) => {
            e.preventDefault();
            jumpToChapter(ch.id);
          }}
        >
          <span class="seg-track" aria-hidden="true">
            <span class="seg-fill" style="height: {isCurrent ? Math.max(12, fill) : fill}%"></span>
          </span>
          <span class="seg-num mono">{ch.num}</span>
          <span class="seg-tooltip">
            <strong>{ch.num} · {ch.title}</strong>
            <span class="mono">{ch.paperRef}</span>
          </span>
        </a>
      {/each}
    </nav>

    <!-- Bottom Progress Only (no QPU job count clutter) -->
    <div class="rail-foot mono" aria-label="Reading progress">
      {Math.round(scrollPct)}%
    </div>
  </aside>

  <!-- Main Book Reading Page with Sticky Push Chapter Headers -->
  <main class="page-shell">
    {#if error}
      <div class="panel" style="margin-top: 32px;">
        <h2>Data load error</h2>
        <p class="mono">{error}</p>
      </div>
    {:else if !data}
      <div class="panel" style="margin-top: 32px;">
        <p class="mono">Loading 2,919 cloud QPU benchmark records…</p>
      </div>
    {:else}
      <Chapter0Hero {data} lang={appState.lang} />
      <Chapter1Simulator
        lang={appState.lang}
        selectedModule={appState.selectedModule}
        onSelectModule={appState.setSelectedModule}
      />
      <Chapter2Decay {data} lang={appState.lang} />
      <Chapter3Shor {data} lang={appState.lang} onInspect={(row) => proof?.inspect(row)} />
      <Chapter4Gap {data} lang={appState.lang} />
      <Chapter5Mosca
        lang={appState.lang}
        preset={appState.moscaPreset}
        controls={appState.mosca}
        onApplyPreset={appState.applyMoscaPreset}
        onUpdateControls={appState.updateMosca}
      />
      <Chapter6Proof bind:this={proof} {data} lang={appState.lang} />
    {/if}
  </main>
</div>
