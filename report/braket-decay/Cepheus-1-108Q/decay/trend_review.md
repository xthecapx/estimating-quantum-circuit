# Comparing linear decay trends

Dots show the observed mean per shared resource level, with equal weight for each configuration. Lines are separate least-squares fits per workload and collection period. Each observed level has equal weight. The lines stop at the observed endpoints.

Profile ρ ranks the observed level means. Local ρ ranks the changes per unit between successive levels (at least three intervals). Slopes are target points on a ×100 scale per resource unit. For success these are percentage points. Ranges span eligible periods. Compare outcomes over the same configurations, levels and periods. Missing outcomes can change the support in future exports. All comparisons are exploratory.

| Target | Measurement | Available jobs |
| --- | --- | ---: |
| Success rate | Fraction of accepted shots | 172 / 172 |
| Adjusted success | Fraction of the chance-to-ideal success gap recovered | 168 / 172 |
| Hellinger fidelity | Squared overlap of measured and ideal outcome distributions | 172 / 172 |
| TVD similarity | One minus total variation distance from the ideal distribution | 172 / 172 |
| Differential success rate | Clipped Michelson contrast of mean expected probability against the strongest unexpected outcome | 172 / 172 |
| Chance-corrected success | Exported (success − chance) / (1 − chance), floored at zero | 172 / 172 |

Chance-corrected success is the primary outcome for pairs involving Shor. Eight of the thirteen Shor configurations stay at their chance floor, so their raw success falls with width only because that floor falls.

For an ideal distribution concentrated on a single accepted bitstring, Hellinger fidelity and TVD similarity both equal success. Agreement across these scores can therefore reflect the same observation.

The Fez vTP configurations use specified one-qubit payload gates with inverse validation and two teleportation variants. RV uses random two-qubit layers and their inverses. Equal total width gives vTP three protocol qubits in addition to its payload. This comparison measures the two recorded workloads, including their different gates and success criteria.

- P1 = rigetti-development-v1 / window 1
- P2 = rigetti-development-v1 / window 2
- P3 = rigetti-development-v1 / window 4

## QFT and Phase estimation

Do QFT and phase estimation share a trend as logical two-qubit gate count grows?

Resource measured: logical two-qubit gates.

| Target | Periods × levels¹ | Slope A | Slope B | Profile ρ | Local ρ | Conclusion | Figure |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| Success rate | 1 × 3 | -1.57 | -1.81 | 1.00 | undefined | Both decline in 1/1 periods | [plot](linear_trends/qft_phase-estimation_success.png) |
| Adjusted success | 1 × 3 | 0.40 | -0.45 | -0.50 | undefined | Both decline in 0/1 periods | [plot](linear_trends/qft_phase-estimation_normalized.png) |
| Hellinger fidelity | 1 × 3 | -1.59 | -1.00 | 1.00 | undefined | Both decline in 1/1 periods. Profile ρ vs success: 0 higher, 1 tied, 0 lower | [plot](linear_trends/qft_phase-estimation_hellinger_fidelity.png) |
| TVD similarity | 1 × 3 | -1.59 | -1.00 | 1.00 | undefined | Both decline in 1/1 periods. Profile ρ vs success: 0 higher, 1 tied, 0 lower | [plot](linear_trends/qft_phase-estimation_tvd_similarity.png) |
| Differential success rate | 1 × 3 | -0.39 | 0.00 | undefined | undefined | Both decline in 0/1 periods | [plot](linear_trends/qft_phase-estimation_dsr.png) |
| Chance-corrected success | 1 × 3 | -0.35 | -0.47 | -0.50 | undefined | Both decline in 1/1 periods. Profile ρ vs success: 0 higher, 0 tied, 1 lower | [plot](linear_trends/qft_phase-estimation_chance_corrected.png) |

## vTP and Random volumetric

Does payload preparation and inverse validation around teleportation track a random mirror circuit at equal total width?

Resource measured: total logical qubits.

| Target | Periods × levels¹ | Slope A | Slope B | Profile ρ | Local ρ | Conclusion | Figure |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| Success rate | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| Adjusted success | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| Hellinger fidelity | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| TVD similarity | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| Differential success rate | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| Chance-corrected success | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |

## Grover and BV

Do the two oracle workloads respond similarly to increasing width?

Resource measured: total logical qubits.

| Target | Periods × levels¹ | Slope A | Slope B | Profile ρ | Local ρ | Conclusion | Figure |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| Success rate | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| Adjusted success | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| Hellinger fidelity | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| TVD similarity | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| Differential success rate | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| Chance-corrected success | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |

## vTP and GHZ

Does vTP track GHZ state preparation as width increases?

Resource measured: total logical qubits.

| Target | Periods × levels¹ | Slope A | Slope B | Profile ρ | Local ρ | Conclusion | Figure |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| Success rate | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| Adjusted success | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| Hellinger fidelity | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| TVD similarity | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| Differential success rate | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| Chance-corrected success | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |

## QFT and Shor

Does QFT track Shor order finding, which uses an inverse QFT?

Resource measured: total logical qubits.

| Target | Periods × levels¹ | Slope A | Slope B | Profile ρ | Local ρ | Conclusion | Figure |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| Success rate | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| Adjusted success | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| Hellinger fidelity | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| TVD similarity | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| Differential success rate | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| Chance-corrected success | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |

## Phase estimation and Shor

Does phase estimation track Shor order finding at shared widths?

Resource measured: total logical qubits.

| Target | Periods × levels¹ | Slope A | Slope B | Profile ρ | Local ρ | Conclusion | Figure |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| Success rate | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| Adjusted success | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| Hellinger fidelity | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| TVD similarity | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| Differential success rate | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |
| Chance-corrected success | 0 × — | undefined | undefined | undefined | undefined | Insufficient shared levels or target coverage | — |

¹ Number of eligible periods and distinct shared-level counts per period.

Machine-readable outputs: [review table](trend_review.csv) and [observations and fitted lines](linear_trends.json).
