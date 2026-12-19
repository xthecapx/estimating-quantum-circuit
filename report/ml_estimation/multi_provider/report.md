# QAQS quality-estimation report

Dataset `6b1a3d086cec` · chips: Cepheus-1-108Q, Forte-Enterprise-1, ibm_fez, ibm_kingston · providers: ibm, ionq, rigetti.

| Campaign role | Jobs | Use |
|---|---:|---|
| train | 2582 | everything in this report |
| validation | 252 | prospective validation only; never trained on |
| exploratory | 32 | one-off studies; never trained on |

Scopes: `Cepheus-1-108Q`, `Forte-Enterprise-1`, `ibm_fez`, `ibm_kingston`, `provider_ibm`, `pooled`.

Braket export `6bb939b15568` contributes 173 training jobs. The export reserves 34 jobs for testing.

## Verdicts

| Scope | `dsr` | `hellinger` | `tvd` | `success` | `success_adj` |
|---|---|---|---|---|---|
| `Cepheus-1-108Q` | FAIL (0.54) | INCONCLUSIVE (0.80) | INCONCLUSIVE (0.83) | INCONCLUSIVE (0.67) | INCONCLUSIVE (0.64) |
| `Forte-Enterprise-1` | FAIL (0.54) | FAIL (0.37) | FAIL (0.44) | FAIL (0.61) | FAIL (0.44) |
| `ibm_fez` | FAIL (0.40) | INCONCLUSIVE (0.76) | INCONCLUSIVE (0.77) | FAIL (0.71) | INCONCLUSIVE (0.70) |
| `ibm_kingston` | FAIL (0.49) | INCONCLUSIVE (0.85) | PASS (0.87) | INCONCLUSIVE (0.83) | INCONCLUSIVE (0.87) |
| `provider_ibm` | FAIL (0.37) | INCONCLUSIVE (0.76) | INCONCLUSIVE (0.76) | FAIL (0.70) | INCONCLUSIVE (0.74) |
| `pooled` | FAIL (0.44) | FAIL (0.74) | INCONCLUSIVE (0.76) | FAIL (0.69) | INCONCLUSIVE (0.74) |

## Validation tests

| Test | Question | Method |
|---|---|---|
| **Unseen-circuit validation** | Does QAQS predict circuits it has never seen? | Repeated grouped K-fold by circuit configuration (5 folds × 3 repeats, 207 configurations, folds shared across chips). Footprint selection, tuning and model choice happen inside each training fold. |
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
| Differential Success Rate (`dsr`) | 0.542 ± 0.026 [0.26, 0.75] | FAIL | 0.1689 | 0.931 | 0.535 [0.21, 0.78] | 0.467 | +0.092 [-0.04, 0.24] |
| Hellinger Fidelity (`hellinger`) | 0.797 ± 0.038 [0.63, 0.90] | INCONCLUSIVE | 0.1017 | 0.973 | 0.795 [0.63, 0.92] | 0.709 | +0.071 [0.01, 0.15] |
| Total Variation Distance (`tvd`) | 0.826 ± 0.022 [0.69, 0.91] | INCONCLUSIVE | 0.0985 | 0.972 | 0.834 [0.70, 0.93] | 0.684 | +0.137 [0.06, 0.23] |
| Success Rate (`success`) | 0.666 ± 0.032 [0.47, 0.80] | INCONCLUSIVE | 0.1379 | 0.970 | 0.627 [0.36, 0.81] | 0.534 | +0.135 [0.04, 0.24] |
| Chance-Corrected Success (`success_adj`) | 0.641 ± 0.029 [0.39, 0.82] | INCONCLUSIVE | 0.1331 | 0.964 | 0.610 [0.30, 0.85] | 0.496 | +0.097 [-0.01, 0.21] |

### `Forte-Enterprise-1` · 25 jobs, 25 configurations

| Target | R² ± sd [95% CI] | H1 | MAE | Ceiling | Config-mean R² | Size baseline R² | Gain over size [95% CI] |
|---|---:|:---:|---:|---:|---:|---:|---:|
| Differential Success Rate (`dsr`) | 0.539 ± 0.059 [0.09, 0.72] | FAIL | 0.0333 | — | 0.539 [0.12, 0.75] | 0.271 | +0.210 [-0.09, 0.75] |
| Hellinger Fidelity (`hellinger`) | 0.369 ± 0.280 [-0.58, 0.65] | FAIL | 0.0571 | — | 0.369 [-0.58, 0.66] | 0.419 | -0.380 [-1.55, 0.34] |
| Total Variation Distance (`tvd`) | 0.439 ± 0.231 [-0.37, 0.67] | FAIL | 0.0558 | — | 0.439 [-0.39, 0.67] | 0.383 | -0.243 [-1.28, 0.42] |
| Success Rate (`success`) | 0.612 ± 0.104 [-0.03, 0.78] | FAIL | 0.0471 | — | 0.612 [0.04, 0.78] | 0.378 | +0.307 [-0.01, 0.88] |
| Chance-Corrected Success (`success_adj`) | 0.436 ± 0.112 [-0.40, 0.65] | FAIL | 0.0555 | — | 0.436 [-0.32, 0.68] | 0.363 | -0.047 [-0.52, 0.57] |

### `ibm_fez` · 1236 jobs, 189 configurations

| Target | R² ± sd [95% CI] | H1 | MAE | Ceiling | Config-mean R² | Size baseline R² | Gain over size [95% CI] |
|---|---:|:---:|---:|---:|---:|---:|---:|
| Differential Success Rate (`dsr`) | 0.398 ± 0.019 [0.25, 0.53] | FAIL | 0.1199 | 0.550 | 0.598 [0.39, 0.74] | 0.361 | +0.007 [-0.08, 0.10] |
| Hellinger Fidelity (`hellinger`) | 0.764 ± 0.003 [0.70, 0.82] | INCONCLUSIVE | 0.0666 | 0.721 | 0.918 [0.88, 0.94] | 0.743 | +0.017 [-0.02, 0.05] |
| Total Variation Distance (`tvd`) | 0.773 ± 0.013 [0.71, 0.83] | INCONCLUSIVE | 0.0648 | 0.732 | 0.928 [0.89, 0.95] | 0.745 | +0.015 [-0.02, 0.05] |
| Success Rate (`success`) | 0.714 ± 0.005 [0.61, 0.80] | FAIL | 0.0714 | 0.763 | 0.858 [0.76, 0.92] | 0.700 | +0.026 [-0.01, 0.06] |
| Chance-Corrected Success (`success_adj`) | 0.701 ± 0.026 [0.54, 0.82] | INCONCLUSIVE | 0.0838 | 0.810 | 0.818 [0.67, 0.92] | 0.698 | +0.027 [-0.03, 0.08] |

### `ibm_kingston` · 1173 jobs, 189 configurations

| Target | R² ± sd [95% CI] | H1 | MAE | Ceiling | Config-mean R² | Size baseline R² | Gain over size [95% CI] |
|---|---:|:---:|---:|---:|---:|---:|---:|
| Differential Success Rate (`dsr`) | 0.487 ± 0.009 [0.26, 0.65] | FAIL | 0.0885 | 0.771 | 0.580 [0.32, 0.77] | 0.223 | +0.177 [0.03, 0.34] |
| Hellinger Fidelity (`hellinger`) | 0.854 ± 0.009 [0.79, 0.91] | INCONCLUSIVE | 0.0464 | 0.912 | 0.909 [0.84, 0.95] | 0.809 | +0.029 [-0.02, 0.08] |
| Total Variation Distance (`tvd`) | 0.866 ± 0.004 [0.81, 0.92] | PASS | 0.0435 | 0.911 | 0.923 [0.87, 0.96] | 0.810 | +0.040 [0.00, 0.09] |
| Success Rate (`success`) | 0.833 ± 0.016 [0.75, 0.89] | INCONCLUSIVE | 0.0517 | 0.918 | 0.883 [0.80, 0.94] | 0.742 | +0.083 [0.02, 0.19] |
| Chance-Corrected Success (`success_adj`) | 0.873 ± 0.032 [0.78, 0.93] | INCONCLUSIVE | 0.0593 | 0.953 | 0.886 [0.79, 0.95] | 0.786 | +0.090 [0.01, 0.20] |

### `provider_ibm` · 2409 jobs, 189 configurations

| Target | R² ± sd [95% CI] | H1 | MAE | Ceiling | Config-mean R² | Size baseline R² | Gain over size [95% CI] |
|---|---:|:---:|---:|---:|---:|---:|---:|
| Differential Success Rate (`dsr`) | 0.369 ± 0.019 [0.21, 0.51] | FAIL | 0.1146 | 0.634 | 0.495 [0.27, 0.68] | 0.265 | +0.044 [-0.05, 0.13] |
| Hellinger Fidelity (`hellinger`) | 0.757 ± 0.008 [0.69, 0.81] | INCONCLUSIVE | 0.0645 | 0.798 | 0.880 [0.83, 0.91] | 0.729 | +0.012 [-0.02, 0.04] |
| Total Variation Distance (`tvd`) | 0.761 ± 0.006 [0.70, 0.82] | INCONCLUSIVE | 0.0631 | 0.804 | 0.885 [0.84, 0.91] | 0.730 | +0.015 [-0.02, 0.05] |
| Success Rate (`success`) | 0.695 ± 0.002 [0.59, 0.78] | FAIL | 0.0680 | 0.826 | 0.819 [0.71, 0.88] | 0.678 | -0.002 [-0.05, 0.05] |
| Chance-Corrected Success (`success_adj`) | 0.743 ± 0.018 [0.59, 0.84] | INCONCLUSIVE | 0.0801 | 0.879 | 0.811 [0.66, 0.90] | 0.719 | -0.018 [-0.09, 0.05] |

### `pooled` · 2582 jobs, 207 configurations

| Target | R² ± sd [95% CI] | H1 | MAE | Ceiling | Config-mean R² | Size baseline R² | Gain over size [95% CI] |
|---|---:|:---:|---:|---:|---:|---:|---:|
| Differential Success Rate (`dsr`) | 0.445 ± 0.017 [0.31, 0.57] | FAIL | 0.1207 | 0.720 | 0.552 [0.40, 0.68] | 0.383 | +0.057 [-0.02, 0.14] |
| Hellinger Fidelity (`hellinger`) | 0.736 ± 0.012 [0.68, 0.79] | FAIL | 0.0740 | 0.842 | 0.759 [0.67, 0.83] | 0.698 | +0.043 [0.01, 0.08] |
| Total Variation Distance (`tvd`) | 0.760 ± 0.003 [0.71, 0.81] | INCONCLUSIVE | 0.0707 | 0.847 | 0.771 [0.69, 0.84] | 0.703 | +0.047 [0.01, 0.09] |
| Success Rate (`success`) | 0.690 ± 0.020 [0.62, 0.76] | FAIL | 0.0790 | 0.860 | 0.697 [0.61, 0.77] | 0.654 | +0.044 [0.00, 0.09] |
| Chance-Corrected Success (`success_adj`) | 0.741 ± 0.014 [0.62, 0.83] | INCONCLUSIVE | 0.0869 | 0.893 | 0.720 [0.61, 0.81] | 0.697 | +0.032 [-0.01, 0.09] |

### What each group of circuits contributes

R² of the same out-of-fold predictions on subsets. `all jobs` includes the composite anchor and is shown only to expose how much it inflates the score.

| Scope | Target | Headline | Core 6 | Random volumetric | Composite anchor | All jobs |
|---|---|---:|---:|---:|---:|---:|
| `Cepheus-1-108Q` | `dsr` | 0.542 | 0.493 | 0.458 | — | 0.542 |
| `Cepheus-1-108Q` | `hellinger` | 0.797 | 0.848 | 0.580 | — | 0.797 |
| `Cepheus-1-108Q` | `tvd` | 0.826 | 0.864 | 0.653 | — | 0.826 |
| `Cepheus-1-108Q` | `success` | 0.666 | 0.641 | 0.643 | — | 0.666 |
| `Cepheus-1-108Q` | `success_adj` | 0.641 | 0.611 | 0.540 | — | 0.641 |
| `Forte-Enterprise-1` | `dsr` | 0.539 | 0.332 | — | — | 0.539 |
| `Forte-Enterprise-1` | `hellinger` | 0.369 | 0.380 | — | — | 0.369 |
| `Forte-Enterprise-1` | `tvd` | 0.439 | 0.364 | — | — | 0.439 |
| `Forte-Enterprise-1` | `success` | 0.612 | 0.596 | — | — | 0.612 |
| `Forte-Enterprise-1` | `success_adj` | 0.436 | 0.377 | — | — | 0.436 |
| `ibm_fez` | `dsr` | 0.398 | 0.397 | 0.292 | -21.105 | 0.609 |
| `ibm_fez` | `hellinger` | 0.764 | 0.741 | 0.903 | 0.499 | 0.793 |
| `ibm_fez` | `tvd` | 0.773 | 0.755 | 0.884 | 0.481 | 0.797 |
| `ibm_fez` | `success` | 0.714 | 0.687 | 0.860 | -0.040 | 0.793 |
| `ibm_fez` | `success_adj` | 0.701 | 0.521 | 0.836 | -2.799 | 0.701 |
| `ibm_kingston` | `dsr` | 0.487 | 0.482 | 0.055 | -1457.375 | 0.751 |
| `ibm_kingston` | `hellinger` | 0.854 | 0.856 | 0.813 | 0.533 | 0.883 |
| `ibm_kingston` | `tvd` | 0.866 | 0.869 | 0.824 | 0.608 | 0.894 |
| `ibm_kingston` | `success` | 0.833 | 0.831 | 0.820 | 0.160 | 0.908 |
| `ibm_kingston` | `success_adj` | 0.873 | 0.737 | 0.724 | -2.380 | 0.873 |
| `provider_ibm` | `dsr` | 0.369 | 0.381 | -0.395 | -35.331 | 0.655 |
| `provider_ibm` | `hellinger` | 0.757 | 0.743 | 0.823 | 0.437 | 0.800 |
| `provider_ibm` | `tvd` | 0.761 | 0.748 | 0.836 | 0.451 | 0.802 |
| `provider_ibm` | `success` | 0.695 | 0.671 | 0.821 | -0.484 | 0.803 |
| `provider_ibm` | `success_adj` | 0.743 | 0.523 | 0.776 | -2.204 | 0.743 |
| `pooled` | `dsr` | 0.445 | 0.436 | 0.477 | -70.889 | 0.645 |
| `pooled` | `hellinger` | 0.736 | 0.737 | 0.712 | 0.464 | 0.775 |
| `pooled` | `tvd` | 0.760 | 0.761 | 0.738 | 0.507 | 0.793 |
| `pooled` | `success` | 0.690 | 0.680 | 0.734 | -0.098 | 0.784 |
| `pooled` | `success_adj` | 0.741 | 0.596 | 0.716 | -2.914 | 0.741 |

### Per algorithm (`success`)

R² inside one algorithm is a harder test: the spread to explain is only that algorithm's own.

| Scope | Algorithm | Configs | Observed mean ± sd | R² [95% CI] | MAE | Ceiling |
|---|---|---:|---:|---:|---:|---:|
| `Cepheus-1-108Q` | BERNSTEIN-VAZIRANI | 10 | 0.40 ± 0.31 | 0.603 [-0.04, 0.88] | 0.1450 | 0.998 |
| `Cepheus-1-108Q` | GHZ | 5 | 0.50 ± 0.35 | 0.891 [0.25, 0.99] | 0.0867 | 0.992 |
| `Cepheus-1-108Q` | GROVER | 10 | 0.49 ± 0.31 | 0.792 [0.31, 0.93] | 0.1099 | 0.997 |
| `Cepheus-1-108Q` | PHASE-ESTIMATION | 10 | 0.35 ± 0.29 | 0.781 [0.15, 0.92] | 0.1014 | 0.995 |
| `Cepheus-1-108Q` | QFT | 11 | 0.43 ± 0.31 | 0.216 [-0.95, 0.66] | 0.1908 | 0.822 |
| `Cepheus-1-108Q` | RANDOM-VOLUMETRIC | 10 | 0.67 ± 0.43 | 0.643 [-11.05, 0.92] | 0.1700 | 0.996 |
| `ibm_fez` | BERNSTEIN-VAZIRANI | 39 | 0.78 ± 0.21 | 0.758 [0.57, 0.90] | 0.0506 | 0.749 |
| `ibm_fez` | GHZ | 15 | 0.84 ± 0.09 | 0.672 [0.31, 0.87] | 0.0385 | 0.934 |
| `ibm_fez` | GROVER | 29 | 0.64 ± 0.28 | 0.784 [0.55, 0.92] | 0.0708 | 0.794 |
| `ibm_fez` | PHASE-ESTIMATION | 21 | 0.72 ± 0.22 | 0.650 [0.43, 0.79] | 0.0875 | 0.808 |
| `ibm_fez` | QFT | 27 | 0.75 ± 0.21 | 0.529 [-0.71, 0.87] | 0.0860 | 0.876 |
| `ibm_fez` | RANDOM-VOLUMETRIC | 15 | 0.62 ± 0.26 | 0.860 [0.69, 0.92] | 0.0724 | 0.923 |
| `ibm_fez` | SHOR | 13 | 0.15 ± 0.10 | -0.040 [-1.33, 0.52] | 0.0799 | 0.900 |
| `ibm_fez` | VTP | 30 | 0.74 ± 0.20 | 0.410 [0.17, 0.60] | 0.0931 | 0.242 |
| `ibm_kingston` | BERNSTEIN-VAZIRANI | 39 | 0.76 ± 0.20 | 0.777 [0.57, 0.91] | 0.0535 | 0.850 |
| `ibm_kingston` | GHZ | 15 | 0.85 ± 0.08 | 0.815 [0.62, 0.88] | 0.0287 | 0.911 |
| `ibm_kingston` | GROVER | 29 | 0.67 ± 0.28 | 0.965 [0.92, 0.98] | 0.0349 | 0.969 |
| `ibm_kingston` | PHASE-ESTIMATION | 21 | 0.79 ± 0.15 | 0.690 [0.47, 0.84] | 0.0595 | 0.938 |
| `ibm_kingston` | QFT | 27 | 0.82 ± 0.15 | 0.562 [-0.74, 0.84] | 0.0689 | 0.923 |
| `ibm_kingston` | RANDOM-VOLUMETRIC | 15 | 0.68 ± 0.23 | 0.820 [0.61, 0.91] | 0.0669 | 0.903 |
| `ibm_kingston` | SHOR | 13 | 0.14 ± 0.10 | 0.160 [-1.35, 0.65] | 0.0691 | 0.843 |
| `ibm_kingston` | VTP | 30 | 0.83 ± 0.09 | 0.526 [0.25, 0.69] | 0.0487 | 0.650 |
| `provider_ibm` | BERNSTEIN-VAZIRANI | 39 | 0.77 ± 0.20 | 0.728 [0.56, 0.86] | 0.0538 | 0.795 |
| `provider_ibm` | GHZ | 15 | 0.85 ± 0.09 | 0.861 [0.73, 0.91] | 0.0256 | 0.924 |
| `provider_ibm` | GROVER | 29 | 0.65 ± 0.28 | 0.750 [0.44, 0.90] | 0.0737 | 0.875 |
| `provider_ibm` | PHASE-ESTIMATION | 21 | 0.75 ± 0.19 | 0.670 [0.51, 0.80] | 0.0698 | 0.852 |
| `provider_ibm` | QFT | 27 | 0.78 ± 0.18 | 0.517 [-0.64, 0.77] | 0.0910 | 0.896 |
| `provider_ibm` | RANDOM-VOLUMETRIC | 15 | 0.65 ± 0.25 | 0.821 [0.64, 0.89] | 0.0774 | 0.916 |
| `provider_ibm` | SHOR | 13 | 0.15 ± 0.10 | -0.484 [-3.19, 0.57] | 0.0818 | 0.867 |
| `provider_ibm` | VTP | 30 | 0.79 ± 0.16 | 0.258 [0.08, 0.43] | 0.0762 | 0.365 |
| `pooled` | BERNSTEIN-VAZIRANI | 42 | 0.75 ± 0.22 | 0.755 [0.67, 0.84] | 0.0636 | 0.840 |
| `pooled` | GHZ | 17 | 0.82 ± 0.16 | 0.525 [0.04, 0.80] | 0.0558 | 0.975 |
| `pooled` | GROVER | 32 | 0.64 ± 0.28 | 0.784 [0.54, 0.91] | 0.0733 | 0.886 |
| `pooled` | PHASE-ESTIMATION | 25 | 0.72 ± 0.23 | 0.705 [0.57, 0.82] | 0.0852 | 0.908 |
| `pooled` | QFT | 30 | 0.76 ± 0.22 | 0.499 [-0.17, 0.74] | 0.1008 | 0.904 |
| `pooled` | RANDOM-VOLUMETRIC | 18 | 0.66 ± 0.28 | 0.734 [0.54, 0.84] | 0.0975 | 0.939 |
| `pooled` | SHOR | 13 | 0.15 ± 0.10 | -0.098 [-2.00, 0.56] | 0.0767 | 0.867 |
| `pooled` | VTP | 30 | 0.79 ± 0.16 | 0.294 [0.13, 0.44] | 0.0830 | 0.365 |

### Targets with a point mass at the floor

Two-stage model (is the job above the floor, then how far) on the same footprint and folds.

| Scope | Target | Jobs at floor | Procedure R² | Two-stage R² | Procedure MAE | Two-stage MAE |
|---|---|---:|---:|---:|---:|---:|
| `Cepheus-1-108Q` | `dsr` | 44.6% | 0.542 | 0.468 | 0.1689 | 0.1780 |
| `Cepheus-1-108Q` | `hellinger` | 7.4% | 0.797 | 0.751 | 0.1017 | 0.1158 |
| `Cepheus-1-108Q` | `success_adj` | 27.0% | 0.641 | 0.572 | 0.1331 | 0.1533 |
| `Forte-Enterprise-1` | `tvd` | 20.0% | 0.439 | -0.072 | 0.0558 | 0.0804 |
| `ibm_fez` | `dsr` | 5.4% | 0.398 | 0.404 | 0.1199 | 0.1152 |
| `ibm_fez` | `success_adj` | 6.7% | 0.701 | 0.712 | 0.0838 | 0.0864 |
| `ibm_kingston` | `success_adj` | 6.2% | 0.873 | 0.855 | 0.0593 | 0.0590 |
| `provider_ibm` | `success_adj` | 6.5% | 0.743 | 0.753 | 0.0801 | 0.0829 |
| `pooled` | `dsr` | 6.3% | 0.445 | 0.452 | 0.1207 | 0.1173 |
| `pooled` | `success_adj` | 7.6% | 0.741 | 0.747 | 0.0869 | 0.0885 |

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
| `pooled` | scaling_extrapolation | Scaling · Fourier (QFT/PHASE-ESTIMATION) | 563 / 91 | -0.939 [-2.19, -0.43] | 0.2139 |
| `pooled` | scaling_extrapolation | Scaling · Fourier (QFT/PHASE-ESTIMATION) · M2 prior alone | 0 / 84 | -0.344 [-1.94, 0.22] | 0.1800 |
| `pooled` | scaling_extrapolation | Scaling · Fourier (QFT/PHASE-ESTIMATION) · M2 prior + residual | 563 / 91 | -0.447 [-2.09, 0.05] | 0.1614 |
| `pooled` | scaling_extrapolation | Scaling · Oracle (GROVER/BERNSTEIN-VAZIRANI) | 669 / 261 | -1.802 [-2.86, -1.22] | 0.3469 |
| `pooled` | scaling_extrapolation | Scaling · Oracle (GROVER/BERNSTEIN-VAZIRANI) · M2 prior alone | 0 / 244 | 0.612 [0.32, 0.78] | 0.1065 |
| `pooled` | scaling_extrapolation | Scaling · Oracle (GROVER/BERNSTEIN-VAZIRANI) · M2 prior + residual | 669 / 261 | 0.453 [0.03, 0.73] | 0.1007 |
| `pooled` | scaling_extrapolation | Scaling · Entanglement (VTP/GHZ) | 443 / 133 | 0.029 [-0.42, 0.25] | 0.0905 |
| `pooled` | scaling_extrapolation | Scaling · Entanglement (VTP/GHZ) · M2 prior alone | 0 / 72 | -0.609 [-1.14, -0.50] | 0.1342 |
| `pooled` | scaling_extrapolation | Scaling · Entanglement (VTP/GHZ) · M2 prior + residual | 443 / 133 | 0.197 [-0.07, 0.38] | 0.0764 |
| `pooled` | leave_algorithm_out | Zero-shot · Core 5 -> QFT | 1796 / 364 | 0.360 [-0.31, 0.60] | 0.1336 |
| `pooled` | leave_algorithm_out | Zero-shot · Core 5 -> PHASE-ESTIMATION | 1870 / 290 | 0.422 [0.16, 0.60] | 0.1250 |
| `pooled` | leave_algorithm_out | Zero-shot · Core 5 -> GROVER | 1754 / 406 | -0.383 [-0.83, -0.07] | 0.2305 |
| `pooled` | leave_algorithm_out | Zero-shot · Core 5 -> BERNSTEIN-VAZIRANI | 1636 / 524 | -0.647 [-1.55, -0.16] | 0.2411 |
| `pooled` | leave_algorithm_out | Zero-shot · Core 5 -> VTP | 1792 / 368 | 0.124 [-0.07, 0.32] | 0.0952 |
| `pooled` | leave_algorithm_out | Zero-shot · Core 5 -> GHZ | 1952 / 208 | -0.556 [-3.01, -0.09] | 0.1660 |
| `pooled` | composite_anchor | Zero-shot composite · Core 6 -> SHOR | 2160 / 203 | -11.116 [-31.08, -6.20] | 0.2991 |

## H3 · Hardware context and transfer (`success`)

Two kinds of calibration input. **Device** (`cal.*`): one value per calibration snapshot, blind to the circuit. **Layout** (`c.*`): calibration of the qubits the circuit was mapped to, so it also carries circuit size.

Judge calibration regimes on the **calibration-cycle** column: there the test windows are new calibration cycles. In the unseen-circuit column train and test share windows, so any input that identifies the window helps; the `collection-window id` row is the control for that.

| Scope | Regime | Features | Unseen-circuit R² ± sd | Calibration-cycle R² [95% CI] | Calibration-cycle MAE |
|---|---|---:|---:|---:|---:|
| `Cepheus-1-108Q` | Circuit footprint only (a.* + b.*) | 5 | 0.666 ± 0.032 | 0.202 [-0.36, 0.67] | 0.1924 |
| `Cepheus-1-108Q` | Size baseline (2Q gates, depth, width, measurements) | 4 | 0.534 ± 0.035 | 0.468 [-0.03, 0.81] | 0.1599 |
| `Cepheus-1-108Q` | Device calibration only (cal.*, one value per snapshot) | 4 | -0.010 ± 0.006 | -0.228 [-0.69, -0.03] | 0.3018 |
| `Cepheus-1-108Q` | Layout calibration only (c.*, qubits the circuit uses) | 2 | -0.010 ± 0.006 | -0.228 [-0.69, -0.03] | 0.3018 |
| `Cepheus-1-108Q` | Footprint + device calibration (cal.*) | 9 | 0.546 ± 0.037 | 0.186 [-0.39, 0.64] | 0.1999 |
| `Cepheus-1-108Q` | Footprint + layout calibration (c.*) | 7 | 0.610 ± 0.043 | 0.195 [-0.37, 0.67] | 0.1942 |
| `Cepheus-1-108Q` | Footprint + collection-window id (control) | 6 | 0.546 ± 0.043 | — | — |
| `Forte-Enterprise-1` | Circuit footprint only (a.* + b.*) | 5 | 0.612 ± 0.104 | — | — |
| `Forte-Enterprise-1` | Size baseline (2Q gates, depth, width, measurements) | 4 | 0.378 ± 0.043 | — | — |
| `ibm_fez` | Circuit footprint only (a.* + b.*) | 7 | 0.714 ± 0.005 | 0.649 [0.53, 0.76] | 0.0855 |
| `ibm_fez` | Size baseline (2Q gates, depth, width, measurements) | 4 | 0.700 ± 0.005 | 0.654 [0.54, 0.77] | 0.0864 |
| `ibm_fez` | Device calibration only (cal.*, one value per snapshot) | 7 | 0.031 ± 0.003 | -0.183 [-0.34, -0.03] | 0.2085 |
| `ibm_fez` | Layout calibration only (c.*, qubits the circuit uses) | 7 | 0.592 ± 0.006 | 0.362 [0.20, 0.47] | 0.1670 |
| `ibm_fez` | Footprint + device calibration (cal.*) | 14 | 0.747 ± 0.010 | 0.671 [0.57, 0.77] | 0.0855 |
| `ibm_fez` | Footprint + layout calibration (c.*) | 14 | 0.808 ± 0.002 | 0.672 [0.58, 0.77] | 0.0953 |
| `ibm_fez` | Footprint + collection-window id (control) | 8 | 0.740 ± 0.004 | — | — |
| `ibm_kingston` | Circuit footprint only (a.* + b.*) | 6 | 0.833 ± 0.016 | 0.909 [0.86, 0.94] | 0.0414 |
| `ibm_kingston` | Size baseline (2Q gates, depth, width, measurements) | 4 | 0.742 ± 0.018 | 0.908 [0.86, 0.94] | 0.0437 |
| `ibm_kingston` | Device calibration only (cal.*, one value per snapshot) | 7 | -0.135 ± 0.005 | -0.797 [-1.49, -0.45] | 0.2088 |
| `ibm_kingston` | Layout calibration only (c.*, qubits the circuit uses) | 7 | 0.548 ± 0.034 | 0.122 [-0.15, 0.29] | 0.1325 |
| `ibm_kingston` | Footprint + device calibration (cal.*) | 13 | 0.799 ± 0.018 | 0.908 [0.86, 0.94] | 0.0415 |
| `ibm_kingston` | Footprint + layout calibration (c.*) | 13 | 0.794 ± 0.012 | 0.877 [0.82, 0.91] | 0.0468 |
| `ibm_kingston` | Footprint + collection-window id (control) | 7 | 0.799 ± 0.014 | — | — |
| `provider_ibm` | Circuit footprint only (a.* + b.*) | 7 | 0.695 ± 0.002 | — | — |
| `provider_ibm` | Size baseline (2Q gates, depth, width, measurements) | 4 | 0.678 ± 0.018 | — | — |
| `provider_ibm` | Device calibration only (cal.*, one value per snapshot) | 7 | -0.026 ± 0.003 | — | — |
| `provider_ibm` | Layout calibration only (c.*, qubits the circuit uses) | 7 | 0.569 ± 0.013 | — | — |
| `provider_ibm` | Footprint + device calibration (cal.*) | 14 | 0.778 ± 0.012 | — | — |
| `provider_ibm` | Footprint + layout calibration (c.*) | 14 | 0.808 ± 0.004 | — | — |
| `provider_ibm` | Footprint + collection-window id (control) | 8 | 0.771 ± 0.017 | — | — |
| `provider_ibm` | Footprint + chip id (one model for all chips) | 9 | 0.736 ± 0.001 | — | — |
| `pooled` | Circuit footprint only (a.* + b.*) | 7 | 0.690 ± 0.020 | — | — |
| `pooled` | Size baseline (2Q gates, depth, width, measurements) | 4 | 0.654 ± 0.015 | — | — |
| `pooled` | Device calibration only (cal.*, one value per snapshot) | 7 | 0.033 ± 0.002 | — | — |
| `pooled` | Layout calibration only (c.*, qubits the circuit uses) | 7 | 0.493 ± 0.005 | — | — |
| `pooled` | Footprint + device calibration (cal.*) | 14 | 0.745 ± 0.010 | — | — |
| `pooled` | Footprint + layout calibration (c.*) | 14 | 0.776 ± 0.012 | — | — |
| `pooled` | Footprint + collection-window id (control) | 8 | 0.752 ± 0.013 | — | — |
| `pooled` | Footprint + chip id (one model for all chips) | 11 | 0.755 ± 0.009 | — | — |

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
| `Cepheus-1-108Q` | `Forte-Enterprise-1` | Circuit Footprint Only | no | -53.286 [-175.58, -29.55] | 0.7221 |
| `Cepheus-1-108Q` | `ibm_fez` | Circuit Footprint Only | no | -2.494 [-3.56, -1.72] | 0.3659 |
| `Cepheus-1-108Q` | `ibm_kingston` | Circuit Footprint Only | no | -4.887 [-7.55, -3.31] | 0.4105 |
| `Forte-Enterprise-1` | `Cepheus-1-108Q` | Circuit Footprint Only | no | -2.006 [-3.07, -1.27] | 0.4904 |
| `Forte-Enterprise-1` | `Forte-Enterprise-1` | Circuit Footprint Only | yes | 0.369 [-0.23, 0.64] | 0.0556 |
| `Forte-Enterprise-1` | `ibm_fez` | Circuit Footprint Only | no | -1.289 [-1.53, -1.05] | 0.2599 |
| `Forte-Enterprise-1` | `ibm_kingston` | Circuit Footprint Only | no | -1.263 [-1.53, -1.04] | 0.2190 |
| `ibm_fez` | `Cepheus-1-108Q` | Circuit Footprint Only | no | -0.722 [-1.40, -0.28] | 0.3761 |
| `ibm_fez` | `Forte-Enterprise-1` | Circuit Footprint Only | no | -10.079 [-42.74, -4.55] | 0.2934 |
| `ibm_fez` | `ibm_fez` | Circuit Footprint Only | yes | 0.702 [0.59, 0.80] | 0.0731 |
| `ibm_fez` | `ibm_fez` | Device Calibration Only | yes | 0.053 [-0.04, 0.12] | 0.1763 |
| `ibm_fez` | `ibm_fez` | Mixed (Footprint + Layout Calibration) | yes | 0.808 [0.70, 0.88] | 0.0567 |
| `ibm_fez` | `ibm_kingston` | Circuit Footprint Only | yes | 0.661 [0.52, 0.75] | 0.0811 |
| `ibm_fez` | `ibm_kingston` | Device Calibration Only | yes | -0.800 [-1.43, -0.49] | 0.2272 |
| `ibm_fez` | `ibm_kingston` | Mixed (Footprint + Layout Calibration) | yes | 0.416 [0.16, 0.61] | 0.0898 |
| `ibm_kingston` | `Cepheus-1-108Q` | Circuit Footprint Only | no | -0.799 [-1.41, -0.34] | 0.3770 |
| `ibm_kingston` | `Forte-Enterprise-1` | Circuit Footprint Only | no | -9.790 [-38.56, -4.33] | 0.2869 |
| `ibm_kingston` | `ibm_fez` | Circuit Footprint Only | yes | 0.618 [0.53, 0.70] | 0.0810 |
| `ibm_kingston` | `ibm_fez` | Device Calibration Only | yes | -0.657 [-1.01, -0.44] | 0.2250 |
| `ibm_kingston` | `ibm_fez` | Mixed (Footprint + Layout Calibration) | yes | 0.630 [0.54, 0.72] | 0.0783 |
| `ibm_kingston` | `ibm_kingston` | Circuit Footprint Only | yes | 0.823 [0.73, 0.89] | 0.0494 |
| `ibm_kingston` | `ibm_kingston` | Device Calibration Only | yes | -0.137 [-0.33, -0.05] | 0.1672 |
| `ibm_kingston` | `ibm_kingston` | Mixed (Footprint + Layout Calibration) | yes | 0.823 [0.73, 0.89] | 0.0488 |

### Cross-provider transfer (leave one provider out)

| Held-out provider | Trained on | Regime | nTrain / nTest | R² [95% CI] | MAE |
|---|---|---|---:|---:|---:|
| `ibm` | ionq, rigetti | Circuit footprint only (a.* + b.*) | 173 / 2206 | -1.888 [-2.85, -1.20] | 0.3026 |
| `ibm` | ionq, rigetti | Size baseline (2Q gates, depth, width, measurements) | 173 / 2206 | -0.859 [-1.48, -0.37] | 0.2418 |
| `ionq` | ibm, rigetti | Circuit footprint only (a.* + b.*) | 2557 / 25 | -41.298 [-148.22, -21.12] | 0.6024 |
| `ionq` | ibm, rigetti | Size baseline (2Q gates, depth, width, measurements) | 2557 / 25 | -49.073 [-169.07, -28.31] | 0.6963 |
| `rigetti` | ibm, ionq | Circuit footprint only (a.* + b.*) | 2434 / 148 | -1.288 [-2.12, -0.71] | 0.4201 |
| `rigetti` | ibm, ionq | Size baseline (2Q gates, depth, width, measurements) | 2434 / 148 | -0.826 [-1.57, -0.35] | 0.3938 |

## H4 · Paradigm circuits vs random-volumetric circuits (`success`)

Forward rows test on paradigm circuits, reverse rows on random-volumetric (RV) circuits; every test configuration is predicted once by a model that never saw it. `size-matched` trains on as many paradigm rows as there are RV rows.

| Scope | Regime | nTrain | nTest | R² [95% CI] | MAE |
|---|---|---:|---:|---:|---:|
| `Cepheus-1-108Q` | Random Volumetric Only (RV) | 26 | 122 | -1.393 [-3.02, -0.62] | 0.3739 |
| `Cepheus-1-108Q` | Paradigm Algorithms Only (6 Core) | 97 | 122 | 0.636 [0.38, 0.80] | 0.1327 |
| `Cepheus-1-108Q` | Combined (RV + 6 Core) | 123 | 122 | 0.601 [0.25, 0.79] | 0.1332 |
| `Cepheus-1-108Q` | Paradigm Only, size-matched to RV | 26 | 122 | 0.313 [-0.21, 0.54] | 0.2065 |
| `Cepheus-1-108Q` | Reverse · paradigm-trained, tested on RV | 97 | 26 | 0.227 [-41.20, 0.52] | 0.3370 |
| `Cepheus-1-108Q` | Reverse · RV-trained, tested on unseen RV | 20 | 26 | 0.915 [-0.11, 1.00] | 0.0605 |
| `Forte-Enterprise-1` | Reverse · paradigm-trained, tested on RV | 16 | 5 | 0.000 | 0.1431 |
| `ibm_fez` | Random Volumetric Only (RV) | 98 | 1052 | 0.378 [0.24, 0.51] | 0.1210 |
| `ibm_fez` | Paradigm Algorithms Only (6 Core) | 841 | 1052 | 0.684 [0.58, 0.78] | 0.0747 |
| `ibm_fez` | Combined (RV + 6 Core) | 939 | 1052 | 0.696 [0.59, 0.79] | 0.0727 |
| `ibm_fez` | Paradigm Only, size-matched to RV | 98 | 1052 | 0.449 [0.24, 0.49] | 0.1180 |
| `ibm_fez` | Reverse · paradigm-trained, tested on RV | 841 | 98 | 0.774 [0.40, 0.90] | 0.0901 |
| `ibm_fez` | Reverse · RV-trained, tested on unseen RV | 78 | 98 | 0.853 [0.75, 0.90] | 0.0810 |
| `ibm_kingston` | Random Volumetric Only (RV) | 90 | 966 | 0.567 [0.40, 0.68] | 0.0864 |
| `ibm_kingston` | Paradigm Algorithms Only (6 Core) | 772 | 966 | 0.797 [0.66, 0.88] | 0.0517 |
| `ibm_kingston` | Combined (RV + 6 Core) | 862 | 966 | 0.797 [0.65, 0.88] | 0.0515 |
| `ibm_kingston` | Paradigm Only, size-matched to RV | 90 | 966 | 0.398 [0.01, 0.37] | 0.1093 |
| `ibm_kingston` | Reverse · paradigm-trained, tested on RV | 772 | 90 | 0.707 [0.54, 0.78] | 0.1022 |
| `ibm_kingston` | Reverse · RV-trained, tested on unseen RV | 72 | 90 | 0.770 [0.57, 0.89] | 0.0755 |
| `provider_ibm` | Random Volumetric Only (RV) | 188 | 2018 | 0.419 [0.26, 0.55] | 0.1079 |
| `provider_ibm` | Paradigm Algorithms Only (6 Core) | 1614 | 2018 | 0.699 [0.58, 0.79] | 0.0691 |
| `provider_ibm` | Combined (RV + 6 Core) | 1802 | 2018 | 0.685 [0.56, 0.78] | 0.0704 |
| `provider_ibm` | Paradigm Only, size-matched to RV | 188 | 2018 | 0.384 [0.13, 0.48] | 0.1149 |
| `provider_ibm` | Reverse · paradigm-trained, tested on RV | 1614 | 188 | 0.674 [0.18, 0.84] | 0.1045 |
| `provider_ibm` | Reverse · RV-trained, tested on unseen RV | 150 | 188 | 0.823 [0.68, 0.87] | 0.0761 |
| `pooled` | Random Volumetric Only (RV) | 219 | 2160 | -1.263 [-2.06, -0.78] | 0.2391 |
| `pooled` | Paradigm Algorithms Only (6 Core) | 1728 | 2160 | 0.704 [0.61, 0.77] | 0.0776 |
| `pooled` | Combined (RV + 6 Core) | 1947 | 2160 | 0.701 [0.61, 0.78] | 0.0778 |
| `pooled` | Paradigm Only, size-matched to RV | 219 | 2160 | 0.271 [0.12, 0.34] | 0.1282 |
| `pooled` | Reverse · paradigm-trained, tested on RV | 1728 | 219 | 0.569 [0.29, 0.74] | 0.1245 |
| `pooled` | Reverse · RV-trained, tested on unseen RV | 175 | 219 | 0.631 [0.35, 0.78] | 0.1149 |

Two intervals that overlap do not show two regimes are equal, and two that do not overlap are not the test either. The comparison is the paired difference on the same test jobs:

| Scope | Question | R²(a) − R²(b) [95% CI] | Verdict |
|---|---|---:|---|
| `Cepheus-1-108Q` | Same training size: do paradigm circuits predict paradigm circuits better than RV circuits do? (`paradigm_matched` − `random_only`) | +1.659 [0.82, 2.88] | first is better |
| `Cepheus-1-108Q` | Do RV circuits add anything once paradigm circuits are in training? (`combined` − `paradigm_only`) | -0.036 [-0.23, 0.11] | no difference shown |
| `Cepheus-1-108Q` | Do paradigm circuits add anything once RV circuits are in training? (`combined` − `random_only`) | +1.993 [1.18, 3.29] | first is better |
| `Cepheus-1-108Q` | Reverse: do RV circuits predict RV circuits better than paradigm circuits do? (`reverse_random_cv` − `reverse_paradigm`) | +0.689 [0.42, 77.00] | first is better |
| `ibm_fez` | Same training size: do paradigm circuits predict paradigm circuits better than RV circuits do? (`paradigm_matched` − `random_only`) | +0.007 [-0.11, 0.13] | no difference shown |
| `ibm_fez` | Do RV circuits add anything once paradigm circuits are in training? (`combined` − `paradigm_only`) | +0.012 [-0.01, 0.03] | no difference shown |
| `ibm_fez` | Do paradigm circuits add anything once RV circuits are in training? (`combined` − `random_only`) | +0.318 [0.22, 0.43] | first is better |
| `ibm_fez` | Reverse: do RV circuits predict RV circuits better than paradigm circuits do? (`reverse_random_cv` − `reverse_paradigm`) | +0.079 [-0.04, 0.40] | no difference shown |
| `ibm_kingston` | Same training size: do paradigm circuits predict paradigm circuits better than RV circuits do? (`paradigm_matched` − `random_only`) | -0.352 [-0.54, -0.13] | second is better |
| `ibm_kingston` | Do RV circuits add anything once paradigm circuits are in training? (`combined` − `paradigm_only`) | +0.000 [-0.02, 0.01] | no difference shown |
| `ibm_kingston` | Do paradigm circuits add anything once RV circuits are in training? (`combined` − `random_only`) | +0.230 [0.15, 0.34] | first is better |
| `ibm_kingston` | Reverse: do RV circuits predict RV circuits better than paradigm circuits do? (`reverse_random_cv` − `reverse_paradigm`) | +0.063 [-0.13, 0.24] | no difference shown |
| `provider_ibm` | Same training size: do paradigm circuits predict paradigm circuits better than RV circuits do? (`paradigm_matched` − `random_only`) | -0.083 [-0.26, 0.07] | no difference shown |
| `provider_ibm` | Do RV circuits add anything once paradigm circuits are in training? (`combined` − `paradigm_only`) | -0.015 [-0.04, 0.00] | no difference shown |
| `provider_ibm` | Do paradigm circuits add anything once RV circuits are in training? (`combined` − `random_only`) | +0.266 [0.17, 0.38] | first is better |
| `provider_ibm` | Reverse: do RV circuits predict RV circuits better than paradigm circuits do? (`reverse_random_cv` − `reverse_paradigm`) | +0.149 [-0.01, 0.50] | no difference shown |
| `pooled` | Same training size: do paradigm circuits predict paradigm circuits better than RV circuits do? (`paradigm_matched` − `random_only`) | +1.501 [0.98, 2.26] | first is better |
| `pooled` | Do RV circuits add anything once paradigm circuits are in training? (`combined` − `paradigm_only`) | -0.003 [-0.03, 0.03] | no difference shown |
| `pooled` | Do paradigm circuits add anything once RV circuits are in training? (`combined` − `random_only`) | +1.964 [1.45, 2.71] | first is better |
| `pooled` | Reverse: do RV circuits predict RV circuits better than paradigm circuits do? (`reverse_random_cv` − `reverse_paradigm`) | +0.062 [-0.12, 0.22] | no difference shown |

## The footprint

A feature belongs to the footprint only if the selection procedure picks it in at least 80% of the outer folds. Features chosen once on the full data but rarely inside folds are listed in `footprint.csv` with their selection frequency and are not part of the claim.

| Feature | Category | Stable in (scope × target) | Mean selection frequency |
|---|---|---:|---:|
| `b.ComplexityMetrics.standardized_metrics.circuit_volume` | ISA Compiled | 16 / 30 | 1.00 |
| `b.ComplexityMetrics.standardized_metrics.gate_density` | ISA Compiled | 11 / 30 | 0.92 |
| `b.ComplexityMetrics.entanglement_metrics.entangling_width` | ISA Compiled | 10 / 30 | 0.93 |
| `b.StructuralMetrics.vocabulary` | ISA Compiled | 9 / 30 | 0.90 |
| `a.quantum_specific.magic` | Quantum Specific | 6 / 30 | 0.92 |
| `a.ComplexityMetrics.gate_based_metrics.multi_qubit_ratio` | Logical Complexity | 6 / 30 | 0.87 |
| `b.BehavioralMetrics.measurement` | ISA Compiled | 5 / 30 | 0.89 |
| `b.ComplexityMetrics.gate_based_metrics.multi_qubit_ratio` | ISA Compiled | 4 / 30 | 0.93 |
| `b.ComplexityMetrics.entanglement_metrics.entangling_gate_density` |  | 3 / 30 | 0.91 |
| `a.StructuralMetrics.volume` | Logical Structural | 3 / 30 | 0.87 |
| `a.ElementMetrics.t_no_sqg` | Logical Element | 1 / 30 | 1.00 |
| `a.StructuralMetrics.difficulty` | Logical Structural | 1 / 30 | 0.87 |
| `b.BehavioralMetrics.critical_depth` | ISA Compiled | 1 / 30 | 0.87 |
| `a.StructuralMetrics.estimated_length` | Logical Structural | 1 / 30 | 0.80 |
| `a.quantum_specific.coherence` | Quantum Specific | 1 / 30 | 0.80 |
| `b.ComplexityMetrics.standardized_metrics.clifford_ratio` | ISA Compiled | 1 / 30 | 0.80 |

Footprint size is the smallest k whose selection score is within 0.0015 R² of the best k. The ablation R² in `footprint_ablation.csv` is a selection score, not accuracy.

| Scope | Target | k deployed | k across folds (min–median–max) | Stable features |
|---|---|---:|---:|---:|
| `Cepheus-1-108Q` | `dsr` | 8 | 3–5–7 | 2 |
| `Cepheus-1-108Q` | `hellinger` | 8 | 4–5–8 | 2 |
| `Cepheus-1-108Q` | `tvd` | 8 | 3–5–7 | 3 |
| `Cepheus-1-108Q` | `success` | 5 | 4–5–7 | 2 |
| `Cepheus-1-108Q` | `success_adj` | 8 | 5–6–9 | 2 |
| `Forte-Enterprise-1` | `dsr` | 5 | 5–5–5 | 1 |
| `Forte-Enterprise-1` | `hellinger` | 5 | 5–5–5 | 1 |
| `Forte-Enterprise-1` | `tvd` | 5 | 5–5–5 | 2 |
| `Forte-Enterprise-1` | `success` | 5 | 5–5–5 | 1 |
| `Forte-Enterprise-1` | `success_adj` | 5 | 5–5–5 | 0 |
| `ibm_fez` | `dsr` | 6 | 5–8–10 | 5 |
| `ibm_fez` | `hellinger` | 10 | 5–6–10 | 2 |
| `ibm_fez` | `tvd` | 10 | 5–8–10 | 3 |
| `ibm_fez` | `success` | 8 | 5–7–10 | 1 |
| `ibm_fez` | `success_adj` | 10 | 5–6–10 | 2 |
| `ibm_kingston` | `dsr` | 6 | 4–6–10 | 4 |
| `ibm_kingston` | `hellinger` | 8 | 5–6–10 | 5 |
| `ibm_kingston` | `tvd` | 7 | 5–6–7 | 4 |
| `ibm_kingston` | `success` | 10 | 5–6–10 | 5 |
| `ibm_kingston` | `success_adj` | 6 | 5–7–10 | 4 |
| `provider_ibm` | `dsr` | 10 | 5–7–10 | 4 |
| `provider_ibm` | `hellinger` | 8 | 5–8–10 | 3 |
| `provider_ibm` | `tvd` | 8 | 5–6–10 | 1 |
| `provider_ibm` | `success` | 10 | 5–8–10 | 3 |
| `provider_ibm` | `success_adj` | 7 | 5–7–10 | 2 |
| `pooled` | `dsr` | 10 | 6–9–10 | 4 |
| `pooled` | `hellinger` | 10 | 6–8–10 | 3 |
| `pooled` | `tvd` | 7 | 5–7–10 | 3 |
| `pooled` | `success` | 10 | 5–7–10 | 2 |
| `pooled` | `success_adj` | 8 | 5–10–10 | 3 |

## Saved models

Each model is fitted on all eligible jobs in its scope.

| Scope | Target | Regime | Model | Features | Procedure R² | MAE | Artifact |
|---|---|---|---|---:|---:|---:|---|
| `Cepheus-1-108Q` | `dsr` | `circuit_only` | SVR | 8 | 0.542 | 0.1689 | `models/Cepheus-1-108Q_dsr_circuit_only.joblib` |
| `Cepheus-1-108Q` | `dsr` | `mixed_submit` | SVR | 10 | 0.476 | 0.1910 | `models/Cepheus-1-108Q_dsr_mixed_submit.joblib` |
| `Cepheus-1-108Q` | `hellinger` | `circuit_only` | SVR | 8 | 0.797 | 0.1017 | `models/Cepheus-1-108Q_hellinger_circuit_only.joblib` |
| `Cepheus-1-108Q` | `hellinger` | `mixed_submit` | Stacking (AutoML) | 10 | 0.753 | 0.1147 | `models/Cepheus-1-108Q_hellinger_mixed_submit.joblib` |
| `Cepheus-1-108Q` | `tvd` | `circuit_only` | Stacking (AutoML) | 8 | 0.826 | 0.0985 | `models/Cepheus-1-108Q_tvd_circuit_only.joblib` |
| `Cepheus-1-108Q` | `tvd` | `mixed_submit` | Stacking (AutoML) | 10 | 0.721 | 0.1266 | `models/Cepheus-1-108Q_tvd_mixed_submit.joblib` |
| `Cepheus-1-108Q` | `success` | `circuit_only` | LR | 5 | 0.666 | 0.1379 | `models/Cepheus-1-108Q_success_circuit_only.joblib` |
| `Cepheus-1-108Q` | `success` | `mixed_submit` | LR | 7 | 0.610 | 0.1596 | `models/Cepheus-1-108Q_success_mixed_submit.joblib` |
| `Cepheus-1-108Q` | `success_adj` | `circuit_only` | SVR | 8 | 0.641 | 0.1331 | `models/Cepheus-1-108Q_success_adj_circuit_only.joblib` |
| `Cepheus-1-108Q` | `success_adj` | `mixed_submit` | SVR | 10 | 0.564 | 0.1573 | `models/Cepheus-1-108Q_success_adj_mixed_submit.joblib` |
| `Forte-Enterprise-1` | `dsr` | `circuit_only` | SVR | 5 | 0.539 | 0.0333 | `models/Forte-Enterprise-1_dsr_circuit_only.joblib` |
| `Forte-Enterprise-1` | `hellinger` | `circuit_only` | SVR | 5 | 0.369 | 0.0571 | `models/Forte-Enterprise-1_hellinger_circuit_only.joblib` |
| `Forte-Enterprise-1` | `tvd` | `circuit_only` | SVR | 5 | 0.439 | 0.0558 | `models/Forte-Enterprise-1_tvd_circuit_only.joblib` |
| `Forte-Enterprise-1` | `success` | `circuit_only` | SVR | 5 | 0.612 | 0.0471 | `models/Forte-Enterprise-1_success_circuit_only.joblib` |
| `Forte-Enterprise-1` | `success_adj` | `circuit_only` | SVR | 5 | 0.436 | 0.0555 | `models/Forte-Enterprise-1_success_adj_circuit_only.joblib` |
| `ibm_fez` | `dsr` | `circuit_only` | XGBoost | 6 | 0.398 | 0.1199 | `models/ibm_fez_dsr_circuit_only.joblib` |
| `ibm_fez` | `dsr` | `mixed_submit` | LightGBM | 13 | 0.657 | 0.0902 | `models/ibm_fez_dsr_mixed_submit.joblib` |
| `ibm_fez` | `hellinger` | `circuit_only` | XGBoost | 10 | 0.764 | 0.0666 | `models/ibm_fez_hellinger_circuit_only.joblib` |
| `ibm_fez` | `hellinger` | `mixed_submit` | LightGBM | 17 | 0.892 | 0.0497 | `models/ibm_fez_hellinger_mixed_submit.joblib` |
| `ibm_fez` | `tvd` | `circuit_only` | RF | 10 | 0.773 | 0.0648 | `models/ibm_fez_tvd_circuit_only.joblib` |
| `ibm_fez` | `tvd` | `mixed_submit` | XGBoost | 17 | 0.899 | 0.0472 | `models/ibm_fez_tvd_mixed_submit.joblib` |
| `ibm_fez` | `success` | `circuit_only` | RF | 8 | 0.714 | 0.0714 | `models/ibm_fez_success_circuit_only.joblib` |
| `ibm_fez` | `success` | `mixed_submit` | XGBoost | 15 | 0.808 | 0.0581 | `models/ibm_fez_success_mixed_submit.joblib` |
| `ibm_fez` | `success_adj` | `circuit_only` | SVR | 10 | 0.701 | 0.0838 | `models/ibm_fez_success_adj_circuit_only.joblib` |
| `ibm_fez` | `success_adj` | `mixed_submit` | SVR | 17 | 0.789 | 0.0690 | `models/ibm_fez_success_adj_mixed_submit.joblib` |
| `ibm_kingston` | `dsr` | `circuit_only` | SVR | 6 | 0.487 | 0.0885 | `models/ibm_kingston_dsr_circuit_only.joblib` |
| `ibm_kingston` | `dsr` | `mixed_submit` | XGBoost | 13 | 0.521 | 0.0823 | `models/ibm_kingston_dsr_mixed_submit.joblib` |
| `ibm_kingston` | `hellinger` | `circuit_only` | SVR | 8 | 0.854 | 0.0464 | `models/ibm_kingston_hellinger_circuit_only.joblib` |
| `ibm_kingston` | `hellinger` | `mixed_submit` | XGBoost | 15 | 0.879 | 0.0419 | `models/ibm_kingston_hellinger_mixed_submit.joblib` |
| `ibm_kingston` | `tvd` | `circuit_only` | SVR | 7 | 0.866 | 0.0435 | `models/ibm_kingston_tvd_circuit_only.joblib` |
| `ibm_kingston` | `tvd` | `mixed_submit` | XGBoost | 14 | 0.885 | 0.0405 | `models/ibm_kingston_tvd_mixed_submit.joblib` |
| `ibm_kingston` | `success` | `circuit_only` | SVR | 10 | 0.833 | 0.0517 | `models/ibm_kingston_success_circuit_only.joblib` |
| `ibm_kingston` | `success` | `mixed_submit` | SVR | 17 | 0.794 | 0.0531 | `models/ibm_kingston_success_mixed_submit.joblib` |
| `ibm_kingston` | `success_adj` | `circuit_only` | SVR | 6 | 0.873 | 0.0593 | `models/ibm_kingston_success_adj_circuit_only.joblib` |
| `ibm_kingston` | `success_adj` | `mixed_submit` | XGBoost | 13 | 0.836 | 0.0620 | `models/ibm_kingston_success_adj_mixed_submit.joblib` |
| `provider_ibm` | `dsr` | `circuit_chip` | LightGBM | 12 | 0.410 | 0.1099 | `models/provider_ibm_dsr_circuit_chip.joblib` |
| `provider_ibm` | `dsr` | `circuit_only` | RF | 10 | 0.369 | 0.1146 | `models/provider_ibm_dsr_circuit_only.joblib` |
| `provider_ibm` | `dsr` | `mixed_submit` | LightGBM | 17 | 0.563 | 0.0924 | `models/provider_ibm_dsr_mixed_submit.joblib` |
| `provider_ibm` | `hellinger` | `circuit_chip` | LightGBM | 10 | 0.801 | 0.0561 | `models/provider_ibm_hellinger_circuit_chip.joblib` |
| `provider_ibm` | `hellinger` | `circuit_only` | LightGBM | 8 | 0.757 | 0.0645 | `models/provider_ibm_hellinger_circuit_only.joblib` |
| `provider_ibm` | `hellinger` | `mixed_submit` | LightGBM | 15 | 0.884 | 0.0470 | `models/provider_ibm_hellinger_mixed_submit.joblib` |
| `provider_ibm` | `tvd` | `circuit_chip` | LightGBM | 10 | 0.795 | 0.0565 | `models/provider_ibm_tvd_circuit_chip.joblib` |
| `provider_ibm` | `tvd` | `circuit_only` | LightGBM | 8 | 0.761 | 0.0631 | `models/provider_ibm_tvd_circuit_only.joblib` |
| `provider_ibm` | `tvd` | `mixed_submit` | LightGBM | 15 | 0.883 | 0.0458 | `models/provider_ibm_tvd_mixed_submit.joblib` |
| `provider_ibm` | `success` | `circuit_chip` | LightGBM | 12 | 0.736 | 0.0625 | `models/provider_ibm_success_circuit_chip.joblib` |
| `provider_ibm` | `success` | `circuit_only` | LightGBM | 10 | 0.695 | 0.0680 | `models/provider_ibm_success_circuit_only.joblib` |
| `provider_ibm` | `success` | `mixed_submit` | LightGBM | 17 | 0.808 | 0.0550 | `models/provider_ibm_success_mixed_submit.joblib` |
| `provider_ibm` | `success_adj` | `circuit_chip` | RF | 9 | 0.770 | 0.0747 | `models/provider_ibm_success_adj_circuit_chip.joblib` |
| `provider_ibm` | `success_adj` | `circuit_only` | RF | 7 | 0.743 | 0.0801 | `models/provider_ibm_success_adj_circuit_only.joblib` |
| `provider_ibm` | `success_adj` | `mixed_submit` | SVR | 14 | 0.797 | 0.0676 | `models/provider_ibm_success_adj_mixed_submit.joblib` |
| `pooled` | `dsr` | `circuit_chip` | XGBoost | 14 | 0.500 | 0.1122 | `models/pooled_dsr_circuit_chip.joblib` |
| `pooled` | `dsr` | `circuit_only` | XGBoost | 10 | 0.445 | 0.1207 | `models/pooled_dsr_circuit_only.joblib` |
| `pooled` | `dsr` | `mixed_submit` | XGBoost | 17 | 0.608 | 0.1002 | `models/pooled_dsr_mixed_submit.joblib` |
| `pooled` | `hellinger` | `circuit_chip` | Stacking (AutoML) | 14 | 0.804 | 0.0633 | `models/pooled_hellinger_circuit_chip.joblib` |
| `pooled` | `hellinger` | `circuit_only` | Stacking (AutoML) | 10 | 0.736 | 0.0740 | `models/pooled_hellinger_circuit_only.joblib` |
| `pooled` | `hellinger` | `mixed_submit` | LightGBM | 17 | 0.846 | 0.0572 | `models/pooled_hellinger_mixed_submit.joblib` |
| `pooled` | `tvd` | `circuit_chip` | XGBoost | 11 | 0.820 | 0.0611 | `models/pooled_tvd_circuit_chip.joblib` |
| `pooled` | `tvd` | `circuit_only` | Stacking (AutoML) | 7 | 0.760 | 0.0707 | `models/pooled_tvd_circuit_only.joblib` |
| `pooled` | `tvd` | `mixed_submit` | Stacking (AutoML) | 14 | 0.856 | 0.0560 | `models/pooled_tvd_mixed_submit.joblib` |
| `pooled` | `success` | `circuit_chip` | SVR | 14 | 0.755 | 0.0700 | `models/pooled_success_circuit_chip.joblib` |
| `pooled` | `success` | `circuit_only` | RF | 10 | 0.690 | 0.0790 | `models/pooled_success_circuit_only.joblib` |
| `pooled` | `success` | `mixed_submit` | XGBoost | 17 | 0.776 | 0.0664 | `models/pooled_success_mixed_submit.joblib` |
| `pooled` | `success_adj` | `circuit_chip` | XGBoost | 12 | 0.794 | 0.0758 | `models/pooled_success_adj_circuit_chip.joblib` |
| `pooled` | `success_adj` | `circuit_only` | LightGBM | 8 | 0.741 | 0.0869 | `models/pooled_success_adj_circuit_only.joblib` |
| `pooled` | `success_adj` | `mixed_submit` | XGBoost | 15 | 0.816 | 0.0726 | `models/pooled_success_adj_mixed_submit.joblib` |

