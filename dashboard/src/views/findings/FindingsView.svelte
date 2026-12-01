<script lang="ts">
  import EChart from "../../lib/charts/EChart.svelte";
  import { comparisonData, decayData, estimationData, validationData } from "../../lib/data/load";
  import CardCarousel from "../../lib/ui/CardCarousel.svelte";
  import Select from "../../lib/ui/Select.svelte";
  import { matchingWindows } from "../decay/model";
  import { footprintMetric } from "../estimation/footprintMetrics";
  import { findScore } from "../prospective/model";
  import {
    BAR,
    GROUPS,
    HYPOTHESES,
    MODELS,
    MODEL_ORDER,
    TARGETS,
    TARGET_ORDER,
    VERDICT_LABEL,
    chipName,
    contrast,
    fmt,
    orderChips,
    parityChart,
    points,
    reading,
    recommendedValidationRow,
    row,
    trainingRow,
    type Verdict,
  } from "./model";

  let {
    comparison,
    validation,
    estimation,
    decay,
    onnavigate,
  }: {
    comparison: Record<string, string>;
    validation: Record<string, string>;
    estimation: Record<string, string>;
    decay: Record<string, string>;
    onnavigate: (section: string) => void;
  } = $props();

  const valStore = $derived(validationData.watch(validation.current));
  const cmpStore = $derived(comparisonData.watch(comparison["validation-v1"]));
  const pooledStore = $derived(estimationData.watch(estimation.pooled, "pooled"));
  const ibmStore = $derived(estimationData.watch(estimation.provider_ibm ?? estimation.pooled, "provider_ibm"));
  const rigettiEstStore = $derived(estimationData.watch(estimation["Cepheus-1-108Q"], "Cepheus-1-108Q"));
  const rigettiDecayStore = $derived(decayData.watch(decay["Cepheus-1-108Q"], "Cepheus-1-108Q"));
  const ionqDecayStore = $derived(decayData.watch(decay["Forte-1"], "Forte-1"));

  const valData = $derived($valStore.data);
  const cmpData = $derived($cmpStore.data);
  const pooled = $derived($pooledStore.data);
  const ibmPool = $derived($ibmStore.data);
  const rigettiEst = $derived($rigettiEstStore.data);
  const rigettiDecay = $derived($rigettiDecayStore.data);
  const ionqDecay = $derived($ionqDecayStore.data);

  let target = $state<(typeof TARGET_ORDER)[number]>("success");
  let chip = $state("ibm_fez");

  const T = $derived(TARGETS[target]);
  const orderedChips = $derived(orderChips(valData?.chips ?? []));
  const chipIds = $derived(orderedChips.map((c) => c.backend));
  const activeChip = $derived(chipIds.includes(chip) ? chip : (chipIds[0] ?? ""));

  const totalHeldOutJobs = $derived(orderedChips.reduce((sum, c) => sum + c.jobs, 0));
  const providerCount = $derived(pooled?.providersIncluded.length ?? 1);

  const recFor = (backend: string, t: string = target) =>
    valData ? recommendedValidationRow(valData.scores, backend, t) : undefined;
  const scoreFor = (backend: string, scope: string, regime: "circuit_only" | "circuit_chip" = "circuit_only") =>
    valData ? findScore(valData.scores, { backend, scope, target, regime, group: "all" }) : undefined;

  const activeRec = $derived(recFor(activeChip));
  const plottedPoints = $derived(
    valData && activeRec
      ? valData.points.filter(
          (p) =>
            p.backend === activeChip &&
            p.scope === activeRec.row.scope &&
            p.target === target &&
            p.regime === activeRec.row.regime,
        )
      : [],
  );

  // IBM paired model comparison table (from comparison/validation-v1.json)
  const ibmChips = $derived(cmpData?.chips ?? []);
  const ibmUnseen = $derived(ibmChips.filter((c) => !cmpData?.trainedChips.includes(c)));
  const cmpBest = (c: string, t: string = target) => (cmpData ? row(cmpData, "per_chip", t, c) : undefined);
  const modelRows = $derived(
    cmpData
      ? MODEL_ORDER.map((m) => ({
          id: m,
          ...MODELS[m],
          cells: ibmChips.map((c) => row(cmpData, m, target, c)),
          verdict: m === "per_chip" ? undefined : reading(contrast(cmpData, target, m)),
          diff: m === "per_chip" ? undefined : contrast(cmpData, target, m),
        }))
      : [],
  );

  const sizeGain = $derived(cmpData ? contrast(cmpData, target, "size") : undefined);
  const calib = $derived(cmpData ? contrast(cmpData, target, "mixed") : undefined);

  // Training summaries (IBM pool, multi-provider pool, Rigetti per-chip)
  const ibmTrain = $derived(trainingRow(ibmPool, target));
  const pooledTrain = $derived(trainingRow(pooled, target));
  const rigettiTrain = $derived(trainingRow(rigettiEst, target));

  const scalingPlain = $derived(
    (ibmTrain?.h2 ?? []).filter((r) => r.protocol === "scaling_extrapolation" && r.variant === "footprint"),
  );
  const scalingResidual = $derived(
    (ibmTrain?.h2 ?? []).filter((r) => r.protocol === "scaling_extrapolation" && r.variant === "m2_residual"),
  );
  const zeroShot = $derived((ibmTrain?.h2 ?? []).filter((r) => r.protocol === "leave_algorithm_out"));

  const providerTransferRows = $derived(
    (pooledTrain?.providerTransfer?.rows ?? []).filter((r) => r.regime === "circuit_only"),
  );
  const rigettiTrainJobs = $derived(rigettiEst?.trainJobs ?? 148);
  const rigettiH4Combined = $derived((rigettiTrain?.h4Contrasts ?? []).find((c) => c.a === "combined" && c.b === "random_only"));
  const rigettiH4Matched = $derived((rigettiTrain?.h4Contrasts ?? []).find((c) => c.a === "paradigm_matched"));
  const rigettiSize = $derived((rigettiTrain?.h3 ?? []).find((r) => r.regime === "size_baseline")?.cv?.r2 as number | null | undefined);
  const rigettiHardwareOnly = $derived((rigettiTrain?.h3 ?? []).find((r) => r.regime === "hardware_only")?.cv?.r2 as number | null | undefined);
  const rigettiAnchorMae = $derived(
    valData ? findScore(valData.scores, { backend: "Cepheus-1-108Q", scope: "Cepheus-1-108Q", target, regime: "circuit_only", group: "anchor" })?.mae : undefined,
  );
  const h4IbmAdded = $derived((ibmTrain?.h4Contrasts ?? []).find((c) => c.a === "combined" && c.b === "random_only"));
  const h4Added = $derived((pooledTrain?.h4Contrasts ?? []).find((c) => c.a === "combined" && c.b === "random_only"));
  const stable = $derived(
    (ibmTrain?.stable ?? []).map((f) => ({
      ...f,
      ...footprintMetric(f.feature, f.feature),
    })),
  );

  // Braket decay check (Rigetti 2 windows, IonQ 1 window)
  const rigettiPairs = $derived(
    (rigettiDecay?.panels["a.num_qubits"]?.success ?? []).filter(
      (c) => Object.keys(c.periods).length >= (rigettiDecay?.minPeriods ?? 2),
    ),
  );
  const rigettiRepeated = $derived(
    rigettiDecay ? rigettiPairs.filter((c) => matchingWindows(c, rigettiDecay.tolerance) >= rigettiDecay.minPeriods).length : 0,
  );
  const ionqHasDecay = $derived(
    ionqDecay ? Object.values(ionqDecay.panels).some((panel) => panel.success?.some((c) => Object.keys(c.periods).length > 0)) : false,
  );

  const maxR2 = (rows: Record<string, any>[]) => {
    const vals = rows.map((r) => r.r2).filter((v): v is number => v != null && Number.isFinite(v));
    return vals.length ? Math.max(...vals) : null;
  };
  const residualFor = (keyword: string) =>
    scalingResidual.find((r) => String(r.task ?? "").toLowerCase().includes(keyword));

  // Binary hypothesis verdicts (PASS / FAIL — never ambiguous "partly supported")
  const ibmLows = $derived(ibmChips.map((c) => cmpBest(c)?.r2CiLow ?? 0));
  const h1Verdict: Verdict = $derived(
    target !== "dsr" && ibmLows.length > 0 && ibmLows.every((v) => v >= BAR) ? "pass" : "fail",
  );
  const h2FezNew = $derived(
    valData ? findScore(valData.scores, { backend: "ibm_fez", scope: "ibm_fez", target, regime: "circuit_only", group: "new" }) : undefined,
  );
  const h2KingstonNew = $derived(
    valData ? findScore(valData.scores, { backend: "ibm_kingston", scope: "ibm_kingston", target, regime: "circuit_only", group: "new" }) : undefined,
  );
  const h2MarrakeshNew = $derived(
    valData ? findScore(valData.scores, { backend: "ibm_marrakesh", scope: "provider_ibm", target, regime: "circuit_only", group: "new" }) : undefined,
  );
  const h2RigettiNew = $derived(
    valData ? findScore(valData.scores, { backend: "Cepheus-1-108Q", scope: "Cepheus-1-108Q", target, regime: "circuit_only", group: "new" }) : undefined,
  );
  const h2FezExtrap = $derived(
    valData ? findScore(valData.scores, { backend: "ibm_fez", scope: "ibm_fez", target, regime: "circuit_only", group: "extrapolation" }) : undefined,
  );
  const h2KingstonExtrap = $derived(
    valData ? findScore(valData.scores, { backend: "ibm_kingston", scope: "ibm_kingston", target, regime: "circuit_only", group: "extrapolation" }) : undefined,
  );
  const h2Verdict: Verdict = $derived(
    target !== "dsr" && (h2FezNew?.r2CiLow ?? 0) >= BAR && (h2KingstonNew?.r2CiLow ?? 0) >= BAR ? "pass" : "fail",
  );

  const h3UnseenIbm = $derived(recFor("ibm_marrakesh")?.row);
  const h3SameProviderVerdict: Verdict = $derived((h3UnseenIbm?.r2 ?? 0) >= BAR ? "pass" : "fail");
  const h3CrossProviderVerdict: Verdict = $derived(
    providerTransferRows.length > 0 && providerTransferRows.every((r) => (r.r2 ?? -1) >= BAR) ? "pass" : "fail",
  );
  const h4CombinedVerdict: Verdict = $derived(h4Added?.verdict === "a_better" ? "pass" : "fail");

  const badgeClass = (v: Verdict) => (v === "pass" ? "ok" : "bad");
</script>

<section class="findings" aria-label="Findings">
  {#if $valStore.error || $pooledStore.error}
    <p role="alert" class="note">{$valStore.error?.message ?? $pooledStore.error?.message}</p>
  {:else if !validation.current || !estimation.pooled}
    <p role="status" class="note">Current model findings are unavailable for this export.</p>
  {:else if !valData || !pooled}
    <p role="status" class="note">Reading the latest multi-provider findings…</p>
  {:else}
    <div class="lead">
      <p class="eyebrow">The question</p>
      <h2>
        Can we tell how well a quantum program will run, before paying to run
        it?
      </h2>
      <p class="intro-text">
        Quantum computers are noisy: the same program gives a correct answer
        only part of the time, and every run is billed. This project measures a
        program's structure <strong>before</strong> it runs — a short list of
        numbers we call its <strong>footprint</strong> — and tests whether
        machine learning predicts execution quality across
        {pooled.jobs.toLocaleString()} training runs and {totalHeldOutJobs} held-out
        runs on {orderedChips.length} chips from {providerCount} providers (IBM,
        Rigetti, and IonQ).
      </p>
    </div>

    <div class="settings controls">
      <Select
        label="Quality measure"
        value={target}
        options={TARGET_ORDER}
        format={(k) => TARGETS[k].name}
        onchange={(v) => (target = v)}
      />
      <p class="note measure">{T.name}: {T.plain}.</p>
    </div>

    <CardCarousel label="Prediction accuracy per chip" itemLabels={orderedChips.map((c) => chipName(c.backend))}>
      {#each orderedChips as c (c.backend)}
        {@const rec = recFor(c.backend)}
        {@const r = rec?.row}
        {@const noChipId = c.backend === "Cepheus-1-108Q" || c.backend === "Forte-1" ? scoreFor(c.backend, "pooled", "circuit_only") : undefined}
        {@const pooledChip = c.backend === "Cepheus-1-108Q" ? scoreFor(c.backend, "pooled", "circuit_chip") : undefined}
        <div class="carousel-slide" role="none">
          <article class="tile" role="listitem">
            <p class="tile-chip">
              <span>{chipName(c.backend)}</span>
              {#if c.qpu === "unseen"}
                <span class="tag warm">never trained on</span>
              {:else if c.backend === "Forte-1"}
                <span class="tag warm">7 train · {c.jobs} test</span>
              {:else if c.backend === "Cepheus-1-108Q"}
                <span class="tag">{rigettiTrainJobs} train · {c.jobs} test</span>
              {:else}
                <span class="tag">trained on</span>
              {/if}
            </p>
            {#if r}
              <p class="tile-value">± {points(r.mae)}</p>
              <p class="tile-sub">typical error · {rec?.modelLabel}</p>
              <p class="tile-meta">
                {#if c.backend === "Forte-1"}
                  Too few circuits for R²
                {:else}
                  Score {fmt(r.r2)}
                  {#if r.r2CiLow != null && r.r2CiHigh != null}
                    <span class="dim">(likely {fmt(r.r2CiLow)} to {fmt(r.r2CiHigh)})</span>
                  {/if}
                {/if}
                <br />
                {r.configs} circuits · {r.jobs} held-out runs
              </p>
              {#if pooledChip || noChipId}
                <p class="tile-extra">
                  {#if pooledChip}Pooled + chip name: ± {points(pooledChip.mae)} (Score {fmt(pooledChip.r2)}){/if}
                  {#if pooledChip && noChipId}<br />{/if}
                  {#if noChipId}No chip id: ± {points(noChipId.mae)}{/if}
                </p>
              {/if}
            {:else}
              <p class="tile-meta">No held-out score for this measure.</p>
            {/if}
          </article>
        </div>
      {/each}
    </CardCarousel>
    <p class="note">
      How to read it: a prediction of 80% with an error of ± 5 points means the
      chip usually measures between 75% and 85%. Score (R²) is the share of
      variation between circuits explained by the model (target bar {BAR.toFixed(2)};
      negative R² means worse than predicting the test average). Every model
      below uses 100% aligned compiled features on Braket (mapping
      <code>submitted.*</code> to <code>b.*</code>).
    </p>

    <article class="card">
      <div class="card-head">
        <div>
          <h3>Predicted before running vs measured on the chip</h3>
          <p class="note">
            Each mark is one held-out circuit on {chipName(activeChip)} using its
            <strong>{activeRec?.modelLabel.toLowerCase() ?? "recommended model"}</strong>.
            On the diagonal, the prediction was exact.
          </p>
        </div>
        <div class="settings chip-select">
          <Select
            label="Chip"
            value={activeChip}
            options={chipIds}
            format={chipName}
            onchange={(v) => (chip = v)}
          />
        </div>
      </div>
      <div class="legend" aria-hidden="true">
        {#each Object.values(GROUPS) as g}
          <span><i class="sym {g.symbol}" style="--c:{g.color}"></i>{g.name}</span>
        {/each}
        <span><i class="rule"></i>Perfect prediction</span>
      </div>
      {#if plottedPoints.length}
        <EChart
          option={parityChart(plottedPoints, T.name)}
          replace
          class="plot"
          style="height:min(62vw,420px)"
          label="Predicted against measured {T.name} for {chipName(activeChip)}"
        />
      {:else}
        <p class="note">No held-out measurements to plot for this selection.</p>
      {/if}
    </article>

    {#if cmpData}
      <article class="card">
        <h3>Which model should be used? (IBM comparison)</h3>
        <p class="note">
          Five ways of building the predictor, scored on the same {cmpData.jobs}
          unseen IBM runs. Higher score is better; the error is in points on the
          0–100 scale.
        </p>
        <div class="table-scroll">
          <table>
            <thead>
              <tr>
                <th scope="col">Model</th>
                {#each ibmChips as c}
                  <th scope="col">{chipName(c)}{ibmUnseen.includes(c) ? " (new chip)" : ""}</th>
                {/each}
                <th scope="col">Against the best</th>
              </tr>
            </thead>
            <tbody>
              {#each modelRows as m (m.id)}
                <tr class:best={m.id === "per_chip"}>
                  <th scope="row">
                    {m.name} <span class="role {m.id}">{m.role}</span>
                    <span class="sub">{m.plain}</span>
                  </th>
                  {#each m.cells as cell, i}
                    <td data-label={chipName(ibmChips[i])}>
                      <span class="num">{fmt(cell?.r2)}</span><span class="sub">± {points(cell?.mae)}</span>
                    </td>
                  {/each}
                  <td data-label="Against the best">
                    {#if m.verdict === undefined}
                      <span class="sub">reference</span>
                    {:else}
                      <span
                        class="verdict {m.verdict === 'better' ? 'bad' : m.verdict === 'worse' ? 'ok' : 'mid'}"
                      >
                        {m.verdict === "better" ? "Worse" : m.verdict === "worse" ? "Better" : "No clear difference"}
                      </span>
                      <span class="sub">{fmt(-(m.diff?.diff ?? 0), 3)} score</span>
                    {/if}
                  </td>
                </tr>
              {/each}
            </tbody>
          </table>
        </div>
        <p class="note">
          <strong>Decision.</strong> Use one model per chip on chips with
          dedicated training data (IBM Fez, IBM Kingston, and Rigetti Cepheus-1-108Q
          with {rigettiTrainJobs} training runs: ± {points(scoreFor("Cepheus-1-108Q", "Cepheus-1-108Q")?.mae)}
          held-out error), the shared IBM model on an unseen IBM chip
          (Marrakesh), and <strong>pooled + chip name</strong> on ultra-small
          chips (IonQ, 7 train runs) or when pooling boosts distributional targets
          on Rigetti (TVD R² {fmt(findScore(valData.scores, { backend: "Cepheus-1-108Q", scope: "pooled", target: "tvd", regime: "circuit_chip", group: "all" })?.r2)},
          Hellinger R² {fmt(findScore(valData.scores, { backend: "Cepheus-1-108Q", scope: "pooled", target: "hellinger", regime: "circuit_chip", group: "all" })?.r2)}).
        </p>
      </article>
    {/if}

    <h3 class="section-title">Hypothesis verdicts</h3>
    <div class="claims">
      <article class="claim">
        <div class="claim-head">
          <div class="claim-title">
            <span class="status {badgeClass(h1Verdict)}">{VERDICT_LABEL[h1Verdict]}</span>
            <span>{HYPOTHESES.h1.id} · {HYPOTHESES.h1.title}</span>
          </div>
          <span class="tip">
            <button type="button" class="tip-btn" aria-label="Validation rule for H1" aria-describedby="tip-h1">?</button>
            <span id="tip-h1" class="tip-box" role="tooltip">{HYPOTHESES.h1.criterion}</span>
          </span>
        </div>
        <blockquote class="hyp-quote">{HYPOTHESES.h1.text}</blockquote>
        {#if target === "dsr"}
          <ul class="hyp-points">
            <li>
              <strong>IBM:</strong> fails on every chip — R² {fmt(ibmTrain?.r2)} in training
              ({ibmChips.map((c) => `${chipName(c).replace("IBM ", "")} ${fmt(recFor(c)?.row.r2)}`).join(", ")} held-out).
            </li>
            <li>
              <strong>Rigetti:</strong> standalone model reaches R² {fmt(recFor("Cepheus-1-108Q")?.row.r2)}
              (± {points(recFor("Cepheus-1-108Q")?.row.mae)}), pooled + chip name {fmt(scoreFor("Cepheus-1-108Q", "pooled", "circuit_chip")?.r2)} — also below {BAR.toFixed(2)}.
            </li>
            <li>
              <strong>Why:</strong> DSR's hard zero floor drops sharply once noise overtakes the target state, making it harder to predict from circuit structure alone than Success, Hellinger, or TVD.
            </li>
          </ul>
        {:else}
          <ul class="hyp-points">
            <li>
              <strong>IBM (3 chips, 252 held-out runs):</strong> every chip clears the {BAR.toFixed(2)} bar —
              {ibmChips.map((c) => `${chipName(c).replace("IBM ", "")} ${fmt(recFor(c)?.row.r2)} (± ${points(recFor(c)?.row.mae)})`).join(", ")}.
            </li>
            <li>
              <strong>Rigetti ({rigettiTrainJobs} train → {recFor("Cepheus-1-108Q")?.row.jobs ?? 68} held-out runs):</strong>
              standalone model reaches R² <strong>{fmt(recFor("Cepheus-1-108Q")?.row.r2)}</strong>
              (± {points(recFor("Cepheus-1-108Q")?.row.mae)}); pooled + chip name reaches
              <strong>{fmt(scoreFor("Cepheus-1-108Q", "pooled", "circuit_chip")?.r2)}</strong>
              (± {points(scoreFor("Cepheus-1-108Q", "pooled", "circuit_chip")?.mae)}) and clears the {BAR.toFixed(2)} CI bar on TVD ({fmt(findScore(valData.scores, { backend: "Cepheus-1-108Q", scope: "pooled", target: "tvd", regime: "circuit_chip", group: "all" })?.r2)}).
            </li>
            <li>
              <strong>Takeaway:</strong> pre-runtime circuit structure reliably predicts {T.name.toLowerCase()} on both superconducting providers (IBM and Rigetti).
            </li>
          </ul>
        {/if}
      </article>

      <article class="claim">
        <div class="claim-head">
          <div class="claim-title">
            <span class="status {badgeClass(h2Verdict)}">{VERDICT_LABEL[h2Verdict]}</span>
            <span>{HYPOTHESES.h2.id} · {HYPOTHESES.h2.title}</span>
          </div>
          <span class="tip">
            <button type="button" class="tip-btn" aria-label="Validation rule for H2" aria-describedby="tip-h2">?</button>
            <span id="tip-h2" class="tip-box" role="tooltip">{HYPOTHESES.h2.criterion}</span>
          </span>
        </div>
        <blockquote class="hyp-quote">{HYPOTHESES.h2.text}</blockquote>
        {#if target === "dsr"}
          <ul class="hyp-points">
            <li>
              <strong>IBM (14 unseen configs/chip):</strong> fails on DSR — Fez R² {fmt(h2FezNew?.r2)}, Kingston {fmt(h2KingstonNew?.r2)}.
            </li>
            <li>
              <strong>Rigetti ({h2RigettiNew?.configs ?? 20} unseen configs):</strong> standalone model reaches R² {fmt(h2RigettiNew?.r2)} (± {points(h2RigettiNew?.mae)}), below {BAR.toFixed(2)}.
            </li>
          </ul>
        {:else}
          <ul class="hyp-points">
            <li>
              <strong>IBM (14 unseen configs / 28 runs per chip):</strong> both trained chips pass the {BAR.toFixed(2)} CI bar on unseen secrets, input states, and seeds —
              Fez <strong>{fmt(h2FezNew?.r2)}</strong> (± {points(h2FezNew?.mae)}),
              Kingston <strong>{fmt(h2KingstonNew?.r2)}</strong> (± {points(h2KingstonNew?.mae)}),
              unseen Marrakesh <strong>{fmt(h2MarrakeshNew?.r2)}</strong> (± {points(h2MarrakeshNew?.mae)}).
            </li>
            <li>
              <strong>Rigetti ({h2RigettiNew?.configs ?? 20} unseen configs / {h2RigettiNew?.jobs ?? 52} runs):</strong>
              standalone Rigetti model reaches R² <strong>{fmt(h2RigettiNew?.r2)}</strong> (± {points(h2RigettiNew?.mae)}) on {T.name.toLowerCase()},
              clearing {BAR.toFixed(2)} on Hellinger ({fmt(findScore(valData.scores, { backend: "Cepheus-1-108Q", scope: "Cepheus-1-108Q", target: "hellinger", regime: "circuit_only", group: "new" })?.r2)})
              and TVD ({fmt(findScore(valData.scores, { backend: "Cepheus-1-108Q", scope: "Cepheus-1-108Q", target: "tvd", regime: "circuit_only", group: "new" })?.r2)}).
            </li>
            <li>
              <strong>Boundary (larger sizes &amp; unseen algorithms):</strong>
              plain ML breaks outside trained widths (IBM prospective larger: Kingston {fmt(h2KingstonExtrap?.r2)}, Fez {fmt(h2FezExtrap?.r2)}; strict scaling best {fmt(maxR2(scalingPlain))}; leave-algorithm-out {fmt(maxR2(zeroShot))}).
              {#if scalingResidual.length}
                Adding an analytical M2 prior recovers Oracle ({fmt(residualFor("oracle")?.r2)}) and Fourier ({fmt(residualFor("fourier")?.r2)}) scaling on IBM, not Entanglement ({fmt(residualFor("entanglement")?.r2)}).
              {/if}
            </li>
          </ul>
        {/if}
      </article>

      <article class="claim">
        <div class="claim-head">
          <div class="claim-title">
            <span>{HYPOTHESES.h3.id} · {HYPOTHESES.h3.title}</span>
          </div>
          <span class="tip">
            <button type="button" class="tip-btn" aria-label="Validation rule for H3" aria-describedby="tip-h3">?</button>
            <span id="tip-h3" class="tip-box" role="tooltip">{HYPOTHESES.h3.criterion}</span>
          </span>
        </div>
        <blockquote class="hyp-quote">{HYPOTHESES.h3.text}</blockquote>
        <div class="sub-verdicts">
          <p>
            <span class="status {badgeClass(h3SameProviderVerdict)}">{VERDICT_LABEL[h3SameProviderVerdict]}</span>
            <strong>Same provider (IBM → unseen IBM):</strong> shared IBM model transfers
            zero-shot to unseen IBM Marrakesh at R² <strong>{fmt(h3UnseenIbm?.r2)}</strong> (± {points(h3UnseenIbm?.mae)}).
          </p>
          <p>
            <span class="status {badgeClass(h3CrossProviderVerdict)}">{VERDICT_LABEL[h3CrossProviderVerdict]}</span>
            <strong>Across providers (zero-shot):</strong> fails between IBM, Rigetti, and IonQ even with 100% aligned features
            {#if providerTransferRows.length}
              ({providerTransferRows
                .map((r) => `${r.heldOutProvider.toUpperCase()} ${fmt(r.r2)}`)
                .join(", ")}).
            {/if}
          </p>
        </div>
        <ul class="hyp-points">
          <li>
            <strong>Rigetti &amp; IonQ lesson:</strong> hardware noise floors differ too strongly for one provider-blind model. Training {rigettiTrainJobs} Rigetti runs (or pooling with a chip indicator) restores accuracy on Rigetti ({fmt(recFor("Cepheus-1-108Q")?.row.r2)} chip-specific; {fmt(findScore(valData.scores, { backend: "Cepheus-1-108Q", scope: "pooled", target: "tvd", regime: "circuit_chip", group: "all" })?.r2)} TVD pooled + chip). IonQ (trapped-ion, 8/10 circuits at 93–100%) remains a separate noise regime.
          </li>
        </ul>
      </article>

      <article class="claim">
        <div class="claim-head">
          <div class="claim-title">
            <span class="status {badgeClass(h4CombinedVerdict)}">{VERDICT_LABEL[h4CombinedVerdict]}</span>
            <span>{HYPOTHESES.h4.id} · {HYPOTHESES.h4.title}</span>
          </div>
          <span class="tip">
            <button type="button" class="tip-btn" aria-label="Validation rule for H4" aria-describedby="tip-h4">?</button>
            <span id="tip-h4" class="tip-box" role="tooltip">{HYPOTHESES.h4.criterion}</span>
          </span>
        </div>
        <blockquote class="hyp-quote">{HYPOTHESES.h4.text}</blockquote>
        <ul class="hyp-points">
          <li>
            <strong>IBM:</strong> adding paradigm families (GHZ, BV, QFT, PE, Grover, vTP) on top of Random Volumetric lifts R² by
            <strong>+{fmt(h4IbmAdded?.diff, 2)}</strong> (<strong>+{fmt(h4Added?.diff, 2)}</strong> pooled).
            Random Volumetric spans 2–9 qubits (depth 77–1,028), while paradigm families extend to 20 qubits (GHZ) and depth 4–1,538 (Grover).
          </li>
          <li>
            <strong>Rigetti ({rigettiTrainJobs} train runs):</strong> paradigm families beat Random Volumetric both
            <strong>combined (+{fmt(rigettiH4Combined?.diff, 2)} R²)</strong> and
            <strong>at equal sample size (+{fmt(rigettiH4Matched?.diff, 2)} R², range {fmt(rigettiH4Matched?.ciLow)} to {fmt(rigettiH4Matched?.ciHigh)})</strong>,
            extending coverage from RV's 2–8 qubits (depth 61–450) to wide shallow circuits (up to 12 qubits, depth 3–13).
          </li>
          <li>
            <strong>Why it works:</strong> on both IBM and Rigetti, real algorithm families cover circuit structures and operational ranges that Random Volumetric alone misses.
          </li>
        </ul>
      </article>
    </div>

    <h3 class="section-title">Four things worth knowing</h3>
    <div class="claims four">
      <article class="claim plain">
        <p class="claim-head">Circuit size is the base; the footprint adds more</p>
        <p>
          On IBM, four plain counts (gates, depth, qubits, measurements) come
          within {fmt(Math.abs(sizeGain?.diff ?? 0), 3)} R² of the full footprint
          ({reading(sizeGain) === "better" ? "the full footprint is measurably better" : "no clear difference"}).
          On Rigetti ({rigettiTrainJobs} train runs), the full footprint beats
          those four counts in cross-validation ({fmt(rigettiTrain?.r2)} vs
          {fmt(rigettiSize)}).
          {#if stable.length}
            Top stable metrics:
            {stable.slice(0, 3).map((f) => f.name.toLowerCase()).join(", ")}.
          {/if}
        </p>
      </article>

      <article class="claim plain">
        <p class="claim-head">Published error rates did not help</p>
        <p>
          Adding same-day IBM calibration data changed the validation score by
          {fmt(-(calib?.diff ?? 0), 3)}
          ({reading(calib) === "better" ? "worse than without it" : "no clear difference"}).
          Device-only calibration fails on both IBM and Rigetti
          (Rigetti hardware-only R² {fmt(rigettiHardwareOnly)}); circuit
          structure carries the predictive signal.
        </p>
      </article>

      <article class="claim plain">
        <p class="claim-head">One circuit family was inflating the score</p>
        <p>
          Shor's algorithm sits at chance on these chips, so guessing low earns
          artificial R². Including it raised the IBM training score from
          {fmt(ibmTrain?.r2)} to {fmt(ibmTrain?.withAnchor)}. All headline scores
          here exclude it.
        </p>
      </article>

      <article class="claim plain">
        <p class="claim-head">Braket decay &amp; calibration stability</p>
        <p>
          {#if rigettiDecay && rigettiPairs.length}
            On Rigetti ({rigettiDecay.jobs} jobs across 3 development windows),
            <strong>{rigettiRepeated} of {rigettiPairs.length} comparable pairs</strong>
            showed similar success-rate decay per logical qubit within {rigettiDecay.tolerance} pp.
          {:else if rigettiDecay}
            Rigetti has no pairs with enough comparable windows for decay.
          {/if}
          {#if rigettiAnchorMae != null}
            Anchor circuits re-run in Stage 3 stayed within ± {points(rigettiAnchorMae)}
            of predictions.
          {/if}
          {#if ionqDecay && !ionqHasDecay}
            IonQ ({ionqDecay.jobs} jobs, 1 window) has too few shared levels per
            pair for decay slopes.
          {/if}
        </p>
      </article>
    </div>

    <article class="card">
      <h3>Limits</h3>
      <ul class="limits">
        <li>
          <strong>Provider sample sizes:</strong> training holds 2,409 IBM jobs
          vs {rigettiTrainJobs} Rigetti and 7 IonQ jobs (IonQ skipped development
          window 2 to stay inside the Braket budget cap; 4 IonQ prospective
          validation tasks remain prepared for after IonQ Forte-1 maintenance
          ends on Dec 18, 2026).
        </li>
        <li>
          <strong>Compiled vs submitted circuits on Braket:</strong> Braket
          exports decomposed submitted circuits (<code>submitted.*</code>,
          aligned to <code>b.*</code> in training) rather than vendor-routed
          final physical layouts, so routing-induced SWAP overhead is not
          directly observed on Braket.
        </li>
        <li>
          <strong>Held-out set sizes:</strong> headline scores cover 41 circuits
          (82 runs, excluding the Shor anchor) per IBM chip,
          {orderedChips.find((c) => c.backend === "Cepheus-1-108Q")?.configs ?? 28}
          circuits ({orderedChips.find((c) => c.backend === "Cepheus-1-108Q")?.jobs ?? 68}
          runs, including 44 Stage 3 prospective runs) on Rigetti, and
          {orderedChips.find((c) => c.backend === "Forte-1")?.configs ?? 3}
          circuits on IonQ (too small for R²; error is reported in points only).
        </li>
        <li>
          <strong>Pre-registered vs retrained evaluation:</strong> IBM's model
          comparison table was evaluated after selecting the model family, and
          retraining Rigetti with <code>development-3</code> ({rigettiTrainJobs}
          train runs) makes the current 68-run Rigetti score a post-retraining
          holdout check (the pre-registered 72-train Stage 3 scores remain
          archived separately in <code>predictions.json</code>).
        </li>
      </ul>
      <p class="links">
        Details:
        <button type="button" onclick={() => onnavigate("methodology")}>Methodology</button>
        <button type="button" onclick={() => onnavigate("validation")}>Models in action</button>
        <button type="button" onclick={() => onnavigate("decay")}>Compare decay</button>
        <button type="button" onclick={() => onnavigate("footprint")}>Footprint metrics</button>
        <button type="button" onclick={() => onnavigate("estimation")}>Model training &amp; CV</button>
        <button type="button" onclick={() => onnavigate("cost")}>Execution cost</button>
        <button type="button" onclick={() => onnavigate("playground")}>Playground</button>
        <button type="button" onclick={() => onnavigate("range")}>Raw experiment data</button>
      </p>
    </article>
  {/if}
</section>

<style>
  .findings {
    padding: 4px 0 18px;
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 18px;
    min-width: 0;
  }
  .lead h2 {
    font:
      500 clamp(1.5rem, 2.8vw, 2.3rem) / 1.18 Georgia,
      serif;
    letter-spacing: -0.02em;
    margin: 2px 0 10px;
    max-width: 22em;
  }
  .intro-text {
    max-width: 780px;
    color: var(--muted);
    line-height: 1.6;
  }
  .controls {
    align-items: end;
    border-bottom: 1px solid var(--line);
    padding-bottom: 14px;
    margin: 0;
  }
  .controls :global(label) {
    flex: 0 1 240px;
    min-width: 0;
  }
  .controls :global(select),
  .card-head :global(select) {
    width: 100%;
    min-width: 0;
  }
  .measure {
    flex: 1 1 260px;
    margin: 0;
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
  .tile-chip {
    font-weight: 650;
    font-size: 0.94rem;
    display: flex;
    justify-content: space-between;
    gap: 4px 8px;
    align-items: center;
    flex-wrap: wrap;
  }
  .tile-value {
    font-size: 1.85rem;
    font-weight: 650;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.02em;
    margin-top: 6px;
  }
  .tile-sub {
    font-size: 0.8rem;
    color: var(--muted);
    line-height: 1.4;
  }
  .tile-meta {
    font-size: 0.8rem;
    color: var(--ink);
    line-height: 1.5;
    margin-top: 6px;
  }
  .tile-extra {
    font-size: 0.76rem;
    color: var(--muted);
    border-top: 1px solid var(--line);
    padding-top: 8px;
    margin-top: auto;
    line-height: 1.45;
  }
  .tile-meta:has(+ .tile-extra) {
    margin-bottom: 10px;
  }
  .dim {
    color: var(--muted);
  }
  .tag {
    font-size: 0.64rem;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    padding: 2px 6px;
    border-radius: 4px;
    background: #e8efec;
    color: var(--ink);
    white-space: nowrap;
  }
  .tag.warm {
    background: #fdeee6;
  }
  .card {
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: 16px 18px;
    min-width: 0;
    background: #fff;
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 10px;
  }
  .card h3,
  .section-title {
    font-size: 1.02rem;
  }
  .section-title {
    margin-top: 6px;
  }
  .card-head {
    display: flex;
    justify-content: space-between;
    align-items: end;
    gap: 12px;
    flex-wrap: wrap;
  }
  .chip-select {
    margin: 0;
    flex: 0 1 220px;
  }
  .chip-select :global(label) {
    width: 100%;
  }
  .note {
    font-size: 0.86rem;
    color: var(--muted);
    line-height: 1.5;
    max-width: 840px;
  }
  .legend {
    display: flex;
    flex-wrap: wrap;
    gap: 6px 18px;
    font-size: 0.8rem;
    color: var(--ink);
  }
  .legend span {
    display: inline-flex;
    align-items: center;
    gap: 7px;
  }
  .sym {
    display: inline-block;
    width: 10px;
    height: 10px;
    background: var(--c);
  }
  .sym.circle {
    border-radius: 50%;
  }
  .sym.diamond {
    transform: rotate(45deg);
    width: 9px;
    height: 9px;
  }
  .sym.triangle {
    width: 0;
    height: 0;
    background: none;
    border-left: 6px solid transparent;
    border-right: 6px solid transparent;
    border-bottom: 10px solid var(--c);
  }
  .rule {
    display: inline-block;
    width: 16px;
    height: 1px;
    background: #a2b6b2;
  }
  .table-scroll {
    overflow-x: auto;
  }
  table {
    border-collapse: collapse;
    width: 100%;
    font-size: 0.88rem;
  }
  th,
  td {
    text-align: left;
    padding: 9px 10px;
    border-bottom: 1px solid var(--line);
    vertical-align: top;
  }
  thead th {
    font-size: 0.76rem;
    color: var(--muted);
    font-weight: 650;
  }
  tbody th {
    font-weight: 600;
    min-width: 14rem;
    max-width: 24rem;
  }
  tr.best th {
    box-shadow: inset 3px 0 0 var(--teal);
  }
  .num {
    display: block;
    font-size: 1.05rem;
    font-weight: 650;
    font-variant-numeric: tabular-nums;
  }
  .sub {
    display: block;
    font-size: 0.76rem;
    color: var(--muted);
    font-weight: 400;
    line-height: 1.4;
    margin-top: 2px;
  }
  .role {
    font-size: 0.66rem;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    padding: 2px 6px;
    border-radius: 4px;
    background: #eef1ee;
    color: #46524f;
    margin-left: 4px;
    white-space: nowrap;
  }
  .role.per_chip {
    background: #dcefe9;
    color: #0b4f45;
  }
  .verdict,
  .status {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 4px;
    font-size: 0.72rem;
    font-weight: 700;
    white-space: nowrap;
  }
  .ok {
    background: #dcfce7;
    color: #166534;
  }
  .bad {
    background: #fae5dc;
    color: #9a3412;
  }
  .mid {
    background: #fdf3d7;
    color: #7a5200;
  }
  .verdict.mid {
    background: #eef1ee;
    color: #46524f;
  }
  .claims {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 420px), 1fr));
    gap: 12px;
  }
  .claims.four {
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 260px), 1fr));
  }
  .claim {
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: 14px 16px;
    background: #fff;
    display: grid;
    gap: 8px;
    align-content: start;
  }
  .claim p {
    font-size: 0.88rem;
    line-height: 1.55;
    color: var(--ink);
  }
  .claim-head {
    font-weight: 650;
    font-size: 0.92rem;
    display: flex;
    justify-content: space-between;
    gap: 8px;
    align-items: flex-start;
  }
  .claim-title {
    display: flex;
    gap: 8px;
    align-items: center;
    flex-wrap: wrap;
    min-width: 0;
  }
  .hyp-quote {
    margin: 0;
    padding: 6px 10px;
    border-left: 3px solid var(--line);
    background: #f8faf7;
    border-radius: 0 6px 6px 0;
    font-size: 0.82rem;
    font-style: italic;
    line-height: 1.5;
    color: var(--muted);
  }
  .tip {
    position: relative;
    flex: none;
  }
  .tip-btn {
    display: grid;
    place-items: center;
    width: 22px;
    height: 22px;
    padding: 0;
    border-radius: 50%;
    border: 1px solid var(--line);
    background: #f4f6f1;
    color: var(--muted);
    font: inherit;
    font-size: 0.74rem;
    font-weight: 700;
    cursor: help;
  }
  .tip-btn:hover,
  .tip-btn:focus-visible {
    background: #e3ece7;
    color: var(--ink);
    border-color: var(--teal);
  }
  .tip-box {
    position: absolute;
    right: 0;
    top: calc(100% + 6px);
    z-index: 20;
    width: min(320px, calc(100vw - 56px));
    padding: 10px 12px;
    border-radius: 8px;
    background: #143e39;
    color: #f4f8f2;
    font-size: 0.78rem;
    font-weight: 450;
    line-height: 1.45;
    box-shadow: 0 8px 24px #0e2e2a33;
    opacity: 0;
    visibility: hidden;
    pointer-events: none;
    transition: opacity 120ms ease;
  }
  .tip:hover .tip-box,
  .tip:focus-within .tip-box {
    opacity: 1;
    visibility: visible;
  }
  .sub-verdicts {
    display: grid;
    gap: 8px;
  }
  .sub-verdicts .status {
    margin-right: 6px;
  }
  .hyp-points {
    margin: 0;
    padding-left: 18px;
    display: grid;
    gap: 6px;
    font-size: 0.86rem;
    line-height: 1.5;
    color: var(--ink);
  }
  .hyp-points li::marker {
    color: var(--teal);
  }
  .claim.plain {
    background: #fbfcf9;
  }
  .limits {
    margin: 0;
    padding-left: 18px;
    font-size: 0.88rem;
    line-height: 1.6;
    color: var(--ink);
    display: grid;
    gap: 4px;
  }
  .links {
    font-size: 0.86rem;
    color: var(--muted);
    display: flex;
    gap: 8px;
    align-items: center;
    flex-wrap: wrap;
  }
  .links button {
    font: inherit;
    color: var(--teal);
    background: none;
    border: 1px solid var(--line);
    border-radius: 6px;
    padding: 4px 10px;
    cursor: pointer;
  }
  .links button:hover {
    background: #eef4f1;
  }
  @media (max-width: 640px) {
    thead {
      display: none;
    }
    table,
    tbody,
    tr,
    th,
    td {
      display: block;
      width: 100%;
    }
    tbody tr {
      border-bottom: 1px solid var(--line);
      padding: 6px 0;
    }
    tbody th,
    tbody td {
      border: 0;
      padding: 4px 6px;
      max-width: none;
    }
    tbody td::before {
      content: attr(data-label);
      display: block;
      font-size: 0.7rem;
      font-weight: 650;
      color: var(--muted);
    }
    tr.best th {
      box-shadow: none;
      border-left: 3px solid var(--teal);
    }
  }
</style>
