<script lang="ts">
  import { evidence, interval, errorText, scaleFor, threshold, type Result } from "../../lib/domain/evidence";

  let { rows, selected, target, cv = false, onselect }: {
    rows: Result[]; selected: string; target: string; cv?: boolean; onselect: (id: string) => void;
  } = $props();
  const scale = $derived(scaleFor(rows));
</script>

<div class="comparison" style:--mark={scale.position(threshold) + "%"}>
  <div class="line labels" aria-hidden="true">
    <span>{cv ? "Training scope" : "Chip and model"}</span>
    <span class="ticks"><span>{scale.min}</span><span class="cutoff">0.80</span><span>1</span></span>
    <span>R² [95% CI]</span>
    <span>Mean absolute error</span>
    <span>Evidence</span>
  </div>
  {#each rows as r (r.id)}
    {@const status = evidence(r.score)}
    <button type="button" class="line" aria-pressed={selected === r.id} onclick={() => onselect(r.id)}>
      <span class="identity"><strong>{r.label}</strong><small>{r.model}</small></span>
      {#if r.score.r2 != null && r.score.r2CiLow != null && r.score.r2CiHigh != null}
        <span class="axis" aria-hidden="true">
          <span class="interval" style:left={scale.position(r.score.r2CiLow) + "%"}
            style:width={scale.position(r.score.r2CiHigh) - scale.position(r.score.r2CiLow) + "%"}></span>
          <span class="dot" style:left={scale.position(r.score.r2) + "%"}></span>
        </span>
        <span><span class="mobile">R² </span><strong>{r.score.r2.toFixed(2)}</strong><small>{interval(r.score)}</small></span>
      {:else if r.score.r2 != null}
        <span class="axis" aria-hidden="true">
          <span class="dot point-only" style:left={scale.position(r.score.r2) + "%"}></span>
        </span>
        <span><span class="mobile">R² </span><strong>{r.score.r2.toFixed(2)}</strong><small>Point est. (n &lt; 5, no CI)</small></span>
      {:else}
        <small class="no-ci">No confidence interval</small><span>MAE only</span>
      {/if}
      <span><span class="mobile">MAE </span><strong>{errorText(target, r.score.mae)}</strong>
        <small>{r.configs == null ? "" : r.configs + " circuits · "}{r.jobs.toLocaleString("en-US")} jobs</small>
      </span>
      <span class="status" class:pass={status === "Meets target"} class:below={status === "Below target"}>{status}</span>
    </button>
  {/each}
  <p class="key">The full 95% confidence interval must reach R² ≥ 0.80. Open dots mark chips with fewer than 5 held-out circuits (point estimate only; no 95% CI). {#if target === "success"}Errors are in percentage points (pp).{/if}</p>
</div>

<style>
  .comparison { background:white; border:1px solid var(--line); border-radius:12px; overflow:hidden; container-type:inline-size; }
  .line { display:grid; grid-template-columns:1.4fr 1.8fr 1fr 1.1fr .85fr; align-items:center; gap:16px; padding:11px 18px; }
  .labels, .key, small { font-size:.81rem; color:var(--muted); }
  .labels { font-weight:600; background:#fafbfc; }
  .ticks { position:relative; display:flex; justify-content:space-between; }
  .cutoff { position:absolute; left:var(--mark); transform:translateX(-50%); color:#864307; }
  button.line { border:0; border-top:1px solid #e2e7eb; background:white; text-align:left; width:100%; color:var(--ink); font:inherit; font-size:.93rem; line-height:1.35; font-variant-numeric:tabular-nums; cursor:pointer; }
  button.line:hover { background:#f6f9fd; }
  button.line[aria-pressed=true] { background:#f1f7ff; box-shadow:inset 3px 0 #2a78d6; }
  button.line:focus-visible { outline:2px solid #1c5b9c; outline-offset:-3px; }
  .line > span { min-width:0; }
  small { display:block; margin-top:2px; }
  .axis { position:relative; height:34px; display:flex; align-items:center; background:linear-gradient(90deg, transparent var(--mark), #2a78d610 var(--mark)); }
  .axis::before { content:""; width:100%; height:1px; background:#d6dfe8; }
  .axis::after { content:""; position:absolute; left:var(--mark); height:100%; border-left:1px dashed #a65e17; }
  .dot,.interval { position:absolute; z-index:1; background:#246cb9; border-radius:3px; height:3px; }
  .dot { width:11px; height:11px; border-radius:50%; transform:translateX(-50%); }
  .dot.point-only { background:white; border:2.5px solid #246cb9; box-sizing:border-box; }
  .status { font-weight:600; font-size:.85rem; color:#566373; }
  .pass { color:#087363; }
  .below { color:#a5421b; }
  .key { padding:11px 18px; border-top:1px solid var(--line); line-height:1.5; }
  .mobile { display:none; margin-right:4px; }
  @container (max-width:780px) {
    .line { gap:9px; padding:10px 12px; grid-template-columns:1.3fr 1fr 1fr 1fr; }
    .labels, .no-ci { display:none; }
    .axis { grid-row:2; grid-column:1/-1; height:18px; }
    .mobile { display:inline; }
  }
  @container (max-width:590px) {
    .line { grid-template-columns:1fr 1fr; gap:6px; }
    .identity { grid-column:1/-1; }
    .axis { height:20px; }
    .status { grid-column:1/-1; }
    .key { padding:10px 12px; }
  }
</style>
