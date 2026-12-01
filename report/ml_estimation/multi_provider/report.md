# QAQS quality-estimation report

Dataset `2fdcc81e9ec2` · chips: Cepheus-1-108Q, Forte-1, ibm_fez, ibm_kingston · providers: ibm, ionq, rigetti.

| Campaign role | Jobs | Use |
|---|---:|---|
| train | 2564 | everything in this report |
| validation | 252 | prospective validation only; never trained on |
| exploratory | 20 | one-off studies; never trained on |

Scopes: `Cepheus-1-108Q`, `Forte-1`, `ibm_fez`, `ibm_kingston`, `provider_ibm`, `pooled`.

Braket export `6bb939b15568` contributes 155 training jobs. The export reserves 27 jobs for testing.

## Verdicts

| Scope | `dsr` | `hellinger` | `tvd` | `success` | `success_adj` |
|---|---|---|---|---|---|
| `Cepheus-1-108Q` | FAIL (0.56) | INCONCLUSIVE (0.74) | INCONCLUSIVE (0.75) | FAIL (0.66) | FAIL (0.56) |
| `Forte-1` | — | — | — | — | — |
| `ibm_fez` | FAIL (0.41) | INCONCLUSIVE (0.75) | INCONCLUSIVE (0.77) | FAIL (0.70) | INCONCLUSIVE (0.70) |
| `ibm_kingston` | FAIL (0.50) | PASS (0.87) | PASS (0.87) | INCONCLUSIVE (0.83) | INCONCLUSIVE (0.87) |
| `provider_ibm` | FAIL (0.39) | INCONCLUSIVE (0.75) | INCONCLUSIVE (0.76) | FAIL (0.70) | INCONCLUSIVE (0.74) |
| `pooled` | FAIL (0.44) | INCONCLUSIVE (0.76) | INCONCLUSIVE (0.77) | FAIL (0.68) | INCONCLUSIVE (0.74) |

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

### `Cepheus-1-108Q` · 148 jobs, 56 configurations

| Target | R² ± sd [95% CI] | H1 | MAE | Ceiling | Config-mean R² | Size baseline R² | Gain over size [95% CI] |
|---|---:|:---:|---:|---:|---:|---:|---:|
| Differential Success Rate (`dsr`) | 0.561 ± 0.014 [0.26, 0.77] | FAIL | 0.1543 | 0.931 | 0.553 [0.23, 0.81] | 0.432 | +0.075 [-0.02, 0.19] |
| Hellinger Fidelity (`hellinger`) | 0.741 ± 0.028 [0.51, 0.88] | INCONCLUSIVE | 0.1116 | 0.973 | 0.728 [0.45, 0.90] | 0.685 | +0.079 [-0.01, 0.20] |
| Total Variation Distance (`tvd`) | 0.749 ± 0.031 [0.54, 0.88] | INCONCLUSIVE | 0.1139 | 0.972 | 0.756 [0.54, 0.90] | 0.650 | +0.061 [-0.02, 0.14] |
| Success Rate (`success`) | 0.663 ± 0.039 [0.47, 0.80] | FAIL | 0.1457 | 0.970 | 0.652 [0.44, 0.81] | 0.468 | +0.180 [0.05, 0.35] |
| Chance-Corrected Success (`success_adj`) | 0.564 ± 0.078 [0.20, 0.78] | FAIL | 0.1565 | 0.964 | 0.558 [0.23, 0.81] | 0.473 | +0.128 [0.04, 0.23] |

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
| Differential Success Rate (`dsr`) | 0.410 ± 0.020 [0.27, 0.54] | FAIL | 0.1219 | 0.550 | 0.620 [0.43, 0.76] | 0.367 | +0.068 [-0.02, 0.15] |
| Hellinger Fidelity (`hellinger`) | 0.753 ± 0.010 [0.68, 0.82] | INCONCLUSIVE | 0.0678 | 0.721 | 0.922 [0.89, 0.95] | 0.739 | -0.000 [-0.04, 0.03] |
| Total Variation Distance (`tvd`) | 0.770 ± 0.004 [0.70, 0.83] | INCONCLUSIVE | 0.0656 | 0.732 | 0.926 [0.89, 0.95] | 0.751 | +0.009 [-0.03, 0.05] |
| Success Rate (`success`) | 0.697 ± 0.009 [0.59, 0.78] | FAIL | 0.0728 | 0.763 | 0.846 [0.74, 0.92] | 0.698 | -0.001 [-0.05, 0.05] |
| Chance-Corrected Success (`success_adj`) | 0.695 ± 0.016 [0.54, 0.80] | INCONCLUSIVE | 0.0829 | 0.810 | 0.822 [0.67, 0.92] | 0.696 | +0.017 [-0.03, 0.07] |

### `ibm_kingston` · 1173 jobs, 189 configurations

| Target | R² ± sd [95% CI] | H1 | MAE | Ceiling | Config-mean R² | Size baseline R² | Gain over size [95% CI] |
|---|---:|:---:|---:|---:|---:|---:|---:|
| Differential Success Rate (`dsr`) | 0.496 ± 0.035 [0.28, 0.66] | FAIL | 0.0892 | 0.771 | 0.591 [0.32, 0.78] | 0.185 | +0.235 [0.07, 0.42] |
| Hellinger Fidelity (`hellinger`) | 0.873 ± 0.010 [0.82, 0.91] | PASS | 0.0440 | 0.912 | 0.930 [0.89, 0.96] | 0.801 | +0.054 [0.02, 0.09] |
| Total Variation Distance (`tvd`) | 0.866 ± 0.006 [0.80, 0.92] | PASS | 0.0436 | 0.911 | 0.923 [0.86, 0.96] | 0.799 | +0.044 [0.01, 0.08] |
| Success Rate (`success`) | 0.827 ± 0.027 [0.74, 0.89] | INCONCLUSIVE | 0.0508 | 0.918 | 0.877 [0.78, 0.94] | 0.741 | +0.052 [0.00, 0.11] |
| Chance-Corrected Success (`success_adj`) | 0.870 ± 0.026 [0.77, 0.93] | INCONCLUSIVE | 0.0590 | 0.953 | 0.881 [0.76, 0.95] | 0.774 | +0.098 [0.03, 0.18] |

### `provider_ibm` · 2409 jobs, 189 configurations

| Target | R² ± sd [95% CI] | H1 | MAE | Ceiling | Config-mean R² | Size baseline R² | Gain over size [95% CI] |
|---|---:|:---:|---:|---:|---:|---:|---:|
| Differential Success Rate (`dsr`) | 0.391 ± 0.028 [0.24, 0.53] | FAIL | 0.1107 | 0.634 | 0.536 [0.32, 0.70] | 0.273 | +0.138 [0.07, 0.21] |
| Hellinger Fidelity (`hellinger`) | 0.754 ± 0.008 [0.69, 0.81] | INCONCLUSIVE | 0.0653 | 0.798 | 0.878 [0.83, 0.91] | 0.728 | +0.015 [-0.02, 0.04] |
| Total Variation Distance (`tvd`) | 0.761 ± 0.009 [0.70, 0.82] | INCONCLUSIVE | 0.0635 | 0.804 | 0.883 [0.83, 0.91] | 0.731 | +0.016 [-0.02, 0.05] |
| Success Rate (`success`) | 0.702 ± 0.006 [0.59, 0.78] | FAIL | 0.0699 | 0.826 | 0.814 [0.70, 0.89] | 0.683 | +0.009 [-0.03, 0.05] |
| Chance-Corrected Success (`success_adj`) | 0.735 ± 0.010 [0.58, 0.83] | INCONCLUSIVE | 0.0820 | 0.879 | 0.804 [0.67, 0.89] | 0.718 | +0.032 [-0.01, 0.08] |

### `pooled` · 2564 jobs, 189 configurations

| Target | R² ± sd [95% CI] | H1 | MAE | Ceiling | Config-mean R² | Size baseline R² | Gain over size [95% CI] |
|---|---:|:---:|---:|---:|---:|---:|---:|
| Differential Success Rate (`dsr`) | 0.444 ± 0.019 [0.31, 0.56] | FAIL | 0.1194 | 0.720 | 0.553 [0.36, 0.68] | 0.371 | +0.023 [-0.09, 0.14] |
| Hellinger Fidelity (`hellinger`) | 0.758 ± 0.007 [0.71, 0.81] | INCONCLUSIVE | 0.0707 | 0.842 | 0.810 [0.73, 0.87] | 0.713 | +0.032 [-0.00, 0.08] |
| Total Variation Distance (`tvd`) | 0.772 ± 0.012 [0.72, 0.81] | INCONCLUSIVE | 0.0695 | 0.847 | 0.802 [0.71, 0.87] | 0.717 | +0.067 [0.03, 0.11] |
| Success Rate (`success`) | 0.684 ± 0.024 [0.59, 0.75] | FAIL | 0.0793 | 0.860 | 0.707 [0.60, 0.78] | 0.670 | +0.006 [-0.05, 0.06] |
| Chance-Corrected Success (`success_adj`) | 0.743 ± 0.006 [0.62, 0.83] | INCONCLUSIVE | 0.0861 | 0.893 | 0.731 [0.59, 0.83] | 0.709 | +0.033 [-0.02, 0.09] |

### What each group of circuits contributes

R² of the same out-of-fold predictions on subsets. `all jobs` includes the composite anchor and is shown only to expose how much it inflates the score.

| Scope | Target | Headline | Core 6 | Random volumetric | Composite anchor | All jobs |
|---|---|---:|---:|---:|---:|---:|
| `Cepheus-1-108Q` | `dsr` | 0.561 | 0.479 | 0.587 | — | 0.561 |
| `Cepheus-1-108Q` | `hellinger` | 0.741 | 0.815 | 0.439 | — | 0.741 |
| `Cepheus-1-108Q` | `tvd` | 0.749 | 0.791 | 0.532 | — | 0.749 |
| `Cepheus-1-108Q` | `success` | 0.663 | 0.647 | 0.615 | — | 0.663 |
| `Cepheus-1-108Q` | `success_adj` | 0.564 | 0.458 | 0.622 | — | 0.564 |
| `ibm_fez` | `dsr` | 0.410 | 0.411 | 0.237 | -10.307 | 0.619 |
| `ibm_fez` | `hellinger` | 0.753 | 0.732 | 0.877 | 0.450 | 0.783 |
| `ibm_fez` | `tvd` | 0.770 | 0.753 | 0.873 | 0.479 | 0.795 |
| `ibm_fez` | `success` | 0.697 | 0.663 | 0.897 | -0.170 | 0.781 |
| `ibm_fez` | `success_adj` | 0.695 | 0.519 | 0.885 | -5.273 | 0.695 |
| `ibm_kingston` | `dsr` | 0.496 | 0.496 | -0.298 | -995.978 | 0.765 |
| `ibm_kingston` | `hellinger` | 0.873 | 0.883 | 0.784 | 0.485 | 0.891 |
| `ibm_kingston` | `tvd` | 0.866 | 0.870 | 0.822 | 0.632 | 0.896 |
| `ibm_kingston` | `success` | 0.827 | 0.830 | 0.776 | 0.476 | 0.910 |
| `ibm_kingston` | `success_adj` | 0.870 | 0.722 | 0.756 | -2.221 | 0.870 |
| `provider_ibm` | `dsr` | 0.391 | 0.388 | 0.217 | -111.039 | 0.658 |
| `provider_ibm` | `hellinger` | 0.754 | 0.744 | 0.792 | 0.405 | 0.797 |
| `provider_ibm` | `tvd` | 0.761 | 0.746 | 0.850 | 0.416 | 0.800 |
| `provider_ibm` | `success` | 0.702 | 0.681 | 0.802 | -0.220 | 0.810 |
| `provider_ibm` | `success_adj` | 0.735 | 0.509 | 0.796 | -2.700 | 0.735 |
| `pooled` | `dsr` | 0.444 | 0.439 | 0.423 | -107.033 | 0.641 |
| `pooled` | `hellinger` | 0.758 | 0.759 | 0.734 | 0.473 | 0.792 |
| `pooled` | `tvd` | 0.772 | 0.774 | 0.745 | 0.354 | 0.794 |
| `pooled` | `success` | 0.684 | 0.670 | 0.754 | -0.088 | 0.780 |
| `pooled` | `success_adj` | 0.743 | 0.602 | 0.656 | -1.998 | 0.743 |

### Per algorithm (`success`)

R² inside one algorithm is a harder test: the spread to explain is only that algorithm's own.

| Scope | Algorithm | Configs | Observed mean ± sd | R² [95% CI] | MAE | Ceiling |
|---|---|---:|---:|---:|---:|---:|
| `Cepheus-1-108Q` | BERNSTEIN-VAZIRANI | 10 | 0.40 ± 0.31 | 0.639 [0.00, 0.86] | 0.1532 | 0.998 |
| `Cepheus-1-108Q` | GHZ | 5 | 0.50 ± 0.35 | 0.753 [-0.69, 0.97] | 0.1177 | 0.992 |
| `Cepheus-1-108Q` | GROVER | 10 | 0.49 ± 0.31 | 0.820 [0.29, 0.96] | 0.0897 | 0.997 |
| `Cepheus-1-108Q` | PHASE-ESTIMATION | 10 | 0.35 ± 0.29 | 0.762 [0.19, 0.89] | 0.1170 | 0.995 |
| `Cepheus-1-108Q` | QFT | 11 | 0.43 ± 0.31 | 0.296 [-0.56, 0.69] | 0.1927 | 0.822 |
| `Cepheus-1-108Q` | RANDOM-VOLUMETRIC | 10 | 0.67 ± 0.43 | 0.615 [-6.66, 0.91] | 0.1897 | 0.996 |
| `ibm_fez` | BERNSTEIN-VAZIRANI | 39 | 0.78 ± 0.21 | 0.758 [0.60, 0.89] | 0.0528 | 0.749 |
| `ibm_fez` | GHZ | 15 | 0.84 ± 0.09 | -0.075 [-1.54, 0.82] | 0.0528 | 0.934 |
| `ibm_fez` | GROVER | 29 | 0.64 ± 0.28 | 0.738 [0.45, 0.90] | 0.0763 | 0.794 |
| `ibm_fez` | PHASE-ESTIMATION | 21 | 0.72 ± 0.22 | 0.646 [0.45, 0.79] | 0.0840 | 0.808 |
| `ibm_fez` | QFT | 27 | 0.75 ± 0.21 | 0.569 [-0.53, 0.87] | 0.0816 | 0.876 |
| `ibm_fez` | RANDOM-VOLUMETRIC | 15 | 0.62 ± 0.26 | 0.897 [0.79, 0.94] | 0.0628 | 0.923 |
| `ibm_fez` | SHOR | 13 | 0.15 ± 0.10 | -0.170 [-1.76, 0.54] | 0.0781 | 0.900 |
| `ibm_fez` | VTP | 30 | 0.74 ± 0.20 | 0.388 [0.17, 0.57] | 0.0961 | 0.242 |
| `ibm_kingston` | BERNSTEIN-VAZIRANI | 39 | 0.76 ± 0.20 | 0.794 [0.60, 0.91] | 0.0504 | 0.850 |
| `ibm_kingston` | GHZ | 15 | 0.85 ± 0.08 | 0.854 [0.70, 0.91] | 0.0270 | 0.911 |
| `ibm_kingston` | GROVER | 29 | 0.67 ± 0.28 | 0.900 [0.68, 0.98] | 0.0443 | 0.969 |
| `ibm_kingston` | PHASE-ESTIMATION | 21 | 0.79 ± 0.15 | 0.763 [0.61, 0.85] | 0.0540 | 0.938 |
| `ibm_kingston` | QFT | 27 | 0.82 ± 0.15 | 0.656 [-0.32, 0.85] | 0.0643 | 0.923 |
| `ibm_kingston` | RANDOM-VOLUMETRIC | 15 | 0.68 ± 0.23 | 0.776 [0.55, 0.89] | 0.0718 | 0.903 |
| `ibm_kingston` | SHOR | 13 | 0.14 ± 0.10 | 0.476 [-0.28, 0.75] | 0.0529 | 0.843 |
| `ibm_kingston` | VTP | 30 | 0.83 ± 0.09 | 0.587 [0.36, 0.74] | 0.0444 | 0.650 |
| `provider_ibm` | BERNSTEIN-VAZIRANI | 39 | 0.77 ± 0.20 | 0.747 [0.59, 0.86] | 0.0557 | 0.795 |
| `provider_ibm` | GHZ | 15 | 0.85 ± 0.09 | 0.652 [0.22, 0.86] | 0.0365 | 0.924 |
| `provider_ibm` | GROVER | 29 | 0.65 ± 0.28 | 0.742 [0.41, 0.91] | 0.0739 | 0.875 |
| `provider_ibm` | PHASE-ESTIMATION | 21 | 0.75 ± 0.19 | 0.615 [0.39, 0.77] | 0.0756 | 0.852 |
| `provider_ibm` | QFT | 27 | 0.78 ± 0.18 | 0.572 [-0.33, 0.81] | 0.0828 | 0.896 |
| `provider_ibm` | RANDOM-VOLUMETRIC | 15 | 0.65 ± 0.25 | 0.802 [0.63, 0.87] | 0.0841 | 0.916 |
| `provider_ibm` | SHOR | 13 | 0.15 ± 0.10 | -0.220 [-2.25, 0.51] | 0.0820 | 0.867 |
| `provider_ibm` | VTP | 30 | 0.79 ± 0.16 | 0.351 [0.18, 0.50] | 0.0792 | 0.365 |
| `pooled` | BERNSTEIN-VAZIRANI | 39 | 0.75 ± 0.22 | 0.753 [0.66, 0.84] | 0.0624 | 0.840 |
| `pooled` | GHZ | 15 | 0.82 ± 0.16 | 0.700 [0.50, 0.86] | 0.0457 | 0.975 |
| `pooled` | GROVER | 29 | 0.64 ± 0.28 | 0.753 [0.47, 0.90] | 0.0767 | 0.886 |
| `pooled` | PHASE-ESTIMATION | 21 | 0.72 ± 0.23 | 0.654 [0.48, 0.79] | 0.0902 | 0.908 |
| `pooled` | QFT | 27 | 0.76 ± 0.22 | 0.483 [-0.07, 0.71] | 0.1052 | 0.904 |
| `pooled` | RANDOM-VOLUMETRIC | 15 | 0.65 ± 0.28 | 0.754 [0.53, 0.87] | 0.0951 | 0.939 |
| `pooled` | SHOR | 13 | 0.15 ± 0.10 | -0.088 [-1.46, 0.52] | 0.0779 | 0.867 |
| `pooled` | VTP | 30 | 0.79 ± 0.16 | 0.303 [0.10, 0.47] | 0.0816 | 0.365 |

### Targets with a point mass at the floor

Two-stage model (is the job above the floor, then how far) on the same footprint and folds.

| Scope | Target | Jobs at floor | Procedure R² | Two-stage R² | Procedure MAE | Two-stage MAE |
|---|---|---:|---:|---:|---:|---:|
| `Cepheus-1-108Q` | `dsr` | 44.6% | 0.561 | 0.448 | 0.1543 | 0.1824 |
| `Cepheus-1-108Q` | `hellinger` | 7.4% | 0.741 | 0.756 | 0.1116 | 0.1117 |
| `Cepheus-1-108Q` | `success_adj` | 27.0% | 0.564 | 0.545 | 0.1565 | 0.1613 |
| `ibm_fez` | `dsr` | 5.4% | 0.410 | 0.402 | 0.1219 | 0.1157 |
| `ibm_fez` | `success_adj` | 6.7% | 0.695 | 0.722 | 0.0829 | 0.0830 |
| `ibm_kingston` | `success_adj` | 6.2% | 0.870 | 0.858 | 0.0590 | 0.0582 |
| `provider_ibm` | `success_adj` | 6.5% | 0.735 | 0.754 | 0.0820 | 0.0805 |
| `pooled` | `dsr` | 6.4% | 0.444 | 0.464 | 0.1194 | 0.1160 |
| `pooled` | `success_adj` | 7.6% | 0.743 | 0.764 | 0.0861 | 0.0833 |

## H2 · Generalization to unseen configurations (`success`)

The held-out circuits are larger than any trained one, or from an algorithm absent from training. Footprint chosen on each protocol's own training set. `M2 prior alone` is the analytical estimate (uses submit-time calibration) with nothing learned; `M2 prior + residual` adds a footprint model of its error. Read the pair together: the gap is what the footprint adds.

| Scope | Protocol | Task | nTrain / nTest | R² [95% CI] | MAE |
|---|---|---|---:|---:|---:|
| `Cepheus-1-108Q` | scaling_extrapolation | Scaling · Fourier (QFT/PHASE-ESTIMATION) | 36 / 18 | -2.549 [-204.84, -0.11] | 0.1889 |
| `Cepheus-1-108Q` | scaling_extrapolation | Scaling · Oracle (GROVER/BERNSTEIN-VAZIRANI) | 38 / 14 | 0.850 [-1.46, 0.95] | 0.0396 |
| `Cepheus-1-108Q` | leave_algorithm_out | Zero-shot · Core 5 -> QFT | 94 / 28 | 0.029 [-1.07, 0.55] | 0.2348 |
| `Cepheus-1-108Q` | leave_algorithm_out | Zero-shot · Core 5 -> PHASE-ESTIMATION | 96 / 26 | 0.312 [-1.08, 0.64] | 0.2144 |
| `Cepheus-1-108Q` | leave_algorithm_out | Zero-shot · Core 5 -> GROVER | 96 / 26 | 0.436 [-0.57, 0.62] | 0.2083 |
| `Cepheus-1-108Q` | leave_algorithm_out | Zero-shot · Core 5 -> BERNSTEIN-VAZIRANI | 96 / 26 | 0.475 [-0.19, 0.78] | 0.1887 |
| `Cepheus-1-108Q` | leave_algorithm_out | Zero-shot · Core 5 -> GHZ | 106 / 16 | 0.546 [-1.63, 0.73] | 0.2196 |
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
| `pooled` | scaling_extrapolation | Scaling · Fourier (QFT/PHASE-ESTIMATION) | 497 / 151 | 0.014 [-0.95, 0.38] | 0.1744 |
| `pooled` | scaling_extrapolation | Scaling · Fourier (QFT/PHASE-ESTIMATION) · M2 prior alone | 0 / 144 | 0.137 [-0.82, 0.50] | 0.1501 |
| `pooled` | scaling_extrapolation | Scaling · Fourier (QFT/PHASE-ESTIMATION) · M2 prior + residual | 497 / 151 | 0.567 [0.22, 0.77] | 0.1050 |
| `pooled` | scaling_extrapolation | Scaling · Oracle (GROVER/BERNSTEIN-VAZIRANI) | 699 / 224 | -1.152 [-2.48, -0.52] | 0.2941 |
| `pooled` | scaling_extrapolation | Scaling · Oracle (GROVER/BERNSTEIN-VAZIRANI) · M2 prior alone | 0 / 212 | 0.556 [0.22, 0.75] | 0.1150 |
| `pooled` | scaling_extrapolation | Scaling · Oracle (GROVER/BERNSTEIN-VAZIRANI) · M2 prior + residual | 699 / 224 | 0.650 [0.40, 0.81] | 0.0869 |
| `pooled` | scaling_extrapolation | Scaling · Entanglement (VTP/GHZ) | 430 / 144 | -0.394 [-1.55, 0.01] | 0.1230 |
| `pooled` | scaling_extrapolation | Scaling · Entanglement (VTP/GHZ) · M2 prior alone | 0 / 72 | -0.609 [-1.14, -0.50] | 0.1342 |
| `pooled` | scaling_extrapolation | Scaling · Entanglement (VTP/GHZ) · M2 prior + residual | 430 / 144 | -0.407 [-1.44, 0.04] | 0.1076 |
| `pooled` | leave_algorithm_out | Zero-shot · Core 5 -> QFT | 1783 / 362 | 0.379 [-0.24, 0.61] | 0.1308 |
| `pooled` | leave_algorithm_out | Zero-shot · Core 5 -> PHASE-ESTIMATION | 1859 / 286 | 0.430 [0.18, 0.63] | 0.1265 |
| `pooled` | leave_algorithm_out | Zero-shot · Core 5 -> GROVER | 1742 / 403 | 0.036 [-0.36, 0.29] | 0.1881 |
| `pooled` | leave_algorithm_out | Zero-shot · Core 5 -> BERNSTEIN-VAZIRANI | 1625 / 520 | 0.041 [-0.45, 0.21] | 0.1883 |
| `pooled` | leave_algorithm_out | Zero-shot · Core 5 -> VTP | 1777 / 368 | -0.085 [-0.46, 0.22] | 0.1131 |
| `pooled` | leave_algorithm_out | Zero-shot · Core 5 -> GHZ | 1939 / 206 | -1.210 [-4.22, -0.43] | 0.2068 |
| `pooled` | composite_anchor | Zero-shot composite · Core 6 -> SHOR | 2145 / 203 | -8.867 [-25.64, -4.35] | 0.2889 |

## H3 · Hardware context and transfer (`success`)

Two kinds of calibration input. **Device** (`cal.*`): one value per calibration snapshot, blind to the circuit. **Layout** (`c.*`): calibration of the qubits the circuit was mapped to, so it also carries circuit size.

Judge calibration regimes on the **calibration-cycle** column: there the test windows are new calibration cycles. In the unseen-circuit column train and test share windows, so any input that identifies the window helps; the `collection-window id` row is the control for that.

| Scope | Regime | Features | Unseen-circuit R² ± sd | Calibration-cycle R² [95% CI] | Calibration-cycle MAE |
|---|---|---:|---:|---:|---:|
| `Cepheus-1-108Q` | Circuit footprint only (a.* + b.*) | 6 | 0.663 ± 0.039 | 0.202 [-0.36, 0.67] | 0.1924 |
| `Cepheus-1-108Q` | Size baseline (2Q gates, depth, width, measurements) | 4 | 0.468 ± 0.033 | 0.468 [-0.03, 0.81] | 0.1599 |
| `Cepheus-1-108Q` | Device calibration only (cal.*, one value per snapshot) | 4 | -0.017 ± 0.019 | -0.228 [-0.69, -0.03] | 0.3018 |
| `Cepheus-1-108Q` | Layout calibration only (c.*, qubits the circuit uses) | 2 | -0.017 ± 0.019 | -0.228 [-0.69, -0.03] | 0.3018 |
| `Cepheus-1-108Q` | Footprint + device calibration (cal.*) | 10 | 0.555 ± 0.078 | 0.186 [-0.39, 0.64] | 0.1999 |
| `Cepheus-1-108Q` | Footprint + layout calibration (c.*) | 8 | 0.599 ± 0.086 | 0.195 [-0.37, 0.67] | 0.1942 |
| `Cepheus-1-108Q` | Footprint + collection-window id (control) | 7 | 0.556 ± 0.085 | — | — |
| `ibm_fez` | Circuit footprint only (a.* + b.*) | 7 | 0.697 ± 0.009 | 0.649 [0.53, 0.76] | 0.0855 |
| `ibm_fez` | Size baseline (2Q gates, depth, width, measurements) | 4 | 0.698 ± 0.009 | 0.654 [0.54, 0.77] | 0.0864 |
| `ibm_fez` | Device calibration only (cal.*, one value per snapshot) | 7 | 0.037 ± 0.004 | -0.183 [-0.34, -0.03] | 0.2085 |
| `ibm_fez` | Layout calibration only (c.*, qubits the circuit uses) | 7 | 0.607 ± 0.009 | 0.362 [0.20, 0.47] | 0.1670 |
| `ibm_fez` | Footprint + device calibration (cal.*) | 14 | 0.753 ± 0.012 | 0.671 [0.57, 0.77] | 0.0855 |
| `ibm_fez` | Footprint + layout calibration (c.*) | 14 | 0.804 ± 0.008 | 0.672 [0.58, 0.77] | 0.0953 |
| `ibm_fez` | Footprint + collection-window id (control) | 8 | 0.742 ± 0.008 | — | — |
| `ibm_kingston` | Circuit footprint only (a.* + b.*) | 6 | 0.827 ± 0.027 | 0.909 [0.86, 0.94] | 0.0414 |
| `ibm_kingston` | Size baseline (2Q gates, depth, width, measurements) | 4 | 0.741 ± 0.011 | 0.908 [0.86, 0.94] | 0.0437 |
| `ibm_kingston` | Device calibration only (cal.*, one value per snapshot) | 7 | -0.136 ± 0.002 | -0.797 [-1.49, -0.45] | 0.2088 |
| `ibm_kingston` | Layout calibration only (c.*, qubits the circuit uses) | 7 | 0.583 ± 0.001 | 0.122 [-0.15, 0.29] | 0.1325 |
| `ibm_kingston` | Footprint + device calibration (cal.*) | 13 | 0.811 ± 0.011 | 0.908 [0.86, 0.94] | 0.0415 |
| `ibm_kingston` | Footprint + layout calibration (c.*) | 13 | 0.797 ± 0.018 | 0.877 [0.82, 0.91] | 0.0468 |
| `ibm_kingston` | Footprint + collection-window id (control) | 7 | 0.813 ± 0.010 | — | — |
| `provider_ibm` | Circuit footprint only (a.* + b.*) | 7 | 0.702 ± 0.006 | — | — |
| `provider_ibm` | Size baseline (2Q gates, depth, width, measurements) | 4 | 0.683 ± 0.012 | — | — |
| `provider_ibm` | Device calibration only (cal.*, one value per snapshot) | 7 | -0.023 ± 0.003 | — | — |
| `provider_ibm` | Layout calibration only (c.*, qubits the circuit uses) | 7 | 0.587 ± 0.006 | — | — |
| `provider_ibm` | Footprint + device calibration (cal.*) | 14 | 0.778 ± 0.005 | — | — |
| `provider_ibm` | Footprint + layout calibration (c.*) | 14 | 0.809 ± 0.009 | — | — |
| `provider_ibm` | Footprint + collection-window id (control) | 8 | 0.773 ± 0.001 | — | — |
| `provider_ibm` | Footprint + chip id (one model for all chips) | 9 | 0.737 ± 0.008 | — | — |
| `pooled` | Circuit footprint only (a.* + b.*) | 8 | 0.684 ± 0.024 | — | — |
| `pooled` | Size baseline (2Q gates, depth, width, measurements) | 4 | 0.670 ± 0.006 | — | — |
| `pooled` | Device calibration only (cal.*, one value per snapshot) | 7 | 0.053 ± 0.002 | — | — |
| `pooled` | Layout calibration only (c.*, qubits the circuit uses) | 7 | 0.520 ± 0.002 | — | — |
| `pooled` | Footprint + device calibration (cal.*) | 15 | 0.767 ± 0.003 | — | — |
| `pooled` | Footprint + layout calibration (c.*) | 15 | 0.788 ± 0.005 | — | — |
| `pooled` | Footprint + collection-window id (control) | 9 | 0.763 ± 0.005 | — | — |
| `pooled` | Footprint + chip id (one model for all chips) | 12 | 0.732 ± 0.018 | — | — |

- `Cepheus-1-108Q` calibration-cycle split: 72 training jobs (2 calibration snapshots), 76 test jobs (1 snapshots); 0 of 38 test configurations also trained; strictly later than training: yes.
- `ibm_fez` calibration-cycle split: 787 training jobs (16 calibration snapshots), 410 test jobs (6 snapshots); 171 of 176 test configurations also trained; strictly later than training: yes.
- `ibm_kingston` calibration-cycle split: 782 training jobs (3 calibration snapshots), 352 test jobs (3 snapshots); 176 of 176 test configurations also trained; strictly later than training: yes.

### Cross-chip transfer (zero-shot)

Model trained on the source chip with the footprint chosen there, scored on every job of the target chip. Diagonal cells are within-chip grouped CV.

| Source | Target | Regime | Same provider | R² [95% CI] | MAE |
|---|---|---|:---:|---:|---:|
| `Cepheus-1-108Q` | `Cepheus-1-108Q` | Circuit Footprint Only | yes | 0.505 [0.23, 0.71] | 0.1673 |
| `Cepheus-1-108Q` | `Cepheus-1-108Q` | Device Calibration Only | yes | -0.088 [-0.29, 0.03] | 0.3218 |
| `Cepheus-1-108Q` | `Cepheus-1-108Q` | Mixed (Footprint + Layout Calibration) | yes | 0.440 [0.17, 0.64] | 0.1857 |
| `Cepheus-1-108Q` | `ibm_fez` | Circuit Footprint Only | no | -2.494 [-3.56, -1.72] | 0.3659 |
| `Cepheus-1-108Q` | `ibm_kingston` | Circuit Footprint Only | no | -4.887 [-7.55, -3.31] | 0.4105 |
| `ibm_fez` | `Cepheus-1-108Q` | Circuit Footprint Only | no | -0.722 [-1.40, -0.28] | 0.3761 |
| `ibm_fez` | `ibm_fez` | Circuit Footprint Only | yes | 0.702 [0.59, 0.80] | 0.0731 |
| `ibm_fez` | `ibm_fez` | Device Calibration Only | yes | 0.053 [-0.04, 0.12] | 0.1763 |
| `ibm_fez` | `ibm_fez` | Mixed (Footprint + Layout Calibration) | yes | 0.808 [0.70, 0.88] | 0.0567 |
| `ibm_fez` | `ibm_kingston` | Circuit Footprint Only | yes | 0.661 [0.52, 0.75] | 0.0811 |
| `ibm_fez` | `ibm_kingston` | Device Calibration Only | yes | -0.800 [-1.43, -0.49] | 0.2272 |
| `ibm_fez` | `ibm_kingston` | Mixed (Footprint + Layout Calibration) | yes | 0.416 [0.16, 0.61] | 0.0898 |
| `ibm_kingston` | `Cepheus-1-108Q` | Circuit Footprint Only | no | -0.799 [-1.41, -0.34] | 0.3770 |
| `ibm_kingston` | `ibm_fez` | Circuit Footprint Only | yes | 0.618 [0.53, 0.70] | 0.0810 |
| `ibm_kingston` | `ibm_fez` | Device Calibration Only | yes | -0.657 [-1.01, -0.44] | 0.2250 |
| `ibm_kingston` | `ibm_fez` | Mixed (Footprint + Layout Calibration) | yes | 0.630 [0.54, 0.72] | 0.0783 |
| `ibm_kingston` | `ibm_kingston` | Circuit Footprint Only | yes | 0.823 [0.73, 0.89] | 0.0494 |
| `ibm_kingston` | `ibm_kingston` | Device Calibration Only | yes | -0.137 [-0.33, -0.05] | 0.1672 |
| `ibm_kingston` | `ibm_kingston` | Mixed (Footprint + Layout Calibration) | yes | 0.823 [0.73, 0.89] | 0.0488 |

### Cross-provider transfer (leave one provider out)

| Held-out provider | Trained on | Regime | nTrain / nTest | R² [95% CI] | MAE |
|---|---|---|---:|---:|---:|
| `ibm` | ionq, rigetti | Circuit footprint only (a.* + b.*) | 155 / 2206 | -2.890 [-4.18, -2.01] | 0.3593 |
| `ibm` | ionq, rigetti | Size baseline (2Q gates, depth, width, measurements) | 155 / 2206 | -1.253 [-2.06, -0.71] | 0.2774 |
| `rigetti` | ibm, ionq | Circuit footprint only (a.* + b.*) | 2416 / 148 | -1.063 [-1.81, -0.54] | 0.4114 |
| `rigetti` | ibm, ionq | Size baseline (2Q gates, depth, width, measurements) | 2416 / 148 | -0.671 [-1.32, -0.26] | 0.3702 |

## H4 · Paradigm circuits vs random-volumetric circuits (`success`)

Forward rows test on paradigm circuits, reverse rows on random-volumetric (RV) circuits; every test configuration is predicted once by a model that never saw it. `size-matched` trains on as many paradigm rows as there are RV rows.

| Scope | Regime | nTrain | nTest | R² [95% CI] | MAE |
|---|---|---:|---:|---:|---:|
| `Cepheus-1-108Q` | Random Volumetric Only (RV) | 26 | 122 | -0.464 [-1.47, 0.13] | 0.2742 |
| `Cepheus-1-108Q` | Paradigm Algorithms Only (6 Core) | 97 | 122 | 0.640 [0.39, 0.80] | 0.1403 |
| `Cepheus-1-108Q` | Combined (RV + 6 Core) | 123 | 122 | 0.633 [0.33, 0.80] | 0.1368 |
| `Cepheus-1-108Q` | Paradigm Only, size-matched to RV | 26 | 122 | 0.344 [-0.28, 0.60] | 0.1913 |
| `Cepheus-1-108Q` | Reverse · paradigm-trained, tested on RV | 97 | 26 | -0.188 [-61.63, 0.38] | 0.4067 |
| `Cepheus-1-108Q` | Reverse · RV-trained, tested on unseen RV | 20 | 26 | 0.947 [0.08, 1.00] | 0.0462 |
| `ibm_fez` | Random Volumetric Only (RV) | 98 | 1052 | 0.371 [0.23, 0.49] | 0.1155 |
| `ibm_fez` | Paradigm Algorithms Only (6 Core) | 841 | 1052 | 0.687 [0.58, 0.79] | 0.0734 |
| `ibm_fez` | Combined (RV + 6 Core) | 939 | 1052 | 0.700 [0.60, 0.80] | 0.0713 |
| `ibm_fez` | Paradigm Only, size-matched to RV | 98 | 1052 | 0.380 [0.26, 0.49] | 0.1200 |
| `ibm_fez` | Reverse · paradigm-trained, tested on RV | 841 | 98 | 0.795 [0.48, 0.91] | 0.0859 |
| `ibm_fez` | Reverse · RV-trained, tested on unseen RV | 78 | 98 | 0.848 [0.74, 0.89] | 0.0794 |
| `ibm_kingston` | Random Volumetric Only (RV) | 90 | 966 | 0.541 [0.35, 0.66] | 0.0873 |
| `ibm_kingston` | Paradigm Algorithms Only (6 Core) | 772 | 966 | 0.781 [0.64, 0.86] | 0.0545 |
| `ibm_kingston` | Combined (RV + 6 Core) | 862 | 966 | 0.798 [0.66, 0.88] | 0.0530 |
| `ibm_kingston` | Paradigm Only, size-matched to RV | 90 | 966 | 0.426 [0.20, 0.58] | 0.1007 |
| `ibm_kingston` | Reverse · paradigm-trained, tested on RV | 772 | 90 | 0.851 [0.73, 0.90] | 0.0737 |
| `ibm_kingston` | Reverse · RV-trained, tested on unseen RV | 72 | 90 | 0.773 [0.56, 0.90] | 0.0705 |
| `provider_ibm` | Random Volumetric Only (RV) | 188 | 2018 | 0.339 [0.17, 0.49] | 0.1211 |
| `provider_ibm` | Paradigm Algorithms Only (6 Core) | 1614 | 2018 | 0.700 [0.59, 0.79] | 0.0683 |
| `provider_ibm` | Combined (RV + 6 Core) | 1802 | 2018 | 0.693 [0.58, 0.79] | 0.0697 |
| `provider_ibm` | Paradigm Only, size-matched to RV | 188 | 2018 | 0.379 [0.21, 0.48] | 0.1081 |
| `provider_ibm` | Reverse · paradigm-trained, tested on RV | 1614 | 188 | 0.631 [0.10, 0.80] | 0.1185 |
| `provider_ibm` | Reverse · RV-trained, tested on unseen RV | 150 | 188 | 0.823 [0.66, 0.88] | 0.0774 |
| `pooled` | Random Volumetric Only (RV) | 216 | 2145 | -0.411 [-0.79, -0.14] | 0.1907 |
| `pooled` | Paradigm Algorithms Only (6 Core) | 1716 | 2145 | 0.695 [0.61, 0.76] | 0.0787 |
| `pooled` | Combined (RV + 6 Core) | 1932 | 2145 | 0.706 [0.60, 0.78] | 0.0766 |
| `pooled` | Paradigm Only, size-matched to RV | 216 | 2145 | 0.333 [0.20, 0.43] | 0.1300 |
| `pooled` | Reverse · paradigm-trained, tested on RV | 1716 | 216 | 0.599 [0.25, 0.75] | 0.1333 |
| `pooled` | Reverse · RV-trained, tested on unseen RV | 172 | 216 | 0.670 [0.34, 0.84] | 0.1088 |

Two intervals that overlap do not show two regimes are equal, and two that do not overlap are not the test either. The comparison is the paired difference on the same test jobs:

| Scope | Question | R²(a) − R²(b) [95% CI] | Verdict |
|---|---|---:|---|
| `Cepheus-1-108Q` | Same training size: do paradigm circuits predict paradigm circuits better than RV circuits do? (`paradigm_matched` − `random_only`) | +0.747 [0.28, 1.47] | first is better |
| `Cepheus-1-108Q` | Do RV circuits add anything once paradigm circuits are in training? (`combined` − `paradigm_only`) | -0.007 [-0.11, 0.08] | no difference shown |
| `Cepheus-1-108Q` | Do paradigm circuits add anything once RV circuits are in training? (`combined` − `random_only`) | +1.097 [0.54, 1.99] | first is better |
| `Cepheus-1-108Q` | Reverse: do RV circuits predict RV circuits better than paradigm circuits do? (`reverse_random_cv` − `reverse_paradigm`) | +1.135 [0.67, 113.06] | first is better |
| `ibm_fez` | Same training size: do paradigm circuits predict paradigm circuits better than RV circuits do? (`paradigm_matched` − `random_only`) | +0.016 [-0.10, 0.13] | no difference shown |
| `ibm_fez` | Do RV circuits add anything once paradigm circuits are in training? (`combined` − `paradigm_only`) | +0.013 [0.00, 0.03] | first is better |
| `ibm_fez` | Do paradigm circuits add anything once RV circuits are in training? (`combined` − `random_only`) | +0.329 [0.24, 0.44] | first is better |
| `ibm_fez` | Reverse: do RV circuits predict RV circuits better than paradigm circuits do? (`reverse_random_cv` − `reverse_paradigm`) | +0.053 [-0.06, 0.32] | no difference shown |
| `ibm_kingston` | Same training size: do paradigm circuits predict paradigm circuits better than RV circuits do? (`paradigm_matched` − `random_only`) | -0.120 [-0.29, 0.02] | no difference shown |
| `ibm_kingston` | Do RV circuits add anything once paradigm circuits are in training? (`combined` − `paradigm_only`) | +0.017 [0.00, 0.04] | first is better |
| `ibm_kingston` | Do paradigm circuits add anything once RV circuits are in training? (`combined` − `random_only`) | +0.257 [0.16, 0.39] | first is better |
| `ibm_kingston` | Reverse: do RV circuits predict RV circuits better than paradigm circuits do? (`reverse_random_cv` − `reverse_paradigm`) | -0.079 [-0.21, 0.08] | no difference shown |
| `provider_ibm` | Same training size: do paradigm circuits predict paradigm circuits better than RV circuits do? (`paradigm_matched` − `random_only`) | +0.019 [-0.11, 0.14] | no difference shown |
| `provider_ibm` | Do RV circuits add anything once paradigm circuits are in training? (`combined` − `paradigm_only`) | -0.007 [-0.02, 0.01] | no difference shown |
| `provider_ibm` | Do paradigm circuits add anything once RV circuits are in training? (`combined` − `random_only`) | +0.354 [0.26, 0.47] | first is better |
| `provider_ibm` | Reverse: do RV circuits predict RV circuits better than paradigm circuits do? (`reverse_random_cv` − `reverse_paradigm`) | +0.192 [0.05, 0.55] | first is better |
| `pooled` | Same training size: do paradigm circuits predict paradigm circuits better than RV circuits do? (`paradigm_matched` − `random_only`) | +0.735 [0.46, 1.06] | first is better |
| `pooled` | Do RV circuits add anything once paradigm circuits are in training? (`combined` − `paradigm_only`) | +0.011 [-0.02, 0.05] | no difference shown |
| `pooled` | Do paradigm circuits add anything once RV circuits are in training? (`combined` − `random_only`) | +1.116 [0.87, 1.45] | first is better |
| `pooled` | Reverse: do RV circuits predict RV circuits better than paradigm circuits do? (`reverse_random_cv` − `reverse_paradigm`) | +0.072 [-0.06, 0.25] | no difference shown |

## The footprint

A feature belongs to the footprint only if the selection procedure picks it in at least 80% of the outer folds. Features chosen once on the full data but rarely inside folds are listed in `footprint.csv` with their selection frequency and are not part of the claim.

| Feature | Category | Stable in (scope × target) | Mean selection frequency |
|---|---|---:|---:|
| `b.ComplexityMetrics.standardized_metrics.circuit_volume` | ISA Compiled | 16 / 25 | 0.99 |
| `b.ComplexityMetrics.standardized_metrics.gate_density` | ISA Compiled | 11 / 25 | 0.93 |
| `b.ComplexityMetrics.entanglement_metrics.entangling_width` | ISA Compiled | 10 / 25 | 0.93 |
| `b.StructuralMetrics.vocabulary` | ISA Compiled | 9 / 25 | 0.88 |
| `a.quantum_specific.magic` | Quantum Specific | 6 / 25 | 0.90 |
| `a.ComplexityMetrics.gate_based_metrics.multi_qubit_ratio` | Logical Complexity | 6 / 25 | 0.84 |
| `a.StructuralMetrics.volume` | Logical Structural | 3 / 25 | 0.89 |
| `b.ComplexityMetrics.gate_based_metrics.multi_qubit_ratio` | ISA Compiled | 2 / 25 | 1.00 |
| `b.StructuralMetrics.effort` | ISA Compiled | 2 / 25 | 0.80 |
| `b.ComplexityMetrics.entanglement_metrics.entangling_gate_density` | ISA Compiled | 1 / 25 | 1.00 |
| `a.StructuralMetrics.difficulty` | Logical Structural | 1 / 25 | 0.87 |

Footprint size is the smallest k whose selection score is within 0.0015 R² of the best k. The ablation R² in `footprint_ablation.csv` is a selection score, not accuracy.

| Scope | Target | k deployed | k across folds (min–median–max) | Stable features |
|---|---|---:|---:|---:|
| `Cepheus-1-108Q` | `dsr` | 8 | 5–5–8 | 2 |
| `Cepheus-1-108Q` | `hellinger` | 8 | 5–6–9 | 2 |
| `Cepheus-1-108Q` | `tvd` | 8 | 5–6–9 | 3 |
| `Cepheus-1-108Q` | `success` | 5 | 4–6–10 | 1 |
| `Cepheus-1-108Q` | `success_adj` | 8 | 5–6–9 | 3 |
| `ibm_fez` | `dsr` | 6 | 6–8–10 | 5 |
| `ibm_fez` | `hellinger` | 10 | 3–6–10 | 3 |
| `ibm_fez` | `tvd` | 10 | 3–7–10 | 2 |
| `ibm_fez` | `success` | 8 | 3–7–10 | 2 |
| `ibm_fez` | `success_adj` | 10 | 3–7–10 | 2 |
| `ibm_kingston` | `dsr` | 6 | 5–7–8 | 3 |
| `ibm_kingston` | `hellinger` | 8 | 5–7–10 | 4 |
| `ibm_kingston` | `tvd` | 7 | 4–7–10 | 4 |
| `ibm_kingston` | `success` | 10 | 4–6–8 | 4 |
| `ibm_kingston` | `success_adj` | 6 | 4–6–8 | 4 |
| `provider_ibm` | `dsr` | 10 | 5–8–10 | 5 |
| `provider_ibm` | `hellinger` | 8 | 5–7–10 | 3 |
| `provider_ibm` | `tvd` | 8 | 5–6–10 | 1 |
| `provider_ibm` | `success` | 10 | 5–7–10 | 1 |
| `provider_ibm` | `success_adj` | 7 | 5–7–10 | 1 |
| `pooled` | `dsr` | 10 | 5–8–10 | 3 |
| `pooled` | `hellinger` | 10 | 6–8–10 | 3 |
| `pooled` | `tvd` | 7 | 5–7–10 | 3 |
| `pooled` | `success` | 5 | 6–8–10 | 2 |
| `pooled` | `success_adj` | 5 | 5–7–10 | 1 |

## Saved models

Each model is fitted on all eligible jobs in its scope.

| Scope | Target | Regime | Model | Features | Procedure R² | MAE | Artifact |
|---|---|---|---|---:|---:|---:|---|
| `Cepheus-1-108Q` | `dsr` | `circuit_only` | SVR | 8 | 0.561 | 0.1543 | `models/Cepheus-1-108Q_dsr_circuit_only.joblib` |
| `Cepheus-1-108Q` | `dsr` | `mixed_submit` | SVR | 10 | 0.476 | 0.1776 | `models/Cepheus-1-108Q_dsr_mixed_submit.joblib` |
| `Cepheus-1-108Q` | `hellinger` | `circuit_only` | SVR | 8 | 0.741 | 0.1116 | `models/Cepheus-1-108Q_hellinger_circuit_only.joblib` |
| `Cepheus-1-108Q` | `hellinger` | `mixed_submit` | Stacking (AutoML) | 10 | 0.733 | 0.1187 | `models/Cepheus-1-108Q_hellinger_mixed_submit.joblib` |
| `Cepheus-1-108Q` | `tvd` | `circuit_only` | Stacking (AutoML) | 8 | 0.749 | 0.1139 | `models/Cepheus-1-108Q_tvd_circuit_only.joblib` |
| `Cepheus-1-108Q` | `tvd` | `mixed_submit` | Stacking (AutoML) | 10 | 0.688 | 0.1255 | `models/Cepheus-1-108Q_tvd_mixed_submit.joblib` |
| `Cepheus-1-108Q` | `success` | `circuit_only` | LR | 5 | 0.663 | 0.1457 | `models/Cepheus-1-108Q_success_circuit_only.joblib` |
| `Cepheus-1-108Q` | `success` | `mixed_submit` | LR | 7 | 0.599 | 0.1644 | `models/Cepheus-1-108Q_success_mixed_submit.joblib` |
| `Cepheus-1-108Q` | `success_adj` | `circuit_only` | SVR | 8 | 0.564 | 0.1565 | `models/Cepheus-1-108Q_success_adj_circuit_only.joblib` |
| `Cepheus-1-108Q` | `success_adj` | `mixed_submit` | SVR | 10 | 0.506 | 0.1705 | `models/Cepheus-1-108Q_success_adj_mixed_submit.joblib` |
| `ibm_fez` | `dsr` | `circuit_only` | XGBoost | 6 | 0.410 | 0.1219 | `models/ibm_fez_dsr_circuit_only.joblib` |
| `ibm_fez` | `dsr` | `mixed_submit` | LightGBM | 13 | 0.656 | 0.0902 | `models/ibm_fez_dsr_mixed_submit.joblib` |
| `ibm_fez` | `hellinger` | `circuit_only` | XGBoost | 10 | 0.753 | 0.0678 | `models/ibm_fez_hellinger_circuit_only.joblib` |
| `ibm_fez` | `hellinger` | `mixed_submit` | LightGBM | 17 | 0.879 | 0.0521 | `models/ibm_fez_hellinger_mixed_submit.joblib` |
| `ibm_fez` | `tvd` | `circuit_only` | RF | 10 | 0.770 | 0.0656 | `models/ibm_fez_tvd_circuit_only.joblib` |
| `ibm_fez` | `tvd` | `mixed_submit` | XGBoost | 17 | 0.886 | 0.0498 | `models/ibm_fez_tvd_mixed_submit.joblib` |
| `ibm_fez` | `success` | `circuit_only` | RF | 8 | 0.697 | 0.0728 | `models/ibm_fez_success_circuit_only.joblib` |
| `ibm_fez` | `success` | `mixed_submit` | XGBoost | 15 | 0.804 | 0.0578 | `models/ibm_fez_success_mixed_submit.joblib` |
| `ibm_fez` | `success_adj` | `circuit_only` | SVR | 10 | 0.695 | 0.0829 | `models/ibm_fez_success_adj_circuit_only.joblib` |
| `ibm_fez` | `success_adj` | `mixed_submit` | SVR | 17 | 0.802 | 0.0687 | `models/ibm_fez_success_adj_mixed_submit.joblib` |
| `ibm_kingston` | `dsr` | `circuit_only` | SVR | 6 | 0.496 | 0.0892 | `models/ibm_kingston_dsr_circuit_only.joblib` |
| `ibm_kingston` | `dsr` | `mixed_submit` | XGBoost | 13 | 0.529 | 0.0842 | `models/ibm_kingston_dsr_mixed_submit.joblib` |
| `ibm_kingston` | `hellinger` | `circuit_only` | SVR | 8 | 0.873 | 0.0440 | `models/ibm_kingston_hellinger_circuit_only.joblib` |
| `ibm_kingston` | `hellinger` | `mixed_submit` | XGBoost | 15 | 0.883 | 0.0416 | `models/ibm_kingston_hellinger_mixed_submit.joblib` |
| `ibm_kingston` | `tvd` | `circuit_only` | SVR | 7 | 0.866 | 0.0436 | `models/ibm_kingston_tvd_circuit_only.joblib` |
| `ibm_kingston` | `tvd` | `mixed_submit` | XGBoost | 14 | 0.879 | 0.0414 | `models/ibm_kingston_tvd_mixed_submit.joblib` |
| `ibm_kingston` | `success` | `circuit_only` | SVR | 10 | 0.827 | 0.0508 | `models/ibm_kingston_success_circuit_only.joblib` |
| `ibm_kingston` | `success` | `mixed_submit` | SVR | 17 | 0.797 | 0.0530 | `models/ibm_kingston_success_mixed_submit.joblib` |
| `ibm_kingston` | `success_adj` | `circuit_only` | SVR | 6 | 0.870 | 0.0590 | `models/ibm_kingston_success_adj_circuit_only.joblib` |
| `ibm_kingston` | `success_adj` | `mixed_submit` | XGBoost | 13 | 0.841 | 0.0634 | `models/ibm_kingston_success_adj_mixed_submit.joblib` |
| `provider_ibm` | `dsr` | `circuit_chip` | LightGBM | 12 | 0.432 | 0.1054 | `models/provider_ibm_dsr_circuit_chip.joblib` |
| `provider_ibm` | `dsr` | `circuit_only` | RF | 10 | 0.391 | 0.1107 | `models/provider_ibm_dsr_circuit_only.joblib` |
| `provider_ibm` | `dsr` | `mixed_submit` | LightGBM | 17 | 0.604 | 0.0880 | `models/provider_ibm_dsr_mixed_submit.joblib` |
| `provider_ibm` | `hellinger` | `circuit_chip` | LightGBM | 10 | 0.791 | 0.0573 | `models/provider_ibm_hellinger_circuit_chip.joblib` |
| `provider_ibm` | `hellinger` | `circuit_only` | LightGBM | 8 | 0.754 | 0.0653 | `models/provider_ibm_hellinger_circuit_only.joblib` |
| `provider_ibm` | `hellinger` | `mixed_submit` | LightGBM | 15 | 0.886 | 0.0466 | `models/provider_ibm_hellinger_mixed_submit.joblib` |
| `provider_ibm` | `tvd` | `circuit_chip` | LightGBM | 10 | 0.795 | 0.0576 | `models/provider_ibm_tvd_circuit_chip.joblib` |
| `provider_ibm` | `tvd` | `circuit_only` | LightGBM | 8 | 0.761 | 0.0635 | `models/provider_ibm_tvd_circuit_only.joblib` |
| `provider_ibm` | `tvd` | `mixed_submit` | LightGBM | 15 | 0.886 | 0.0458 | `models/provider_ibm_tvd_mixed_submit.joblib` |
| `provider_ibm` | `success` | `circuit_chip` | LightGBM | 12 | 0.737 | 0.0649 | `models/provider_ibm_success_circuit_chip.joblib` |
| `provider_ibm` | `success` | `circuit_only` | LightGBM | 10 | 0.702 | 0.0699 | `models/provider_ibm_success_circuit_only.joblib` |
| `provider_ibm` | `success` | `mixed_submit` | LightGBM | 17 | 0.809 | 0.0561 | `models/provider_ibm_success_mixed_submit.joblib` |
| `provider_ibm` | `success_adj` | `circuit_chip` | RF | 9 | 0.767 | 0.0752 | `models/provider_ibm_success_adj_circuit_chip.joblib` |
| `provider_ibm` | `success_adj` | `circuit_only` | RF | 7 | 0.735 | 0.0820 | `models/provider_ibm_success_adj_circuit_only.joblib` |
| `provider_ibm` | `success_adj` | `mixed_submit` | SVR | 14 | 0.824 | 0.0642 | `models/provider_ibm_success_adj_mixed_submit.joblib` |
| `pooled` | `dsr` | `circuit_chip` | XGBoost | 14 | 0.493 | 0.1159 | `models/pooled_dsr_circuit_chip.joblib` |
| `pooled` | `dsr` | `circuit_only` | XGBoost | 10 | 0.444 | 0.1194 | `models/pooled_dsr_circuit_only.joblib` |
| `pooled` | `dsr` | `mixed_submit` | XGBoost | 17 | 0.617 | 0.1005 | `models/pooled_dsr_mixed_submit.joblib` |
| `pooled` | `hellinger` | `circuit_chip` | XGBoost | 14 | 0.809 | 0.0618 | `models/pooled_hellinger_circuit_chip.joblib` |
| `pooled` | `hellinger` | `circuit_only` | LightGBM | 10 | 0.758 | 0.0707 | `models/pooled_hellinger_circuit_only.joblib` |
| `pooled` | `hellinger` | `mixed_submit` | XGBoost | 17 | 0.869 | 0.0527 | `models/pooled_hellinger_mixed_submit.joblib` |
| `pooled` | `tvd` | `circuit_chip` | LightGBM | 11 | 0.817 | 0.0597 | `models/pooled_tvd_circuit_chip.joblib` |
| `pooled` | `tvd` | `circuit_only` | LightGBM | 7 | 0.772 | 0.0695 | `models/pooled_tvd_circuit_only.joblib` |
| `pooled` | `tvd` | `mixed_submit` | LightGBM | 14 | 0.862 | 0.0539 | `models/pooled_tvd_mixed_submit.joblib` |
| `pooled` | `success` | `circuit_chip` | RF | 9 | 0.732 | 0.0691 | `models/pooled_success_circuit_chip.joblib` |
| `pooled` | `success` | `circuit_only` | RF | 5 | 0.684 | 0.0793 | `models/pooled_success_circuit_only.joblib` |
| `pooled` | `success` | `mixed_submit` | RF | 12 | 0.788 | 0.0639 | `models/pooled_success_mixed_submit.joblib` |
| `pooled` | `success_adj` | `circuit_chip` | RF | 9 | 0.778 | 0.0771 | `models/pooled_success_adj_circuit_chip.joblib` |
| `pooled` | `success_adj` | `circuit_only` | SVR | 5 | 0.743 | 0.0861 | `models/pooled_success_adj_circuit_only.joblib` |
| `pooled` | `success_adj` | `mixed_submit` | LightGBM | 12 | 0.817 | 0.0711 | `models/pooled_success_adj_mixed_submit.joblib` |

