# Scalability generalization: exploratory regression analysis

For the relationship between success decay in related algorithms, see the [matched decay profiles](decay/report.md).

Backend: **Cepheus-1-108Q**. Selected jobs: **96**; configurations: **24**; campaigns: **1**.
Collection periods (campaign × window): **2**.

```text
         algorithm  jobs
BERNSTEIN-VAZIRANI    16
               GHZ    16
            GROVER    16
  PHASE-ESTIMATION    16
               QFT    16
 RANDOM-VOLUMETRIC    16
```

## Method

Success rate is accepted shots / shots. Error rate is its complement, 1 − success; declining success means increasing error. Each model has one pre-runtime circuit metric, an intercept, and campaign/window fixed effects. OLS uses an identity link; binomial GLM uses accepted/rejected shot counts and a logit link. Standard errors cluster by algorithm/configuration across every campaign and repetition.
Exported rates are rounded to six decimals. Exact success is reconstructed from the stored histograms and frozen accepted labels, after checking the rounded rates agree; binomial counts are not obtained by rounding an approximate rate.

The descriptive model adds algorithm intercept and slope differences. Its slope contrast is algorithm 2 minus algorithm 1; coefficients are per original metric unit. BH q-values adjust all reported slope tests across families, metrics, and model types. A large p/q-value is NOT evidence of equivalent decay or generalization.

Unseen-algorithm tests train on one member of a family and predict the other without using target outcomes. Larger-configuration tests hold out the upper tail of configuration median metric values, preserving all repetitions and campaigns of a configuration. Scaling and baselines are learned from training data only. Unseen collection periods cannot be predicted by fixed effects and are explicitly counted as unsupported. Metric range overlap is reported separately from extrapolation. OLS predictions are not clipped.

## Interpretation limits

- This is exploratory metric screening, not a locked confirmatory test. Selecting the best metric using these holdouts requires a fresh campaign or nested validation for confirmation.
- The thesis pairs QFT/PE, Grover/BV, and vTP/GHZ. An oracle-based pairing does not imply BV contains Grover, nor does GHZ contain teleportation. These tests assess paradigm-level transfer, not arbitrary composition of primitives. Shor composition tests and random-volumetric controls are reported separately below; all eight algorithms enter the analysis.
- Success criteria and random-chance floors differ across algorithms/configurations. Raw-success transfer alone cannot establish a universal physical noise-decay law. Chance baselines are included in held-out predictions for sensitivity analysis, never as predictors.
- Campaign/window effects reduce observed period confounding; they do not remove within-period calibration, layout, or structural differences. One backend cannot establish cross-provider transfer.
- Missing metrics are excluded per feature, not imputed. Rank deficiency, separation, insufficient independent configurations, and convergence failures are logged in skipped_models.csv.
- Confidence bands describe fitted mean uncertainty, not prediction intervals for future jobs.
- Repeated jobs of one configuration run minutes apart. The number of independent units in a held-out score is test_configs, not test_jobs.

## Run order and calibration

Execution timestamps are not in this export, so run order could not be examined. WAITING FOR DATA.

## Held-out performance

The thesis R² ≥ 0.80 criterion is displayed per prespecified candidate. Every R² carries a 95% interval (r2_ci_low, r2_ci_high) from 1000 bootstrap draws of whole target configurations, with predictions held fixed. An interval that includes the criterion neither passes nor fails it. Negative R² values and out-of-bounds OLS predictions are retained.

rmse_skill is 1 − RMSE / baseline RMSE, where the baseline predicts the per-period mean success of the largest third of the training configurations. The earlier baseline, the per-period mean of all training configurations, overpredicts larger targets by construction; it remains in period_mean_rmse_skill for comparison.

<!-- replication-summary:start -->
Replication across chips and directions (Cepheus-1-108Q, Forte-1): no held-out scores.
<!-- replication-summary:end -->

## Artifacts

- `provenance.json`: hashed inputs, selected campaigns, software versions, and settings.
- `slope_comparisons.csv`: slopes, cluster-robust contrast intervals, p/q-values, missingness, and the time-adjusted contrast.
- `run_order_confounding.csv`: run order against algorithm, calibration and circuit size.
- `replication_summary.csv`: which chips and directions reach the criterion per metric.
- `summaries/`: full statsmodels descriptive fit summaries and coefficient tables. Their residual normality diagnostics are descriptive; they do not account for clustering.
- `heldout_scores.csv`: all algorithm-transfer and larger-configuration evaluations.
- `heldout_predictions.csv`: per-job held-out predictions, chance floors, baselines, support.
- `skipped_models.csv`: 188 explicitly unsupported fits/evaluations.


## Shor composition and random-volumetric controls

QFT → Shor and PE → Shor hold all Shor outcomes out of training. Random-volumetric models predict each of the seven algorithmic workloads as a generic hardware control. Shor and random volumetric also receive separate larger-configuration holdouts.

Raw success uses OLS and binomial GLM. A separate OLS sensitivity analysis uses (success − chance) / (ideal success − chance), with both reference probabilities taken from frozen circuit definitions, never measured target outcomes. Zero means chance and one means ideal task success. Undefined denominators are excluded and counted; values are never clipped. This response is not binomial. Normalized scores and raw-success scores have different units; raw_* columns score the normalized model after converting its predictions back to each target's raw probability scale.

Current Shor references have ideal order-recovery success 0.5, versus 1.0 for the mirror circuits. Shor success means order recovery, not completed factorization. The exported Shor configurations all use N=15: width scaling does not demonstrate generalization to larger integers. The Shor runner requests dynamical decoupling and gate twirling; algorithm-specific execution settings are not removed by period effects. Mirror circuits have inverse correlations and a fixed seed in these configurations, so this control is not a universal noise benchmark.

Collection periods absent from the source remain unsupported, including the Shor-only growth campaign for QFT/PE/RV transfer. All jobs remain in the cohort; unsupported prediction counts are explicit. A failure on raw success alone cannot distinguish structural transfer failure from task-definition and execution-setting differences.

`control_comparisons.csv` compares family/composition models with RV models using the same target job IDs, metric, outcome, and model. Positive control_minus_family_rmse favors the family model. Shared jobs and jobs within both training ranges are reported separately. These are descriptive error differences, not significance tests or evidence that circuit-family membership causes an improvement.

Extension evaluations: 0; paired control comparisons: 0; unsupported cases: 357.

Tables: `extension_scores.csv`, `extension_predictions.csv`, `extension_skipped_models.csv`, and `control_comparisons.csv`. The original six-algorithm tables and slope tests retain their original scope.

## Decay curves

![fourier-ols-a_num_qubits.png](figures/fourier-ols-a_num_qubits.png)

![fourier-binomial_logit-a_num_qubits.png](figures/fourier-binomial_logit-a_num_qubits.png)

![fourier-ols-a_depth.png](figures/fourier-ols-a_depth.png)

![fourier-binomial_logit-a_depth.png](figures/fourier-binomial_logit-a_depth.png)

![fourier-ols-a_size.png](figures/fourier-ols-a_size.png)

![fourier-binomial_logit-a_size.png](figures/fourier-binomial_logit-a_size.png)

![fourier-ols-a_ComplexityMetrics_gate_based_metrics_two_qubit_count.png](figures/fourier-ols-a_ComplexityMetrics_gate_based_metrics_two_qubit_count.png)

![fourier-binomial_logit-a_ComplexityMetrics_gate_based_metrics_two_qubit_count.png](figures/fourier-binomial_logit-a_ComplexityMetrics_gate_based_metrics_two_qubit_count.png)

![fourier-ols-a_StructuralMetrics_volume.png](figures/fourier-ols-a_StructuralMetrics_volume.png)

![fourier-binomial_logit-a_StructuralMetrics_volume.png](figures/fourier-binomial_logit-a_StructuralMetrics_volume.png)

![fourier-ols-a_quantum_specific_entanglement_ratio.png](figures/fourier-ols-a_quantum_specific_entanglement_ratio.png)

![fourier-binomial_logit-a_quantum_specific_entanglement_ratio.png](figures/fourier-binomial_logit-a_quantum_specific_entanglement_ratio.png)

![oracle-ols-a_num_qubits.png](figures/oracle-ols-a_num_qubits.png)

![oracle-binomial_logit-a_num_qubits.png](figures/oracle-binomial_logit-a_num_qubits.png)

![oracle-ols-a_depth.png](figures/oracle-ols-a_depth.png)

![oracle-binomial_logit-a_depth.png](figures/oracle-binomial_logit-a_depth.png)

![oracle-ols-a_size.png](figures/oracle-ols-a_size.png)

![oracle-binomial_logit-a_size.png](figures/oracle-binomial_logit-a_size.png)

![oracle-ols-a_StructuralMetrics_volume.png](figures/oracle-ols-a_StructuralMetrics_volume.png)

![oracle-binomial_logit-a_StructuralMetrics_volume.png](figures/oracle-binomial_logit-a_StructuralMetrics_volume.png)

![oracle-ols-a_quantum_specific_entanglement_ratio.png](figures/oracle-ols-a_quantum_specific_entanglement_ratio.png)

![oracle-binomial_logit-a_quantum_specific_entanglement_ratio.png](figures/oracle-binomial_logit-a_quantum_specific_entanglement_ratio.png)
