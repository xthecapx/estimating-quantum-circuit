<script lang="ts">
  let {
    onnavigate,
  }: {
    onnavigate: (section: string) => void;
  } = $props();

  const pipelineSteps = [
    {
      num: "01",
      title: "Extract pre-runtime metrics",
      body: "Compute logical (a.*) and compiled/submitted (b.*) structural circuit metrics with QWARD before execution, plus submit-time calibration (c.*) for hardware-boundary ablations.",
    },
    {
      num: "02",
      title: "Curate the circuit footprint",
      body: "Inside each training fold, remove redundant metrics (Spearman + VIF ≤ 10), rank by out-of-fold Permutation ΔR² and TreeSHAP, and keep the smallest top-k set (5–10 features) within 0.0015 R² of peak CV.",
    },
    {
      num: "03",
      title: "Tune & select the best model",
      body: "Train 7 regressors plus a Stacking ensemble inside each fold with inner 3-fold grouped CV (by circuit configuration). Pick the highest inner-CV R² and clip outputs to [0, 1].",
    },
    {
      num: "04",
      title: "Validate without leakage",
      body: "Grade the whole nested procedure across 5-fold × 3 repeated unseen-circuit splits, then freeze the fitted models and evaluate them on reserved hardware runs never used in training.",
    },
  ];

  const candidateModels = [
    { name: "Linear Regression (Ridge)", family: "Linear", tuning: "alpha ∈ {0.1, 1.0, 10.0}", prep: "Median impute + scale" },
    { name: "Decision Tree (DTR)", family: "Tree", tuning: "max_depth ∈ {4, 6, 10}", prep: "Median impute" },
    { name: "Random Forest (RF)", family: "Bagged trees", tuning: "min_samples_leaf ∈ {1, 2, 5}", prep: "Median impute" },
    { name: "K-Nearest Neighbors (KNN)", family: "Distance", tuning: "n_neighbors ∈ {5, 9, 15}, distance-weighted", prep: "Median impute + scale" },
    { name: "Support Vector Regression (SVR)", family: "RBF kernel", tuning: "C ∈ {0.5, 2.0, 8.0}, ε = 0.03", prep: "Median impute + scale" },
    { name: "XGBoost", family: "Boosted trees", tuning: "(max_depth, lr) ∈ {(3, 0.1), (5, 0.07), (7, 0.05)}", prep: "Median impute" },
    { name: "LightGBM", family: "Boosted trees", tuning: "num_leaves ∈ {15, 31, 63}", prep: "Median impute (small-n split cap)" },
    { name: "Stacking Ensemble (AutoML)", family: "Meta-ensemble", tuning: "XGBoost + LightGBM + RF + SVR → RidgeCV (3-fold)", prep: "Median impute" },
  ];

  const validationTests = [
    {
      name: "Unseen-circuit validation",
      where: "Training & cross-validation",
      section: "estimation",
      protocol: "5-fold × 3 repeats grouped by circuit configuration (meta.config_id), stratified by algorithm and 2-qubit gate count (seed 11).",
      question: "Does QAQS predict circuit configurations it never trained on?",
    },
    {
      name: "Calibration-cycle validation",
      where: "Training & cross-validation · Hardware tab",
      section: "estimation",
      protocol: "Forward temporal split per chip: train on earlier calibration windows, test on the latest window.",
      question: "Does chip calibration drift degrade predictions over time?",
    },
    {
      name: "Held-out hardware jobs",
      where: "Held-out results",
      section: "validation",
      protocol: "Current fitted models evaluated on reserved IBM (Fez, Kingston, unseen Marrakesh) and AWS Braket (Rigetti, IonQ) runs split into Known, New, and Larger circuits.",
      question: "How accurately do the fitted models predict reserved jobs?",
    },
  ];

  const libraries = [
    { category: "Quantum & circuit metrics", name: "qiskit-qward (0.30.0)", role: "Extracts pre-runtime logical and compiled circuit metrics, quality targets (DSR, fidelity, success), and benchmark circuits." },
    { category: "Quantum & circuit metrics", name: "qiskit (2.6.2) · qiskit-ibm-runtime (0.52.0)", role: "Circuit construction, IBM ISA transpilation, hardware execution, and billed resource-unit (RU) usage logs." },
    { category: "Quantum & circuit metrics", name: "qiskit-braket-provider (0.23.2) · amazon-braket-sdk (1.126.1)", role: "AWS Braket submission, device snapshots, and result collection for Rigetti Cepheus-1-108Q, IonQ Forte-1 and IonQ Forte-Enterprise-1." },
    { category: "ML training & selection", name: "scikit-learn (1.9.1)", role: "Pipelines, SimpleImputer, StandardScaler, GroupKFold, Ridge/RidgeCV, DTR, RF, KNN, SVR, StackingRegressor, GradientBoostingRegressor, and permutation importance." },
    { category: "ML training & selection", name: "xgboost (3.2.0)", role: "Gradient-boosted tree regressor and out-of-fold contribution estimator for footprint feature ranking." },
    { category: "ML training & selection", name: "lightgbm (4.7.0)", role: "Gradient-boosted tree regressor, footprint top-k size ablation model, and cross-chip transfer regressor." },
    { category: "ML training & selection", name: "shap (0.51.0)", role: "TreeSHAP mean(|φ|) attribution used to score each candidate circuit metric's impact on predictions." },
    { category: "Statistics & data", name: "statsmodels (0.15.0) · scipy (1.17.1)", role: "Variance Inflation Factor (VIF) collinearity checks and Spearman rank correlation screening." },
    { category: "Statistics & data", name: "pandas (3.1.1) · numpy (2.4.6) · joblib (1.6.0)", role: "Dataset joins, cluster-bootstrap confidence intervals, parallel fold execution, and model serialization." },
    { category: "Dashboard & verification", name: "Svelte 5 · ECharts · Playwright", role: "Interactive thesis dashboard, statistical plots, and end-to-end UI regression testing." },
  ];
</script>

<section class="methodology" aria-label="Methodology">
  <div class="lead">
    <p class="eyebrow">Summary · QAQS methodology</p>
    <h2>How we train, select, and test the prediction models</h2>
    <p class="intro-text">
      QAQS (Quality-Aware Quantum Software) predicts a quantum circuit's execution quality and billed QPU time
      <strong>before running it on hardware</strong>. QWARD measures each circuit. QAQS uses those measurements to make predictions.
    </p>
  </div>

  <article class="card">
    <div>
      <h3>What did each test hold out?</h3>
      <p class="note">A new job can repeat a familiar circuit. An unseen configuration has no repetitions in its training fold.</p>
    </div>
    <div class="scroll">
      <table aria-label="Validation protocols">
        <thead>
          <tr>
            <th scope="col">Validation test</th>
            <th scope="col">How it splits data</th>
            <th scope="col">Question answered</th>
            <th scope="col">Where to inspect</th>
          </tr>
        </thead>
        <tbody>
          {#each validationTests as v}
            <tr>
              <th scope="row">{v.name}</th>
              <td>{v.protocol}</td>
              <td>{v.question}</td>
              <td>
                <button type="button" class="link-btn" onclick={() => onnavigate(v.section)}>{v.where}</button>
              </td>
            </tr>
          {/each}
        </tbody>
      </table>
    </div>

    <p class="note"><strong>Prospective validation</strong> uses predictions frozen before the hardware jobs ran. The original IBM test evaluated H1 on new configurations with circuit-only models. The held-out view shows the current fitted models and includes results after Rigetti retraining.</p>
  </article>

  <article class="card">
    <div>
      <h3>How we train the models</h3>
      <p class="note">Every modeling choice learned from data happens strictly inside training folds so held-out scores remain honest.</p>
    </div>
    <ol class="steps" aria-label="QAQS training pipeline">
      {#each pipelineSteps as step}
        <li>
          <span class="step-num">{step.num}</span>
          <h4>{step.title}</h4>
          <p>{step.body}</p>
        </li>
      {/each}
    </ol>
  </article>

  <div class="two-col">
    <article class="card">
      <div>
        <h3>What we train</h3>
        <p class="note">Quality models predict how well a circuit will execute; the cost model predicts billed IBM QPU time.</p>
      </div>
      <dl class="facts">
        <div>
          <dt>Primary inputs (circuit footprint)</dt>
          <dd>
            5–10 pre-runtime metrics computed from logical (<code>a.*</code>) and compiled/submitted (<code>b.*</code>)
            circuits — width, depth, two-qubit gates, structural volume, communication, and entangling density. No live
            chip calibration is needed for the primary model.
          </dd>
        </div>
        <div>
          <dt>Hardware-boundary ablations (H3)</dt>
          <dd>
            To test whether live chip calibration adds signal, we also train <em>hardware-only</em> (device-wide
            calibration), <em>layout-only</em> (active-qubit calibration), and <em>mixed</em> (footprint + submit or
            execution calibration) variants.
          </dd>
        </div>
        <div>
          <dt>Quality targets (5 outcomes)</dt>
          <dd>
            <strong>Success Rate</strong>, <strong>Chance-Corrected Success</strong>, <strong>Hellinger Fidelity (HF)</strong>,
            <strong>Total Variation Distance (TVD)</strong>, and <strong>Differential Success Rate (DSR)</strong>.
          </dd>
        </div>
        <div>
          <dt>Execution cost model</dt>
          <dd>
            Hybrid physical + residual model: <code>overhead + shots × (per_shot[chip] + slope × duration) + residual(circuit)</code>,
            combining <code>LinearRegression</code> for the shot-scaling physics with a <code>GradientBoostingRegressor</code>
            circuit residual in IBM resource units (RUs).
          </dd>
        </div>
        <div>
          <dt>Training scopes &amp; benchmarks</dt>
          <dd>
            Models are fitted per chip for IBM Fez, IBM Kingston, Rigetti Cepheus-1-108Q, and IonQ Forte-Enterprise-1
            (25 training runs spanning 2–36 qubits). We also fit an <strong>IBM-only pool</strong> and an
            <strong>all-QPU pooled</strong> model with chip-identity indicators. IBM Marrakesh and IonQ Forte-1
            (10 archived runs spanning 2–10 qubits) are excluded from training and reserved as unseen within-provider
            transfer chips. Circuits span Fourier (QFT, PE), Oracle (Grover, BV), Entanglement (vTP, GHZ), Random
            Volumetric (H4 control), and Shor.
          </dd>
        </div>
        <div>
          <dt>IonQ scaling and transfer</dt>
          <dd>
            IonQ Forte-Enterprise-1 replaces the earlier small Forte-1 training pilot so Forte-1 serves as an unseen
            trapped-ion transfer chip, analogous to IBM Marrakesh. In addition to the unified multi-provider pipeline,
            four prospective Enterprise validation circuits (12–36 qubits) and eight archived Forte-1 runs (five shared
            training programs and three unseen configurations, 2–10 qubits) were pre-registered with frozen predictions
            committed before Enterprise validation ran. Device and execution date both changed between Enterprise and
            Forte-1.
          </dd>
        </div>
      </dl>
    </article>

    <article class="card">
      <div>
        <h3>How we choose the circuit footprint</h3>
        <p class="note">We want the smallest pre-runtime feature set that preserves predictive accuracy without collinearity.</p>
      </div>
      <ol class="rule-list">
        <li>
          <strong>Coverage &amp; redundancy screen:</strong> Keep metrics present on ≥ 65% of training rows, sort by
          <code>|Spearman ρ|</code> with the target, reject near-duplicates (<code>|r| ≥ 0.985</code>), and greedily
          keep up to 16 candidates with Variance Inflation Factor <code>VIF ≤ 10</code>.
        </li>
        <li>
          <strong>Out-of-fold predictive contribution:</strong> Fit <code>XGBoost</code> inside training folds to
          measure <em>Permutation Importance</em> (mean R² drop across 10 shuffles) and <em>TreeSHAP</em>
          <code>mean(|φ|)</code>. Metrics with <code>ΔR² ≤ 0</code> and <code>mean(|SHAP|) &lt; 0.005</code> are
          flagged as tail noise and ranked last.
        </li>
        <li>
          <strong>Composite feature ranking:</strong> Remaining metrics are ordered by
          <code>mean(|SHAP|) + 0.5 × max(0, ΔR²)</code>, breaking ties by <code>mean(|SHAP|)</code> and then
          <code>|Spearman ρ|</code>.
        </li>
        <li>
          <strong>Top-k size cutoff:</strong> Run <code>LightGBM</code> GroupKFold ablation over top-<em>k</em>
          prefixes and pick the smallest eligible <em>k</em> (between 5 and 10) within <code>0.0015</code> R² of the
          peak ablation score. Features surviving ≥ 80% of outer folds are marked <em>stable</em>.
        </li>
      </ol>
      <p class="card-action">
        <button type="button" class="link-btn" onclick={() => onnavigate("footprint")}>Inspect selected footprints →</button>
      </p>
    </article>
  </div>

  <article class="card">
    <div class="card-head">
      <div>
        <h3>How we select a model</h3>
        <p class="note">
          Inside every outer fold, all 8 candidate pipelines run inner 3-fold grouped CV over a compact hyperparameter
          grid. The highest inner-CV R² wins that fold. Scoring this entire nested selection loop gives an unbiased H1
          estimate; individual models and analytical baselines (M2 prior and plain circuit size) are shown alongside it.
        </p>
      </div>
      <button type="button" class="link-btn" onclick={() => onnavigate("estimation")}>Open Training &amp; cross-validation →</button>
    </div>
    <details><summary>Candidate models and tuning grids</summary><div class="scroll">
      <table aria-label="Candidate models and tuning grids">
        <thead>
          <tr>
            <th scope="col">Model</th>
            <th scope="col">Family</th>
            <th scope="col">Inner-CV tuning grid</th>
            <th scope="col">Preprocessing</th>
          </tr>
        </thead>
        <tbody>
          {#each candidateModels as m}
            <tr>
              <th scope="row">{m.name}</th>
              <td>{m.family}</td>
              <td><code>{m.tuning}</code></td>
              <td>{m.prep}</td>
            </tr>
          {/each}
        </tbody>
      </table>
    </div></details>
  </article>

  <article class="card">
    <div class="decisions">
      <h4>Key design decisions</h4>
      <ul>
        <li>
          <strong>Group by circuit configuration, not individual job:</strong> Repeated runs of the same circuit are
          not independent. Grouping folds by <code>meta.config_id</code> (shared across chips in the pooled scope)
          prevents memorization, and 95% confidence intervals use cluster bootstrapping over whole configurations
          (300 resamples for R², 1,000 paired resamples for model comparisons).
        </li>
        <li>
          <strong>Strict H1 pass rule (whole 95% CI ≥ 0.80):</strong> A scope passes H1 only when the entire 95%
          confidence interval lies at or above R² 0.80. Intervals crossing 0.80 are labeled <em>Inconclusive</em>;
          intervals entirely below 0.80 are labeled <em>Below 0.80</em>.
        </li>
        <li>
          <strong>0.0015 R² footprint tolerance over the 1-SE rule:</strong> A stricter one-standard-error cutoff
          trimmed footprints to ~5 features and hurt held-out validation accuracy. Using a <code>0.0015</code> R²
          margin keeps footprints compact (5–10 metrics) while preserving accuracy.
        </li>
        <li>
          <strong>Shor anchor exclusion on raw targets:</strong> On current QPUs, Shor sits near the random floor.
          Separating it from higher-performing circuits inflates raw R² without real skill, so raw headline scores
          exclude Shor while <em>Chance-Corrected Success</em> scores every job including Shor.
        </li>
        <li>
          <strong>Braket submitted vs. vendor-routed circuits:</strong> AWS Braket exports decomposed submitted
          circuits (<code>submitted.*</code>, aligned to <code>b.*</code>) rather than post-routing physical layouts,
          so SWAP routing overhead is not directly observed on Braket chips.
        </li>
      </ul>
    </div>
  </article>

  <article class="card">
    <div>
      <h3>Libraries &amp; software stack</h3>
      <p class="note">Exact libraries used across circuit measurement, feature selection, model training, statistics, and this dashboard.</p>
    </div>
    <details><summary>Library versions and roles</summary><div class="scroll">
      <table aria-label="Libraries and software stack">
        <thead>
          <tr>
            <th scope="col">Layer</th>
            <th scope="col">Library</th>
            <th scope="col">Role in QAQS</th>
          </tr>
        </thead>
        <tbody>
          {#each libraries as lib}
            <tr>
              <td>{lib.category}</td>
              <th scope="row">{lib.name}</th>
              <td>{lib.role}</td>
            </tr>
          {/each}
        </tbody>
      </table>
    </div></details>
    <p class="links">
      Explore results:
      <button type="button" onclick={() => onnavigate("findings")}>Findings</button>
      <button type="button" onclick={() => onnavigate("footprint")}>Footprint</button>
      <button type="button" onclick={() => onnavigate("estimation")}>Training &amp; cross-validation</button>
      <button type="button" onclick={() => onnavigate("validation")}>Held-out results</button>
      <button type="button" onclick={() => onnavigate("cost")}>Execution cost model</button>
    </p>
  </article>
</section>

<style>
  summary { cursor:pointer; font-weight:600; }
  @media(max-width:640px) {
    .scroll table, .scroll tbody, .scroll tr, .scroll td, .scroll th { display:block; width:100%; min-width:0; overflow-wrap:anywhere; }
    .scroll thead { display:none; }
    .scroll tr { padding:12px 0; border-bottom:1px solid var(--line); }
    .scroll td, .scroll th { padding:4px 0; border:0; }
  }
  .methodology {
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
    max-width: 26em;
  }
  .intro-text {
    max-width: 780px;
    color: var(--muted);
    line-height: 1.6;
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
    align-content: start;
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
  .steps {
    list-style: none;
    margin: 0;
    padding: 0;
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 210px), 1fr));
    gap: 12px;
  }
  .steps li {
    border: 1px solid var(--line);
    border-radius: 9px;
    padding: 12px 14px;
    background: #f6faf8;
    display: grid;
    gap: 6px;
    align-content: start;
  }
  .step-num {
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    color: var(--teal);
  }
  .steps h4 {
    font-size: 0.9rem;
    margin: 0;
  }
  .steps p {
    font-size: 0.82rem;
    color: var(--muted);
    line-height: 1.45;
    margin: 0;
  }
  .facts {
    display: grid;
    gap: 10px;
    margin: 0;
  }
  .facts dt {
    font-weight: 650;
    font-size: 0.86rem;
    color: var(--ink);
  }
  .facts dd {
    margin: 3px 0 0;
    font-size: 0.83rem;
    color: var(--muted);
    line-height: 1.5;
  }
  .rule-list {
    margin: 0;
    padding-left: 18px;
    display: grid;
    gap: 10px;
    font-size: 0.84rem;
    color: var(--muted);
    line-height: 1.5;
  }
  .rule-list strong {
    color: var(--ink);
  }
  .decisions {
    border-top: 1px solid var(--line);
    padding-top: 12px;
  }
  .decisions h4 {
    font-size: 0.9rem;
    margin: 0 0 8px;
  }
  .decisions ul {
    margin: 0;
    padding-left: 18px;
    display: grid;
    gap: 8px;
    font-size: 0.84rem;
    color: var(--muted);
    line-height: 1.5;
  }
  .decisions strong {
    color: var(--ink);
  }
  .card-action {
    margin: 2px 0 0;
  }
  .link-btn {
    border: 0;
    background: none;
    padding: 0;
    color: var(--teal);
    font: 600 0.84rem/1.3 inherit;
    cursor: pointer;
    text-align: left;
  }
  .link-btn:hover {
    text-decoration: underline;
  }
  .links {
    display: flex;
    flex-wrap: wrap;
    gap: 6px 14px;
    align-items: center;
    font-size: 0.84rem;
    color: var(--muted);
    border-top: 1px solid var(--line);
    padding-top: 12px;
    margin: 4px 0 0;
  }
  .links button {
    border: 0;
    background: none;
    padding: 0;
    color: var(--teal);
    font: 600 0.84rem/1.3 inherit;
    cursor: pointer;
  }
  .links button:hover {
    text-decoration: underline;
  }
  .scroll {
    overflow-x: auto;
  }
  table {
    border-collapse: collapse;
    width: 100%;
    font-size: 0.85rem;
  }
  th,
  td {
    text-align: left;
    padding: 8px 10px;
    border-bottom: 1px solid var(--line);
    vertical-align: top;
    line-height: 1.45;
  }
  thead th {
    font-size: 0.76rem;
    color: var(--muted);
    font-weight: 650;
  }
  tbody th {
    font-weight: 600;
    color: var(--ink);
  }
  code {
    font-size: 0.82em;
    background: #f1f5f3;
    padding: 1px 4px;
    border-radius: 4px;
  }
</style>
