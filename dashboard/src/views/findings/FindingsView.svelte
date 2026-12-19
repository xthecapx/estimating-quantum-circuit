<script lang="ts">
  import { derived } from "svelte/store";
  import { comparisonData, estimationData, validationData } from "../../lib/data/load";
  import { evidence, errorText, headline, interval, type Result } from "../../lib/domain/evidence";
  import type { FindingsChoices } from "../../lib/state/dashboard";
  import type { UrlState } from "../../lib/state/url";
  import Select from "../../lib/ui/Select.svelte";
  import EChart from "../../lib/charts/EChart.svelte";
  import { findScore, parityChart, CHIP_LABELS, GROUP_LABELS, GROUP_COLOR } from "../prospective/model";
  import { accuracyVerdict, gainVerdict, HYPOTHESES, MODELS, MODEL_ORDER, TARGETS, TARGET_ORDER, chipName, contrast,
    fmt, orderChips, reading, recommendedValidationRow, row } from "./model";
  import { footprintMetric } from "../estimation/footprintMetrics";
  import ScoreComparison from "./ScoreComparison.svelte";

  let { comparison, validation, estimation, choices, onchange, onnavigate }: {
    comparison: Record<string, string>;
    validation: Record<string, string>;
    estimation: Record<string, string>;
    choices: FindingsChoices;
    onchange: (choices: FindingsChoices) => void;
    onnavigate: (section: string, params?: UrlState) => void;
  } = $props();

  const val = $derived(validationData.watch(validation.current));
  const cmp = $derived(comparisonData.watch(comparison["validation-v1"]));
  const scopes = $derived(["ibm_fez", "ibm_kingston", "Cepheus-1-108Q", "Forte-Enterprise-1", "provider_ibm", "pooled"]
    .filter(id => estimation[id]));
  const training = $derived(derived(scopes.map(id => estimationData.watch(estimation[id], id)), entries => entries));
  const target = $derived(TARGET_ORDER.find(t => t === choices.target) ?? "success");
  const cv = $derived(choices.test === "cv");
  const measure = $derived(TARGETS[target]);
  const chips = $derived(orderChips($val.data?.chips ?? []));
  const reserved = $derived(chips.reduce((sum, c) => sum + c.jobs, 0));
  const results = $derived.by(() => {
    const rows: Result[] = [];
    for (const chip of chips) {
      const rec = recommendedValidationRow($val.data!.scores, chip.backend, target);
      if (!rec) continue;
      const s = rec.row;
      rows.push({ id: chip.backend, label: chipName(chip.backend), model: rec.modelLabel +
        (chip.qpu === "unseen" ? " · unseen chip" : ""), jobs: s.jobs, configs: s.configs, score: s, held: s });
    }
    return rows;
  });
  const scored = $derived(results.reduce((sum, r) => sum + r.jobs, 0));
  const cvRows = $derived.by(() => {
    const rows: Result[] = [];
    for (const {data} of $training) {
      const scope = data?.backend;
      const score = data?.targets[target]?.leaderboard.find(r => r.kind === "procedure")?.cv;
      if (!scope || !score) continue;
      rows.push({ id: scope, label: CHIP_LABELS[scope] ?? scope, jobs: score.n, score,
        model: scope === "provider_ibm" ? "Fez and Kingston" : scope === "pooled" ? "All providers" : "Chip-specific" });
    }
    return rows;
  });
  const loading = $derived($training.some(entry => !entry.data && !entry.error));
  const rows = $derived(cv ? cvRows : results);
  const current = $derived(rows.find(r => r.id === (cv ? choices.scope : choices.chip)) ?? rows[0]);
  const held = $derived(current?.held);
  const points = $derived(held ? $val.data?.points.filter(p => p.backend === held.backend && p.target === target
    && p.scope === held.scope && p.regime === held.regime) ?? [] : []);
  const report = (id: string) => $training.find(e => e.data?.backend === id)?.data?.targets[target];
  const transfer = $derived(report("pooled")?.h3.providerTransfer?.rows.filter(r => r.regime === "circuit_only") ?? []);
  const marrakesh = $derived(findScore($val.data?.scores ?? [], {
    backend: "ibm_marrakesh", scope: "provider_ibm", target, regime: "circuit_only", group: "all",
  }));
  const ibmTransfer = $derived(marrakesh?.qpu === "unseen" ? marrakesh : undefined);
  const forte1 = $derived(findScore($val.data?.scores ?? [], {
    backend: "Forte-1", scope: "Forte-Enterprise-1", target, regime: "circuit_only", group: "all",
  }));
  const ionqTransfer = $derived(forte1?.qpu === "unseen" ? forte1 : undefined);
  const ibm = $derived(report("provider_ibm"));
  const allJobs = $derived(ibm?.diagnostics?.subsets?.allJobs);
  const cmpData = $derived($cmp.data);
  const testedChips = ["ibm_fez", "ibm_kingston"];
  const chipScore = (id: string) => results.find(r => r.id === id)?.score;
  const groupScore = (id: string, group: "new" | "extrapolation") =>
    findScore($val.data?.scores ?? [], { backend:id, scope:id, target, regime:"circuit_only", group });
  const gain = $derived(report("pooled")?.h4Contrasts?.find(c => c.a === "combined" && c.b === "random_only"));
  const verdicts = $derived({
    H1: accuracyVerdict([...testedChips, "ibm_marrakesh"].map(chipScore)),
    H2: accuracyVerdict(testedChips.map(id => groupScore(id, "new"))),
    H3: accuracyVerdict([ibmTransfer]),
    H4: gainVerdict(gain),
  });

  function openTraining(scope: string, view = "h1") {
    onnavigate("estimation", { estTarget: target, estScope: scope, estView: view, estSplit: "cv" });
  }
  function openHeld() {
    if (held) onnavigate("validation", { valTarget: target, valChip: held.backend, valRegime: held.regime, valScope: held.scope });
  }
</script>

<section class="findings" aria-label="Findings">
  {#if $val.error || !validation.current}
    <p role="alert">Held-out results are unavailable for this export.</p>
  {:else if !$val.data || (cv && loading)}
    <p role="status">Loading prediction results…</p>
  {:else}
    <header>
      <p class="eyebrow">Predicting circuit quality before execution</p>
      <h2 aria-live="polite">{headline(rows, cv, measure.name.toLowerCase())}</h2>
      <p>QAQS predicts quality from a circuit’s <strong>footprint</strong>, a few measurements such as depth and gate counts.
        <button onclick={() => onnavigate("footprint", {estTarget: target, estScope: held?.scope ?? current?.id})}>Explore the footprint →</button>
      </p>
    </header>

    <div class="settings controls">
      <Select label="Validation" value={choices.test} options={["held", "cv"]}
        format={v => v === "cv" ? "Unseen-circuit cross-validation" : "Held-out hardware jobs"}
        onchange={test => onchange({ ...choices, test })} />
      <Select label="Quality measure" value={target} options={TARGET_ORDER} format={k => TARGETS[k].name}
        onchange={target => onchange({ ...choices, target })} />
    </div>
    <p class="context">
      {#if cv}
        Every configuration is excluded from its prediction model’s training folds. Pooled rows reuse the chip data.
      {:else}
        <strong>{scored} of {reserved} reserved jobs scored.</strong>
        {#if scored < reserved && target !== "success_adj" && results.length === chips.length}The raw score excludes Shor.{/if}
        Some circuits repeat. Rigetti was evaluated after retraining.
      {/if}
    </p>
    {#if cv && $training.some(e => e.error)}<p role="alert">Some training results could not be loaded.</p>{/if}
    {#if current}
      <ScoreComparison {rows} {cv} {target} selected={current.id}
        onselect={id => onchange(cv ? {...choices, scope:id} : {...choices, chip:id})} />
      <div class="selection">
        <p><strong>{current.label}</strong> · {measure.name} measures {measure.plain}.</p>
        {#if cv}
          <button onclick={() => openTraining(current.id)}>View training evidence →</button>
        {:else}
          <button onclick={openHeld}>View held-out results →</button>
        {/if}
      </div>
    {/if}
    <details>
      <summary>How to read these results</summary>
      <p>Higher R² means a closer fit. A negative value means the predictions performed worse than using the test mean.
        The horizontal lines show 95% confidence intervals from resampling whole circuit configurations. An interval crossing 0.80 leaves the result inconclusive.</p>
      <p>Mean absolute error (MAE) averages the size of prediction errors across jobs. A job contains many shots. Each circuit count represents a distinct configuration.</p>
      {#if cv}
        <p>We repeat five-fold validation three times. Each fold selects its own footprint and model. The counts show jobs scored for this measure.</p>
      {:else}
        <p>Each chip uses its own model when available. Marrakesh uses the shared IBM model trained on Fez and Kingston. IonQ Forte-1 uses the circuit-only model trained on Forte-Enterprise-1 (unseen-chip transfer across 2–10 qubits; device and execution date both changed).</p>
        <p>The original prospective study froze predictions before hardware measurements. These results evaluate the current fitted models on reserved jobs.</p>
      {/if}
      <button onclick={() => onnavigate("methodology")}>Read the methodology →</button>
    </details>

    {#if held && points.length}
      <article class="parity">
        <div>
          <p class="eyebrow">{current.label} · {current.model}</p>
          <h3>Predicted vs. observed {measure.name.toLowerCase()}</h3>
          <p>Each mark averages the repeated jobs for one circuit. Above the diagonal, the model predicted too high. Below it, the model predicted too low.</p>
          <div class="legend">
            {#each Object.entries(GROUP_LABELS) as [key, label]}
              <span><i class={key} style:background={GROUP_COLOR[key as keyof typeof GROUP_COLOR]}></i>{label}</span>
            {/each}
          </div>
          <button onclick={openHeld}>Compare circuit groups →</button>
        </div>
        <EChart option={parityChart(points, measure.name)} replace style="width:100%;aspect-ratio:1"
          label={"Predicted and observed " + measure.name + " for " + current.label} />
      </article>
    {/if}

    <div>
      <h3 class="section-title">Research questions · {measure.name}</h3>
      <p>Each verdict uses the test defined for that question, regardless of the comparison selected above.</p>
    </div>
    <div class="questions">
      {#each Object.values(HYPOTHESES) as q}
        {@const verdict = verdicts[q.id]}
        <article aria-labelledby={"question-" + q.id}>
          <h4 id={"question-" + q.id}><span>{q.id}</span> {q.question}</h4>
          {#if loading}
            <p>Loading evidence…</p>
          {:else}
            <div class="answer" aria-live="polite">
              <span class="verdict" class:yes={verdict === "Supported"} class:no={verdict === "Not supported"}>
                {q.id === "H3" && verdict === "Supported" ? "Supported within IBM" : verdict}
              </span>
              <strong>{verdict === "Limited data" ? "The required results are unavailable for this measure." : q.answers[verdict]}</strong>
            </div>
            {#if q.id === "H1"}
              {@const passed = cvRows.filter(r => evidence(r.score) === "Meets target")}
              {@const ent = results.find(r => r.id === "Forte-Enterprise-1")}
              {@const f1 = results.find(r => r.id === "Forte-1")}
              {#if cvRows.length}
                <p>When entire configurations were held out, {passed.length ? passed.map(r => r.label).join(", ") : "no model"} met the target.</p>
              {/if}
              <p>Rigetti · {evidence(chipScore("Cepheus-1-108Q"))}. IonQ Forte-Enterprise-1 · {#if ent?.score.r2 != null}R² {fmt(ent.score.r2)} · MAE {errorText(target, ent.score.mae)} ({ent.configs} held-out, no CI){:else}{evidence(ent?.score)}{/if}. IonQ Forte-1 (unseen) · {evidence(f1?.score)}{#if f1?.score.mae != null} (MAE {errorText(target, f1.score.mae)}){/if}.</p>
              <button onclick={() => openTraining(held?.scope ?? current?.id ?? "pooled")}>Inspect cross-validation →</button>
            {:else if q.id === "H2"}
              {@const entNew = groupScore("Forte-Enterprise-1", "new")}
              {@const entExt = groupScore("Forte-Enterprise-1", "extrapolation")}
              <p><strong>Beyond the training range</strong></p>
              {#each testedChips as id}
                <p>{chipName(id)} · {evidence(groupScore(id,"extrapolation"))}</p>
              {/each}
              {#if entNew || entExt}
                <p>IonQ Forte-Enterprise-1 · {#if entNew}new MAE {errorText(target, entNew.mae)} ({entNew.configs} circuits){/if}{#if entNew && entExt} · {/if}{#if entExt}larger MAE {errorText(target, entExt.mae)} ({entExt.configs} circuit){/if}</p>
              {/if}
              <button onclick={() => openTraining("provider_ibm","h2_h4")}>Explore scaling tests →</button>
            {:else if q.id === "H3"}
              {#if ibmTransfer}
                <p>IBM Marrakesh · R² {fmt(ibmTransfer.r2)} · 95% CI {interval(ibmTransfer)}</p>
              {/if}
              {#if ionqTransfer}
                <p>IonQ Forte-1 (from Enterprise) · {#if ionqTransfer.r2 != null}R² {fmt(ionqTransfer.r2)} · 95% CI {interval(ionqTransfer)}{:else}{evidence(ionqTransfer)}{/if} · MAE {errorText(target, ionqTransfer.mae)} ({ionqTransfer.configs} circuits, 2–10q)</p>
              {/if}
              <p>Transfer across providers · {accuracyVerdict(transfer)}</p>
              {#if ibmTransfer}
                <button onclick={() => onnavigate("validation", {valTarget: target, valChip: "ibm_marrakesh", valScope: "provider_ibm", valRegime: "circuit_only"})}>View Marrakesh results →</button>
              {/if}
              {#if ionqTransfer}
                <button onclick={() => onnavigate("validation", {valTarget: target, valChip: "Forte-1", valScope: "Forte-Enterprise-1", valRegime: "circuit_only"})}>View IonQ Forte-1 transfer →</button>
              {/if}
            {:else}
              {#if gain}
                <p>All providers combined · ΔR² {gain.diff > 0 ? "+" : ""}{fmt(gain.diff)} (95% CI {fmt(gain.ciLow)} to {fmt(gain.ciHigh)}) across {gain.nConfigs} configurations.</p>
              {/if}
              <button onclick={() => openTraining("pooled","h2_h4")}>Compare training sets →</button>
            {/if}
          {/if}
          <details>
            <summary>How we tested {q.id}</summary>
            <p>{q.criterion}</p>
            {#if q.id === "H1" || q.id === "H2"}
              {#each q.id === "H1" ? [...testedChips, "ibm_marrakesh"] : testedChips as id}
                {@const score = q.id === "H1" ? chipScore(id) : groupScore(id, "new")}
                {#if score}
                  <p>{chipName(id)} · R² {fmt(score.r2)} · 95% CI {interval(score)}</p>
                {/if}
              {/each}
            {:else if q.id === "H3"}
              <p><strong>Original cross-provider hypothesis</strong></p>
              <p><em>{q.text}</em></p>
              <p>We also left each provider out of training in turn and applied the same accuracy target. Hardware architectures differ across providers, and this test cannot isolate the effect of architecture.</p>
              {#each transfer as r}
                <p>Withheld {r.heldOutProvider === "ibm" ? "IBM" : r.heldOutProvider === "rigetti" ? "Rigetti" : r.heldOutProvider === "ionq" ? "IonQ" : r.heldOutProvider} · R² {fmt(r.r2)} · 95% CI {interval(r)} · {r.nTest} jobs</p>
              {/each}
              <button onclick={() => openTraining("pooled","h3")}>Inspect cross-provider tests →</button>
            {:else}
              {#each ["provider_ibm","Cepheus-1-108Q","Forte-Enterprise-1"] as id}
                {@const pairs = report(id)?.h4Contrasts?.filter(c => c.b === "random_only") ?? []}
                <p><strong>{CHIP_LABELS[id]}</strong>
                  {#each pairs as c}
                    <br/>{c.a === "combined" ? "Combined" : "Equal training size"} · ΔR² {fmt(c.diff)} [{fmt(c.ciLow)}, {fmt(c.ciHigh)}] · {c.nConfigs} configurations
                  {:else} · No paired comparison{/each}
                </p>
              {/each}
            {/if}
            {#if q.id !== "H3"}<p><em>{q.text}</em></p>{/if}
          </details>
        </article>
      {/each}
    </div>
    {#if ibm}
      <details class="comparison">
        <summary>What shaped the IBM results?</summary>
        {#if allJobs && target !== "success_adj"}
          {@const raw = ibm.leaderboard[0].cv}
          <p>In unseen-circuit validation, the IBM pool scored R² {fmt(raw.r2)} {interval(raw)} on {raw.n} jobs without Shor.
            Including Shor gave R² {fmt(allJobs.r2)} {interval(allJobs)} on {allJobs.n} jobs.
            Shor ran near chance, so separating it from other algorithms could inflate the score. Both intervals are 95% confidence intervals.</p>
        {:else if target === "success_adj"}
          <p>Chance-corrected success accounts for the guessing baseline and includes Shor.</p>
        {/if}
        {#if ibm.stableFootprintFeatures?.length}
          <p>Measurements selected in at least 80% of training folds include
            {ibm.stableFootprintFeatures.map(f => footprintMetric(f.feature,f.feature).name).join(", ")}.</p>
        {/if}
        <button onclick={() => openTraining("provider_ibm","h3")}>Compare circuit features and calibration →</button>
      </details>
    {/if}
    {#if cmpData && cmpData.rows.some(r => r.target === target)}
      <details class="comparison">
        <summary>Compare five model designs on the same IBM jobs</summary>
        <p>{cmpData.jobs} scored jobs · R² and mean absolute error. The paired difference is the reference minus each alternative.</p>
        <table>
          <thead><tr><th>Model</th>{#each cmpData.chips as id}<th>{chipName(id)}</th>{/each}<th>ΔR² [95% CI]</th></tr></thead>
          <tbody>
            {#each MODEL_ORDER as id}
              {@const diff = contrast(cmpData, target, id)}
              <tr>
                <th scope="row">{MODELS[id].name}<small>{MODELS[id].plain}</small></th>
                {#each cmpData.chips as chip}
                  {@const cell = row(cmpData, id, target, chip)}
                  <td data-label={chipName(chip)}>{fmt(cell?.r2)}<small>MAE {errorText(target, cell?.mae)}</small></td>
                {/each}
                <td data-label="ΔR²">{#if id === "per_chip"}Reference{:else if diff}
                  {fmt(diff.diff, 3)} [{fmt(diff.ciLow)}, {fmt(diff.ciHigh)}]
                  <small>{reading(diff) === "better" ? "Reference higher" : reading(diff) === "worse" ? "Alternative higher" : "No clear difference"}</small>
                {:else}Comparison unavailable{/if}</td>
              </tr>
            {/each}
          </tbody>
        </table>
      </details>
    {/if}
    <div class="selection">
      <button onclick={() => onnavigate("decay")}>Compare decay →</button>
      <button onclick={() => onnavigate("range")}>Explore hardware measurements →</button>
      <button onclick={() => onnavigate("cost")}>How much QPU time will IBM bill? →</button>
      <button onclick={() => onnavigate("playground", {pgTarget: target, pgScope: held?.scope ?? current?.id, pgChip: held?.backend})}>Try a prediction →</button>
    </div>
  {/if}
</section>

<style>
  .findings { display:grid; grid-template-columns:minmax(0,1fr); gap:15px; padding:4px 0 16px; }
  h2,.section-title { font:500 clamp(1.65rem,2.75vw,2.35rem)/1.16 Georgia,serif; letter-spacing:-.026em; text-wrap:balance; }
  h2 { margin-bottom:9px; }
  p:not(.eyebrow),summary,button { font-size:.92rem; line-height:1.5; color:var(--muted); }
  .controls { margin:0; }
  .controls :global(label) { flex:1 1 240px; min-width:0; font-size:.86rem; }
  .context { margin-bottom:-4px; }
  button { font-family:inherit; background:none; border:0; color:#205e9d; padding:2px 0; font-weight:600; text-align:left; cursor:pointer; }
  button:hover,summary:hover { text-decoration:underline; }
  .selection { display:flex; justify-content:space-between; gap:6px 18px; flex-wrap:wrap; align-items:baseline; }
  .selection p { flex:1 1 390px; }
  summary { cursor:pointer; color:var(--ink); font-weight:600; }
  details p,article p:not(.eyebrow),article button { margin-top:9px; }
  article,.comparison { padding:clamp(14px,2vw,24px); border:1px solid var(--line); background:white; border-radius:12px; min-width:0; }
  .parity { display:grid; grid-template-columns:1fr minmax(300px,41%); align-items:center; gap:24px; }
  .parity h3,.section-title { font:500 clamp(1.45rem,2vw,1.8rem)/1.2 Georgia,serif; }
  .legend { display:flex; flex-wrap:wrap; gap:10px 18px; margin:18px 0 6px; font-size:.85rem; }
  .legend i { display:inline-block; width:10px; height:10px; margin-right:8px; }
  .anchor { border-radius:50%; }
  .new { transform:rotate(45deg); }
  .extrapolation { clip-path:polygon(50% 0,100% 100%,0 100%); }
  .section-title { margin-top:8px; }
  .questions { display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,370px),1fr)); gap:14px; }
  .questions article { display:flex; flex-direction:column; align-items:flex-start; }
  .questions article button { margin-top:auto; padding-top:14px; }
  .questions details { width:100%; }
  .answer { display:grid; justify-items:start; gap:8px; margin-top:14px; line-height:1.45; }
  .verdict { padding:4px 10px; font-size:.84rem; font-weight:700; border-radius:5px; color:#71480d; background:#fff3d9; }
  .verdict.yes { color:#12614a; background:#e4f5ed; }
  .verdict.no { color:#9a361c; background:#ffebe4; }
  h4 { font-size:1.05rem; margin:0; }
  h4 span { font-size:.82rem; margin-right:6px; color:#205e9d; }
  article details { margin-top:12px; border-top:1px solid var(--line); padding-top:10px; }
  table { width:100%; border-collapse:collapse; font-size:.87rem; margin-top:12px; }
  th,td { padding:10px 6px; text-align:left; border-top:1px solid var(--line); }
  small { display:block; color:var(--muted); font-weight:400; font-size:.8rem; }
  @media(max-width:760px) {
    .parity { grid-template-columns:minmax(0,1fr); gap:12px; }
    thead { display:none; }
    table,tbody,tr,td,th { display:block; }
    td::before { content:attr(data-label) " · "; font-weight:600; }
  }
</style>
