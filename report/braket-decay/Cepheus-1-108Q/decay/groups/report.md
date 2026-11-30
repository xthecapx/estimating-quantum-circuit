# Which algorithms have similar decay?

Compared all 15 pairs of observed algorithms. Each resource metric and outcome has its own grouping. Family labels enter only after clustering.

In each campaign/window, fit each algorithm’s line on at least three identical observed resource levels. The absolute difference in fitted changes from the first shared level to the last is the absolute slope difference multiplied by that resource span. Multiply by 100 to express the gap in target points (percentage points for success). This measures slope agreement independently of the starting success rate. Different pairs can have different spans, and short spans can hide slope differences.

Use the median gap over at least 2 eligible periods. Start with one group per supported algorithm and merge the groups whose largest cross-group gap is smallest. Stop when no merge keeps every pair within 5 points. A missing distance prevents a merge. Ties resolve alphabetically. Pairwise support can come from different periods or levels within a group.

The exploratory tolerance of 5 points is a display choice. Memberships are also exported at 2.5 and 10 points. The provisional grouping admits pairs observed in only one period (minimum_periods=1 in memberships.csv). Repeated periods reuse configurations. The groups describe these data and have no inferential equivalence interpretation.

Read each gap with its interval. pair_comparisons.csv gives a 95% bootstrap interval for the median gap (gap_ci_low, gap_ci_high) and the bootstrap probability that the median gap is within 5 points (p_within_tolerance). A gap whose interval straddles the tolerance is neither a match nor a mismatch. Pairs involving Shor are read on chance-corrected success (primary_outcome), because Shor's raw success falls with its chance floor.

Bootstrap: 1000 draws; jobs are resampled with replacement within each configuration at each resource level (algorithm × level × configuration × period), so the set of configurations and levels stays fixed; deviations of a resampled configuration mean are scaled by sqrt(n/(n-1)) to offset the small number of repetitions, and a configuration with one job contributes no variation. This is not binomial shot resampling: it reflects job-to-job variation, which includes shot noise. Intervals are 2.5th to 97.5th percentiles.

![Pairwise differences in fitted success loss](success_gaps.png)

| Resource | Outcome | Supported pairs | Groups with ≥2 members | Singletons | Insufficient overlap |
| --- | --- | ---: | --- | --- | --- |
| a.BehavioralMetrics.program_communication | chance_corrected | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.BehavioralMetrics.program_communication | dsr | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.BehavioralMetrics.program_communication | hellinger_fidelity | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.BehavioralMetrics.program_communication | normalized | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.BehavioralMetrics.program_communication | success | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.BehavioralMetrics.program_communication | tvd_similarity | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.ComplexityMetrics.gate_based_metrics.two_qubit_count | chance_corrected | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.ComplexityMetrics.gate_based_metrics.two_qubit_count | dsr | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.ComplexityMetrics.gate_based_metrics.two_qubit_count | hellinger_fidelity | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.ComplexityMetrics.gate_based_metrics.two_qubit_count | normalized | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.ComplexityMetrics.gate_based_metrics.two_qubit_count | success | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.ComplexityMetrics.gate_based_metrics.two_qubit_count | tvd_similarity | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.StructuralMetrics.volume | chance_corrected | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.StructuralMetrics.volume | dsr | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.StructuralMetrics.volume | hellinger_fidelity | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.StructuralMetrics.volume | normalized | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.StructuralMetrics.volume | success | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.StructuralMetrics.volume | tvd_similarity | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.depth | chance_corrected | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.depth | dsr | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.depth | hellinger_fidelity | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.depth | normalized | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.depth | success | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.depth | tvd_similarity | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.num_qubits | chance_corrected | 4 | — | BV, Grover, PE, QFT, RV | GHZ |
| a.num_qubits | dsr | 4 | — | BV, Grover, PE, QFT, RV | GHZ |
| a.num_qubits | hellinger_fidelity | 4 | — | BV, Grover, PE, QFT, RV | GHZ |
| a.num_qubits | normalized | 4 | — | BV, Grover, PE, QFT, RV | GHZ |
| a.num_qubits | success | 4 | — | BV, Grover, PE, QFT, RV | GHZ |
| a.num_qubits | tvd_similarity | 4 | — | BV, Grover, PE, QFT, RV | GHZ |
| a.quantum_specific.entanglement_ratio | chance_corrected | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.quantum_specific.entanglement_ratio | dsr | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.quantum_specific.entanglement_ratio | hellinger_fidelity | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.quantum_specific.entanglement_ratio | normalized | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.quantum_specific.entanglement_ratio | success | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.quantum_specific.entanglement_ratio | tvd_similarity | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.size | chance_corrected | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.size | dsr | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.size | hellinger_fidelity | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.size | normalized | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.size | success | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |
| a.size | tvd_similarity | 0 | — | — | BV, GHZ, Grover, PE, QFT, RV |

[Pairwise gaps and support](pair_comparisons.csv) · [Membership at each tolerance](memberships.csv) · [Pair recurrence across resources, with family annotations](pair_recurrence.csv) · [Dashboard data](decay_groups.json). The per-period slopes, exact levels, and observed profiles are in the parent directory’s decay_comparisons.csv and matched_levels.csv.
