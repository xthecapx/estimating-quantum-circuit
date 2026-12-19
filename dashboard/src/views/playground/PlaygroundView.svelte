<script lang="ts">
  import { errorText } from "../../lib/domain/evidence";
  import type { PlaygroundChoices } from "../../lib/state/dashboard";
  import { playgroundCostData, playgroundManifestData, playgroundModelData } from "../../lib/data/load";
  import InfoTip from "../../lib/ui/InfoTip.svelte";
  import Select from "../../lib/ui/Select.svelte";
  import { footprintMetric } from "../estimation/footprintMetrics";
  import { TARGET_LABELS, VERDICT_LABELS } from "../estimation/model";
  import {
    calculateBraketCost,
    predictIbmCost,
    predictQuality,
    type CostPreset,
    type PlaygroundFeatureStat,
    type PlaygroundPreset,
  } from "./infer";

  let {
    reports,
    choices,
    onchange,
  }: {
    reports?: { manifest: string; files: Record<string, string> } | null;
    choices: PlaygroundChoices;
    onchange: (v: PlaygroundChoices) => void;
  } = $props();

  const CHIP_NAMES: Record<string, string> = {
    ibm_fez: "IBM Fez",
    ibm_kingston: "IBM Kingston",
    ibm_marrakesh: "IBM Marrakesh (unseen)",
    "Cepheus-1-108Q": "Rigetti Cepheus-1-108Q",
    "Forte-Enterprise-1": "IonQ Forte-Enterprise-1",
    "Forte-1": "IonQ Forte-1 (unseen)",
    unseen: "Unseen chip (no chip indicator)",
  };

  const TARGET_ORDER = ["success", "hellinger", "tvd", "dsr", "success_adj"] as const;
  const SHOT_OPTIONS = ["256", "512", "1024", "2048", "4096", "8192", "16384", "32768", "custom"] as const;

  const COST_INFO: Record<string, { label: string; key: string; meaning: string }> = {
    durationUs: {
      label: "Scheduled duration (µs)",
      key: "c.duration_s",
      meaning: "Scheduled single-shot execution time of the compiled IBM circuit in microseconds. Ignored for dynamic circuits.",
    },
    pricePerRu: {
      label: "Price per RU (USD)",
      key: "1 RU = 60 s QPU time",
      meaning: "Optional dollar rate per IBM Resource Unit (1 minute of QPU time) to convert predicted RUs into USD.",
    },
    twirling: {
      label: "Gate twirling",
      key: "g.twirling_gates",
      meaning: "Pauli gate twirling randomizes two-qubit errors; adds a small per-job overhead and per-shot duration multiplier.",
    },
    dynamic: {
      label: "Dynamic circuit",
      key: "g.dynamic_circuit",
      meaning: "Circuits with mid-circuit measurements and feed-forward cannot be statically scheduled; duration uses the training median.",
    },
    dd: {
      label: "Dynamical decoupling",
      key: "g.dynamical_decoupling",
      meaning: "Inserts idle-qubit pulse sequences to suppress decoherence; included as an input to the 1,024-shot GBR residual.",
    },
    depth: {
      label: "Compiled ISA depth",
      key: "b.depth",
      meaning: "Longest layer path through the transpiled IBM ISA circuit.",
    },
    twoQubitGates: {
      label: "Two-qubit gates",
      key: "b.two_qubit_gates",
      meaning: "Total count of two-qubit entangling gates (ECR/CZ) in the compiled circuit.",
    },
    twoQubitDepth: {
      label: "Two-qubit depth",
      key: "b.two_qubit_depth",
      meaning: "Critical-path depth counting only layers that contain two-qubit gates.",
    },
    size: {
      label: "Total operations",
      key: "b.size",
      meaning: "Total number of instructions in the compiled circuit (gates plus measurements).",
    },
    numQubits: {
      label: "Active qubits",
      key: "b.QiskitMetrics.basic_metrics.num_qubits",
      meaning: "Number of qubits present in the compiled circuit.",
    },
    measures: {
      label: "Measurements",
      key: "b.count_ops.measure",
      meaning: "Total number of measurement instructions in the compiled circuit.",
    },
    braketShots: {
      label: "Shots per task",
      key: "meta.shots",
      meaning: "Number of circuit executions per AWS Braket quantum task. Billed linearly at each QPU's per-shot rate.",
    },
    braketTasks: {
      label: "Tasks / repetitions",
      key: "tasks",
      meaning: "Number of independent AWS Braket tasks submitted. Each task incurs a fixed $0.30 task fee.",
    },
  };

  const manifestRes = $derived(playgroundManifestData.watch(reports?.manifest));
  const manifest = $derived($manifestRes.data);

  const activeTab = $derived(choices.tab === "cost" ? "cost" : "quality");
  const scopes = $derived(manifest?.scopes ?? []);
  const scopeMeta = $derived(scopes.find((s) => s.scope === choices.scope) ?? scopes[0]);
  const availableTargets = $derived(scopeMeta ? TARGET_ORDER.filter((t) => t in scopeMeta.targets) : []);
  const targetKey = $derived(
    availableTargets.includes(choices.target as (typeof TARGET_ORDER)[number])
      ? choices.target
      : (availableTargets[0] ?? "success"),
  );
  const targetMeta = $derived(scopeMeta?.targets[targetKey]);
  const modelPublicFile = $derived(targetMeta && reports ? reports.files[targetMeta.file] : undefined);
  const modelRes = $derived(playgroundModelData.watch(modelPublicFile));
  const model = $derived($modelRes.data);

  const costPublicFile = $derived(manifest && reports ? reports.files[manifest.costModelFile] : undefined);
  const costRes = $derived(playgroundCostData.watch(activeTab === "cost" ? costPublicFile : undefined));
  const costModel = $derived($costRes.data);

  // Quality input state keyed by QWARD feature name
  let featureValues = $state<Record<string, number>>({});
  let selectedPresetKey = $state<string>("__medians__");
  let presetModified = $state(false);
  let jsonInput = $state("");
  let jsonStatus = $state("");
  let initializedScope = $state("");

  const featureStatsByName = $derived.by(() => {
    const map = new Map<string, PlaygroundFeatureStat>();
    for (const f of scopeMeta?.features ?? []) map.set(f.feature, f);
    return map;
  });

  const activeFeatures = $derived.by(() => {
    if (!model) return [] as (PlaygroundFeatureStat & { humanName: string; meaning: string; circuitKind: string })[];
    const list = model.features
      .filter((f) => !f.startsWith("chip."))
      .map((f) => {
        const stat = featureStatsByName.get(f) ?? {
          feature: f,
          label: f,
          category: "Circuit",
          isChipIndicator: false,
          integer: false,
          min: 0,
          p10: 0,
          median: 0,
          p90: 1,
          max: 1,
        };
        const def = footprintMetric(stat.feature, stat.label);
        const circuitKind = stat.feature.startsWith("a.")
          ? "Logical"
          : stat.feature.startsWith("b.")
            ? "Compiled"
            : "";
        return { ...stat, humanName: def.name, meaning: def.meaning, circuitKind };
      });
    // Disambiguate when both Logical (a.*) and Compiled (b.*) versions of the same metric appear.
    const counts = new Map<string, number>();
    for (const item of list) counts.set(item.humanName, (counts.get(item.humanName) ?? 0) + 1);
    return list.map((item) => ({
      ...item,
      humanName:
        (counts.get(item.humanName) ?? 0) > 1 && item.circuitKind
          ? `${item.humanName} (${item.circuitKind.toLowerCase()})`
          : item.humanName,
    }));
  });

  const presetOptions = $derived.by(() => {
    const ids = (scopeMeta?.presets ?? []).map((p) => p.id);
    if (presetModified) return ["__custom__", ...ids, "__medians__"];
    return [...ids, "__medians__"];
  });

  function formatPresetOption(id: string): string {
    if (id === "__custom__") return "Custom values (edited)";
    if (id === "__medians__") return "Training medians (baseline)";
    return scopeMeta?.presets.find((p) => p.id === id)?.label ?? id;
  }

  $effect(() => {
    if (!scopeMeta || initializedScope === scopeMeta.scope) return;
    initializedScope = scopeMeta.scope;
    const preset = scopeMeta.presets[0];
    if (preset) applyPreset(preset);
    else resetToMedians();
  });

  function onPresetSelect(id: string) {
    if (id === "__medians__") {
      resetToMedians();
      return;
    }
    const preset = scopeMeta?.presets.find((p) => p.id === id);
    if (preset) applyPreset(preset);
  }

  function applyPreset(preset: PlaygroundPreset) {
    if (!scopeMeta) return;
    const next: Record<string, number> = {};
    for (const stat of scopeMeta.features) {
      const pv = preset.values[stat.feature];
      next[stat.feature] = pv != null && Number.isFinite(pv) ? pv : stat.median;
    }
    featureValues = next;
    selectedPresetKey = preset.id;
    presetModified = false;
    jsonStatus = "";
    if (scopeMeta.hasChipSelector && scopeMeta.chips.includes(preset.backend)) {
      change({ chip: preset.backend });
    }
  }

  function resetToMedians() {
    if (!scopeMeta) return;
    const next: Record<string, number> = {};
    for (const stat of scopeMeta.features) next[stat.feature] = stat.median;
    featureValues = next;
    selectedPresetKey = "__medians__";
    presetModified = false;
    jsonStatus = "";
  }

  function setFeature(name: string, raw: number) {
    if (!Number.isFinite(raw)) return;
    featureValues = { ...featureValues, [name]: raw };
    presetModified = true;
    selectedPresetKey = "__custom__";
  }

  function applyJson() {
    try {
      const parsed = JSON.parse(jsonInput);
      if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
        jsonStatus = "Expected a JSON object mapping feature keys to numbers.";
        return;
      }
      const next = { ...featureValues };
      let applied = 0;
      for (const stat of activeFeatures) {
        if (stat.feature in parsed) {
          const val = Number((parsed as Record<string, unknown>)[stat.feature]);
          if (Number.isFinite(val)) {
            next[stat.feature] = val;
            applied++;
          }
        }
      }
      if (applied === 0) {
        jsonStatus = "No matching footprint feature keys found in the pasted JSON.";
        return;
      }
      featureValues = next;
      presetModified = true;
      selectedPresetKey = "__custom__";
      jsonStatus = `Applied ${applied} of ${activeFeatures.length} features.`;
    } catch {
      jsonStatus = "Invalid JSON syntax.";
    }
  }

  function exportJson() {
    const out: Record<string, number> = {};
    for (const stat of activeFeatures) {
      out[stat.feature] = featureValues[stat.feature] ?? stat.median;
    }
    jsonInput = JSON.stringify(out, null, 2);
    jsonStatus = "Copied current feature values into the JSON box.";
  }

  const pooledChip = $derived(
    scopeMeta?.hasChipSelector
      ? choices.chip === "unseen" || scopeMeta.chips.includes(choices.chip)
        ? choices.chip
        : (scopeMeta.chips[0] ?? "ibm_fez")
      : "",
  );

  const prediction = $derived.by(() => {
    if (!model) return null;
    const chipArg = pooledChip === "unseen" ? "" : pooledChip;
    return predictQuality(model, featureValues, chipArg);
  });

  const activePreset = $derived(scopeMeta?.presets.find((p) => p.id === selectedPresetKey));
  const presetObserved = $derived(activePreset && !presetModified ? activePreset.observed[targetKey] : null);

  const outOfRangeCount = $derived(
    activeFeatures.filter((stat) => {
      const v = featureValues[stat.feature];
      return v != null && (v < stat.min || v > stat.max);
    }).length,
  );

  // Cost estimator state
  let costInitialized = $state(false);
  let ibmChip = $state("ibm_fez");
  let ibmShotChoice = $state("1024");
  let ibmCustomShots = $state(1024);
  let ibmDurationUs = $state(120);
  let ibmTwirling = $state(false);
  let ibmDynamic = $state(false);
  let ibmDd = $state(false);
  let ibmDepth = $state(40);
  let ibmTwoQubitGates = $state(16);
  let ibmTwoQubitDepth = $state(12);
  let ibmSize = $state(80);
  let ibmNumQubits = $state(6);
  let ibmMeasures = $state(6);
  let ibmPricePerRu = $state("");
  let selectedCostPresetId = $state("");
  let braketShots = $state(1024);
  let braketTasks = $state(1);

  const ibmShots = $derived(ibmShotChoice === "custom" ? ibmCustomShots : Number(ibmShotChoice));

  $effect(() => {
    if (!costModel || costInitialized) return;
    costInitialized = true;
    if (costModel.presets[0]) applyCostPreset(costModel.presets[0]);
  });

  function applyCostPreset(p: CostPreset) {
    ibmChip = p.chip;
    const s = String(p.shots);
    if ((SHOT_OPTIONS as readonly string[]).includes(s)) {
      ibmShotChoice = s;
    } else {
      ibmShotChoice = "custom";
      ibmCustomShots = p.shots;
    }
    ibmDurationUs = Number(p.durationUs.toFixed(1));
    ibmTwirling = p.twirling === 1;
    ibmDynamic = p.dynamic === 1;
    ibmDd = p.dynamicalDecoupling === 1;
    ibmDepth = p.depth;
    ibmTwoQubitGates = p.twoQubitGates;
    ibmTwoQubitDepth = p.twoQubitDepth;
    ibmSize = p.size;
    ibmNumQubits = p.numQubits;
    ibmMeasures = p.measures;
    selectedCostPresetId = p.id;
  }

  function onCostPresetSelect(id: string) {
    const p = costModel?.presets.find((item) => item.id === id);
    if (p) applyCostPreset(p);
  }

  const ibmPrediction = $derived.by(() => {
    if (!costModel) return null;
    return predictIbmCost(costModel, {
      chip: ibmChip,
      shots: ibmShots,
      durationUs: ibmDynamic ? null : ibmDurationUs,
      twirling: ibmTwirling ? 1 : 0,
      dynamic: ibmDynamic ? 1 : 0,
      dynamicalDecoupling: ibmDd ? 1 : 0,
      depth: ibmDepth,
      twoQubitGates: ibmTwoQubitGates,
      twoQubitDepth: ibmTwoQubitDepth,
      size: ibmSize,
      numQubits: ibmNumQubits,
      measures: ibmMeasures,
    });
  });

  const parsedRuPrice = $derived.by(() => {
    const n = parseFloat(ibmPricePerRu);
    return Number.isFinite(n) && n >= 0 ? n : null;
  });

  function stepFor(stat: PlaygroundFeatureStat): number {
    if (stat.integer) return 1;
    const span = stat.max - stat.min;
    if (span <= 0) return 0.01;
    if (span <= 2) return 0.01;
    if (span <= 20) return 0.1;
    return 1;
  }

  function change(v: Partial<PlaygroundChoices>) {
    onchange({ ...choices, ...v });
  }

  function verdictClass(v?: string | null) {
    return v === "pass" ? "ok" : v === "fail" ? "bad" : "mid";
  }

  const fmtPct = (v: number | null | undefined) =>
    v == null || !Number.isFinite(v) ? "—" : `${(v * 100).toFixed(1)}%`;
  const fmtNum = (v: number | null | undefined, digits = 3) =>
    v == null || !Number.isFinite(v) ? "—" : v.toFixed(digits);
  const fmtUsd = (v: number) => `$${v < 0.01 ? v.toFixed(4) : v.toFixed(2)}`;
</script>

<section class="playground" aria-label="Model playground">
  <div class="lead">
    <p class="eyebrow">Interactive inference · runs locally in JavaScript</p>
    <h2>QAQS Model Playground</h2>
    <p class="intro-text">
      Choose a circuit or adjust its footprint to see the model’s prediction. The cost estimator predicts
      billed IBM time and estimates Braket charges using the displayed rates.
    </p>
  </div>

  <div class="subtabs" role="tablist" aria-label="Playground modes">
    <button
      type="button"
      role="tab"
      aria-selected={activeTab === "quality"}
      class:active={activeTab === "quality"}
      onclick={() => change({ tab: "quality" })}
    >
      Quality prediction
    </button>
    <button
      type="button"
      role="tab"
      aria-selected={activeTab === "cost"}
      class:active={activeTab === "cost"}
      onclick={() => change({ tab: "cost" })}
    >
      Cost estimator
    </button>
  </div>

  {#if $manifestRes.error}
    <p class="error" role="alert">The playground model manifest could not be loaded. Rebuild dashboard data and reload.</p>
  {:else if !reports?.manifest}
    <article class="card">
      <p role="status">
        No serialized playground models are bundled yet. Run <code>python dashboard/export_playground.py</code> and
        <code>python dashboard/build.py</code>.
      </p>
    </article>
  {:else if !manifest}
    <p role="status">Loading playground models…</p>
  {:else if activeTab === "quality"}
    <div class="settings scope-fields" role="group" aria-label="Quality prediction controls">
      <Select
        icon="chip"
        label="Chip / Model scope"
        value={scopeMeta?.scope ?? ""}
        options={scopes.map((s) => s.scope)}
        format={(id) => scopes.find((s) => s.scope === id)?.label ?? id}
        onchange={(scope) => change({ scope })}
      />
      <Select
        icon="compare"
        label="Quality measure"
        value={targetKey}
        options={[...availableTargets]}
        format={(t) => TARGET_LABELS[t] ?? t}
        onchange={(target) => change({ target })}
      />
      {#if scopeMeta?.hasChipSelector}
        <Select
          icon="chip"
          label="Target chip"
          value={pooledChip}
          options={[...scopeMeta.chips, "unseen"]}
          format={(c) => CHIP_NAMES[c] ?? c}
          onchange={(chip) => change({ chip })}
        />
      {/if}
      <Select
        icon="experiment"
        label="Circuit preset"
        value={selectedPresetKey}
        options={presetOptions}
        format={formatPresetOption}
        onchange={onPresetSelect}
      />
    </div>

    {#if $modelRes.error}
      <p class="error" role="alert">Could not load the selected model JSON.</p>
    {:else if !model}
      <p role="status">Loading {scopeMeta?.label} model…</p>
    {:else}
      <div class="mobile-prediction">Predicted {(TARGET_LABELS[targetKey] ?? targetKey).toLowerCase()}
        <strong>{targetKey === "success" ? fmtPct(prediction) : fmtNum(prediction)}</strong>
      </div>
      <div class="pg-grid">
        <article class="card">
          <div class="card-head">
            <div>
              <h3>Footprint inputs ({activeFeatures.length} metrics)</h3>
              <p class="note">
                Hover or click any <strong>i</strong> icon to see what the metric measures, its QWARD key, and its training range.
              </p>
            </div>
            {#if outOfRangeCount > 0}
              <span class="warn-pill">{outOfRangeCount} outside training range</span>
            {/if}
          </div>

          <div class="feature-grid">
            {#each activeFeatures as stat (stat.feature)}
              {@const val = featureValues[stat.feature] ?? stat.median}
              {@const oor = val < stat.min || val > stat.max}
              <div class="feat-item" class:oor>
                <div class="feat-head">
                  <label for="feat-{stat.feature}">{stat.humanName}</label>
                  <InfoTip
                    label={stat.humanName}
                    meaning={stat.meaning}
                    keyName={stat.feature}
                    meta={`${stat.circuitKind ? `${stat.circuitKind} circuit · ` : ""}Train range: ${stat.min} – ${stat.max} (median ${stat.median})`}
                  />
                  {#if oor}
                    <span class="oor-tag">extrapolating</span>
                  {/if}
                </div>
                <div class="feat-controls">
                  <input
                    id="feat-{stat.feature}"
                    type="number"
                    step={stepFor(stat)}
                    value={val}
                    oninput={(e) => setFeature(stat.feature, parseFloat(e.currentTarget.value))}
                  />
                  {#if stat.max > stat.min}
                    <input
                      type="range"
                      aria-label="{stat.humanName} slider"
                      min={stat.min}
                      max={stat.max}
                      step={stepFor(stat)}
                      value={Math.max(stat.min, Math.min(stat.max, val))}
                      oninput={(e) => setFeature(stat.feature, parseFloat(e.currentTarget.value))}
                    />
                  {/if}
                </div>
              </div>
            {/each}
          </div>

          <details class="json-box">
            <summary>Paste or copy footprint values as JSON</summary>
            <p class="note">Paste a QWARD feature dictionary keyed by column name (shown in each metric's info tooltip) to fill all inputs at once.</p>
            <textarea
              bind:value={jsonInput}
              rows="4"
              placeholder={'{"b.two_qubit_gates": 24, "b.depth": 32}'}
              aria-label="Footprint JSON input"
            ></textarea>
            <div class="json-actions">
              <button type="button" class="action-btn" onclick={applyJson}>Apply JSON</button>
              <button type="button" class="action-btn secondary" onclick={exportJson}>Copy current values</button>
              {#if jsonStatus}<span class="json-status">{jsonStatus}</span>{/if}
            </div>
          </details>
        </article>

        <aside class="card result-card" aria-label="Live quality prediction">
          <div class="result-top">
            <p class="eyebrow">{scopeMeta?.label}{#if pooledChip} · {CHIP_NAMES[pooledChip] ?? pooledChip}{/if}</p>
          </div>
          <h3>Predicted {(TARGET_LABELS[targetKey] ?? targetKey).toLowerCase()}</h3>
          <p class="big-score" aria-live="polite">{targetKey === "success" ? fmtPct(prediction) : fmtNum(prediction)}</p>
          <p class="score-sub">
            Raw score <strong>{fmtNum(prediction, 4)}</strong>
            {#if targetKey === "tvd"} · lower is better (distance from ideal){:else} · higher is better{/if}
          </p>

          <div class="meter" aria-hidden="true">
            <div
              class="meter-fill"
              class:invert={targetKey === "tvd"}
              style:width={`${Math.max(0, Math.min(100, (prediction ?? 0) * 100))}%`}
            ></div>
          </div>

          {#if presetObserved != null && activePreset}
            <div class="observed-box">
              <p class="obs-title">Observed on hardware ({activePreset.label})</p>
              <p class="obs-val">
                <strong>{targetKey === "success" ? fmtPct(presetObserved) : fmtNum(presetObserved)}</strong>
                <span>· Absolute error {errorText(targetKey,Math.abs((prediction ?? 0) - presetObserved))}</span>
              </p>
            </div>
          {/if}

          <div class="result-top">
            <strong>Model accuracy on unseen circuits</strong>
            {#if model.cv.h1Verdict}
              <span class="verdict {verdictClass(model.cv.h1Verdict)}">{VERDICT_LABELS[model.cv.h1Verdict]}</span>
            {/if}
          </div>
          <p class="band">Cross-validation MAE <strong>{errorText(targetKey,model.cv.mae)}</strong></p>
          <dl class="model-meta">
            <div><dt>Active model</dt><dd>{model.modelLabel || model.modelName}</dd></div>
            <div><dt>R² · 95% CI</dt><dd>{fmtNum(model.cv.r2, 3)}{#if model.cv.r2CiLow != null && model.cv.r2CiHigh != null} [{fmtNum(model.cv.r2CiLow, 2)}, {fmtNum(model.cv.r2CiHigh, 2)}]{/if}</dd></div>
            <div><dt>Training jobs</dt><dd>{model.trainRows.toLocaleString("en-US")}</dd></div>
            <div><dt>JS vs Python parity</dt><dd>max Δ {model.parityMaxDiff === 0 ? "< 1e-6" : model.parityMaxDiff}</dd></div>
          </dl>
        </aside>
      </div>
    {/if}
  {:else}
    {#if $costRes.error}
      <p class="error" role="alert">Could not load the serialized cost model.</p>
    {:else if !costModel}
      <p role="status">Loading cost model…</p>
    {:else}
      <div class="settings scope-fields" role="group" aria-label="IBM cost controls">
        <Select
          icon="chip"
          label="IBM chip"
          value={ibmChip}
          options={[...Object.keys(costModel.physical.perShotByChip), "unseen_ibm"]}
          format={(c) => CHIP_NAMES[c] ?? "Unseen IBM chip (fallback offset)"}
          onchange={(c) => (ibmChip = c)}
        />
        <Select
          icon="experiment"
          label="Circuit preset"
          value={selectedCostPresetId}
          options={costModel.presets.map((p) => p.id)}
          format={(id) => costModel.presets.find((p) => p.id === id)?.label ?? id}
          onchange={onCostPresetSelect}
        />
        <Select
          icon="shots"
          label="Shots"
          value={ibmShotChoice}
          options={[...SHOT_OPTIONS]}
          format={(s) => (s === "custom" ? "Custom shot count…" : `${Number(s).toLocaleString("en-US")} shots`)}
          onchange={(s) => (ibmShotChoice = s)}
        />
      </div>

      <article class="card">
        <div>
          <h3>IBM Quantum · Hybrid cost model inference</h3>
          <p class="note">
            Runs the fitted physical + gradient-boosted residual model directly in JavaScript to estimate QPU seconds
            and Resource Units (1 RU = 1 minute).
          </p>
        </div>

        <div class="pg-grid">
          <div class="cost-inputs">
            <div class="field-grid">
              {#if ibmShotChoice === "custom"}
                <div class="field-item">
                  <div class="feat-head">
                    <label for="cost-custom-shots">Custom shots</label>
                    <InfoTip label="Custom shots" meaning="Number of circuit executions per job. At shot counts other than 1,024, only physical scaling is applied." keyName="meta.shots" />
                  </div>
                  <input id="cost-custom-shots" type="number" min="1" step="256" bind:value={ibmCustomShots} />
                </div>
              {/if}

              <div class="field-item">
                <div class="feat-head">
                  <label for="cost-duration">{COST_INFO.durationUs.label}</label>
                  <InfoTip label={COST_INFO.durationUs.label} meaning={COST_INFO.durationUs.meaning} keyName={COST_INFO.durationUs.key} />
                </div>
                <input id="cost-duration" type="number" min="0" step="10" disabled={ibmDynamic} bind:value={ibmDurationUs} />
              </div>

              <div class="field-item">
                <div class="feat-head">
                  <label for="cost-ru-price">{COST_INFO.pricePerRu.label}</label>
                  <InfoTip label={COST_INFO.pricePerRu.label} meaning={COST_INFO.pricePerRu.meaning} keyName={COST_INFO.pricePerRu.key} />
                </div>
                <input id="cost-ru-price" type="number" min="0" step="0.1" placeholder="Optional, e.g. 96" bind:value={ibmPricePerRu} />
              </div>
            </div>

            <div class="flags-row">
              <div class="flag-item">
                <label><input type="checkbox" bind:checked={ibmTwirling} /> {COST_INFO.twirling.label}</label>
                <InfoTip label={COST_INFO.twirling.label} meaning={COST_INFO.twirling.meaning} keyName={COST_INFO.twirling.key} />
              </div>
              <div class="flag-item">
                <label><input type="checkbox" bind:checked={ibmDynamic} /> {COST_INFO.dynamic.label}</label>
                <InfoTip label={COST_INFO.dynamic.label} meaning={COST_INFO.dynamic.meaning} keyName={COST_INFO.dynamic.key} />
              </div>
              <div class="flag-item">
                <label><input type="checkbox" bind:checked={ibmDd} /> {COST_INFO.dd.label}</label>
                <InfoTip label={COST_INFO.dd.label} meaning={COST_INFO.dd.meaning} keyName={COST_INFO.dd.key} />
              </div>
            </div>

            <details class="circuit-extra">
              <summary>Compiled circuit features (used by the 1,024-shot GBR residual)</summary>
              <div class="mini-grid">
                <div class="field-item">
                  <div class="feat-head">
                    <label for="c-depth">{COST_INFO.depth.label}</label>
                    <InfoTip label={COST_INFO.depth.label} meaning={COST_INFO.depth.meaning} keyName={COST_INFO.depth.key} />
                  </div>
                  <input id="c-depth" type="number" min="0" bind:value={ibmDepth} />
                </div>
                <div class="field-item">
                  <div class="feat-head">
                    <label for="c-2q">{COST_INFO.twoQubitGates.label}</label>
                    <InfoTip label={COST_INFO.twoQubitGates.label} meaning={COST_INFO.twoQubitGates.meaning} keyName={COST_INFO.twoQubitGates.key} />
                  </div>
                  <input id="c-2q" type="number" min="0" bind:value={ibmTwoQubitGates} />
                </div>
                <div class="field-item">
                  <div class="feat-head">
                    <label for="c-2qd">{COST_INFO.twoQubitDepth.label}</label>
                    <InfoTip label={COST_INFO.twoQubitDepth.label} meaning={COST_INFO.twoQubitDepth.meaning} keyName={COST_INFO.twoQubitDepth.key} />
                  </div>
                  <input id="c-2qd" type="number" min="0" bind:value={ibmTwoQubitDepth} />
                </div>
                <div class="field-item">
                  <div class="feat-head">
                    <label for="c-size">{COST_INFO.size.label}</label>
                    <InfoTip label={COST_INFO.size.label} meaning={COST_INFO.size.meaning} keyName={COST_INFO.size.key} />
                  </div>
                  <input id="c-size" type="number" min="0" bind:value={ibmSize} />
                </div>
                <div class="field-item">
                  <div class="feat-head">
                    <label for="c-qubits">{COST_INFO.numQubits.label}</label>
                    <InfoTip label={COST_INFO.numQubits.label} meaning={COST_INFO.numQubits.meaning} keyName={COST_INFO.numQubits.key} />
                  </div>
                  <input id="c-qubits" type="number" min="1" bind:value={ibmNumQubits} />
                </div>
                <div class="field-item">
                  <div class="feat-head">
                    <label for="c-meas">{COST_INFO.measures.label}</label>
                    <InfoTip label={COST_INFO.measures.label} meaning={COST_INFO.measures.meaning} keyName={COST_INFO.measures.key} />
                  </div>
                  <input id="c-meas" type="number" min="0" bind:value={ibmMeasures} />
                </div>
              </div>
            </details>
          </div>

          {#if ibmPrediction}
            <aside class="result-panel" aria-label="IBM cost prediction">
              <p class="eyebrow">IBM Quantum · {CHIP_NAMES[ibmChip] ?? "Unseen IBM chip"}</p>
              <p class="big-score">{fmtNum(ibmPrediction.predictedSeconds, 3)} s</p>
              <p class="score-sub">
                Billed whole seconds: <strong>{ibmPrediction.billedWholeSeconds} s</strong> ·
                <strong>{fmtNum(ibmPrediction.resourceUnits, 4)} RU</strong>
                {#if parsedRuPrice != null}
                  · <strong>{fmtUsd(ibmPrediction.resourceUnits * parsedRuPrice)}</strong>
                {/if}
              </p>

              <dl class="model-meta">
                <div><dt>Physical term</dt><dd>{fmtNum(ibmPrediction.physicalSeconds, 3)} s</dd></div>
                <div>
                  <dt>GBR residual</dt>
                  <dd>
                    {#if ibmPrediction.residualApplied}
                      {ibmPrediction.residualSeconds >= 0 ? "+" : ""}{fmtNum(ibmPrediction.residualSeconds * 1000, 1)} ms
                    {:else}
                      omitted (fitted at {costModel.shotsSeen.join(", ")} shots)
                    {/if}
                  </dd>
                </div>
                <div>
                  <dt>IBM rule of thumb</dt>
                  <dd>{fmtNum(ibmPrediction.ibmRuleSeconds, 3)} s ({ibmPrediction.ibmRuleWholeSeconds} s billed)</dd>
                </div>
                {#if ibmPrediction.unseenChip}
                  <div><dt>Chip offset</dt><dd>Job-weighted fallback</dd></div>
                {/if}
              </dl>
            </aside>
          {/if}
        </div>
      </article>

      <article class="card">
        <div class="card-head">
          <div>
            <h3>AWS Braket · Rigetti &amp; IonQ price estimates</h3>
            <p class="note">
              AWS Braket bills on-demand QPU tasks deterministically by <code>task fee + shots × shot fee</code>,
              independent of circuit depth or qubits — no ML model is needed.
            </p>
          </div>
          <a
            class="pricing-link"
            href={costModel.braket.pricingUrl}
            target="_blank"
            rel="noopener noreferrer"
          >
            Official AWS Braket pricing ↗
          </a>
        </div>

        <div class="braket-controls">
          <div class="field-item">
            <div class="feat-head">
              <label for="braket-shots">{COST_INFO.braketShots.label}</label>
              <InfoTip label={COST_INFO.braketShots.label} meaning={COST_INFO.braketShots.meaning} keyName={COST_INFO.braketShots.key} />
            </div>
            <input id="braket-shots" type="number" min="1" step="100" bind:value={braketShots} />
          </div>
          <div class="field-item">
            <div class="feat-head">
              <label for="braket-tasks">{COST_INFO.braketTasks.label}</label>
              <InfoTip label={COST_INFO.braketTasks.label} meaning={COST_INFO.braketTasks.meaning} keyName={COST_INFO.braketTasks.key} />
            </div>
            <input id="braket-tasks" type="number" min="1" step="1" bind:value={braketTasks} />
          </div>
          <button type="button" class="action-btn secondary sync-btn" onclick={() => (braketShots = ibmShots)}>
            Sync shots from IBM ({ibmShots.toLocaleString("en-US")})
          </button>
        </div>

        <div class="braket-grid">
          {#each costModel.braket.devices as dev (dev.id)}
            {@const res = calculateBraketCost(dev, braketShots, braketTasks)}
            <article class="device-tile">
              <div class="device-head">
                <h4>{dev.name}</h4>
                <span class="region-badge">{dev.region}</span>
              </div>
              <p class="tariff">${dev.taskUsd.toFixed(2)} / task + ${dev.shotUsd} / shot</p>
              <p class="device-total">{fmtUsd(res.totalUsd)}</p>
              <p class="device-sub">
                {fmtUsd(res.perTaskUsd)} per task × {Math.max(1, Math.round(braketTasks))} {Math.max(1, Math.round(braketTasks)) === 1 ? "task" : "tasks"}
              </p>
              <dl class="device-breakdown">
                <div><dt>Task fees</dt><dd>{fmtUsd(res.taskFeeTotalUsd)}</dd></div>
                <div><dt>Shot fees ({Math.max(0, Math.round(braketShots)).toLocaleString("en-US")} × {Math.max(1, Math.round(braketTasks))})</dt><dd>{fmtUsd(res.shotFeeTotalUsd)}</dd></div>
              </dl>
            </article>
          {/each}
        </div>
      </article>
    {/if}
  {/if}
</section>

<style>
  .playground {
    padding: 4px 0 18px;
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 18px;
    min-width: 0;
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
    padding: 7px 16px;
    font: 600 0.86rem/1.2 inherit;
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
  .scope-fields {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 200px), 1fr));
    gap: 12px;
    border-bottom: 1px solid var(--line);
    padding-bottom: 14px;
    margin: 0;
  }
  .scope-fields :global(label) {
    min-width: 0;
  }
  .scope-fields :global(select) {
    width: 100%;
    min-width: 0;
    text-overflow: ellipsis;
  }
  .pg-grid {
    display: grid;
    grid-template-columns: minmax(0, 1.55fr) minmax(0, 1fr);
    gap: 16px;
    align-items: start;
    min-width: 0;
  }
  @media (max-width: 860px) {
    .pg-grid {
      grid-template-columns: minmax(0, 1fr);
    }
  }
  .card {
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: 18px 20px;
    background: #fff;
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 14px;
    min-width: 0;
  }
  .card h3 {
    font-size: 1rem;
    margin: 0;
  }
  .card-head {
    display: flex;
    justify-content: space-between;
    align-items: start;
    gap: 12px;
    flex-wrap: wrap;
  }
  .note {
    font-size: 0.84rem;
    color: var(--muted);
    line-height: 1.45;
    margin-top: 4px;
  }
  .warn-pill {
    font-size: 0.72rem;
    font-weight: 700;
    padding: 3px 8px;
    border-radius: 4px;
    background: #fae5dc;
    color: #9a3412;
  }
  .feature-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 230px), 1fr));
    gap: 14px 18px;
  }
  .feat-item {
    display: grid;
    gap: 6px;
    padding-bottom: 10px;
    border-bottom: 1px solid #edf2ef;
  }
  .feat-item.oor {
    border-bottom-color: #d97706;
  }
  .feat-head {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-wrap: wrap;
  }
  .feat-head label {
    font-size: 0.83rem;
    font-weight: 600;
    color: var(--ink);
  }
  .oor-tag {
    margin-left: auto;
    font-size: 0.68rem;
    font-weight: 700;
    color: #9a3412;
    background: #fae5dc;
    padding: 1px 6px;
    border-radius: 4px;
  }
  .feat-controls {
    display: grid;
    grid-template-columns: 90px minmax(0, 1fr);
    gap: 10px;
    align-items: center;
  }
  .feat-controls input[type="number"],
  .field-item input[type="number"] {
    border: 1px solid var(--line);
    border-radius: 7px;
    padding: 7px 9px;
    font: 500 0.85rem/1.2 inherit;
    font-variant-numeric: tabular-nums;
    width: 100%;
    min-width: 0;
    background: #fff;
    color: var(--ink);
  }
  .feat-controls input[type="number"]:focus,
  .field-item input[type="number"]:focus {
    outline: 2px solid rgba(8, 115, 99, 0.2);
    border-color: var(--teal);
  }
  .feat-controls input[type="range"] {
    width: 100%;
    accent-color: var(--teal);
  }
  .json-box {
    border-top: 1px solid var(--line);
    padding-top: 12px;
    font-size: 0.84rem;
  }
  .json-box summary {
    cursor: pointer;
    font-weight: 600;
    color: var(--ink);
  }
  .json-box textarea {
    width: 100%;
    margin-top: 8px;
    padding: 8px 10px;
    border: 1px solid var(--line);
    border-radius: 6px;
    font: 0.78rem/1.4 ui-monospace, SFMono-Regular, Menlo, monospace;
    resize: vertical;
  }
  .json-actions {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
    margin-top: 8px;
  }
  .action-btn {
    border: 1px solid var(--teal);
    background: var(--teal);
    color: #fff;
    border-radius: 7px;
    padding: 7px 13px;
    font: 600 0.82rem/1.2 inherit;
    cursor: pointer;
  }
  .action-btn.secondary {
    background: #fff;
    color: var(--teal);
  }
  .action-btn.secondary:hover {
    background: #e6f2ed;
  }
  .json-status {
    font-size: 0.78rem;
    color: var(--muted);
  }
  .mobile-prediction { display:none; }
  @media (max-width:850px) {
    .mobile-prediction { display:flex; align-items:center; gap:8px; justify-content:space-between; position:sticky; top:var(--topbar-h); z-index:4; background:white; padding:12px; border-bottom:2px solid #2a78d6; }
  }
  .result-card {
    position: sticky;
    top: calc(var(--topbar-h) + 16px);
  }
  .result-panel {
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: 16px 18px;
    background: #f6faf8;
    display: grid;
    gap: 10px;
    align-content: start;
  }
  .result-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }
  .big-score {
    font-size: 2.35rem;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.03em;
    line-height: 1.1;
    color: var(--ink);
    margin: 2px 0 0;
  }
  .score-sub {
    font-size: 0.83rem;
    color: var(--muted);
    margin: 0;
  }
  .meter {
    height: 10px;
    border-radius: 999px;
    background: #e7eeeb;
    overflow: hidden;
  }
  .meter-fill {
    height: 100%;
    background: var(--teal);
    border-radius: 999px;
    transition: width 160ms ease;
  }
  .meter-fill.invert {
    background: #eb6834;
  }
  .band {
    font-size: 0.82rem;
    color: var(--ink);
    margin: 0;
  }
  .observed-box {
    border: 1px solid var(--line);
    border-radius: 8px;
    padding: 10px 12px;
    background: #f6faf8;
  }
  .obs-title {
    font-size: 0.74rem;
    font-weight: 650;
    color: var(--muted);
    margin: 0;
  }
  .obs-val {
    font-size: 0.88rem;
    margin: 3px 0 0;
  }
  .obs-val span {
    color: var(--muted);
    font-size: 0.8rem;
  }
  .model-meta {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px 12px;
    border-top: 1px solid var(--line);
    padding-top: 10px;
    margin: 2px 0 0;
  }
  .model-meta dt {
    font-size: 0.72rem;
    color: var(--muted);
  }
  .model-meta dd {
    margin: 2px 0 0;
    font-size: 0.82rem;
    font-weight: 600;
    color: var(--ink);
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
  .cost-inputs {
    display: grid;
    gap: 14px;
    min-width: 0;
  }
  .field-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 190px), 1fr));
    gap: 12px 16px;
  }
  .field-item {
    display: grid;
    gap: 6px;
    min-width: 0;
  }
  .flags-row {
    display: flex;
    flex-wrap: wrap;
    gap: 10px 20px;
    padding: 10px 0 2px;
    border-top: 1px solid #edf2ef;
  }
  .flag-item {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 0.84rem;
    color: var(--ink);
  }
  .flag-item label {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    cursor: pointer;
  }
  .circuit-extra {
    border-top: 1px solid var(--line);
    padding-top: 12px;
    font-size: 0.84rem;
  }
  .circuit-extra summary {
    cursor: pointer;
    font-weight: 600;
    color: var(--ink);
  }
  .mini-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 155px), 1fr));
    gap: 12px 14px;
    margin-top: 12px;
  }
  .pricing-link {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 7px 12px;
    border: 1px solid var(--teal);
    border-radius: 7px;
    color: var(--teal);
    font-size: 0.82rem;
    font-weight: 650;
    text-decoration: none;
    white-space: nowrap;
  }
  .pricing-link:hover {
    background: #e6f2ed;
  }
  .braket-controls {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 180px), 1fr));
    gap: 12px 16px;
    align-items: end;
  }
  .sync-btn {
    height: 36px;
  }
  .braket-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 260px), 1fr));
    gap: 14px;
  }
  .device-tile {
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: 16px 18px;
    background: #fbfdfb;
    display: grid;
    gap: 6px;
  }
  .device-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
  }
  .device-head h4 {
    margin: 0;
    font-size: 0.96rem;
  }
  .region-badge {
    font-size: 0.68rem;
    font-weight: 700;
    padding: 2px 6px;
    border-radius: 4px;
    background: #e8efec;
    color: var(--ink);
  }
  .tariff {
    font-size: 0.8rem;
    color: var(--muted);
    margin: 0;
    font-variant-numeric: tabular-nums;
  }
  .device-total {
    font-size: 2rem;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.02em;
    color: var(--ink);
    margin: 4px 0 0;
  }
  .device-sub {
    font-size: 0.8rem;
    color: var(--muted);
    margin: 0;
  }
  .device-breakdown {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px;
    border-top: 1px solid var(--line);
    padding-top: 8px;
    margin: 6px 0 0;
  }
  .device-breakdown dt {
    font-size: 0.72rem;
    color: var(--muted);
  }
  .device-breakdown dd {
    margin: 2px 0 0;
    font-size: 0.84rem;
    font-weight: 600;
    font-variant-numeric: tabular-nums;
  }
</style>
