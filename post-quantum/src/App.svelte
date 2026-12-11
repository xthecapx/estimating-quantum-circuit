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
  let activeChapter = $state("ch0");

  const t = $derived(dict(appState.lang));

  onMount(() => {
    const unsub = appStore.subscribe((next) => {
      appState = next;
    });

    document.documentElement.lang = appState.lang;

    loadPaperData()
      .then((loaded) => {
        data = loaded;
        document.title = `${loaded.paper.shortTitle} · Post-Quantum Guide`;
      })
      .catch((err) => {
        error = err instanceof Error ? err.message : String(err);
      });

    const onScroll = () => {
      const doc = document.documentElement;
      const max = doc.scrollHeight - window.innerHeight;
      scrollPct = max > 0 ? Math.min(100, Math.max(0, (window.scrollY / max) * 100)) : 0;

      const ids = ["ch0", "ch1", "ch2", "ch3", "ch4", "ch5", "ch6"];
      let current = "ch0";
      for (const id of ids) {
        const el = document.getElementById(id);
        if (el && el.getBoundingClientRect().top <= 130) {
          current = id;
        }
      }
      activeChapter = current;
    };

    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();

    return () => {
      unsub();
      window.removeEventListener("scroll", onScroll);
    };
  });
</script>

<header class="topbar">
  <div class="topbar-inner">
    <a class="brand" href="#ch0">
      <span class="brand-mark">◈</span>
      <span>{t.nav.brandTag}</span>
    </a>

    <nav class="chapter-nav" aria-label="Chapters">
      {#each t.nav.chapters as ch}
        <a
          class="chapter-link"
          class:active={activeChapter === ch.id}
          href="#{ch.id}"
          title={ch.title}
        >
          {ch.short}
        </a>
      {/each}
    </nav>

    <div class="topbar-actions">
      <a
        class="pdf-pill"
        href={PUBLICATION.pdfPath}
        download="quantum-security-ground-truth.pdf"
      >
        ↓ PDF
      </a>

      <div class="lang-toggle" role="group" aria-label={t.nav.langSwitchAria}>
        <button
          type="button"
          class="lang-btn"
          class:active={appState.lang === "en"}
          onclick={() => appState.setLang("en")}
        >
          EN
        </button>
        <button
          type="button"
          class="lang-btn"
          class:active={appState.lang === "es"}
          onclick={() => appState.setLang("es")}
        >
          ES
        </button>
      </div>
    </div>
  </div>
  <div class="progress-track" aria-hidden="true">
    <div class="progress-fill" style="width: {scrollPct}%"></div>
  </div>
</header>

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
    <Chapter3Shor {data} lang={appState.lang} />
    <Chapter4Gap {data} lang={appState.lang} />
    <Chapter5Mosca
      lang={appState.lang}
      preset={appState.moscaPreset}
      controls={appState.mosca}
      onApplyPreset={appState.applyMoscaPreset}
      onUpdateControls={appState.updateMosca}
    />
    <Chapter6Proof {data} lang={appState.lang} />
  {/if}
</main>
