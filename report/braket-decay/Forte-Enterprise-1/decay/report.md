# Do related circuits lose success in the same way?

Backend Forte-Enterprise-1. The cohort contains 25 jobs and 25 configurations in 1 collection periods.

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
| GHZ / GROVER | other | success | 1 | 2.00 [2.00, 2.00] | 1.00 |
| QFT / PHASE-ESTIMATION | fourier | success | 1 | 11.00 [11.00, 11.00] | 0.00 |
| GROVER / RANDOM-VOLUMETRIC | control | success | 1 | 23.00 [23.00, 23.00] | 0.00 |
| GHZ / RANDOM-VOLUMETRIC | control | success | 1 | 25.00 [25.00, 25.00] | 0.00 |

## Do related pairs agree more often than unrelated ones?

Base rates over every resource, on each pair's primary outcome. A window is a point match when both fitted lines fall and the gap is at most 5 points. Mean P(match) averages the bootstrap probability of that event. A cell is one pair on one resource with at least two eligible windows; it repeats when two or more of its windows are point matches. Family = QFT/PE, Grover/BV, vTP/GHZ and QFT or PE with Shor. Control = any workload with random volumetric. Agreement within a family is evidence of family-specific decay only to the extent that it exceeds the unrelated and control rates.

| Pair class | Pairs | Windows | Point matches | Mean P(match) | Cells | Repeated matches |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| family | 1 | 1 | 0 (0.0%) | 0.000 | 0 | 0 |
| random-volumetric control | 2 | 2 | 0 (0.0%) | 0.000 | 0 | 0 |
| unrelated | 1 | 1 | 1 (100.0%) | 1.000 | 0 | 0 |

[Base rates as a table](base_rates.csv)

## Width comparisons

Ranges below span eligible collection periods and describe variation across periods. Repeated configurations recur across periods. Width is total logical qubits and may represent different computational resources across workloads.

Pairs involving Shor use chance-corrected success; all others use success.

| Pair | Outcome | Periods | Shared widths per period | Spearman ρ | Change A (points/qubit) | Change B (points/qubit) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| GHZ / GROVER | success | 1 | 3 | 1.00 | -1.04 | -0.96 |
| GHZ / RANDOM-VOLUMETRIC | success | 1 | 3 | undefined | -1.04 | 0.00 |
| GROVER / RANDOM-VOLUMETRIC | success | 1 | 3 | undefined | -0.96 | 0.00 |
| QFT / PHASE-ESTIMATION | success | 1 | 3 | -0.50 | 0.75 | -2.00 |

## Interpretation

These are descriptive comparisons. With three shared sizes, even perfect rank agreement uses only three points. Changing configuration mix across widths, different success criteria, and shared hardware noise can affect trends. Random-volumetric profiles provide a generic comparator. Interpreting differences between pairs requires checking the common levels used by each pair. [Matched controls](matched_controls.csv) compare both family members with the mirror circuit at the same levels in the same period.

The comparison does not assign a predictive R² threshold or infer slope equivalence. The existing family interaction models provide configuration-clustered uncertainty for slope differences across their fitted ranges, which can extend beyond the exact shared levels used here.

See [all metric comparisons](decay_comparisons.csv), [observed level means](matched_levels.csv), and [coverage including unsupported comparisons](overlap.csv).
