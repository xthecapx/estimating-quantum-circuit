<script lang="ts">
  import type { Lang, PublishedStudy } from "../lib/data/types";
  import { PUBLISHED_STUDIES } from "../lib/data/curated";
  import { matchesStudy } from "../lib/domain/scale";
  import { dict } from "../lib/i18n";

  let { lang }: { lang: Lang } = $props();
  const t = $derived(dict(lang).ch4);
  const es = $derived(lang === "es");
  const filters = ["All", "QFT", "Phase Estimation", "Shor", "Grover"] as const;
  type Filter = typeof filters[number];
  const label = (key: Filter) => key === "All" ? t.filterAll :
    key === "Phase Estimation" ? es ? "Estimación de fase" : "Phase estimation" : key;

  let filter = $state<Filter>("All");
  let query = $state("");
  const matches = $derived(PUBLISHED_STUDIES.filter(study => matchesStudy(study, query)));
  const byAlgorithm = (key: Filter) => matches.filter(study => key === "All" || study.algorithm === key);
  const visible = $derived(byAlgorithm(filter));
  const filtered = $derived(filter !== "All" || query.length > 0);

  // Show a first answer in every new result set. Readers can open several to compare.
  let expanded = $derived(visible.slice(0, 1).map(study => study.id));
  const allOpen = $derived(visible.length > 0 && expanded.length === visible.length);
  function toggle(study: PublishedStudy) {
    expanded = expanded.includes(study.id)
      ? expanded.filter(id => id !== study.id) : [...expanded, study.id];
  }
</script>

<div class="tools">
  <div class="btn-row" role="group" aria-label={es ? "Filtrar por algoritmo" : "Filter by algorithm"}>
    {#each filters as key}
      <button type="button" class="btn btn-chip" class:active={filter === key}
        aria-pressed={filter === key} onclick={() => filter = key}>
        {label(key)} <span class="count mono">{byAlgorithm(key).length}</span>
      </button>
    {/each}
  </div>
  <label class="search">
    <svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
      <circle cx="8" cy="8" r="6" /><path d="M12.5 12.5L18 18" />
    </svg>
    <input type="search" aria-label={t.search} placeholder={t.placeholder} bind:value={query} />
  </label>
</div>

<div class="results">
  <span role="status" aria-live="polite">{visible.length} {es ? "de" : "of"} {PUBLISHED_STUDIES.length} {es ? "estudios" : "studies"}</span>
  {#if filtered}
    <button type="button" onclick={() => { filter = "All"; query = ""; }}>{t.clear}</button>
  {/if}
  {#if visible.length > 0}
    <button type="button" class="expand" onclick={() => expanded = allOpen ? [] : visible.map(study => study.id)}>
      {allOpen ? t.collapse : t.expand}
    </button>
  {/if}
</div>

<div class="questions">
  {#each visible as study (study.id)}
    {@const open = expanded.includes(study.id)}
    <article class:open>
      <h4>
        <button type="button" class="question" aria-expanded={open} aria-controls={"answer-" + study.id}
          onclick={() => toggle(study)}>
          <span class="topic">{label(study.algorithm)}</span>
          <span class="title">{study.question[lang]}</span>
          <span class="meta">{study.authors} ({study.year})
            {#if study.preprint}<span class="preprint">{t.preprint}</span>{/if}
          </span>
          <svg width="20" height="20" viewBox="0 0 20 20" stroke="currentColor" stroke-width="1.7" aria-hidden="true">
            <path d="M3 10h14" />{#if !open}<path d="M10 3v14" />{/if}
          </svg>
        </button>
      </h4>
      <div class="answer" id={"answer-" + study.id} hidden={!open}>
        <div class="findings">
          <div><strong>{t.result}</strong><p>{study.result[lang]}</p></div>
          <div><strong>{t.method}</strong><p>{study.technique[lang]}</p></div>
        </div>
        <p class="meaning"><strong>{t.meaning}</strong> {study.meaning[lang]}</p>
        <div class="source">
          <span>{study.processor[lang]}</span>
          <a href={study.url} target="_blank" rel="noreferrer">[{study.reference}] {study.authors} ↗</a>
        </div>
      </div>
    </article>
  {:else}
    <p class="empty">{t.empty}</p>
  {/each}
</div>

<style>
  .tools, .results, .source, .meta { display:flex; flex-wrap:wrap; align-items:center; gap:8px 14px; }
  .tools, .source { justify-content:space-between; }
  .tools .btn-row { gap:6px; }
  .btn { padding:6px 10px; }
  .count { font-size:.74rem; opacity:.82; }
  .search { flex:1; max-width:320px; min-width:min(232px,100%); position:relative; color:var(--muted); }
  .search svg { position:absolute; top:50%; left:10px; transform:translateY(-50%); }
  input { width:100%; color:var(--ink); border:1px solid var(--line-strong); border-radius:7px; padding:7px 9px 7px 34px; font-size:.86rem; }
  input::placeholder { color:var(--muted); }
  .results { margin:5px 0; color:var(--muted); font-size:.82rem; }
  .results button { border:0; background:none; color:var(--teal); font-weight:650; cursor:pointer; padding:8px 0; }
  .expand { margin-left:auto; }
  .results button:hover, .question:hover .title { text-decoration:underline; text-underline-offset:3px; }
  .questions { border-block:1px solid var(--line); }
  article + article { border-top:1px solid var(--line); }
  .open { background:#f7f9ff; box-shadow:inset 3px 0 var(--teal); }
  h4, p { margin:0; }
  .question { width:100%; display:grid; grid-template-columns:112px 1fr auto 20px; gap:12px; align-items:center; text-align:left; background:none; border:0; color:var(--ink); padding:16px; cursor:pointer; line-height:1.35; }
  .question:hover { background:#2546d807; }
  .topic, .question svg { color:var(--teal); }
  .topic { font-size:.81rem; }
  .title { font:700 1.04rem/1.35 Georgia,serif; color:var(--ink-strong); }
  .meta, .source { font-size:.78rem; color:var(--muted); font-weight:550; gap:4px 8px; }
  .preprint { color:#8c4b04; background:var(--trust-soft); border:1px solid #ebd09d; border-radius:4px; font-size:.71rem; padding:2px 5px; }
  .answer { padding:0 22px 14px; font-size:.88rem; line-height:1.52; color:var(--muted); }
  .findings { display:grid; grid-template-columns:1fr 1fr; gap:24px; border-top:1px solid var(--line); padding:13px 0; }
  .answer strong { display:block; margin-bottom:4px; color:var(--ink); }
  .meaning { background:var(--teal-soft); padding:10px 14px; border-radius:7px; color:var(--ink); }
  .meaning strong { display:inline; color:var(--teal); margin-right:6px; }
  .source { margin-top:10px; }
  .empty { padding:24px; text-align:center; color:var(--muted); }
  @media(max-width:960px) {
    .question { grid-template-columns:1fr 20px; gap:5px 10px; padding:12px; }
    .question svg { grid-area:1/2/4/3; }
    .search { max-width:none; }
    input { font-size:1rem; }
    .answer { padding:0 12px 12px; }
  }
  @media(max-width:680px) {
    .findings { grid-template-columns:1fr; gap:10px; }
    .title { font-size:1rem; }
    .btn { padding:6px 9px; font-size:.78rem; }
    .results { gap:0 10px; }
    .results button { min-height:42px; }
  }
</style>
