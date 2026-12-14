<script lang="ts">
  import { errorText, interval } from "../../lib/domain/evidence";
  import type { PooledTrainingRow } from "../../lib/data/types";
  import type { EstimationChoices } from "../../lib/state/dashboard";
  import { estimationData } from "../../lib/data/load";
  import FootprintEvidence from "./FootprintEvidence.svelte";
  import EChart from "../../lib/charts/EChart.svelte";
  import Select from "../../lib/ui/Select.svelte";
  import { palette } from "../../lib/charts/echarts";
  import type { Explorer } from "../../lib/state/explorer.svelte";
  import {
    ALGO_COLORS,
    ALGO_SHORT,
    SCOPE_LABELS,
    SPLIT_LABELS,
    VALIDATION,
    VERDICT_LABELS,
    sortTargetsByScore,
    targetScore,
    TARGET_LABELS,
    VIEW_LABELS,
    fmt,
    leaderboardChart,
    pickSplit,
    regimeBarChart,
    scatterChart,
    type SplitMetrics,
  } from "./model";

  let {
    explorer,
    footprintOnly = false,
    pooledComparison,
    reports,
    choices,
    onchange,
  }: {
    explorer: Explorer;
    footprintOnly?: boolean;
    pooledComparison: PooledTrainingRow[];
    reports: Record<string, string>;
    choices: EstimationChoices;
    onchange: (v: EstimationChoices) => void;
  } = $props();

  const providerNames: Record<string, string> = { ibm: "IBM", ionq: "IonQ", rigetti: "Rigetti" };
  const viewKeys = Object.keys(VIEW_LABELS);

  const availableScopes = $derived.by(() => {
    const keys = Object.keys(reports);
    const ordered = ["pooled", ...explorer.backends].filter((k) => keys.includes(k));
    const extras = keys.filter((k) => !ordered.includes(k)).sort();
    return [...ordered, ...extras];
  });

  const activeScope = $derived(
    availableScopes.includes(choices.scope) ? choices.scope : (availableScopes[0] ?? explorer.backend),
  );

  const resource = $derived(estimationData.watch(reports[activeScope], activeScope));
  const data = $derived($resource.data);

  const hasHoldout = $derived(Boolean(data && data.holdoutJobs > 0));
  const targetKeys = $derived(
    data ? sortTargetsByScore(data.targets, choices.split === "cv" || !hasHoldout ? "cv" : "holdout") : [],
  );
  const targetKey = $derived(
    targetKeys.includes(choices.target) ? choices.target : (targetKeys[0] ?? ""),
  );
  const report = $derived(data?.targets[targetKey]);
  const skipReasons = $derived(
    [...new Set(Object.values(data?.skippedTargets ?? {}))]
      .map((reason) => reason.replace(/^WAITING FOR DATA: /, ""))
      .join(". "),
  );
  const split = $derived<"holdout" | "cv">(
    choices.split === "cv" || (data && data.holdoutJobs === 0) ? "cv" : "holdout",
  );
  const viewMode = $derived(
    footprintOnly ? "footprint" : choices.view in VIEW_LABELS ? choices.view : "h1",
  );

  const combinedLeaderboard = $derived(
    report ? [...report.leaderboard, ...report.baselines] : [],
  );
  const topMlRow = $derived(report?.leaderboard[0]);
  const temporal = $derived(report?.h3.temporal ?? null);
  const topMetrics = $derived(topMlRow ? pickSplit(topMlRow, split) : undefined);

  const algoPointsLegend = $derived.by(() => {
    if (!report) return [];
    const seen = new Set(report.points.map((p) => p.algorithm));
    return Object.keys(ALGO_SHORT).filter((a) => seen.has(a));
  });

  const h3ChartItems = $derived(
    (report?.h3.regimes ?? []).map((r, i) => ({
      label: r.label.replace("Mixed · ", ""),
      r2: pickSplit(r, split).r2,
      mae: pickSplit(r, split).mae,
      color: i === 2 || i === 4 ? palette.teal : i === 1 ? palette.accent : palette.blue,
    })),
  );

  const h4ChartItems = $derived(
    (report?.h4 ?? []).map((r, i) => ({
      label: r.label,
      r2: r.r2,
      mae: r.mae,
      color: i === 2 ? palette.teal : i === 1 ? palette.blue : palette.muted,
    })),
  );

  const transferBackends = $derived.by(() => {
    const cells = report?.h3.transferMatrix ?? [];
    return [...new Set(cells.map((c) => c.sourceBackend))];
  });

  let transferRegime = $state("mixed_submit");

  function findTransfer(src: string, dst: string) {
    return report?.h3.transferMatrix.find(
      (c) => c.sourceBackend === src && c.targetBackend === dst && c.regime === transferRegime,
    );
  }

  function change(v: Partial<EstimationChoices>) {
    onchange({ ...choices, ...v });
  }

  function verdictFor(m: SplitMetrics): "pass" | "inconclusive" | "fail" {
    return m.h1Verdict ?? (m.meetsH1 ? "pass" : "fail");
  }

  function verdictClass(v: string) {
    return v === "pass" ? "ok" : v === "fail" ? "bad" : "mid";
  }

  function modelTypeLabel(kind: string) {
    if (kind === "procedure") return "Nested QAQS";
    if (kind === "analytical_baseline") return "Analytical baseline";
    if (kind === "ml_ensemble") return "Stacking ensemble";
    return "ML regressor";
  }

  function chipLabel(id: string) {
    return (SCOPE_LABELS[id] ?? id).replace(/ \(ibm_\w+\)$/, "");
  }

  function onViewKeydown(event: KeyboardEvent, index: number) {
    let next = index;
    if (event.key === "ArrowRight") next = (index + 1) % viewKeys.length;
    else if (event.key === "ArrowLeft") next = (index - 1 + viewKeys.length) % viewKeys.length;
    else if (event.key === "Home") next = 0;
    else if (event.key === "End") next = viewKeys.length - 1;
    else return;
    event.preventDefault();
    change({ view: viewKeys[next] });
    const list = (event.currentTarget as HTMLElement | null)?.parentElement;
    list?.querySelectorAll<HTMLButtonElement>('[role="tab"]')[next]?.focus();
  }
</script>

<section
  class={footprintOnly ? "surface estimation footprint-mode" : "estimation"}
  aria-label={footprintOnly ? "Footprint selection experiment" : "Training & cross-validation"}
>
  {#if !footprintOnly}
    <div class="lead">
      <p class="eyebrow">Model training &amp; cross-validation</p>
      <h2>How were the models trained and graded?</h2>
      <p class="intro-text">
        Each test fold holds out entire circuit configurations. Compare models and see how circuit size,
        hardware and training data affect predictions. For reserved hardware jobs, see
        <a class="inline-link" href={"#section=validation&vt=" + targetKey + "&vs=" + activeScope +
          (activeScope === "pooled" || activeScope === "provider_ibm" ? "" : "&vc=" + activeScope)}>Held-out results</a>.
      </p>
    </div>
  {/if}

  <div class="settings controls">
    {#if availableScopes.length}
      <Select
        label="Chip / Scope"
        value={activeScope}
        options={availableScopes}
        format={(s) => SCOPE_LABELS[s] ?? s}
        onchange={(scope) => change({ scope })}
      />
    {/if}
    {#if targetKeys.length}
      <Select
        label="Quality measure"
        value={targetKey}
        options={targetKeys}
        format={(k) => {
          if (footprintOnly) return TARGET_LABELS[k] ?? k;
          const r2 = data ? targetScore(data.targets[k], split) : null;
          return `${TARGET_LABELS[k] ?? k}${r2 === null ? "" : ` · R² ${r2.toFixed(2)}`}`;
        }}
        onchange={(target) => change({ target })}
      />
    {/if}
    {#if hasHoldout && viewMode !== "footprint"}
      <Select
        label="Evaluation split"
        value={split}
        options={["holdout", "cv"]}
        format={(s) => SPLIT_LABELS[s] ?? s}
        onchange={(s) => change({ split: s })}
      />
    {/if}
  </div>

  {#if !footprintOnly}
    <div class="subtabs" role="tablist" aria-label="Training analysis views">
      {#each viewKeys as key, index (key)}
        <button
          type="button"
          role="tab"
          aria-selected={viewMode === key}
          tabindex={viewMode === key ? 0 : -1}
          class:active={viewMode === key}
          onclick={() => change({ view: key })}
          onkeydown={(event) => onViewKeydown(event, index)}
        >
          {VIEW_LABELS[key]}
        </button>
      {/each}
    </div>
  {/if}

  {#if $resource.error}
    <p class="error" role="alert">The training results could not be loaded. Reload to try again.</p>
  {:else if !reports[activeScope]}
    <p role="status">
      No quality estimation snapshot is bundled yet for {activeScope}. Run
      <code>python -m experiments.ml_estimation --include-braket</code> and rebuild dashboard data.
    </p>
  {:else if !data}
    <p role="status">Loading training results…</p>
  {:else if !report}
    <article class="card">
      <p role="status">
        {SCOPE_LABELS[data.backend] ?? data.backend} has no fitted model for this scope.
        {skipReasons}.
        {#if availableScopes.includes("pooled") && data.backend !== "pooled"}
          These jobs are included in the pooled training data.
        {/if}
      </p>
    </article>
  {:else}
    {#if !footprintOnly && viewMode !== "footprint"}
      <div class="kpi-grid" aria-label="Training summary">
        {#if topMetrics}
          {@const verdict = verdictFor(topMetrics)}
          <article class="tile">
            <p class="tile-head">
              <span>Cross-validation score</span>
              <span class="verdict {verdictClass(verdict)}">{VERDICT_LABELS[verdict]}</span>
            </p>
            <p class="tile-value">R² {fmt(topMetrics.r2, 3)}</p>
            <p class="tile-sub">Mean absolute error {errorText(targetKey,topMetrics.mae)} · {topMetrics.n.toLocaleString("en-US")} scored jobs</p>
            <p class="tile-meta">
              {#if topMetrics.r2CiLow != null && topMetrics.r2CiHigh != null}
                95% CI {interval(topMetrics)} ·
              {/if}
              RMSE {fmt(topMetrics.rmse, 4)}
            </p>
          </article>
        {/if}

        <article class="tile">
          <p class="tile-head"><span>Selected model</span></p>
          <p class="tile-value">{report.bestModel}</p>
          <p class="tile-sub">{report.footprintCount} pre-runtime circuit features</p>
          <p class="tile-meta">{TARGET_LABELS[targetKey] ?? report.label}</p>
        </article>

        <article class="tile">
          <p class="tile-head"><span>Training split</span></p>
          <p class="tile-value">{data.jobs.toLocaleString("en-US")} jobs</p>
          <p class="tile-sub">
            {#if data.split?.mode === "kfold"}
              {data.split.totalConfigs} configurations · {data.split.nSplits}-fold × {data.split.nRepeats} CV
            {:else}
              {data.trainJobs} train, {data.holdoutJobs} held out
            {/if}
          </p>
          <p class="tile-meta">
            {SCOPE_LABELS[data.backend] ?? data.backend}
            {#if data.split?.mode === "kfold" && report.foldCount != null && data.split.nSplits && data.split.nRepeats && report.foldCount < data.split.nSplits * data.split.nRepeats}
              · {report.foldCount} of {data.split.nSplits * data.split.nRepeats} folds scored
            {/if}
          </p>
        </article>
      </div>
    {/if}

    {#if viewMode === "h1"}
      <div class="two-col">
        <article class="card">
          <div>
            <h3>Model leaderboard</h3>
            <p class="note">
              {SPLIT_LABELS[split]} R² across all candidate models and analytical baselines. Dashed line marks H1 ≥ {report.r2Threshold.toFixed(2)}.
            </p>
          </div>
          <EChart
            option={leaderboardChart(combinedLeaderboard, split, report.r2Threshold)}
            replace
            label="Model R2 leaderboard"
            style="height:310px;width:100%"
          />
        </article>
        <article class="card">
          <div>
            <h3>Predicted vs. observed ({report.bestModel})</h3>
            <p class="note">
              Each dot is one circuit configuration averaged across runs. Points closer to the dashed diagonal are more accurate.
            </p>
          </div>
          <EChart
            option={scatterChart(report.points, split, report.label)}
            replace
            label="Predicted vs observed scatter plot"
            style="height:310px;width:100%"
          />
          <div class="algo-legend">
            {#each algoPointsLegend as algo}
              <span><i style:background={ALGO_COLORS[algo] ?? palette.blue}></i>{ALGO_SHORT[algo] ?? algo}</span>
            {/each}
          </div>
        </article>
      </div>

      <article class="card">
        <div>
          <h3>All candidate models and baselines</h3>
          <p class="note">
            Every regressor, stacking ensemble, nested selection run, and analytical baseline is graded on the same unseen-circuit splits.
          </p>
        </div>
        <div class="scroll">
          <table>
            <thead>
              <tr>
                <th>Model</th>
                <th>Type</th>
                {#if hasHoldout}
                  <th>{VALIDATION.calibrationCycle.short} R²</th>
                  <th>{VALIDATION.calibrationCycle.short} MAE</th>
                  <th>{VALIDATION.calibrationCycle.short} RMSE</th>
                {/if}
                <th>{VALIDATION.unseenCircuit.short} R²</th>
                <th>{VALIDATION.unseenCircuit.short} MAE</th>
                <th>Spearman ρ</th>
                <th>H1 (&ge; 0.80)</th>
              </tr>
            </thead>
            <tbody>
              {#each combinedLeaderboard as row}
                {@const activeM = pickSplit(row, split)}
                {@const verdict = verdictFor(activeM)}
                <tr>
                  <td><strong>{row.label}</strong></td>
                  <td>{modelTypeLabel(row.kind)}</td>
                  {#if hasHoldout}
                    <td>{fmt(row.holdout?.r2, 3)}</td>
                    <td>{fmt(row.holdout?.mae, 4)}</td>
                    <td>{fmt(row.holdout?.rmse, 4)}</td>
                  {/if}
                  <td>{fmt(row.cv.r2, 3)}</td>
                  <td>{fmt(row.cv.mae, 4)}</td>
                  <td>{fmt(activeM.spearmanRho, 3)}</td>
                  <td><span class="verdict {verdictClass(verdict)}">{VERDICT_LABELS[verdict]}</span></td>
                </tr>
              {/each}
            </tbody>
          </table>
        </div>
        {#if report.baselines.length === 0}
          <p class="note">No analytical baseline is available for this scope and metric.</p>
        {/if}
      </article>

      {#if split === "cv" && pooledComparison.length && (activeScope === "pooled" || activeScope === "provider_ibm")}
        <article class="card">
          <div>
            <h3>How did the pooled training score change?</h3>
            <p class="note">
              Each row scores {report.label.toLowerCase()} on held-out circuit configurations across the training rounds.
            </p>
          </div>
          <div class="scroll">
            <table aria-label="Pooled training comparison">
              <thead>
                <tr>
                  <th scope="col">Training pool</th>
                  <th scope="col">Providers</th>
                  <th scope="col">Training jobs</th>
                  <th scope="col">CV R²</th>
                </tr>
              </thead>
              <tbody>
                {#each pooledComparison as row}
                  <tr>
                    <th scope="row">{row.label}</th>
                    <td>{row.providers.map((p) => providerNames[p] ?? p).join(", ")}</td>
                    <td>{row.jobs.toLocaleString("en-US")}</td>
                    <td>{fmt(row.r2[targetKey], 4)}</td>
                  </tr>
                {/each}
              </tbody>
            </table>
          </div>
        </article>
      {/if}

    {:else if viewMode === "footprint"}
      {#if footprintOnly}
        <FootprintEvidence {report} combined={reports[activeScope].startsWith("training-")} scope={SCOPE_LABELS[data.backend] ?? data.backend} />
      {:else}
        <article class="card footprint-card">
          <FootprintEvidence {report} combined={reports[activeScope].startsWith("training-")} scope={SCOPE_LABELS[data.backend] ?? data.backend} />
        </article>
      {/if}

    {:else if viewMode === "h3"}
      <article class="card">
        <div>
          <h3>Circuit metrics vs. hardware calibration</h3>
          <p class="note">
            Compares models using only pre-runtime circuit features, only live hardware calibration, or both together ({SPLIT_LABELS[split]}).
          </p>
        </div>
        <EChart
          option={regimeBarChart(h3ChartItems, "r2")}
          replace
          label="H3 feature boundary R2 comparison"
          style="height:280px;width:100%"
        />

        {#if temporal}
          <dl class="tests">
            <div>
              <dt>{VALIDATION.unseenCircuit.name}</dt>
              <dd>
                {VALIDATION.unseenCircuit.question} Every circuit configuration is predicted by a model that
                never saw it; calibration windows are shared with training ({VALIDATION.unseenCircuit.method}).
              </dd>
            </div>
            <div>
              <dt>{VALIDATION.calibrationCycle.name}</dt>
              <dd>
                {VALIDATION.calibrationCycle.question} Trained on earlier windows, tested on
                {temporal.holdoutPeriods.join(", ")}. {temporal.holdoutConfigsSeenInTrain} of
                {temporal.holdoutConfigs} test circuits were also in training, isolating calibration drift.
              </dd>
            </div>
          </dl>
        {/if}

        <div class="scroll">
          <table>
            <thead>
              <tr>
                <th>Input Configuration</th>
                <th>Features</th>
                <th>{VALIDATION.unseenCircuit.short} R²</th>
                <th>{VALIDATION.unseenCircuit.short} MAE</th>
                <th>{VALIDATION.calibrationCycle.short} R²</th>
                <th>{VALIDATION.calibrationCycle.short} MAE</th>
                <th>{VALIDATION.calibrationCycle.short} RMSE</th>
              </tr>
            </thead>
            <tbody>
              {#each report.h3.regimes as reg}
                {@const ho = temporal ? temporal.regimes.find((t) => t.regime === reg.regime)?.holdout : reg.holdout}
                <tr>
                  <td><strong>{reg.label}</strong></td>
                  <td>{reg.featureCount}</td>
                  <td>{fmt(reg.cv.r2, 3)}</td>
                  <td>{fmt(reg.cv.mae, 4)}</td>
                  <td>{fmt(ho?.r2, 3)}</td>
                  <td>{fmt(ho?.mae, 4)}</td>
                  <td>{fmt(ho?.rmse, 4)}</td>
                </tr>
              {/each}
            </tbody>
          </table>
        </div>
      </article>

      {#if report.h3.drift.available}
        <article class="card">
          <div>
            <h3>Calibration drift: submit-time vs. execution-time</h3>
            <p class="note">
              Compares submit-time calibration snapshots against execution-time readings to measure whether fresher calibration improves accuracy.
            </p>
          </div>
          <div class="scroll">
            <table>
              <thead>
                <tr>
                  <th>{VALIDATION.calibrationCycle.short} subset</th>
                  <th>Jobs</th>
                  <th>Submit R²</th>
                  <th>Submit MAE</th>
                  <th>Exec R²</th>
                  <th>Exec MAE</th>
                  <th>MAE Δ (Exec − Submit)</th>
                </tr>
              </thead>
              <tbody>
                {#each report.h3.drift.rows as d}
                  <tr>
                    <td><strong>{d.subset}</strong></td>
                    <td>{d.jobs}</td>
                    <td>{fmt(d.submitR2, 3)}</td>
                    <td>{fmt(d.submitMae, 4)}</td>
                    <td>{fmt(d.execR2, 3)}</td>
                    <td>{fmt(d.execMae, 4)}</td>
                    <td>{fmt(d.maeDeltaExecMinusSubmit, 4)}</td>
                  </tr>
                {/each}
              </tbody>
            </table>
          </div>
        </article>
      {/if}

      {#if transferBackends.length >= 2}
        <article class="card">
          <div class="matrix-head">
            <div>
              <h3>Cross-chip transfer (train row → test column)</h3>
              <p class="note">Diagonal cells are within-chip cross-validation; off-diagonal cells are zero-shot transfers to another chip.</p>
            </div>
            <div class="settings compact-select">
              <Select
                label="Transfer features"
                value={transferRegime}
                options={["circuit_only", "hardware_only", "mixed_submit"]}
                format={(r) =>
                  r === "circuit_only"
                    ? "Circuit Footprint Only"
                    : r === "hardware_only"
                      ? "Hardware Only"
                      : "Mixed (Footprint + HW)"}
                onchange={(v) => (transferRegime = v)}
              />
            </div>
          </div>
          <div class="scroll">
            <table>
              <thead>
                <tr>
                  <th>Train \ Test</th>
                  {#each transferBackends as dst}
                    <th>{chipLabel(dst)}</th>
                  {/each}
                </tr>
              </thead>
              <tbody>
                {#each transferBackends as src}
                  <tr>
                    <th>{chipLabel(src)}</th>
                    {#each transferBackends as dst}
                      {@const c = findTransfer(src, dst)}
                      <td>
                        {#if c}
                          <strong>R² {fmt(c.r2, 3)}</strong>
                          <br />
                          <small class="muted">MAE {fmt(c.mae, 4)} ({c.mode === "within_chip_cv" ? "CV" : "0-shot"})</small>
                        {:else}
                          —
                        {/if}
                      </td>
                    {/each}
                  </tr>
                {/each}
              </tbody>
            </table>
          </div>
        </article>
      {/if}

      {#if data.backend === "pooled" && report.h3.providerTransfer?.rows.length}
        <article class="card">
          <div>
            <h3>Cross-provider transfer (leave one provider out)</h3>
            <p class="note">Trains on the remaining providers and evaluates zero-shot on the held-out provider.</p>
          </div>
          <div class="scroll">
            <table aria-label="Leave-one-provider-out scores">
              <thead>
                <tr>
                  <th>Training providers</th>
                  <th>Held-out provider</th>
                  <th>Features</th>
                  <th>Train / Test jobs</th>
                  <th>R²</th>
                  <th>MAE</th>
                </tr>
              </thead>
              <tbody>
                {#each report.h3.providerTransfer.rows as row}
                  <tr>
                    <td>{row.trainProviders.join(", ")}</td>
                    <th scope="row">{row.heldOutProvider}</th>
                    <td>{row.label}</td>
                    <td>{row.nTrain} / {row.nTest}</td>
                    <td>{fmt(row.r2, 3)}<br/><small>95% CI {interval(row)}</small></td>
                    <td>{fmt(row.mae, 4)}</td>
                  </tr>
                {/each}
              </tbody>
            </table>
          </div>
        </article>
      {/if}

    {:else if viewMode === "h2_h4"}
      <article class="card">
        <div>
          <h3>Scaling &amp; unseen-algorithm generalization (H2)</h3>
          <p class="note">Tests whether models trained on smaller circuit widths or a subset of algorithm families generalize to larger or unseen circuits.</p>
        </div>
        <div class="scroll">
          <table>
            <thead>
              <tr>
                <th>Protocol / Task</th>
                <th>Training Scope</th>
                <th>Held-Out Target</th>
                <th>Train / Test</th>
                <th>R²</th>
                <th>MAE</th>
                <th>RMSE</th>
                <th>Spearman ρ</th>
              </tr>
            </thead>
            <tbody>
              {#each report.h2 as row}
                <tr>
                  <td><strong>{row.task}</strong>
                    {#if row.variant}<br/>{row.variant === "m2_residual" ? "M2 with learned residual" : row.variant === "m2_only" ? "M2 only" : row.variant === "footprint" ? "Circuit footprint" : row.variant}{/if}
                  </td>
                  <td>{row.trainScope}</td>
                  <td>{row.testTarget}</td>
                  <td>{row.nTrain} / {row.nTest}</td>
                  <td>{fmt(row.r2, 3)}<br/><small>95% CI {interval(row)}</small></td>
                  <td>{fmt(row.mae, 4)}</td>
                  <td>{fmt(row.rmse, 4)}</td>
                  <td>{fmt(row.spearmanRho, 3)}</td>
                </tr>
              {/each}
            </tbody>
          </table>
        </div>
      </article>

      <article class="card">
        <div>
          <h3>Random Volumetric vs. paradigm benchmarks (H4)</h3>
          <p class="note">Measures whether adding structured algorithm benchmarks improves accuracy over Random Volumetric circuits alone.</p>
        </div>
        {#each report.h4Contrasts?.filter(c => c.b === "random_only") ?? [] as c}
          <p class="note"><strong>{c.a === "combined" ? "Combined training" : "Equal training size"}</strong> ·
            ΔR² {fmt(c.diff,3)} (95% CI [{fmt(c.ciLow,3)}, {fmt(c.ciHigh,3)}]) across {c.nConfigs} test configurations.
            {c.ciLow > 0 ? "The gain is above zero." : c.ciHigh < 0 ? "The change is below zero." : "No clear difference."}
          </p>
        {/each}
        <EChart
          option={regimeBarChart(h4ChartItems, "r2")}
          replace
          label="H4 benchmarking regime R2"
          style="height:260px;width:100%"
        />
        <div class="scroll">
          <table>
            <thead>
              <tr>
                <th>Training Regime</th>
                <th>Train / Test</th>
                <th>R²</th>
                <th>MAE</th>
                <th>RMSE</th>
                <th>Fourier R²</th>
                <th>Oracle R²</th>
                <th>Entanglement R²</th>
              </tr>
            </thead>
            <tbody>
              {#each report.h4 as row}
                <tr>
                  <td><strong>{row.label}</strong></td>
                  <td>{row.nTrain} / {row.nTest}</td>
                  <td>{fmt(row.r2, 3)}<br/><small>95% CI {interval(row)}</small></td>
                  <td>{fmt(row.mae, 4)}</td>
                  <td>{fmt(row.rmse, 4)}</td>
                  <td>{fmt(row.byFamily?.fourier?.r2, 3)}</td>
                  <td>{fmt(row.byFamily?.oracle?.r2, 3)}</td>
                  <td>{fmt(row.byFamily?.entanglement?.r2, 3)}</td>
                </tr>
              {/each}
            </tbody>
          </table>
        </div>
      </article>
    {/if}
  {/if}
</section>

<style>
  .estimation {
    padding: 4px 0 18px;
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 18px;
    min-width: 0;
  }
  .estimation.footprint-mode {
    padding: clamp(12px, 2.3vw, 28px);
    gap: 16px;
  }
  .lead h2 {
    font: 500 clamp(1.5rem, 2.8vw, 2.3rem) / 1.18 Georgia, serif;
    letter-spacing: -0.02em;
    margin: 2px 0 10px;
  }
  .intro-text {
    max-width: 780px;
    color: var(--muted);
    line-height: 1.6;
  }
  .inline-link {
    color: var(--teal);
    font-weight: 600;
    text-decoration: none;
  }
  .inline-link:hover {
    text-decoration: underline;
  }
  .controls {
    border-bottom: 1px solid var(--line);
    padding-bottom: 14px;
    margin: 0;
  }
  .controls :global(label) {
    flex: 1 1 200px;
    min-width: 0;
  }
  .controls :global(select) {
    width: 100%;
    min-width: 0;
  }
  .subtabs {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
  }
  .subtabs button {
    border: 1px solid var(--line);
    background: #fff;
    color: var(--muted);
    border-radius: 999px;
    padding: 7px 14px;
    font: 600 0.84rem/1.2 inherit;
    cursor: pointer;
    transition: background-color 140ms ease, border-color 140ms ease, color 140ms ease;
  }
  .subtabs button:hover {
    border-color: var(--teal);
    color: var(--ink);
  }
  .subtabs button.active {
    background: #e6f2ed;
    border-color: var(--teal);
    color: var(--teal);
  }
  .kpi-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 220px), 1fr));
    gap: 12px;
    min-width: 0;
  }
  .tile {
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: 14px 16px;
    background: #fff;
    display: flex;
    flex-direction: column;
    gap: 2px;
    min-width: 0;
  }
  .tile-head {
    font-size: 0.78rem;
    font-weight: 650;
    color: var(--muted);
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }
  .tile-value {
    font-size: 1.65rem;
    font-weight: 650;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.02em;
    margin-top: 6px;
    color: var(--ink);
  }
  .tile-sub {
    font-size: 0.82rem;
    color: var(--ink);
    line-height: 1.4;
  }
  .tile-meta {
    font-size: 0.78rem;
    color: var(--muted);
    line-height: 1.45;
    margin-top: 4px;
  }
  .two-col {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 360px), 1fr));
    gap: 14px;
    min-width: 0;
  }
  .card {
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: 16px 18px;
    background: #fff;
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 12px;
    min-width: 0;
  }
  .card h3 {
    font-size: 1rem;
    margin: 0;
  }
  .footprint-card {
    gap: 16px;
  }
  .note {
    font-size: 0.84rem;
    color: var(--muted);
    line-height: 1.45;
    margin-top: 4px;
  }
  .tests {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 260px), 1fr));
    gap: 10px 18px;
    margin: 4px 0;
  }
  .tests dt {
    font-weight: 600;
    font-size: 0.84rem;
  }
  .tests dd {
    margin: 2px 0 0;
    color: var(--muted);
    font-size: 0.8rem;
    line-height: 1.45;
  }
  .algo-legend {
    display: flex;
    flex-wrap: wrap;
    gap: 8px 14px;
    font-size: 0.76rem;
    color: var(--muted);
  }
  .algo-legend span {
    display: inline-flex;
    align-items: center;
    gap: 5px;
  }
  .algo-legend i {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    display: inline-block;
  }
  .verdict {
    display: inline-block;
    padding: 2px 7px;
    border-radius: 4px;
    font-size: 0.72rem;
    font-weight: 700;
    white-space: nowrap;
  }
  .verdict.ok {
    background: #dcfce7;
    color: #166534;
  }
  .verdict.bad {
    background: #fae5dc;
    color: #9a3412;
  }
  .verdict.mid {
    background: #eef1ee;
    color: #46524f;
  }
  .muted {
    color: var(--muted);
    font-size: 0.75rem;
    font-weight: 400;
  }
  .matrix-head {
    display: flex;
    justify-content: space-between;
    align-items: end;
    gap: 12px;
    flex-wrap: wrap;
  }
  .compact-select {
    margin: 0;
    width: min(100%, 15rem);
  }
  .scroll {
    overflow-x: auto;
  }
  table {
    border-collapse: collapse;
    width: 100%;
    font-size: 0.86rem;
    font-variant-numeric: tabular-nums;
  }
  th,
  td {
    text-align: left;
    padding: 8px 10px;
    border-bottom: 1px solid var(--line);
    vertical-align: top;
  }
  thead th {
    font-size: 0.76rem;
    color: var(--muted);
    font-weight: 650;
  }
</style>
