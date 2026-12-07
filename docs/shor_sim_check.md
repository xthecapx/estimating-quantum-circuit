# Shor N=15 simulation check, December 6, 2026

Offline only. No QPU job was submitted. This note exists so the check is not repeated.

## Question

Fez and Kingston Shor jobs with a=2 and a=7 sit at chance (normalized signal about 0), while a=4 keeps signal. Is that a circuit or labelling bug, ordinary calibration noise, or something else?

## What was run

| Check | Script | Output |
| --- | --- | --- |
| Logical and freshly transpiled circuits, noiseless Aer, 13 configs on FakeFez and FakeKingston, 8,192 shots | `scripts/shor_sim_check.py` | `report/shor_sim_check.csv` (26 rows) |
| The exact saved `isa.qpy` and frozen `success_set` of one hardware record per backend and config, noiseless and noisy Aer from the matching fake backend, 8,192 shots | `scripts/shor_sim_saved_isa.py` | `report/shor_sim_saved_isa.csv` (26 rows) |
| Calibration: the same noisy simulation on Grover, QFT and phase-estimation ISA circuits that ran on the same chips, 60 to 530 two-qubit gates, 4 to 11 active qubits, 4,096 shots | `scripts/shor_sim_calibration.py` | `report/shor_sim_calibration.csv` (71 rows) |

Success uses the repository rule (continued-fraction recovery of the true order). Signal is `(p - p_uniform) / (0.5 - p_uniform)`. The fake backends model gate, readout and relaxation noise from their stored calibration. They do not model dynamical decoupling or twirling, and they are not the calibration of the day each job ran.

## Results

**1. No circuit or label bug.** Noiseless simulation of the exact hardware ISA circuits gives success 0.4995 on average (range 0.488 to 0.513, signal 0.97 to 1.03) for every config, a=2, a=4 and a=7. The logical circuits give 0.500. The ideal ceiling is 0.5, as the benchmark assumes. The hardware circuits compute order finding correctly.

**2. Calibration noise alone predicts clear signal for every family. Hardware shows none for a=2 and a=7.**

| Family | Mean two-qubit gates | Noisy simulation signal | Hardware signal |
| --- | ---: | ---: | ---: |
| a=2 | 183 | 0.76 | 0.02 |
| a=4 | 79 | 0.88 | 0.25 |
| a=7 | 1,168 | 0.62 | -0.01 |

**3. The gap is specific to Shor, not a general simulator weakness.** Gap is simulated success minus hardware success.

| Group | Records | Mean gap | Records with gap of 0.20 or more |
| --- | ---: | ---: | ---: |
| Shor, all families | 26 | 0.258 | 19 |
| Grover, QFT, phase estimation on the same chips | 71 | 0.015 (sd 0.10) | 2 |

For circuits of 59 to 230 two-qubit gates, the non-Shor gap is 0.02. The Shor a=2 and a=4 gap in that same range is 0.27. The smallest Shor gap (0.128) is larger than 92% of the non-Shor gaps. The simulator tracks hardware where no suppression was used.

**4. The gap does not depend on circuit depth.** a=4 has only 59 to 115 gates and its gap (0.25) matches a=7 at 1,100 gates (0.24). A noise-accumulation explanation would predict the gap to grow with depth. It does not.

## What this means

- The result is not explained by a bug and not by calibration noise. Something Shor-specific is missing from the simulation.
- Every Shor job ran with gate twirling and dynamical decoupling on. No other family did. The two are perfectly confounded, and the data cannot separate "Shor is hard on hardware" from "twirling or DD hurts these circuits".
- Suppression is the leading suspect but unproven. Other candidates: the delay-heavy ALAP schedule that Shor circuits carry (a=2 M3 has about 275 delays), the 16 twirling randomizations splitting 1,024 shots into 64-shot groups, and queue timing.
- The paper currently says a=2 and a=7 sit at chance "even with" suppression. If suppression is the cause, that wording is backwards. Resolve before relying on that sentence. See `review.md` C1.

## Limits of this check

- The fake-backend calibration is a stored snapshot, not the calibration at run time. The calibration set of 71 circuits shows this introduces a spread of about 0.10 (sd), not a bias.
- Noise models in Aer approximate crosstalk, leakage and readout correlations. A systematic gap of 0.26 is far outside the 0.10 spread seen elsewhere, but it is still a model comparison, not a hardware test.
- One hardware record per backend and config was compared in the saved-ISA table. The hardware mean is over that record's jobs, 1 to 6 jobs.

## Next step

A small hardware control that varies only the suppression options. See `docs/shor_suppression_control_plan.md`.
