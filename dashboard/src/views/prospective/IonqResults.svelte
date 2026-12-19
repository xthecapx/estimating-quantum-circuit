<script lang="ts">
  import EChart from "../../lib/charts/EChart.svelte";
  import type { IonqValidation } from "../../lib/data/types";
  import { ionqChart, ionqGroups } from "../../lib/domain/ionq";
  import { TARGET_LABELS } from "./model";

  let { data, target }: { data: IonqValidation; target: string } = $props();
  const groups = $derived(ionqGroups(data, target));
</script>

<article aria-label="IonQ scaling and transfer">
  <p class="eyebrow">Separate study · circuit footprint only</p>
  <h3>How well does the Enterprise model transfer to Forte-1?</h3>
  <p>We trained on {data.training} Forte-Enterprise-1 circuits spanning 2–36 qubits.
    {groups[0].points.length} of {data.planned} prospective validation results are available.
    The eight Forte-1 measurements predate the fit and cover 2–10 qubits. Device and date both changed.</p>
  {#if target === "success_adj"}
    <p>Choose success rate, Hellinger fidelity, TVD or DSR to see the frozen IonQ predictions.</p>
  {:else}
    <div class="key">
      <strong>{TARGET_LABELS[target]}</strong>
      <span>Predicted</span><span>Observed</span>
    </div>
    <div class="panels">
      {#each groups as group}
        <div class="panel">
          <h4>{group.title}</h4>
          {#if group.mae !== null}
            <p>{group.points.length} of {group.planned} circuits · MAE {group.mae.toFixed(3)}</p>
            <EChart option={ionqChart(group.points, target)} replace label={group.title + " predicted and observed " + TARGET_LABELS[target]}
              style={`height:${group.points.length * 36 + 38}px;width:100%`} />
          {:else}
            <p>Awaiting recovered measurements.</p>
          {/if}
        </div>
      {/each}
    </div>
    <p>Both Forte-1 groups are retrospective. Known circuits repeat Enterprise training programs on the unseen chip.
      Each observation uses 100 shots. The quality measure above applies to this study independently of the chip and model filters.</p>
    <details>
      <summary>Values by circuit{target === "success" ? " and 99% Wilson intervals" : ""}</summary>
      {#each groups as group}
        {#if group.points.length}
          <h4>{group.title}</h4>
          {#each group.points as p}
            <p>{p.config} · predicted {p.predicted[target].toFixed(3)} · observed {p.observed[target].toFixed(3)}
              {#if target === "success" && p.successInterval}
                [{p.successInterval[0].toFixed(3)}, {p.successInterval[1].toFixed(3)}]
              {/if}
            </p>
          {/each}
        {/if}
      {/each}
    </details>
  {/if}
</article>

<style>
  article { display: grid; gap: 10px; min-width: 0; grid-template-columns: minmax(0,1fr); padding: 16px 18px; border: 1px solid var(--line); border-radius: 10px; background: white; }
  h3 { font-size: 1rem; }
  h4, summary { font-size: .88rem; margin: 6px 0; }
  summary { color: var(--teal); cursor: pointer; }
  p { color: var(--muted); font-size: .84rem; line-height: 1.5; }
  .key { display: flex; flex-wrap: wrap; gap: 12px; align-items: center; font-size: .83rem; }
  span::before { content: ""; display: inline-block; width: .75rem; height: .55rem; margin-right: .35rem; background: #387b9a; }
  span:last-child::before { background: #c44d16; }
  .panels { display: grid; grid-template-columns: repeat(auto-fit,minmax(min(100%,290px),1fr)); gap: 16px; }
  .panel { min-width: 0; border-top: 1px solid var(--line); padding-top: 4px; }
</style>
