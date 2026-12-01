<script lang="ts">
  import type { ProspectiveChoices } from "../../lib/state/dashboard";
  import { validationData } from "../../lib/data/load";
  import EChart from "../../lib/charts/EChart.svelte";
  import CardCarousel from "../../lib/ui/CardCarousel.svelte";
  import Select from "../../lib/ui/Select.svelte";
  import {
    CHIP_LABELS,
    GROUP_HELP,
    GROUP_LABELS,
    H1_THRESHOLD,
    REGIME_LABELS,
    TARGET_LABELS,
    VERDICT_LABELS,
    findScore,
    fmt,
    intervalChart,
    modelsFor,
    orderChips,
    parityChart,
    transferLabel,
    type ChipRun,
    type Group,
    type ScoreRow,
  } from "./model";

  let {
    reports,
    choices,
    onchange,
  }: {
    reports: Record<string, string>;
    choices: ProspectiveChoices;
    onchange: (v: ProspectiveChoices) => void;
  } = $props();

  const resource = $derived(validationData.watch(reports["current"]));
  const data = $derived($resource.data);

  const targets = ["success", "hellinger", "tvd", "dsr", "success_adj"] as const;
  const groups: Group[] = ["new", "anchor", "extrapolation"];

  const target = $derived(targets.includes(choices.target as never) ? choices.target : "success");
  const availableRegimes = $derived(
    [...new Set(data?.scores.filter(s => s.target === target).map(s => s.regime) ?? [])],
  );
  const regime = $derived(availableRegimes.includes(choices.regime as ScoreRow["regime"]) ? choices.regime as ScoreRow["regime"] : "circuit_only");
  const chips = $derived(orderChips(data?.chips ?? []));
  const chip = $derived(chips.find((c) => c.backend === choices.chip) ?? chips[0]);

  /** Headline rows: every chip × every model that predicted it, `new` group. */
  function rowsFor(group: ScoreRow["group"]) {
    if (!data) return [];
    return chips.flatMap((c) =>
      modelsFor(c, data!.scores.filter(s => s.target === target && s.regime === regime)).map((scope) => ({
        chip: c,
        scope,
        label: `${CHIP_LABELS[c.backend] ?? c.backend}\n${scope === c.backend ? "own model" : scope === "pooled" ? "pooled model" : scope === "provider_ibm" ? "IBM-only pool" : `${(CHIP_LABELS[scope] ?? scope).replace("IBM ", "")} model`}`,
        score: findScore(data!.scores, { backend: c.backend, scope, target, regime, group }),
      })),
    );
  }
  const newRows = $derived(rowsFor("all"));

  /** One headline number per chip: its default model on new circuits. */
  function headline(c: ChipRun) {
    if (!data) return undefined;
    const scope = modelsFor(c, data.scores.filter(s => s.target === target && s.regime === regime))[0];
    return { scope, score: findScore(data.scores, { backend: c.backend, scope, target, regime, group: "all" }) };
  }

  const chipModels = $derived(chip && data ? modelsFor(chip, data.scores.filter(s => s.target === target && s.regime === regime)) : []);
  const scatterScope = $derived(chipModels[0]);
  const scatterPoints = $derived(
    data && chip
      ? data.points.filter((p) => p.backend === chip.backend && p.scope === scatterScope && p.target === target && p.regime === regime)
      : [],
  );

  function change(v: Partial<ProspectiveChoices>) {
    onchange({ ...choices, ...v });
  }

  const verdictClass = (v?: string) => (v === "pass" ? "ok" : v === "fail" ? "bad" : "mid");
  const day = (iso?: string) => (iso ? iso.slice(0, 10) : "");
  const points = (mae?: number | null) => (mae == null || !Number.isFinite(mae) ? "—" : `${(mae * 100).toFixed(1)} points`);
  const chipBadge = (c: ChipRun): { text: string; warm: boolean } => {
    if (c.qpu === "unseen") return { text: "unseen QPU", warm: true };
    if (c.backend === "Forte-1") return { text: `7 train · ${c.jobs} test`, warm: true };
    if (c.backend === "Cepheus-1-108Q") return { text: `148 train · ${c.jobs} test`, warm: false };
    return { text: "seen QPU", warm: false };
  };
</script>

<section class="prospective" aria-label="Models in action">
  {#if $resource.error}
    <p role="alert">The held-out evaluation results could not be loaded. Reload to try again.</p>
  {:else if !reports["current"]}
    <p class="note">Held-out scores will appear after training the models on the current export.</p>
  {:else if !data}
    <p role="status">Loading held-out evaluation results…</p>
  {:else}
    <div class="lead">
      <p class="eyebrow">Models in action · unseen hardware runs</p>
      <h2>How well do the models predict runs never used in training?</h2>
      <p class="intro-text">
        Every score here uses reserved IBM, Rigetti and IonQ runs excluded from training so you can see the fitted models in action.
        To inspect how candidate models were split and graded during training, open <a class="inline-link" href="#section=estimation">Model training &amp; CV</a>.
      </p>
    </div>

    <div class="settings controls">
      <Select
        label="Quality metric"
        value={target}
        options={targets}
        format={(k) => TARGET_LABELS[k] ?? k}
        onchange={(t) => change({ target: t })}
      />
      <Select
        label="Model inputs"
        value={regime}
        options={availableRegimes}
        format={(r) => REGIME_LABELS[r] ?? r}
        onchange={(r) => change({ regime: r })}
      />
    </div>

    <CardCarousel label="Held-out accuracy per chip" itemLabels={chips.map((c) => CHIP_LABELS[c.backend] ?? c.backend)}>
      {#each chips as c (c.backend)}
        {@const h = headline(c)}
        {@const s = h?.score}
        {@const badge = chipBadge(c)}
        {@const smallSample = (s?.configs ?? 0) < 5}
        <div class="carousel-slide" role="none">
          <article class="tile" role="listitem">
            <p class="tile-chip">
              <span>{CHIP_LABELS[c.backend] ?? c.backend}</span>
              <span class="qpu" class:unseen={badge.warm}>{badge.text}</span>
            </p>
            {#if smallSample}
              <p class="tile-value">± {points(s?.mae)}</p>
              <p class="tile-sub">typical error · {transferLabel(c, h?.scope ?? "")}</p>
              <p class="tile-meta">
                R² {fmt(s?.r2)} <span class="dim">(too few circuits for CI)</span><br />
                {s?.configs ?? 0} circuits · {s?.jobs ?? 0} held-out jobs
              </p>
            {:else}
              <p class="tile-value">R² {fmt(s?.r2)}</p>
              <p class="tile-sub">MAE ± {points(s?.mae)} · {transferLabel(c, h?.scope ?? "")}</p>
              <p class="tile-meta">
                95% CI [{fmt(s?.r2CiLow)}, {fmt(s?.r2CiHigh)}]<br />
                {s?.configs ?? 0} circuits · {s?.jobs ?? 0} held-out jobs
              </p>
            {/if}
            <p class="tile-foot">
              <span class="verdict {verdictClass(s?.h1Verdict)}">
                {s ? VERDICT_LABELS[s.h1Verdict] : "—"}
              </span>
              <span>vs H1 ≥ {H1_THRESHOLD.toFixed(2)}</span>
            </p>
          </article>
        </div>
      {/each}
    </CardCarousel>

    <article class="card">
      <h3>Held-out runs on every chip and model</h3>
      <p class="note">
        Blue dots show held-out R² with 95% intervals. Orange diamonds show training cross-validation.
        Both scores come from the current model selection and fitting workflow.
      </p>
      <EChart
        option={intervalChart(newRows)}
        replace
        label="R² with 95% intervals for held-out runs, per chip and model"
        style={`height:${Math.max(240, 60 + newRows.length * 44)}px;width:100%`}
      />
      <div class="legend" aria-hidden="true">
        <span><i class="dot blue"></i>Held-out R² and 95% CI</span>
        <span><i class="diamond"></i>Training-data validation (reference)</span>
        <span><i class="rule"></i>H1 threshold</span>
      </div>
    </article>

    <article class="card">
      <h3>Known, new and larger circuits</h3>
      <p class="note">Circuit groups are determined separately for each model using its training configurations. Empty cells mean that group has no reserved measurements.</p>
      <div class="table-scroll">
        <table aria-label="Known, new and larger circuits">
          <thead>
            <tr>
              <th scope="col">Chip · model</th>
              {#each groups as g}<th scope="col" title={GROUP_HELP[g]}>{GROUP_LABELS[g]}</th>{/each}
              <th scope="col">All held-out runs</th><th scope="col">Training-data validation</th>
            </tr>
          </thead>
          <tbody>
            {#each chips as c (c.backend)}
              {#each modelsFor(c, data.scores.filter(s => s.target === target && s.regime === regime)) as scope (scope)}
                {@const ref = findScore(data.scores, { backend: c.backend, scope, target, regime, group: "all" })}
                <tr class:unseen-row={c.qpu === "unseen"}>
                  <th scope="row">
                    {CHIP_LABELS[c.backend] ?? c.backend}
                    <span class="sub">{transferLabel(c, scope)}</span>
                  </th>
                  {#each groups as g}
                    {@const s = findScore(data.scores, { backend: c.backend, scope, target, regime, group: g })}
                    <td data-label={GROUP_LABELS[g]}>
                      <span class="num">{fmt(s?.r2)}</span>
                      <span class="sub">{s?.configs ?? 0} circuits · {s?.jobs ?? 0} jobs</span>
                      <span class="sub">[{fmt(s?.r2CiLow)}, {fmt(s?.r2CiHigh)}] · MAE {fmt(s?.mae, 3)}</span>
                      {#if g === "new" && s && regime === "circuit_only"}
                        <span class="verdict {verdictClass(s.h1Verdict)}">{VERDICT_LABELS[s.h1Verdict]}</span>
                      {/if}
                    </td>
                  {/each}
                  <td data-label="All held-out runs">
                    <span class="num">{fmt(ref?.r2)}</span>
                    <span class="sub">MAE {fmt(ref?.mae, 3)} · {ref?.configs ?? 0} circuits · {ref?.jobs ?? 0} jobs</span>
                    <span class="sub">{Math.round((ref?.inputCoverage ?? 0) * 100)}% measured model inputs</span>
                  </td>
                  <td class="ref" data-label="Training-data validation"><span class="num">{fmt(ref?.trainingR2)}</span><span class="sub">MAE {fmt(ref?.trainingMae, 3)}</span></td>
                </tr>
              {/each}
            {/each}
          </tbody>
        </table>
      </div>
      <dl class="groups">
        {#each groups as g}<div><dt>{GROUP_LABELS[g]}</dt><dd>{GROUP_HELP[g]}</dd></div>{/each}
      </dl>
    </article>

    <article class="card">
      <div class="card-head">
        <div>
          <h3>Predicted vs observed, per circuit</h3>
          {#if chip}
            <p class="note">
              {CHIP_LABELS[chip.backend]} · {transferLabel(chip, scatterScope ?? "")}. Each marker is one circuit (mean of its
              repetitions). On the diagonal = perfect prediction.
            </p>
          {/if}
        </div>
        <div class="settings chip-select">
          <Select
            label="Chip"
            value={chip?.backend ?? ""}
            options={chips.map((c) => c.backend)}
            format={(b) => `${CHIP_LABELS[b] ?? b}${chips.find((c) => c.backend === b)?.qpu === "unseen" ? " (unseen QPU)" : ""}`}
            onchange={(b) => change({ chip: b })}
          />
        </div>
      </div>
      {#if chip}
        <EChart
          option={parityChart(scatterPoints, TARGET_LABELS[target] ?? target)}
          replace
          label="Current prediction against observed value per circuit"
          style="height:380px;width:100%"
        />
        <div class="legend" aria-hidden="true">
          <span><i class="dot blue"></i>Known circuits</span>
          <span><i class="diamond orange"></i>New circuits</span>
          <span><i class="tri"></i>Larger circuits</span>
        </div>
      {/if}
    </article>

    <details class="provenance">
      <summary>How this was run</summary>
      <ul>
        {#each chips as c (c.backend)}
          <li>
            <strong>{CHIP_LABELS[c.backend] ?? c.backend}</strong> ({c.qpu === "unseen" ? "no training data" : "training chip"}):
            {c.configs} circuits, {c.jobs} reserved jobs, executed {day(c.executedFrom)}.
            Collections {c.campaignId}.
          </li>
        {/each}
        <li>Each score uses jobs excluded from fitting. Known configurations may have appeared on another training chip.</li>
        <li>Measured model inputs reports feature availability before imputation. Missing compiled-circuit features can affect transfer predictions.</li>
        <li>Intervals resample whole configurations. Scores based on very few configurations can vary widely.</li>
      </ul>
    </details>
  {/if}
</section>

<style>
  .prospective { padding: 4px 0 18px; display: grid; grid-template-columns: minmax(0, 1fr); gap: 18px; min-width: 0; }
  .lead h2 { font: 500 clamp(1.5rem, 2.8vw, 2.3rem) / 1.18 Georgia, serif; letter-spacing: -0.02em; margin: 2px 0 10px; }
  .intro-text { max-width: 780px; color: var(--muted); line-height: 1.6; }
  .inline-link { color: var(--teal); font-weight: 600; text-decoration: none; }
  .inline-link:hover { text-decoration: underline; }
  .controls { border-bottom: 1px solid var(--line); padding-bottom: 14px; margin: 0; }
  .controls :global(label) { flex: 1 1 200px; min-width: 0; }
  .controls :global(select) { width: 100%; min-width: 0; }
  .tile { border: 1px solid var(--line); border-radius: 10px; padding: 14px 16px; background: #fff; display: flex; flex-direction: column; gap: 2px; min-width: 0; }
  .tile-chip { font-weight: 650; font-size: 0.94rem; display: flex; justify-content: space-between; gap: 4px 8px; align-items: center; flex-wrap: wrap; }
  .tile-value { font-size: 1.85rem; font-weight: 650; font-variant-numeric: tabular-nums; letter-spacing: -0.02em; margin-top: 6px; }
  .tile-sub { font-size: 0.8rem; color: var(--muted); line-height: 1.4; }
  .tile-meta { font-size: 0.8rem; color: var(--ink); line-height: 1.5; margin: 6px 0 10px; }
  .tile-foot { display: flex; align-items: center; gap: 8px; font-size: 0.78rem; color: var(--muted); border-top: 1px solid var(--line); padding-top: 8px; margin-top: auto; }
  .dim { color: var(--muted); }
  .qpu { font-size: 0.64rem; font-weight: 700; letter-spacing: 0.05em; text-transform: uppercase; padding: 2px 6px; border-radius: 4px; background: #e8efec; color: var(--ink); white-space: nowrap; }
  .qpu.unseen { background: #fdeee6; }
  .verdict { display: inline-block; padding: 2px 7px; border-radius: 4px; font-size: 0.72rem; font-weight: 700; }
  .verdict.ok { background: #dcfce7; color: #166534; }
  .verdict.bad { background: #fae5dc; color: #9a3412; }
  .verdict.mid { background: #eef1ee; color: #46524f; }
  .card { border: 1px solid var(--line); border-radius: 10px; padding: 16px 18px; min-width: 0; background: #fff; display: grid; grid-template-columns: minmax(0, 1fr); gap: 10px; }
  .card h3 { font-size: 1rem; }
  .card-head { display: flex; justify-content: space-between; align-items: end; gap: 12px; flex-wrap: wrap; }
  .note { font-size: 0.84rem; color: var(--muted); line-height: 1.45; }
  .legend { display: flex; flex-wrap: wrap; gap: 6px 16px; font-size: 0.78rem; color: var(--muted); }
  .legend span { display: inline-flex; align-items: center; gap: 6px; }
  .legend i { display: inline-block; }
  .dot { width: 10px; height: 10px; border-radius: 50%; }
  .dot.blue { background: #2a78d6; }
  .diamond { width: 9px; height: 9px; background: #eb6834; transform: rotate(45deg); }
  .tri { width: 0; height: 0; border-left: 6px solid transparent; border-right: 6px solid transparent; border-bottom: 10px solid #1baf7a; }
  .rule { width: 2px; height: 12px; background: #9a5b12; }
  .table-scroll { overflow-x: auto; }
  .chip-select { margin: 0; width: min(100%, 16rem); }
  .chip-select :global(label) { width: 100%; }
  .chip-select :global(select) { width: 100%; }
  @media (max-width: 640px) {
    thead { display: none; }
    table, tbody, tr, th, td { display: block; width: 100%; }
    tbody tr { border-bottom: 1px solid var(--line); padding: 6px 0; }
    tbody th, tbody td { border: 0; padding: 4px 6px; }
    tbody td::before { content: attr(data-label); display: block; font-size: 0.7rem; font-weight: 650; color: var(--muted); }
    tr.unseen-row th { box-shadow: none; border-left: 3px solid #eb6834; }
  }
  table { border-collapse: collapse; width: 100%; font-size: 0.86rem; }
  th, td { text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--line); vertical-align: top; }
  thead th { font-size: 0.76rem; color: var(--muted); font-weight: 650; }
  tbody th { font-weight: 600; min-width: 11rem; }
  .num { display: block; font-size: 1.02rem; font-weight: 650; font-variant-numeric: tabular-nums; }
  .sub { display: block; font-size: 0.74rem; color: var(--muted); font-weight: 400; }
  td.ref .num { color: var(--muted); font-weight: 500; }
  tr.unseen-row th { box-shadow: inset 3px 0 0 #eb6834; }
  .groups { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 240px), 1fr)); gap: 8px 18px; margin: 6px 0 0; }
  .groups dt { font-weight: 600; font-size: 0.84rem; }
  .groups dd { margin: 2px 0 0; font-size: 0.8rem; color: var(--muted); line-height: 1.4; }
  .provenance { font-size: 0.84rem; color: var(--muted); }
  .provenance summary { cursor: pointer; font-weight: 600; color: var(--ink); }
  .provenance ul { margin: 8px 0 0; padding-left: 18px; line-height: 1.55; }
</style>
