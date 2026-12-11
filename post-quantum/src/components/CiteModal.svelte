<script lang="ts">
  import { PUBLICATION } from "../lib/data/publication";
  import type { Lang, PaperMetadata } from "../lib/data/types";
  import { buildCitation, type CitationFormat } from "../lib/domain/citation";

  interface Props {
    open: boolean;
    paper: PaperMetadata;
    lang: Lang;
    onClose: () => void;
  }

  let { open, paper, lang, onClose }: Props = $props();

  let format = $state<CitationFormat>("bibtex");
  let copied = $state(false);

  const citationText = $derived(buildCitation(paper, format));

  const formats: Array<{ id: CitationFormat; label: string }> = [
    { id: "bibtex", label: "BibTeX" },
    { id: "apa", label: "APA 7" },
    { id: "ieee", label: "IEEE" },
    { id: "plain", label: "Plain" },
  ];

  async function copyCitation() {
    let ok = false;
    try {
      if (navigator.clipboard?.writeText) {
        await navigator.clipboard.writeText(citationText);
        ok = true;
      }
    } catch {
      ok = false;
    }
    if (!ok && typeof document !== "undefined") {
      try {
        const ta = document.createElement("textarea");
        ta.value = citationText;
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        ok = document.execCommand("copy");
        document.body.removeChild(ta);
      } catch {
        ok = false;
      }
    }
    copied = ok;
    if (ok) {
      setTimeout(() => (copied = false), 2200);
    }
  }

  function onKeydown(e: KeyboardEvent) {
    if (open && e.key === "Escape") {
      onClose();
    }
  }
</script>

<svelte:window onkeydown={onKeydown} />

{#if open}
  <button
    type="button"
    class="cite-backdrop"
    aria-label={lang === "es" ? "Cerrar ventana de cita" : "Close citation dialog"}
    onclick={onClose}
  ></button>

  <div
    class="cite-dialog"
    role="dialog"
    aria-modal="true"
    aria-label={lang === "es" ? "Citar este estudio" : "Cite this study"}
  >
    <div class="cite-head">
      <div>
        <span class="cite-kicker mono">{lang === "es" ? "REFERENCIA LISTA PARA COPIAR" : "READY-TO-COPY CITATION"}</span>
        <h3>{lang === "es" ? "Citar este estudio" : "Cite Us"}</h3>
      </div>
      <button
        type="button"
        class="cite-close"
        aria-label={lang === "es" ? "Cerrar" : "Close"}
        onclick={onClose}
      >
        ✕
      </button>
    </div>

    <p class="cite-note">
      {lang === "es"
        ? "El manuscrito está enviado a npj Quantum Information y su PDF está disponible públicamente en GitHub. Elige un formato y cópialo con un clic."
        : "The manuscript is submitted to npj Quantum Information with its PDF publicly hosted on GitHub. Pick a format and copy in one click."}
    </p>

    <div class="cite-tabs" role="tablist" aria-label="Citation format">
      {#each formats as f}
        <button
          type="button"
          role="tab"
          aria-selected={format === f.id}
          class="cite-tab"
          class:active={format === f.id}
          onclick={() => {
            format = f.id;
            copied = false;
          }}
        >
          {f.label}
        </button>
      {/each}
    </div>

    <textarea
      class="cite-box mono"
      readonly
      rows={format === "bibtex" ? 8 : 4}
      value={citationText}
      aria-label="Generated citation"
    ></textarea>

    <div class="cite-foot">
      <button type="button" class="btn btn-primary" onclick={copyCitation}>
        📋 {copied
          ? lang === "es"
            ? "¡Cita copiada!"
            : "Citation copied!"
          : lang === "es"
            ? `Copiar ${formats.find((x) => x.id === format)?.label}`
            : `Copy ${formats.find((x) => x.id === format)?.label}`}
      </button>

      <div class="cite-ext-links">
        <a href={PUBLICATION.githubPdfUrl} target="_blank" rel="noreferrer">
          {lang === "es" ? "PDF en GitHub ↗" : "PDF on GitHub ↗"}
        </a>
        <a href={PUBLICATION.zenodoUrl} target="_blank" rel="noreferrer">
          {lang === "es" ? "Dataset en Zenodo ↗" : "Zenodo Dataset ↗"}
        </a>
      </div>
    </div>
  </div>
{/if}

<style>
  .cite-backdrop {
    position: fixed;
    inset: 0;
    z-index: 80;
    border: 0;
    padding: 0;
    background: rgba(11, 18, 32, 0.62);
    backdrop-filter: blur(4px);
    cursor: default;
  }

  .cite-dialog {
    position: fixed;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    z-index: 85;
    width: min(640px, calc(100vw - 28px));
    max-height: calc(100vh - 36px);
    overflow-y: auto;
    background: var(--surface);
    color: var(--ink);
    border: 1.5px solid var(--line-strong);
    border-top: 3px solid var(--teal);
    border-radius: 14px;
    padding: 20px 22px;
    box-shadow: 0 24px 60px rgba(2, 6, 23, 0.45);
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .cite-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 12px;
  }

  .cite-kicker {
    display: block;
    font-size: 0.7rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    color: var(--teal);
    margin-bottom: 3px;
  }

  .cite-head h3 {
    font-size: 1.35rem;
  }

  .cite-close {
    width: 30px;
    height: 30px;
    border-radius: 7px;
    border: 1px solid var(--line-strong);
    background: var(--paper);
    color: var(--ink);
    cursor: pointer;
    font-weight: 700;
  }

  .cite-close:hover {
    background: var(--surface-tint);
  }

  .cite-note {
    margin: 0;
    font-size: 0.87rem;
    color: var(--muted);
  }

  .cite-tabs {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }

  .cite-tab {
    padding: 6px 13px;
    border-radius: 7px;
    border: 1px solid var(--line-strong);
    background: var(--paper);
    color: var(--ink);
    font-size: 0.82rem;
    font-weight: 700;
    cursor: pointer;
  }

  .cite-tab.active {
    background: var(--topbar-bg);
    border-color: var(--topbar-bg);
    color: #ffffff;
  }

  .cite-box {
    width: 100%;
    border: 1px solid var(--line-strong);
    border-radius: 9px;
    padding: 11px 13px;
    font-size: 0.79rem;
    line-height: 1.48;
    background: #0f172a;
    color: #e2e8f0;
    resize: vertical;
  }

  .cite-foot {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    flex-wrap: wrap;
  }

  .cite-ext-links {
    display: flex;
    gap: 14px;
    font-size: 0.82rem;
    font-weight: 600;
  }
</style>
