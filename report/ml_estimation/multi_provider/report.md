# QAQS quality-estimation report

Dataset `2fdcc81e9ec2` · chips: Cepheus-1-108Q, Forte-1, ibm_fez, ibm_kingston · providers: ibm, ionq, rigetti.

| Campaign role | Jobs | Use |
|---|---:|---|
| train | 2488 | everything in this report |
| validation | 252 | prospective validation only; never trained on |
| exploratory | 20 | one-off studies; never trained on |

Scopes: `Cepheus-1-108Q`, `Forte-1`, `ibm_fez`, `ibm_kingston`, `provider_ibm`, `pooled`.

Braket export `2520fc742533` contributes 79 training jobs. The export reserves 27 jobs for testing.

## Verdicts

| Scope | `dsr` | `hellinger` | `tvd` | `success` | `success_adj` |
|---|---|---|---|---|---|
| `Cepheus-1-108Q` | FAIL (0.32) | INCONCLUSIVE (0.66) | FAIL (0.53) | FAIL (0.57) | FAIL (0.38) |
| `Forte-1` | — | — | — | — | — |
| `ibm_fez` | FAIL (0.40) | INCONCLUSIVE (0.76) | INCONCLUSIVE (0.78) | FAIL (0.69) | INCONCLUSIVE (0.70) |
| `ibm_kingston` | FAIL (0.51) | PASS (0.87) | PASS (0.87) | INCONCLUSIVE (0.83) | INCONCLUSIVE (0.85) |
| `provider_ibm` | FAIL (0.39) | INCONCLUSIVE (0.75) | INCONCLUSIVE (0.76) | FAIL (0.70) | INCONCLUSIVE (0.74) |
| `pooled` | FAIL (0.40) | FAIL (0.72) | FAIL (0.72) | FAIL (0.64) | FAIL (0.69) |

## Validation tests

| Test | Question | Method |
|---|---|---|
| **Unseen-circuit validation** | Does QAQS predict circuits it has never seen? | Repeated grouped K-fold by circuit configuration (5 folds × 3 repeats, 189 configurations, folds shared across chips). Footprint selection, tuning and model choice happen inside each training fold. |
| **Calibration-cycle validation** | Does QAQS predict a later calibration cycle? | Per chip: train on the earlier collection windows, test on the latest ones (mostly the same circuits). |
| **Prospective validation** | Does QAQS predict a run that did not exist at training time? | Frozen models, predictions committed before the results exist. |

R² is the mean over repeats ± sd between repeats; intervals are 95% cluster bootstraps that resample configurations.

## H1 · Does the footprint predict execution quality?

Unseen-circuit validation. PASS needs the whole 95% interval at or above 0.80.

- **Scored jobs.** `SHOR` sits at its chance level, so telling it apart from the other algorithms earns R² without predicting anything. Raw targets are scored without it; `success_adj` (chance-corrected success) scores every job.
- **Ceiling.** R² of predicting a job from the other repeats of the same circuit on the same chip. The footprint is identical across repeats, so no pre-runtime model can beat it at job level.
- **Config-mean R².** Observed and predicted averaged over the repeats of a circuit: the score with repeat-to-repeat noise removed.
- **Size baseline.** Same model class on four counts only (two-qubit gates, depth, width, measurements). **Gain** is footprint minus baseline, paired bootstrap over configurations.

### `Cepheus-1-108Q` · 72 jobs, 18 configurations

| Target | R² ± sd [95% CI] | H1 | MAE | Ceiling | Config-mean R² | Size baseline R² | Gain over size [95% CI] |
|---|---:|:---:|---:|---:|---:|---:|---:|
| Differential Success Rate (`dsr`) | 0.316 ± 0.130 [-0.43, 0.65] | FAIL | 0.2402 | 0.862 | 0.342 [-0.34, 0.68] | 0.270 | -0.053 [-0.60, 0.31] |
| Hellinger Fidelity (`hellinger`) | 0.655 ± 0.107 [0.34, 0.83] | INCONCLUSIVE | 0.1613 | 0.944 | 0.676 [0.35, 0.84] | 0.618 | +0.077 [-0.10, 0.35] |
| Total Variation Distance (`tvd`) | 0.529 ± 0.068 [0.05, 0.75] | FAIL | 0.1936 | 0.944 | 0.546 [0.03, 0.76] | 0.521 | -0.014 [-0.33, 0.31] |
| Success Rate (`success`) | 0.568 ± 0.109 [0.02, 0.79] | FAIL | 0.1909 | 0.941 | 0.587 [0.04, 0.79] | 0.486 | +0.016 [-0.42, 0.37] |
| Chance-Corrected Success (`success_adj`) | 0.379 ± 0.142 [-0.25, 0.68] | FAIL | 0.2212 | 0.928 | 0.395 [-0.29, 0.71] | 0.395 | -0.124 [-0.46, 0.26] |

### `Forte-1` · 7 jobs, 7 configurations

| Target | R² ± sd [95% CI] | H1 | MAE | Ceiling | Config-mean R² | Size baseline R² | Gain over size [95% CI] |
|---|---:|:---:|---:|---:|---:|---:|---:|
| `dsr` | WAITING FOR DATA: 7 jobs, need 20 | | | | | | |
| `hellinger` | WAITING FOR DATA: 7 jobs, need 20 | | | | | | |
| `tvd` | WAITING FOR DATA: 7 jobs, need 20 | | | | | | |
| `success` | WAITING FOR DATA: 7 jobs, need 20 | | | | | | |
| `success_adj` | WAITING FOR DATA: 7 jobs, need 20 | | | | | | |

### `ibm_fez` · 1236 jobs, 189 configurations

| Target | R² ± sd [95% CI] | H1 | MAE | Ceiling | Config-mean R² | Size baseline R² | Gain over size [95% CI] |
|---|---:|:---:|---:|---:|---:|---:|---:|
| Differential Success Rate (`dsr`) | 0.403 ± 0.012 [0.27, 0.53] | FAIL | 0.1212 | 0.550 | 0.614 [0.42, 0.75] | 0.373 | +0.054 [-0.04, 0.14] |
| Hellinger Fidelity (`hellinger`) | 0.757 ± 0.003 [0.68, 0.82] | INCONCLUSIVE | 0.0677 | 0.721 | 0.924 [0.89, 0.95] | 0.743 | +0.010 [-0.02, 0.05] |
| Total Variation Distance (`tvd`) | 0.775 ± 0.006 [0.71, 0.84] | INCONCLUSIVE | 0.0655 | 0.732 | 0.930 [0.90, 0.95] | 0.755 | +0.012 [-0.02, 0.05] |
| Success Rate (`success`) | 0.691 ± 0.016 [0.58, 0.78] | FAIL | 0.0732 | 0.763 | 0.843 [0.74, 0.92] | 0.700 | -0.001 [-0.05, 0.05] |
| Chance-Corrected Success (`success_adj`) | 0.696 ± 0.018 [0.54, 0.81] | INCONCLUSIVE | 0.0833 | 0.810 | 0.822 [0.67, 0.92] | 0.697 | +0.022 [-0.03, 0.07] |

### `ibm_kingston` · 1173 jobs, 189 configurations

| Target | R² ± sd [95% CI] | H1 | MAE | Ceiling | Config-mean R² | Size baseline R² | Gain over size [95% CI] |
|---|---:|:---:|---:|---:|---:|---:|---:|
| Differential Success Rate (`dsr`) | 0.510 ± 0.025 [0.28, 0.67] | FAIL | 0.0874 | 0.771 | 0.604 [0.33, 0.80] | 0.193 | +0.248 [0.08, 0.43] |
| Hellinger Fidelity (`hellinger`) | 0.873 ± 0.004 [0.82, 0.92] | PASS | 0.0437 | 0.912 | 0.930 [0.90, 0.96] | 0.800 | +0.051 [0.02, 0.09] |
| Total Variation Distance (`tvd`) | 0.866 ± 0.001 [0.80, 0.92] | PASS | 0.0434 | 0.911 | 0.923 [0.86, 0.96] | 0.800 | +0.045 [0.01, 0.08] |
| Success Rate (`success`) | 0.826 ± 0.032 [0.74, 0.89] | INCONCLUSIVE | 0.0507 | 0.918 | 0.876 [0.78, 0.93] | 0.744 | +0.048 [-0.00, 0.10] |
| Chance-Corrected Success (`success_adj`) | 0.853 ± 0.005 [0.72, 0.93] | INCONCLUSIVE | 0.0597 | 0.953 | 0.861 [0.70, 0.95] | 0.774 | +0.098 [0.03, 0.18] |

### `provider_ibm` · 2409 jobs, 189 configurations

| Target | R² ± sd [95% CI] | H1 | MAE | Ceiling | Config-mean R² | Size baseline R² | Gain over size [95% CI] |
|---|---:|:---:|---:|---:|---:|---:|---:|
| Differential Success Rate (`dsr`) | 0.391 ± 0.015 [0.24, 0.52] | FAIL | 0.1113 | 0.634 | 0.533 [0.32, 0.70] | 0.274 | +0.117 [0.05, 0.19] |
| Hellinger Fidelity (`hellinger`) | 0.755 ± 0.005 [0.69, 0.81] | INCONCLUSIVE | 0.0657 | 0.798 | 0.881 [0.84, 0.91] | 0.725 | +0.021 [-0.01, 0.05] |
| Total Variation Distance (`tvd`) | 0.759 ± 0.007 [0.69, 0.82] | INCONCLUSIVE | 0.0630 | 0.804 | 0.883 [0.84, 0.91] | 0.730 | +0.016 [-0.02, 0.06] |
| Success Rate (`success`) | 0.703 ± 0.013 [0.60, 0.78] | FAIL | 0.0699 | 0.826 | 0.815 [0.71, 0.88] | 0.683 | +0.016 [-0.01, 0.05] |
| Chance-Corrected Success (`success_adj`) | 0.737 ± 0.011 [0.58, 0.84] | INCONCLUSIVE | 0.0814 | 0.879 | 0.805 [0.67, 0.89] | 0.718 | +0.034 [-0.01, 0.09] |

### `pooled` · 2488 jobs, 189 configurations

| Target | R² ± sd [95% CI] | H1 | MAE | Ceiling | Config-mean R² | Size baseline R² | Gain over size [95% CI] |
|---|---:|:---:|---:|---:|---:|---:|---:|
| Differential Success Rate (`dsr`) | 0.397 ± 0.011 [0.25, 0.52] | FAIL | 0.1231 | 0.684 | 0.481 [0.31, 0.62] | 0.327 | +0.073 [0.00, 0.14] |
| Hellinger Fidelity (`hellinger`) | 0.720 ± 0.010 [0.66, 0.78] | FAIL | 0.0739 | 0.824 | 0.747 [0.66, 0.84] | 0.719 | +0.006 [-0.03, 0.04] |
| Total Variation Distance (`tvd`) | 0.721 ± 0.017 [0.66, 0.78] | FAIL | 0.0745 | 0.829 | 0.735 [0.63, 0.84] | 0.714 | -0.012 [-0.06, 0.03] |
| Success Rate (`success`) | 0.642 ± 0.026 [0.54, 0.72] | FAIL | 0.0810 | 0.847 | 0.663 [0.54, 0.79] | 0.662 | -0.015 [-0.05, 0.03] |
| Chance-Corrected Success (`success_adj`) | 0.686 ± 0.037 [0.55, 0.78] | FAIL | 0.0938 | 0.886 | 0.687 [0.55, 0.81] | 0.701 | +0.023 [-0.02, 0.07] |

### What each group of circuits contributes

R² of the same out-of-fold predictions on subsets. `all jobs` includes the composite anchor and is shown only to expose how much it inflates the score.

| Scope | Target | Headline | Core 6 | Random volumetric | Composite anchor | All jobs |
|---|---|---:|---:|---:|---:|---:|
| `Cepheus-1-108Q` | `dsr` | 0.316 | 0.155 | 0.434 | — | 0.316 |
| `Cepheus-1-108Q` | `hellinger` | 0.655 | 0.603 | 0.664 | — | 0.655 |
| `Cepheus-1-108Q` | `tvd` | 0.529 | 0.493 | 0.414 | — | 0.529 |
| `Cepheus-1-108Q` | `success` | 0.568 | 0.478 | 0.629 | — | 0.568 |
| `Cepheus-1-108Q` | `success_adj` | 0.379 | 0.215 | 0.464 | — | 0.379 |
| `ibm_fez` | `dsr` | 0.403 | 0.404 | 0.221 | -10.180 | 0.615 |
| `ibm_fez` | `hellinger` | 0.757 | 0.737 | 0.870 | 0.437 | 0.785 |
| `ibm_fez` | `tvd` | 0.775 | 0.759 | 0.872 | 0.523 | 0.801 |
| `ibm_fez` | `success` | 0.691 | 0.657 | 0.893 | -0.152 | 0.777 |
| `ibm_fez` | `success_adj` | 0.696 | 0.518 | 0.885 | -4.995 | 0.696 |
| `ibm_kingston` | `dsr` | 0.510 | 0.508 | -0.142 | -980.790 | 0.771 |
| `ibm_kingston` | `hellinger` | 0.873 | 0.878 | 0.815 | 0.454 | 0.888 |
| `ibm_kingston` | `tvd` | 0.866 | 0.870 | 0.821 | 0.637 | 0.896 |
| `ibm_kingston` | `success` | 0.826 | 0.830 | 0.773 | 0.425 | 0.909 |
| `ibm_kingston` | `success_adj` | 0.853 | 0.679 | 0.757 | -2.142 | 0.853 |
| `provider_ibm` | `dsr` | 0.391 | 0.387 | 0.225 | -81.424 | 0.661 |
| `provider_ibm` | `hellinger` | 0.755 | 0.744 | 0.800 | 0.424 | 0.798 |
| `provider_ibm` | `tvd` | 0.759 | 0.744 | 0.849 | 0.416 | 0.798 |
| `provider_ibm` | `success` | 0.703 | 0.684 | 0.794 | -0.354 | 0.809 |
| `provider_ibm` | `success_adj` | 0.737 | 0.507 | 0.816 | -2.481 | 0.737 |
| `pooled` | `dsr` | 0.397 | 0.403 | 0.088 | -24.676 | 0.640 |
| `pooled` | `hellinger` | 0.720 | 0.717 | 0.710 | 0.392 | 0.764 |
| `pooled` | `tvd` | 0.721 | 0.719 | 0.712 | 0.378 | 0.762 |
| `pooled` | `success` | 0.642 | 0.628 | 0.701 | -0.428 | 0.757 |
| `pooled` | `success_adj` | 0.686 | 0.490 | 0.672 | -5.600 | 0.686 |

### Per algorithm (`success`)

R² inside one algorithm is a harder test: the spread to explain is only that algorithm's own.

| Scope | Algorithm | Configs | Observed mean ± sd | R² [95% CI] | MAE | Ceiling |
|---|---|---:|---:|---:|---:|---:|
| `Cepheus-1-108Q` | BERNSTEIN-VAZIRANI | 3 | 0.25 ± 0.30 | 0.138 | 0.2141 | 0.999 |
| `Cepheus-1-108Q` | GHZ | 3 | 0.49 ± 0.33 | 0.352 | 0.2307 | 0.988 |
| `Cepheus-1-108Q` | GROVER | 3 | 0.48 ± 0.33 | 0.450 | 0.2150 | 0.996 |
| `Cepheus-1-108Q` | PHASE-ESTIMATION | 3 | 0.28 ± 0.20 | 0.463 | 0.1237 | 0.984 |
| `Cepheus-1-108Q` | QFT | 3 | 0.26 ± 0.30 | 0.653 | 0.1392 | 0.523 |
| `Cepheus-1-108Q` | RANDOM-VOLUMETRIC | 3 | 0.64 ± 0.45 | 0.629 | 0.2228 | 0.993 |
| `ibm_fez` | BERNSTEIN-VAZIRANI | 39 | 0.78 ± 0.21 | 0.738 [0.56, 0.89] | 0.0527 | 0.749 |
| `ibm_fez` | GHZ | 15 | 0.84 ± 0.09 | 0.370 [-0.58, 0.89] | 0.0426 | 0.934 |
| `ibm_fez` | GROVER | 29 | 0.64 ± 0.28 | 0.739 [0.45, 0.91] | 0.0768 | 0.794 |
| `ibm_fez` | PHASE-ESTIMATION | 21 | 0.72 ± 0.22 | 0.645 [0.45, 0.79] | 0.0856 | 0.808 |
| `ibm_fez` | QFT | 27 | 0.75 ± 0.21 | 0.514 [-0.67, 0.86] | 0.0859 | 0.876 |
| `ibm_fez` | RANDOM-VOLUMETRIC | 15 | 0.62 ± 0.26 | 0.893 [0.79, 0.94] | 0.0664 | 0.923 |
| `ibm_fez` | SHOR | 13 | 0.15 ± 0.10 | -0.152 [-1.72, 0.63] | 0.0771 | 0.900 |
| `ibm_fez` | VTP | 30 | 0.74 ± 0.20 | 0.374 [0.14, 0.57] | 0.0966 | 0.242 |
| `ibm_kingston` | BERNSTEIN-VAZIRANI | 39 | 0.76 ± 0.20 | 0.790 [0.60, 0.91] | 0.0504 | 0.850 |
| `ibm_kingston` | GHZ | 15 | 0.85 ± 0.08 | 0.825 [0.63, 0.90] | 0.0286 | 0.911 |
| `ibm_kingston` | GROVER | 29 | 0.67 ± 0.28 | 0.900 [0.68, 0.98] | 0.0439 | 0.969 |
| `ibm_kingston` | PHASE-ESTIMATION | 21 | 0.79 ± 0.15 | 0.760 [0.60, 0.85] | 0.0542 | 0.938 |
| `ibm_kingston` | QFT | 27 | 0.82 ± 0.15 | 0.675 [-0.26, 0.86] | 0.0624 | 0.923 |
| `ibm_kingston` | RANDOM-VOLUMETRIC | 15 | 0.68 ± 0.23 | 0.773 [0.54, 0.89] | 0.0724 | 0.903 |
| `ibm_kingston` | SHOR | 13 | 0.14 ± 0.10 | 0.425 [-0.37, 0.71] | 0.0555 | 0.843 |
| `ibm_kingston` | VTP | 30 | 0.83 ± 0.09 | 0.575 [0.32, 0.73] | 0.0451 | 0.650 |
| `provider_ibm` | BERNSTEIN-VAZIRANI | 39 | 0.77 ± 0.20 | 0.751 [0.61, 0.86] | 0.0560 | 0.795 |
| `provider_ibm` | GHZ | 15 | 0.85 ± 0.09 | 0.686 [0.34, 0.89] | 0.0338 | 0.924 |
| `provider_ibm` | GROVER | 29 | 0.65 ± 0.28 | 0.743 [0.42, 0.90] | 0.0748 | 0.875 |
| `provider_ibm` | PHASE-ESTIMATION | 21 | 0.75 ± 0.19 | 0.653 [0.49, 0.77] | 0.0728 | 0.852 |
| `provider_ibm` | QFT | 27 | 0.78 ± 0.18 | 0.542 [-0.39, 0.78] | 0.0858 | 0.896 |
| `provider_ibm` | RANDOM-VOLUMETRIC | 15 | 0.65 ± 0.25 | 0.794 [0.62, 0.87] | 0.0850 | 0.916 |
| `provider_ibm` | SHOR | 13 | 0.15 ± 0.10 | -0.354 [-2.82, 0.58] | 0.0808 | 0.867 |
| `provider_ibm` | VTP | 30 | 0.79 ± 0.16 | 0.359 [0.18, 0.51] | 0.0781 | 0.365 |
| `pooled` | BERNSTEIN-VAZIRANI | 39 | 0.75 ± 0.22 | 0.705 [0.58, 0.82] | 0.0650 | 0.830 |
| `pooled` | GHZ | 15 | 0.83 ± 0.14 | 0.658 [0.40, 0.83] | 0.0461 | 0.969 |
| `pooled` | GROVER | 29 | 0.65 ± 0.28 | 0.721 [0.42, 0.88] | 0.0802 | 0.881 |
| `pooled` | PHASE-ESTIMATION | 21 | 0.73 ± 0.21 | 0.525 [0.27, 0.70] | 0.0962 | 0.887 |
| `pooled` | QFT | 27 | 0.77 ± 0.21 | 0.474 [-0.23, 0.73] | 0.1014 | 0.894 |
| `pooled` | RANDOM-VOLUMETRIC | 15 | 0.65 ± 0.26 | 0.701 [0.38, 0.86] | 0.0943 | 0.929 |
| `pooled` | SHOR | 13 | 0.15 ± 0.10 | -0.428 [-1.43, 0.12] | 0.0869 | 0.867 |
| `pooled` | VTP | 30 | 0.79 ± 0.16 | 0.280 [0.09, 0.45] | 0.0855 | 0.365 |

### Targets with a point mass at the floor

Two-stage model (is the job above the floor, then how far) on the same footprint and folds.

| Scope | Target | Jobs at floor | Procedure R² | Two-stage R² | Procedure MAE | Two-stage MAE |
|---|---|---:|---:|---:|---:|---:|
| `Cepheus-1-108Q` | `dsr` | 52.8% | 0.316 | 0.208 | 0.2402 | 0.2760 |
| `Cepheus-1-108Q` | `hellinger` | 13.9% | 0.655 | 0.573 | 0.1613 | 0.1711 |
| `Cepheus-1-108Q` | `success` | 6.9% | 0.568 | 0.525 | 0.1909 | 0.1951 |
| `Cepheus-1-108Q` | `success_adj` | 26.4% | 0.379 | 0.350 | 0.2212 | 0.2285 |
| `ibm_fez` | `dsr` | 5.4% | 0.403 | 0.400 | 0.1212 | 0.1156 |
| `ibm_fez` | `success_adj` | 6.7% | 0.696 | 0.726 | 0.0833 | 0.0826 |
| `ibm_kingston` | `success_adj` | 6.2% | 0.853 | 0.864 | 0.0597 | 0.0575 |
| `provider_ibm` | `success_adj` | 6.5% | 0.737 | 0.753 | 0.0814 | 0.0811 |
| `pooled` | `dsr` | 5.3% | 0.397 | 0.396 | 0.1231 | 0.1197 |
| `pooled` | `success_adj` | 7.0% | 0.686 | 0.719 | 0.0938 | 0.0895 |

## H2 · Generalization to unseen configurations (`success`)

The held-out circuits are larger than any trained one, or from an algorithm absent from training. Footprint chosen on each protocol's own training set. `M2 prior alone` is the analytical estimate (uses submit-time calibration) with nothing learned; `M2 prior + residual` adds a footprint model of its error. Read the pair together: the gap is what the footprint adds.

| Scope | Protocol | Task | nTrain / nTest | R² [95% CI] | MAE |
|---|---|---|---:|---:|---:|
| `Cepheus-1-108Q` | leave_algorithm_out | Zero-shot · Core 5 -> QFT | 48 / 12 | 0.177 | 0.2068 |
| `Cepheus-1-108Q` | leave_algorithm_out | Zero-shot · Core 5 -> PHASE-ESTIMATION | 48 / 12 | -0.131 | 0.1648 |
| `Cepheus-1-108Q` | leave_algorithm_out | Zero-shot · Core 5 -> GROVER | 48 / 12 | -0.328 | 0.3390 |
| `Cepheus-1-108Q` | leave_algorithm_out | Zero-shot · Core 5 -> BERNSTEIN-VAZIRANI | 48 / 12 | 0.839 | 0.1000 |
| `Cepheus-1-108Q` | leave_algorithm_out | Zero-shot · Core 5 -> GHZ | 48 / 12 | 0.482 | 0.1988 |
| `ibm_fez` | scaling_extrapolation | Scaling · Fourier (QFT/PHASE-ESTIMATION) | 232 / 72 | -0.288 [-1.71, 0.16] | 0.2070 |
| `ibm_fez` | scaling_extrapolation | Scaling · Fourier (QFT/PHASE-ESTIMATION) · M2 prior alone | 0 / 72 | -0.131 [-1.82, 0.38] | 0.1967 |
| `ibm_fez` | scaling_extrapolation | Scaling · Fourier (QFT/PHASE-ESTIMATION) · M2 prior + residual | 232 / 72 | 0.528 [0.05, 0.72] | 0.1215 |
| `ibm_fez` | scaling_extrapolation | Scaling · Oracle (GROVER/BERNSTEIN-VAZIRANI) | 352 / 110 | -1.134 [-2.31, -0.53] | 0.2892 |
| `ibm_fez` | scaling_extrapolation | Scaling · Oracle (GROVER/BERNSTEIN-VAZIRANI) · M2 prior alone | 0 / 110 | 0.241 [-0.30, 0.58] | 0.1664 |
| `ibm_fez` | scaling_extrapolation | Scaling · Oracle (GROVER/BERNSTEIN-VAZIRANI) · M2 prior + residual | 352 / 110 | 0.587 [0.27, 0.79] | 0.0914 |
| `ibm_fez` | scaling_extrapolation | Scaling · Entanglement (VTP/GHZ) | 214 / 72 | -0.171 [-0.53, -0.03] | 0.1122 |
| `ibm_fez` | scaling_extrapolation | Scaling · Entanglement (VTP/GHZ) · M2 prior alone | 0 / 36 | -0.891 [-1.80, -0.72] | 0.1918 |
| `ibm_fez` | scaling_extrapolation | Scaling · Entanglement (VTP/GHZ) · M2 prior + residual | 214 / 72 | -0.156 [-0.61, 0.17] | 0.1002 |
| `ibm_fez` | leave_algorithm_out | Zero-shot · Core 5 -> QFT | 882 / 170 | 0.188 [-1.50, 0.60] | 0.1568 |
| `ibm_fez` | leave_algorithm_out | Zero-shot · Core 5 -> PHASE-ESTIMATION | 918 / 134 | 0.377 [0.08, 0.56] | 0.1223 |
| `ibm_fez` | leave_algorithm_out | Zero-shot · Core 5 -> GROVER | 850 / 202 | 0.533 [0.22, 0.70] | 0.1121 |
| `ibm_fez` | leave_algorithm_out | Zero-shot · Core 5 -> BERNSTEIN-VAZIRANI | 792 / 260 | -1.170 [-2.84, -0.60] | 0.2718 |
| `ibm_fez` | leave_algorithm_out | Zero-shot · Core 5 -> VTP | 864 / 188 | 0.031 [-0.26, 0.30] | 0.1265 |
| `ibm_fez` | leave_algorithm_out | Zero-shot · Core 5 -> GHZ | 954 / 98 | -5.501 [-13.23, -2.53] | 0.2064 |
| `ibm_fez` | composite_anchor | Zero-shot composite · Core 6 -> SHOR | 1052 / 86 | -6.573 [-24.63, -2.00] | 0.2201 |
| `ibm_kingston` | scaling_extrapolation | Scaling · Fourier (QFT/PHASE-ESTIMATION) | 216 / 72 | -0.182 [-1.99, 0.39] | 0.1330 |
| `ibm_kingston` | scaling_extrapolation | Scaling · Fourier (QFT/PHASE-ESTIMATION) · M2 prior alone | 0 / 72 | 0.340 [-0.81, 0.66] | 0.1034 |
| `ibm_kingston` | scaling_extrapolation | Scaling · Fourier (QFT/PHASE-ESTIMATION) · M2 prior + residual | 216 / 72 | 0.737 [0.28, 0.88] | 0.0597 |
| `ibm_kingston` | scaling_extrapolation | Scaling · Oracle (GROVER/BERNSTEIN-VAZIRANI) | 306 / 102 | -1.629 [-3.24, -0.96] | 0.3242 |
| `ibm_kingston` | scaling_extrapolation | Scaling · Oracle (GROVER/BERNSTEIN-VAZIRANI) · M2 prior alone | 0 / 102 | 0.904 [0.79, 0.95] | 0.0596 |
| `ibm_kingston` | scaling_extrapolation | Scaling · Oracle (GROVER/BERNSTEIN-VAZIRANI) · M2 prior + residual | 306 / 102 | 0.945 [0.87, 0.98] | 0.0387 |
| `ibm_kingston` | scaling_extrapolation | Scaling · Entanglement (VTP/GHZ) | 198 / 72 | 0.376 [-0.36, 0.49] | 0.0476 |
| `ibm_kingston` | scaling_extrapolation | Scaling · Entanglement (VTP/GHZ) · M2 prior alone | 0 / 36 | -2.614 [-9.18, -1.75] | 0.0767 |
| `ibm_kingston` | scaling_extrapolation | Scaling · Entanglement (VTP/GHZ) · M2 prior + residual | 198 / 72 | 0.459 [-0.03, 0.55] | 0.0429 |
| `ibm_kingston` | leave_algorithm_out | Zero-shot · Core 5 -> QFT | 804 / 162 | 0.405 [-1.03, 0.69] | 0.0852 |
| `ibm_kingston` | leave_algorithm_out | Zero-shot · Core 5 -> PHASE-ESTIMATION | 840 / 126 | 0.197 [-0.45, 0.51] | 0.1009 |
| `ibm_kingston` | leave_algorithm_out | Zero-shot · Core 5 -> GROVER | 792 / 174 | 0.048 [-0.34, 0.30] | 0.1694 |
| `ibm_kingston` | leave_algorithm_out | Zero-shot · Core 5 -> BERNSTEIN-VAZIRANI | 732 / 234 | 0.155 [-0.26, 0.30] | 0.1511 |
| `ibm_kingston` | leave_algorithm_out | Zero-shot · Core 5 -> VTP | 786 / 180 | 0.429 [0.13, 0.62] | 0.0597 |
| `ibm_kingston` | leave_algorithm_out | Zero-shot · Core 5 -> GHZ | 876 / 90 | -2.491 [-6.23, -1.09] | 0.1389 |
| `ibm_kingston` | composite_anchor | Zero-shot composite · Core 6 -> SHOR | 966 / 117 | -12.242 [-33.55, -6.58] | 0.3138 |
| `provider_ibm` | scaling_extrapolation | Scaling · Fourier (QFT/PHASE-ESTIMATION) | 448 / 144 | 0.001 [-0.98, 0.42] | 0.1550 |
| `provider_ibm` | scaling_extrapolation | Scaling · Fourier (QFT/PHASE-ESTIMATION) · M2 prior alone | 0 / 144 | 0.137 [-0.82, 0.50] | 0.1501 |
| `provider_ibm` | scaling_extrapolation | Scaling · Fourier (QFT/PHASE-ESTIMATION) · M2 prior + residual | 448 / 144 | 0.638 [0.28, 0.80] | 0.0904 |
| `provider_ibm` | scaling_extrapolation | Scaling · Oracle (GROVER/BERNSTEIN-VAZIRANI) | 658 / 212 | -0.956 [-2.12, -0.42] | 0.2718 |
| `provider_ibm` | scaling_extrapolation | Scaling · Oracle (GROVER/BERNSTEIN-VAZIRANI) · M2 prior alone | 0 / 212 | 0.556 [0.22, 0.75] | 0.1150 |
| `provider_ibm` | scaling_extrapolation | Scaling · Oracle (GROVER/BERNSTEIN-VAZIRANI) · M2 prior + residual | 658 / 212 | 0.743 [0.54, 0.87] | 0.0745 |
| `provider_ibm` | scaling_extrapolation | Scaling · Entanglement (VTP/GHZ) | 412 / 144 | 0.042 [-0.15, 0.13] | 0.0875 |
| `provider_ibm` | scaling_extrapolation | Scaling · Entanglement (VTP/GHZ) · M2 prior alone | 0 / 72 | -0.609 [-1.14, -0.50] | 0.1342 |
| `provider_ibm` | scaling_extrapolation | Scaling · Entanglement (VTP/GHZ) · M2 prior + residual | 412 / 144 | 0.055 [-0.20, 0.31] | 0.0746 |
| `provider_ibm` | leave_algorithm_out | Zero-shot · Core 5 -> QFT | 1686 / 332 | 0.236 [-1.30, 0.61] | 0.1313 |
| `provider_ibm` | leave_algorithm_out | Zero-shot · Core 5 -> PHASE-ESTIMATION | 1758 / 260 | 0.393 [0.11, 0.65] | 0.1018 |
| `provider_ibm` | leave_algorithm_out | Zero-shot · Core 5 -> GROVER | 1642 / 376 | -0.581 [-1.11, -0.25] | 0.2338 |
| `provider_ibm` | leave_algorithm_out | Zero-shot · Core 5 -> BERNSTEIN-VAZIRANI | 1524 / 494 | -0.326 [-1.12, -0.06] | 0.2029 |
| `provider_ibm` | leave_algorithm_out | Zero-shot · Core 5 -> VTP | 1650 / 368 | 0.243 [0.05, 0.42] | 0.0784 |
| `provider_ibm` | leave_algorithm_out | Zero-shot · Core 5 -> GHZ | 1830 / 188 | -1.882 [-5.17, -0.50] | 0.1314 |
| `provider_ibm` | composite_anchor | Zero-shot composite · Core 6 -> SHOR | 2018 / 203 | -5.804 [-16.36, -2.47] | 0.2149 |
| `pooled` | scaling_extrapolation | Scaling · Fourier (QFT/PHASE-ESTIMATION) | 448 / 144 | 0.001 [-0.98, 0.42] | 0.1550 |
| `pooled` | scaling_extrapolation | Scaling · Fourier (QFT/PHASE-ESTIMATION) · M2 prior alone | 0 / 144 | 0.137 [-0.82, 0.50] | 0.1501 |
| `pooled` | scaling_extrapolation | Scaling · Fourier (QFT/PHASE-ESTIMATION) · M2 prior + residual | 448 / 144 | 0.638 [0.28, 0.80] | 0.0904 |
| `pooled` | scaling_extrapolation | Scaling · Oracle (GROVER/BERNSTEIN-VAZIRANI) | 658 / 212 | -0.956 [-2.12, -0.42] | 0.2718 |
| `pooled` | scaling_extrapolation | Scaling · Oracle (GROVER/BERNSTEIN-VAZIRANI) · M2 prior alone | 0 / 212 | 0.556 [0.22, 0.75] | 0.1150 |
| `pooled` | scaling_extrapolation | Scaling · Oracle (GROVER/BERNSTEIN-VAZIRANI) · M2 prior + residual | 658 / 212 | 0.743 [0.54, 0.87] | 0.0745 |
| `pooled` | scaling_extrapolation | Scaling · Entanglement (VTP/GHZ) | 412 / 144 | 0.042 [-0.15, 0.13] | 0.0875 |
| `pooled` | scaling_extrapolation | Scaling · Entanglement (VTP/GHZ) · M2 prior alone | 0 / 72 | -0.609 [-1.14, -0.50] | 0.1342 |
| `pooled` | scaling_extrapolation | Scaling · Entanglement (VTP/GHZ) · M2 prior + residual | 412 / 144 | 0.055 [-0.20, 0.31] | 0.0746 |
| `pooled` | leave_algorithm_out | Zero-shot · Core 5 -> QFT | 1737 / 346 | 0.351 [-0.58, 0.62] | 0.1305 |
| `pooled` | leave_algorithm_out | Zero-shot · Core 5 -> PHASE-ESTIMATION | 1811 / 272 | 0.492 [0.27, 0.66] | 0.1040 |
| `pooled` | leave_algorithm_out | Zero-shot · Core 5 -> GROVER | 1694 / 389 | 0.083 [-0.30, 0.29] | 0.1889 |
| `pooled` | leave_algorithm_out | Zero-shot · Core 5 -> BERNSTEIN-VAZIRANI | 1577 / 506 | -0.082 [-0.79, 0.22] | 0.1907 |
| `pooled` | leave_algorithm_out | Zero-shot · Core 5 -> VTP | 1715 / 368 | -0.631 [-1.28, -0.13] | 0.1475 |
| `pooled` | leave_algorithm_out | Zero-shot · Core 5 -> GHZ | 1881 / 202 | 0.158 [-1.43, 0.49] | 0.1073 |
| `pooled` | composite_anchor | Zero-shot composite · Core 6 -> SHOR | 2083 / 203 | -6.098 [-17.39, -2.96] | 0.2270 |

## H3 · Hardware context and transfer (`success`)

Two kinds of calibration input. **Device** (`cal.*`): one value per calibration snapshot, blind to the circuit. **Layout** (`c.*`): calibration of the qubits the circuit was mapped to, so it also carries circuit size.

Judge calibration regimes on the **calibration-cycle** column: there the test windows are new calibration cycles. In the unseen-circuit column train and test share windows, so any input that identifies the window helps; the `collection-window id` row is the control for that.

| Scope | Regime | Features | Unseen-circuit R² ± sd | Calibration-cycle R² [95% CI] | Calibration-cycle MAE |
|---|---|---:|---:|---:|---:|
| `Cepheus-1-108Q` | Circuit footprint only (a.* + b.*) | 5 | 0.568 ± 0.109 | -0.008 [-0.34, -0.00] | 0.3208 |
| `Cepheus-1-108Q` | Size baseline (2Q gates, depth, width, measurements) | 1 | 0.486 ± 0.055 | -0.008 [-0.34, -0.00] | 0.3208 |
| `Cepheus-1-108Q` | Device calibration only (cal.*, one value per snapshot) | 4 | -0.088 ± 0.013 | — | — |
| `Cepheus-1-108Q` | Layout calibration only (c.*, qubits the circuit uses) | 1 | -0.088 ± 0.013 | -0.008 [-0.34, -0.00] | 0.3208 |
| `Cepheus-1-108Q` | Footprint + device calibration (cal.*) | 9 | 0.520 ± 0.029 | -0.008 [-0.34, -0.00] | 0.3208 |
| `Cepheus-1-108Q` | Footprint + layout calibration (c.*) | 6 | 0.557 ± 0.109 | -0.008 [-0.34, -0.00] | 0.3208 |
| `Cepheus-1-108Q` | Footprint + collection-window id (control) | 6 | 0.530 ± 0.018 | — | — |
| `Cepheus-1-108Q` | Footprint, two-stage (floor / above floor) | 5 | 0.525 ± 0.034 | — | — |
| `ibm_fez` | Circuit footprint only (a.* + b.*) | 7 | 0.691 ± 0.016 | 0.649 [0.53, 0.76] | 0.0855 |
| `ibm_fez` | Size baseline (2Q gates, depth, width, measurements) | 4 | 0.700 ± 0.007 | 0.654 [0.54, 0.77] | 0.0864 |
| `ibm_fez` | Device calibration only (cal.*, one value per snapshot) | 7 | 0.037 ± 0.005 | -0.183 [-0.34, -0.03] | 0.2085 |
| `ibm_fez` | Layout calibration only (c.*, qubits the circuit uses) | 7 | 0.613 ± 0.002 | 0.362 [0.20, 0.47] | 0.1670 |
| `ibm_fez` | Footprint + device calibration (cal.*) | 14 | 0.754 ± 0.012 | 0.671 [0.57, 0.77] | 0.0855 |
| `ibm_fez` | Footprint + layout calibration (c.*) | 14 | 0.813 ± 0.001 | 0.672 [0.58, 0.77] | 0.0953 |
| `ibm_fez` | Footprint + collection-window id (control) | 8 | 0.741 ± 0.011 | — | — |
| `ibm_kingston` | Circuit footprint only (a.* + b.*) | 6 | 0.826 ± 0.032 | 0.909 [0.86, 0.94] | 0.0414 |
| `ibm_kingston` | Size baseline (2Q gates, depth, width, measurements) | 4 | 0.744 ± 0.010 | 0.908 [0.86, 0.94] | 0.0437 |
| `ibm_kingston` | Device calibration only (cal.*, one value per snapshot) | 7 | -0.137 ± 0.002 | -0.797 [-1.49, -0.45] | 0.2088 |
| `ibm_kingston` | Layout calibration only (c.*, qubits the circuit uses) | 7 | 0.585 ± 0.019 | 0.122 [-0.15, 0.29] | 0.1325 |
| `ibm_kingston` | Footprint + device calibration (cal.*) | 13 | 0.810 ± 0.007 | 0.908 [0.86, 0.94] | 0.0415 |
| `ibm_kingston` | Footprint + layout calibration (c.*) | 13 | 0.795 ± 0.016 | 0.877 [0.82, 0.91] | 0.0468 |
| `ibm_kingston` | Footprint + collection-window id (control) | 7 | 0.809 ± 0.010 | — | — |
| `provider_ibm` | Circuit footprint only (a.* + b.*) | 7 | 0.703 ± 0.013 | — | — |
| `provider_ibm` | Size baseline (2Q gates, depth, width, measurements) | 4 | 0.683 ± 0.010 | — | — |
| `provider_ibm` | Device calibration only (cal.*, one value per snapshot) | 7 | -0.023 ± 0.004 | — | — |
| `provider_ibm` | Layout calibration only (c.*, qubits the circuit uses) | 7 | 0.591 ± 0.010 | — | — |
| `provider_ibm` | Footprint + device calibration (cal.*) | 14 | 0.783 ± 0.002 | — | — |
| `provider_ibm` | Footprint + layout calibration (c.*) | 14 | 0.808 ± 0.007 | — | — |
| `provider_ibm` | Footprint + collection-window id (control) | 8 | 0.776 ± 0.005 | — | — |
| `provider_ibm` | Footprint + chip id (one model for all chips) | 9 | 0.736 ± 0.009 | — | — |
| `pooled` | Circuit footprint only (a.* + b.*) | 6 | 0.642 ± 0.026 | — | — |
| `pooled` | Size baseline (2Q gates, depth, width, measurements) | 4 | 0.662 ± 0.007 | — | — |
| `pooled` | Device calibration only (cal.*, one value per snapshot) | 7 | 0.034 ± 0.004 | — | — |
| `pooled` | Layout calibration only (c.*, qubits the circuit uses) | 7 | 0.553 ± 0.001 | — | — |
| `pooled` | Footprint + device calibration (cal.*) | 13 | 0.734 ± 0.005 | — | — |
| `pooled` | Footprint + layout calibration (c.*) | 13 | 0.770 ± 0.018 | — | — |
| `pooled` | Footprint + collection-window id (control) | 7 | 0.735 ± 0.013 | — | — |
| `pooled` | Footprint + chip id (one model for all chips) | 10 | 0.723 ± 0.003 | — | — |

- `Cepheus-1-108Q` calibration-cycle split: 36 training jobs (1 calibration snapshots), 36 test jobs (1 snapshots); 18 of 18 test configurations also trained; strictly later than training: yes.
- `ibm_fez` calibration-cycle split: 787 training jobs (16 calibration snapshots), 410 test jobs (6 snapshots); 171 of 176 test configurations also trained; strictly later than training: yes.
- `ibm_kingston` calibration-cycle split: 782 training jobs (3 calibration snapshots), 352 test jobs (3 snapshots); 176 of 176 test configurations also trained; strictly later than training: yes.

### Cross-chip transfer (zero-shot)

Model trained on the source chip with the footprint chosen there, scored on every job of the target chip. Diagonal cells are within-chip grouped CV.

| Source | Target | Regime | Same provider | R² [95% CI] | MAE |
|---|---|---|:---:|---:|---:|
| `Cepheus-1-108Q` | `Cepheus-1-108Q` | Circuit Footprint Only | yes | 0.631 [0.17, 0.83] | 0.1748 |
| `Cepheus-1-108Q` | `Cepheus-1-108Q` | Device Calibration Only | yes | -0.176 [-0.66, -0.09] | 0.3356 |
| `Cepheus-1-108Q` | `Cepheus-1-108Q` | Mixed (Footprint + Layout Calibration) | yes | 0.649 [0.25, 0.82] | 0.1732 |
| `Cepheus-1-108Q` | `ibm_fez` | Circuit Footprint Only | no | -3.669 [-5.06, -2.59] | 0.4319 |
| `Cepheus-1-108Q` | `ibm_kingston` | Circuit Footprint Only | no | -6.558 [-9.67, -4.61] | 0.4791 |
| `ibm_fez` | `Cepheus-1-108Q` | Circuit Footprint Only | no | -0.760 [-2.96, -0.13] | 0.4060 |
| `ibm_fez` | `ibm_fez` | Circuit Footprint Only | yes | 0.702 [0.59, 0.80] | 0.0731 |
| `ibm_fez` | `ibm_fez` | Device Calibration Only | yes | 0.053 [-0.04, 0.12] | 0.1763 |
| `ibm_fez` | `ibm_fez` | Mixed (Footprint + Layout Calibration) | yes | 0.808 [0.70, 0.88] | 0.0567 |
| `ibm_fez` | `ibm_kingston` | Circuit Footprint Only | yes | 0.661 [0.52, 0.75] | 0.0811 |
| `ibm_fez` | `ibm_kingston` | Device Calibration Only | yes | -0.800 [-1.43, -0.49] | 0.2272 |
| `ibm_fez` | `ibm_kingston` | Mixed (Footprint + Layout Calibration) | yes | 0.416 [0.16, 0.61] | 0.0898 |
| `ibm_kingston` | `Cepheus-1-108Q` | Circuit Footprint Only | no | -0.957 [-3.65, -0.18] | 0.4162 |
| `ibm_kingston` | `ibm_fez` | Circuit Footprint Only | yes | 0.618 [0.53, 0.70] | 0.0810 |
| `ibm_kingston` | `ibm_fez` | Device Calibration Only | yes | -0.657 [-1.01, -0.44] | 0.2250 |
| `ibm_kingston` | `ibm_fez` | Mixed (Footprint + Layout Calibration) | yes | 0.630 [0.54, 0.72] | 0.0783 |
| `ibm_kingston` | `ibm_kingston` | Circuit Footprint Only | yes | 0.823 [0.73, 0.89] | 0.0494 |
| `ibm_kingston` | `ibm_kingston` | Device Calibration Only | yes | -0.137 [-0.33, -0.05] | 0.1672 |
| `ibm_kingston` | `ibm_kingston` | Mixed (Footprint + Layout Calibration) | yes | 0.823 [0.73, 0.89] | 0.0488 |

### Cross-provider transfer (leave one provider out)

| Held-out provider | Trained on | Regime | nTrain / nTest | R² [95% CI] | MAE |
|---|---|---|---:|---:|---:|
| `ibm` | ionq, rigetti | Circuit footprint only (a.* + b.*) | 79 / 2206 | -3.839 [-5.53, -2.78] | 0.4115 |
| `ibm` | ionq, rigetti | Size baseline (2Q gates, depth, width, measurements) | 79 / 2206 | -3.846 [-5.55, -2.73] | 0.4061 |
| `rigetti` | ibm, ionq | Circuit footprint only (a.* + b.*) | 2416 / 72 | -0.805 [-3.20, -0.07] | 0.4043 |
| `rigetti` | ibm, ionq | Size baseline (2Q gates, depth, width, measurements) | 2416 / 72 | -0.609 [-3.14, 0.03] | 0.3642 |

## H4 · Paradigm circuits vs random-volumetric circuits (`success`)

Forward rows test on paradigm circuits, reverse rows on random-volumetric (RV) circuits; every test configuration is predicted once by a model that never saw it. `size-matched` trains on as many paradigm rows as there are RV rows.

| Scope | Regime | nTrain | nTest | R² [95% CI] | MAE |
|---|---|---:|---:|---:|---:|
| `Cepheus-1-108Q` | Random Volumetric Only (RV) | 12 | 60 | -0.901 [-3.29, -0.19] | 0.3697 |
| `Cepheus-1-108Q` | Paradigm Algorithms Only (6 Core) | 48 | 60 | 0.463 [0.11, 0.62] | 0.1882 |
| `Cepheus-1-108Q` | Combined (RV + 6 Core) | 60 | 60 | 0.409 [-0.59, 0.74] | 0.1828 |
| `Cepheus-1-108Q` | Paradigm Only, size-matched to RV | 12 | 60 | -0.259 [-0.97, 0.18] | 0.2530 |
| `Cepheus-1-108Q` | Reverse · paradigm-trained, tested on RV | 49 | 12 | 0.512 | 0.2779 |
| `ibm_fez` | Random Volumetric Only (RV) | 98 | 1052 | 0.262 [0.10, 0.40] | 0.1415 |
| `ibm_fez` | Paradigm Algorithms Only (6 Core) | 841 | 1052 | 0.692 [0.58, 0.79] | 0.0737 |
| `ibm_fez` | Combined (RV + 6 Core) | 939 | 1052 | 0.701 [0.60, 0.80] | 0.0722 |
| `ibm_fez` | Paradigm Only, size-matched to RV | 98 | 1052 | 0.336 [0.22, 0.46] | 0.1243 |
| `ibm_fez` | Reverse · paradigm-trained, tested on RV | 841 | 98 | 0.801 [0.49, 0.91] | 0.0844 |
| `ibm_fez` | Reverse · RV-trained, tested on unseen RV | 78 | 98 | 0.812 [0.65, 0.88] | 0.0840 |
| `ibm_kingston` | Random Volumetric Only (RV) | 90 | 966 | 0.563 [0.37, 0.68] | 0.0873 |
| `ibm_kingston` | Paradigm Algorithms Only (6 Core) | 772 | 966 | 0.783 [0.64, 0.86] | 0.0544 |
| `ibm_kingston` | Combined (RV + 6 Core) | 862 | 966 | 0.802 [0.67, 0.88] | 0.0526 |
| `ibm_kingston` | Paradigm Only, size-matched to RV | 90 | 966 | 0.429 [0.26, 0.61] | 0.0976 |
| `ibm_kingston` | Reverse · paradigm-trained, tested on RV | 772 | 90 | 0.839 [0.69, 0.89] | 0.0757 |
| `ibm_kingston` | Reverse · RV-trained, tested on unseen RV | 72 | 90 | 0.776 [0.54, 0.86] | 0.0805 |
| `provider_ibm` | Random Volumetric Only (RV) | 188 | 2018 | 0.305 [0.12, 0.46] | 0.1266 |
| `provider_ibm` | Paradigm Algorithms Only (6 Core) | 1614 | 2018 | 0.700 [0.59, 0.79] | 0.0685 |
| `provider_ibm` | Combined (RV + 6 Core) | 1802 | 2018 | 0.693 [0.57, 0.78] | 0.0696 |
| `provider_ibm` | Paradigm Only, size-matched to RV | 188 | 2018 | 0.385 [0.21, 0.49] | 0.1066 |
| `provider_ibm` | Reverse · paradigm-trained, tested on RV | 1614 | 188 | 0.654 [0.17, 0.80] | 0.1143 |
| `provider_ibm` | Reverse · RV-trained, tested on unseen RV | 150 | 188 | 0.829 [0.69, 0.88] | 0.0765 |
| `pooled` | Random Volumetric Only (RV) | 202 | 2083 | -0.714 [-1.13, -0.42] | 0.2251 |
| `pooled` | Paradigm Algorithms Only (6 Core) | 1666 | 2083 | 0.695 [0.60, 0.77] | 0.0750 |
| `pooled` | Combined (RV + 6 Core) | 1868 | 2083 | 0.681 [0.58, 0.76] | 0.0759 |
| `pooled` | Paradigm Only, size-matched to RV | 202 | 2083 | 0.258 [0.10, 0.38] | 0.1235 |
| `pooled` | Reverse · paradigm-trained, tested on RV | 1666 | 202 | 0.529 [0.24, 0.69] | 0.1276 |
| `pooled` | Reverse · RV-trained, tested on unseen RV | 161 | 202 | 0.580 [0.12, 0.81] | 0.1150 |

Two intervals that overlap do not show two regimes are equal, and two that do not overlap are not the test either. The comparison is the paired difference on the same test jobs:

| Scope | Question | R²(a) − R²(b) [95% CI] | Verdict |
|---|---|---:|---|
| `Cepheus-1-108Q` | Same training size: do paradigm circuits predict paradigm circuits better than RV circuits do? (`paradigm_matched` − `random_only`) | +0.753 [-0.26, 3.27] | no difference shown |
| `Cepheus-1-108Q` | Do RV circuits add anything once paradigm circuits are in training? (`combined` − `paradigm_only`) | -0.054 [-0.70, 0.24] | no difference shown |
| `Cepheus-1-108Q` | Do paradigm circuits add anything once RV circuits are in training? (`combined` − `random_only`) | +1.310 [0.51, 3.47] | first is better |
| `ibm_fez` | Same training size: do paradigm circuits predict paradigm circuits better than RV circuits do? (`paradigm_matched` − `random_only`) | +0.089 [-0.05, 0.24] | no difference shown |
| `ibm_fez` | Do RV circuits add anything once paradigm circuits are in training? (`combined` − `paradigm_only`) | +0.009 [-0.00, 0.02] | no difference shown |
| `ibm_fez` | Do paradigm circuits add anything once RV circuits are in training? (`combined` − `random_only`) | +0.439 [0.32, 0.60] | first is better |
| `ibm_fez` | Reverse: do RV circuits predict RV circuits better than paradigm circuits do? (`reverse_random_cv` − `reverse_paradigm`) | +0.011 [-0.12, 0.25] | no difference shown |
| `ibm_kingston` | Same training size: do paradigm circuits predict paradigm circuits better than RV circuits do? (`paradigm_matched` − `random_only`) | -0.102 [-0.22, 0.01] | no difference shown |
| `ibm_kingston` | Do RV circuits add anything once paradigm circuits are in training? (`combined` − `paradigm_only`) | +0.018 [0.00, 0.04] | first is better |
| `ibm_kingston` | Do paradigm circuits add anything once RV circuits are in training? (`combined` − `random_only`) | +0.238 [0.15, 0.36] | first is better |
| `ibm_kingston` | Reverse: do RV circuits predict RV circuits better than paradigm circuits do? (`reverse_random_cv` − `reverse_paradigm`) | -0.063 [-0.20, 0.05] | no difference shown |
| `provider_ibm` | Same training size: do paradigm circuits predict paradigm circuits better than RV circuits do? (`paradigm_matched` − `random_only`) | +0.059 [-0.08, 0.20] | no difference shown |
| `provider_ibm` | Do RV circuits add anything once paradigm circuits are in training? (`combined` − `paradigm_only`) | -0.007 [-0.02, 0.01] | no difference shown |
| `provider_ibm` | Do paradigm circuits add anything once RV circuits are in training? (`combined` − `random_only`) | +0.389 [0.29, 0.52] | first is better |
| `provider_ibm` | Reverse: do RV circuits predict RV circuits better than paradigm circuits do? (`reverse_random_cv` − `reverse_paradigm`) | +0.175 [0.04, 0.51] | first is better |
| `pooled` | Same training size: do paradigm circuits predict paradigm circuits better than RV circuits do? (`paradigm_matched` − `random_only`) | +0.961 [0.61, 1.42] | first is better |
| `pooled` | Do RV circuits add anything once paradigm circuits are in training? (`combined` − `paradigm_only`) | -0.014 [-0.04, 0.01] | no difference shown |
| `pooled` | Do paradigm circuits add anything once RV circuits are in training? (`combined` − `random_only`) | +1.395 [1.11, 1.82] | first is better |
| `pooled` | Reverse: do RV circuits predict RV circuits better than paradigm circuits do? (`reverse_random_cv` − `reverse_paradigm`) | +0.051 [-0.40, 0.44] | no difference shown |

## The footprint

A feature belongs to the footprint only if the selection procedure picks it in at least 80% of the outer folds. Features chosen once on the full data but rarely inside folds are listed in `footprint.csv` with their selection frequency and are not part of the claim.

| Feature | Category | Stable in (scope × target) | Mean selection frequency |
|---|---|---:|---:|
| `b.ComplexityMetrics.standardized_metrics.circuit_volume` | ISA Compiled | 18 / 25 | 0.99 |
| `b.ComplexityMetrics.standardized_metrics.gate_density` | ISA Compiled | 11 / 25 | 0.92 |
| `a.ComplexityMetrics.gate_based_metrics.multi_qubit_ratio` |  | 8 / 25 | 0.87 |
| `a.quantum_specific.magic` | Quantum Specific | 7 / 25 | 0.90 |
| `b.ComplexityMetrics.entanglement_metrics.entangling_width` | ISA Compiled | 4 / 25 | 0.95 |
| `b.ComplexityMetrics.gate_based_metrics.multi_qubit_ratio` | ISA Compiled | 3 / 25 | 0.96 |
| `b.StructuralMetrics.effort` | ISA Compiled | 3 / 25 | 0.80 |
| `a.StructuralMetrics.avg_dens` | Logical Structural | 1 / 25 | 0.87 |
| `a.StructuralMetrics.difficulty` | Logical Structural | 1 / 25 | 0.87 |
| `b.StructuralMetrics.vocabulary` | ISA Compiled | 1 / 25 | 0.87 |
| `a.StructuralMetrics.effort` | Logical Structural | 1 / 25 | 0.80 |

Footprint size is the smallest k whose selection score is within 0.0015 R² of the best k. The ablation R² in `footprint_ablation.csv` is a selection score, not accuracy.

| Scope | Target | k deployed | k across folds (min–median–max) | Stable features |
|---|---|---:|---:|---:|
| `Cepheus-1-108Q` | `dsr` | 5 | 3–5–7 | 0 |
| `Cepheus-1-108Q` | `hellinger` | 6 | 4–5–8 | 0 |
| `Cepheus-1-108Q` | `tvd` | 6 | 4–5–9 | 0 |
| `Cepheus-1-108Q` | `success` | 4 | 2–5–7 | 1 |
| `Cepheus-1-108Q` | `success_adj` | 5 | 2–5–6 | 0 |
| `ibm_fez` | `dsr` | 6 | 6–8–10 | 5 |
| `ibm_fez` | `hellinger` | 10 | 3–6–10 | 3 |
| `ibm_fez` | `tvd` | 10 | 3–7–10 | 3 |
| `ibm_fez` | `success` | 8 | 3–7–10 | 2 |
| `ibm_fez` | `success_adj` | 10 | 3–7–10 | 2 |
| `ibm_kingston` | `dsr` | 6 | 5–6–8 | 3 |
| `ibm_kingston` | `hellinger` | 8 | 5–7–10 | 5 |
| `ibm_kingston` | `tvd` | 7 | 4–7–10 | 4 |
| `ibm_kingston` | `success` | 10 | 4–7–10 | 4 |
| `ibm_kingston` | `success_adj` | 6 | 4–6–8 | 4 |
| `provider_ibm` | `dsr` | 10 | 5–8–10 | 5 |
| `provider_ibm` | `hellinger` | 8 | 5–7–10 | 3 |
| `provider_ibm` | `tvd` | 8 | 5–7–10 | 1 |
| `provider_ibm` | `success` | 10 | 5–7–10 | 1 |
| `provider_ibm` | `success_adj` | 7 | 5–7–10 | 1 |
| `pooled` | `dsr` | 10 | 5–7–10 | 5 |
| `pooled` | `hellinger` | 8 | 5–5–8 | 3 |
| `pooled` | `tvd` | 7 | 5–6–10 | 1 |
| `pooled` | `success` | 6 | 5–6–10 | 1 |
| `pooled` | `success_adj` | 6 | 5–8–10 | 1 |

## Saved models

Each model is fitted on all eligible jobs in its scope.

| Scope | Target | Regime | Model | Features | Procedure R² | MAE | Artifact |
|---|---|---|---|---:|---:|---:|---|
| `Cepheus-1-108Q` | `dsr` | `circuit_only` | LightGBM | 5 | 0.316 | 0.2402 | `models/Cepheus-1-108Q_dsr_circuit_only.joblib` |
| `Cepheus-1-108Q` | `dsr` | `mixed_submit` | LightGBM | 6 | 0.215 | 0.2549 | `models/Cepheus-1-108Q_dsr_mixed_submit.joblib` |
| `Cepheus-1-108Q` | `hellinger` | `circuit_only` | LightGBM | 6 | 0.655 | 0.1613 | `models/Cepheus-1-108Q_hellinger_circuit_only.joblib` |
| `Cepheus-1-108Q` | `hellinger` | `mixed_submit` | LightGBM | 7 | 0.553 | 0.1726 | `models/Cepheus-1-108Q_hellinger_mixed_submit.joblib` |
| `Cepheus-1-108Q` | `tvd` | `circuit_only` | LightGBM | 6 | 0.529 | 0.1936 | `models/Cepheus-1-108Q_tvd_circuit_only.joblib` |
| `Cepheus-1-108Q` | `tvd` | `mixed_submit` | LightGBM | 7 | 0.383 | 0.2111 | `models/Cepheus-1-108Q_tvd_mixed_submit.joblib` |
| `Cepheus-1-108Q` | `success` | `circuit_only` | LR | 4 | 0.568 | 0.1909 | `models/Cepheus-1-108Q_success_circuit_only.joblib` |
| `Cepheus-1-108Q` | `success` | `mixed_submit` | LR | 5 | 0.557 | 0.1925 | `models/Cepheus-1-108Q_success_mixed_submit.joblib` |
| `Cepheus-1-108Q` | `success_adj` | `circuit_only` | SVR | 5 | 0.379 | 0.2212 | `models/Cepheus-1-108Q_success_adj_circuit_only.joblib` |
| `Cepheus-1-108Q` | `success_adj` | `mixed_submit` | SVR | 6 | 0.363 | 0.2305 | `models/Cepheus-1-108Q_success_adj_mixed_submit.joblib` |
| `ibm_fez` | `dsr` | `circuit_only` | XGBoost | 6 | 0.403 | 0.1212 | `models/ibm_fez_dsr_circuit_only.joblib` |
| `ibm_fez` | `dsr` | `mixed_submit` | LightGBM | 13 | 0.655 | 0.0903 | `models/ibm_fez_dsr_mixed_submit.joblib` |
| `ibm_fez` | `hellinger` | `circuit_only` | XGBoost | 10 | 0.757 | 0.0677 | `models/ibm_fez_hellinger_circuit_only.joblib` |
| `ibm_fez` | `hellinger` | `mixed_submit` | LightGBM | 17 | 0.889 | 0.0500 | `models/ibm_fez_hellinger_mixed_submit.joblib` |
| `ibm_fez` | `tvd` | `circuit_only` | RF | 10 | 0.775 | 0.0655 | `models/ibm_fez_tvd_circuit_only.joblib` |
| `ibm_fez` | `tvd` | `mixed_submit` | XGBoost | 17 | 0.890 | 0.0489 | `models/ibm_fez_tvd_mixed_submit.joblib` |
| `ibm_fez` | `success` | `circuit_only` | RF | 8 | 0.691 | 0.0732 | `models/ibm_fez_success_circuit_only.joblib` |
| `ibm_fez` | `success` | `mixed_submit` | XGBoost | 15 | 0.813 | 0.0570 | `models/ibm_fez_success_mixed_submit.joblib` |
| `ibm_fez` | `success_adj` | `circuit_only` | SVR | 10 | 0.696 | 0.0833 | `models/ibm_fez_success_adj_circuit_only.joblib` |
| `ibm_fez` | `success_adj` | `mixed_submit` | SVR | 17 | 0.799 | 0.0697 | `models/ibm_fez_success_adj_mixed_submit.joblib` |
| `ibm_kingston` | `dsr` | `circuit_only` | SVR | 6 | 0.510 | 0.0874 | `models/ibm_kingston_dsr_circuit_only.joblib` |
| `ibm_kingston` | `dsr` | `mixed_submit` | XGBoost | 13 | 0.524 | 0.0845 | `models/ibm_kingston_dsr_mixed_submit.joblib` |
| `ibm_kingston` | `hellinger` | `circuit_only` | SVR | 8 | 0.873 | 0.0437 | `models/ibm_kingston_hellinger_circuit_only.joblib` |
| `ibm_kingston` | `hellinger` | `mixed_submit` | XGBoost | 15 | 0.879 | 0.0417 | `models/ibm_kingston_hellinger_mixed_submit.joblib` |
| `ibm_kingston` | `tvd` | `circuit_only` | SVR | 7 | 0.866 | 0.0434 | `models/ibm_kingston_tvd_circuit_only.joblib` |
| `ibm_kingston` | `tvd` | `mixed_submit` | XGBoost | 14 | 0.881 | 0.0407 | `models/ibm_kingston_tvd_mixed_submit.joblib` |
| `ibm_kingston` | `success` | `circuit_only` | SVR | 10 | 0.826 | 0.0507 | `models/ibm_kingston_success_circuit_only.joblib` |
| `ibm_kingston` | `success` | `mixed_submit` | SVR | 17 | 0.795 | 0.0526 | `models/ibm_kingston_success_mixed_submit.joblib` |
| `ibm_kingston` | `success_adj` | `circuit_only` | SVR | 6 | 0.853 | 0.0597 | `models/ibm_kingston_success_adj_circuit_only.joblib` |
| `ibm_kingston` | `success_adj` | `mixed_submit` | XGBoost | 13 | 0.836 | 0.0642 | `models/ibm_kingston_success_adj_mixed_submit.joblib` |
| `provider_ibm` | `dsr` | `circuit_chip` | LightGBM | 12 | 0.453 | 0.1048 | `models/provider_ibm_dsr_circuit_chip.joblib` |
| `provider_ibm` | `dsr` | `circuit_only` | RF | 10 | 0.391 | 0.1113 | `models/provider_ibm_dsr_circuit_only.joblib` |
| `provider_ibm` | `dsr` | `mixed_submit` | LightGBM | 17 | 0.621 | 0.0871 | `models/provider_ibm_dsr_mixed_submit.joblib` |
| `provider_ibm` | `hellinger` | `circuit_chip` | LightGBM | 10 | 0.794 | 0.0582 | `models/provider_ibm_hellinger_circuit_chip.joblib` |
| `provider_ibm` | `hellinger` | `circuit_only` | LightGBM | 8 | 0.755 | 0.0657 | `models/provider_ibm_hellinger_circuit_only.joblib` |
| `provider_ibm` | `hellinger` | `mixed_submit` | LightGBM | 15 | 0.885 | 0.0468 | `models/provider_ibm_hellinger_mixed_submit.joblib` |
| `provider_ibm` | `tvd` | `circuit_chip` | LightGBM | 10 | 0.793 | 0.0571 | `models/provider_ibm_tvd_circuit_chip.joblib` |
| `provider_ibm` | `tvd` | `circuit_only` | LightGBM | 8 | 0.759 | 0.0630 | `models/provider_ibm_tvd_circuit_only.joblib` |
| `provider_ibm` | `tvd` | `mixed_submit` | LightGBM | 15 | 0.888 | 0.0451 | `models/provider_ibm_tvd_mixed_submit.joblib` |
| `provider_ibm` | `success` | `circuit_chip` | LightGBM | 12 | 0.736 | 0.0647 | `models/provider_ibm_success_circuit_chip.joblib` |
| `provider_ibm` | `success` | `circuit_only` | LightGBM | 10 | 0.703 | 0.0699 | `models/provider_ibm_success_circuit_only.joblib` |
| `provider_ibm` | `success` | `mixed_submit` | LightGBM | 17 | 0.808 | 0.0559 | `models/provider_ibm_success_mixed_submit.joblib` |
| `provider_ibm` | `success_adj` | `circuit_chip` | RF | 9 | 0.765 | 0.0751 | `models/provider_ibm_success_adj_circuit_chip.joblib` |
| `provider_ibm` | `success_adj` | `circuit_only` | RF | 7 | 0.737 | 0.0814 | `models/provider_ibm_success_adj_circuit_only.joblib` |
| `provider_ibm` | `success_adj` | `mixed_submit` | SVR | 14 | 0.823 | 0.0651 | `models/provider_ibm_success_adj_mixed_submit.joblib` |
| `pooled` | `dsr` | `circuit_chip` | RF | 14 | 0.459 | 0.1106 | `models/pooled_dsr_circuit_chip.joblib` |
| `pooled` | `dsr` | `circuit_only` | RF | 10 | 0.397 | 0.1231 | `models/pooled_dsr_circuit_only.joblib` |
| `pooled` | `dsr` | `mixed_submit` | LightGBM | 17 | 0.607 | 0.0976 | `models/pooled_dsr_mixed_submit.joblib` |
| `pooled` | `hellinger` | `circuit_chip` | XGBoost | 12 | 0.783 | 0.0625 | `models/pooled_hellinger_circuit_chip.joblib` |
| `pooled` | `hellinger` | `circuit_only` | XGBoost | 8 | 0.720 | 0.0739 | `models/pooled_hellinger_circuit_only.joblib` |
| `pooled` | `hellinger` | `mixed_submit` | XGBoost | 15 | 0.841 | 0.0551 | `models/pooled_hellinger_mixed_submit.joblib` |
| `pooled` | `tvd` | `circuit_chip` | LightGBM | 11 | 0.768 | 0.0636 | `models/pooled_tvd_circuit_chip.joblib` |
| `pooled` | `tvd` | `circuit_only` | XGBoost | 7 | 0.721 | 0.0745 | `models/pooled_tvd_circuit_only.joblib` |
| `pooled` | `tvd` | `mixed_submit` | XGBoost | 14 | 0.826 | 0.0560 | `models/pooled_tvd_mixed_submit.joblib` |
| `pooled` | `success` | `circuit_chip` | LightGBM | 10 | 0.723 | 0.0687 | `models/pooled_success_circuit_chip.joblib` |
| `pooled` | `success` | `circuit_only` | LightGBM | 6 | 0.642 | 0.0810 | `models/pooled_success_circuit_only.joblib` |
| `pooled` | `success` | `mixed_submit` | LightGBM | 13 | 0.770 | 0.0638 | `models/pooled_success_mixed_submit.joblib` |
| `pooled` | `success_adj` | `circuit_chip` | SVR | 10 | 0.753 | 0.0821 | `models/pooled_success_adj_circuit_chip.joblib` |
| `pooled` | `success_adj` | `circuit_only` | LightGBM | 6 | 0.686 | 0.0938 | `models/pooled_success_adj_circuit_only.joblib` |
| `pooled` | `success_adj` | `mixed_submit` | SVR | 13 | 0.788 | 0.0744 | `models/pooled_success_adj_mixed_submit.joblib` |

