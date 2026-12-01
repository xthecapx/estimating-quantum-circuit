# Do related circuits lose success in the same way?

Backend Cepheus-1-108Q. The cohort contains 172 jobs and 62 configurations in 3 collection periods.

[Linear fits, target definitions, and comparison table](trend_review.md)

[All algorithm pairs and exploratory decay groups](groups/report.md)

Each comparison uses exact resource values observed for both algorithms in the same campaign and window. At each resource value we average repetitions within each configuration, then give each configuration equal weight. At least three shared values are required. Each value has equal weight in the descriptive straight-line slope.

Spearman rho measures whether the observed success means rank the shared resource values similarly. The slopes show the direction and average size of change per unit. Step-rate Spearman rho ranks the observed changes per resource unit between adjacent levels and compares those ranks when at least three intervals exist. The adjacent-interval counts show how often both workloads actually decline or rise over the same step. A high rho can accompany very different slopes. Correlating two fitted nonconstant straight lines on the same grid would always give +1 or −1.

Error is one minus success, so the raw error slopes have the opposite signs and the same magnitudes. Normalized comparisons use (success − chance) / (ideal success − chance) wherever the denominator exceeds 1e-8.

## How far apart are the fitted losses?

The gap is 100 × |slope A − slope B| × (largest − smallest shared level): the difference in fitted change over the shared range, in target points. Each pair is read on success, except pairs involving Shor, which are read on chance-corrected success because Shor's raw success falls with its chance floor. The table gives the median gap across eligible periods with a 95% bootstrap interval and the bootstrap probability that this median is within 5 points. An interval that straddles 5 supports neither similar nor different decay.

Bootstrap: 1000 draws; jobs are resampled with replacement within each configuration at each resource level (algorithm × level × configuration × period), so the set of configurations and levels stays fixed; deviations of a resampled configuration mean are scaled by sqrt(n/(n-1)) to offset the small number of repetitions, and a configuration with one job contributes no variation. This is not binomial shot resampling: it reflects job-to-job variation, which includes shot noise. Intervals are 2.5th to 97.5th percentiles.

### Total logical qubits

| Pair | Role | Outcome | Periods | Median gap [95% interval] | P(gap ≤ 5) |
| --- | --- | --- | ---: | ---: | ---: |
| QFT / RANDOM-VOLUMETRIC | control | success | 1 | 11.27 [9.78, 12.88] | 0.00 |
| GROVER / RANDOM-VOLUMETRIC | control | success | 3 | 11.87 [10.85, 15.32] | 0.00 |
| BERNSTEIN-VAZIRANI / QFT | other | success | 3 | 16.09 [13.44, 18.49] | 0.00 |
| PHASE-ESTIMATION / RANDOM-VOLUMETRIC | control | success | 1 | 19.60 [16.88, 22.30] | 0.00 |
| QFT / PHASE-ESTIMATION | fourier | success | 3 | 20.00 [18.55, 22.42] | 0.00 |
| BERNSTEIN-VAZIRANI / PHASE-ESTIMATION | other | success | 3 | 30.50 [26.88, 34.87] | 0.00 |
| BERNSTEIN-VAZIRANI / RANDOM-VOLUMETRIC | control | success | 1 | 41.21 [38.10, 44.39] | 0.00 |

### Logical two-qubit gates

| Pair | Role | Outcome | Periods | Median gap [95% interval] | P(gap ≤ 5) |
| --- | --- | --- | ---: | ---: | ---: |
| QFT / PHASE-ESTIMATION | fourier | success | 1 | 4.62 [1.58, 7.72] | 0.61 |

## Do related pairs agree more often than unrelated ones?

Base rates over every resource, on each pair's primary outcome. A window is a point match when both fitted lines fall and the gap is at most 5 points. Mean P(match) averages the bootstrap probability of that event. A cell is one pair on one resource with at least two eligible windows; it repeats when two or more of its windows are point matches. Family = QFT/PE, Grover/BV, vTP/GHZ and QFT or PE with Shor. Control = any workload with random volumetric. Agreement within a family is evidence of family-specific decay only to the extent that it exceeds the unrelated and control rates.

| Pair class | Pairs | Windows | Point matches | Mean P(match) | Cells | Repeated matches |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| family | 1 | 7 | 4 (57.1%) | 0.412 | 1 | 0 (0.0%) |
| random-volumetric control | 4 | 7 | 0 (0.0%) | 0.000 | 1 | 0 (0.0%) |
| unrelated | 2 | 6 | 0 (0.0%) | 0.001 | 2 | 0 (0.0%) |

[Base rates as a table](base_rates.csv)

## Width comparisons

Ranges below span eligible collection periods and describe variation across periods. Repeated configurations recur across periods. Width is total logical qubits and may represent different computational resources across workloads.

![Observed success at shared widths](shared_widths.png)

Each line connects observed means within one collection period.

Pairs involving Shor use chance-corrected success; all others use success.

| Pair | Outcome | Periods | Shared widths per period | Spearman ρ | Change A (points/qubit) | Change B (points/qubit) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| BERNSTEIN-VAZIRANI / PHASE-ESTIMATION | success | 3 | 3 to 4 | -0.50 to 0.80 | -12.46 to 0.57 | -19.28 to -15.08 |
| BERNSTEIN-VAZIRANI / QFT | success | 3 | 3 to 4 | 0.50 to 1.00 | -12.24 to 0.57 | -8.42 to -4.80 |
| GROVER / RANDOM-VOLUMETRIC | success | 3 | 3 | 1.00 | -40.80 to -36.57 | -32.98 to -22.96 |
| QFT / PHASE-ESTIMATION | success | 3 | 3 | 0.50 | -8.42 to -4.80 | -17.49 to -12.28 |
| BERNSTEIN-VAZIRANI / RANDOM-VOLUMETRIC | success | 1 | 3 | 0.50 | -2.71 | -23.32 |
| PHASE-ESTIMATION / RANDOM-VOLUMETRIC | success | 1 | 3 | 1.00 | -33.12 | -23.32 |
| QFT / RANDOM-VOLUMETRIC | success | 1 | 3 | 0.50 | -13.14 | -16.90 |

## QFT and phase estimation by logical two-qubit gate count

| Period | Shared levels | Profile ρ | QFT loss (pp/gate) | PE loss (pp/gate) | Correlation of local rates |
| --- | ---: | ---: | ---: | ---: | ---: |
| rigetti-development-v1 / window 4 | 3 | 1.00 | 1.57 | 1.81 | undefined |

## Interpretation

These are descriptive comparisons. With three shared sizes, even perfect rank agreement uses only three points. Changing configuration mix across widths, different success criteria, and shared hardware noise can affect trends. Random-volumetric profiles provide a generic comparator. Interpreting differences between pairs requires checking the common levels used by each pair. [Matched controls](matched_controls.csv) compare both family members with the mirror circuit at the same levels in the same period.

The comparison does not assign a predictive R² threshold or infer slope equivalence. The existing family interaction models provide configuration-clustered uncertainty for slope differences across their fitted ranges, which can extend beyond the exact shared levels used here.

See [all metric comparisons](decay_comparisons.csv), [observed level means](matched_levels.csv), and [coverage including unsupported comparisons](overlap.csv).
