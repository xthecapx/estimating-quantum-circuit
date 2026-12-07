# Shor execution settings on Kingston: results, December 6, 2026

Campaign `kingston-shor-suppression-control-v1-2026-12-06`, `ibm_kingston`, 12 jobs in one Batch, 1,024 shots, optimization level 3, seed 11, Runtime 0.52.0. All jobs completed, none recalibrated between submission and execution. Billed 0.403 RU (about US$38.67). Plan: [shor_suppression_control_plan.md](shor_suppression_control_plan.md). Per-job rows are in the corpus export `experiments/dataset_out` (2,919 jobs). Paper Table 6 (`tables/shor_protocol.tex`) and Figure 3 are generated from it by `papers/quantum-security-ground-truth/scripts/prepare_manuscript.py`.

Role: part of the paper corpus (12 Shor jobs, corpus of 2,919). Dataset role stays `exploratory` (campaign marker `-suppression-control-v`) so model training excludes them.

## Results

Normalized signal `(p - p_U) / (0.5 - p_U)`, with `p_U = 0.25` for both circuits.

| Circuit | Arm | Twirling | DD | Jobs | Mean signal | Per-job signal |
| --- | --- | --- | --- | ---: | ---: | --- |
| a=2 M3 | none | off | off | 4 | **0.721** | 0.668, 0.773, 0.781, 0.660 |
| a=2 M3 | both (paper protocol) | on | on | 2 | **-0.012** | -0.043, 0.020 |
| a=2 M3 | DD only | off | on | 2 | 0.693 | 0.727, 0.660 |
| a=2 M3 | twirling only | on | off | 2 | 0.438 | 0.477, 0.398 |
| a=4 M3 | none | off | off | 2 | **0.910** | 0.914, 0.906 |

Kingston jobs with twirling and DD on, including the two repeats here: a=2 M3, 11 jobs, mean signal -0.021; a=4 M3, 11 jobs, mean signal 0.255.

## Decision rule (fixed before submission)

| Test | Threshold | Observed | Met |
| --- | --- | --- | --- |
| A (a=2 none) mean signal | at least 0.30 | 0.721 | yes |
| A minus B (both, same day) | at least 0.20 | 0.732 | yes |
| E (a=4 none) mean signal | at least 0.15 | 0.910 | yes, none path healthy |

Outcome: **suppression suppresses signal on these circuits.** The a=2 "no signal" result is a protocol effect, not a hardware limit. The paper wording "even with twirling and dynamical decoupling" is backwards.

## Reading

- Same-day re-baseline of the paper protocol (both on) gives -0.012, matching the November a=2 M3 Kingston mean (-0.023). Not drift.
- Noisy simulation from calibration predicted 0.76 to 0.83 for a=2 without suppression. Unsuppressed hardware gives 0.72.
- Gate twirling is the harmful component: alone it costs about 0.28 of signal. DD alone costs about nothing (0.69 against 0.72). The combination removes the signal.
- With suppression the a=4 signal drops from 0.91 to 0.26 on the same chip.

## Caveats

- Twirling on switches the sampler implementation (server-side path). Arms with twirling off use the client-side executor sampler. "Twirling" and "that sampler path" cannot be separated here.
- Arms of two jobs (DD only, twirling only, both) are descriptive. Only the none arm (4 jobs) and the none against both contrast support inference.
- One circuit (a=2 M3), one chip, one day. a=7 and wider counting registers (M4 to M6) not tested. Same cause is likely but is an inference.
- Per-job spread in the none arm is 0.66 to 0.78 (0.06 sd), so the effect (0.73) is many times the spread.

## Consequences

- All 209 Shor rows in the thesis dataset ran with twirling and DD on. Their Shor signals are protocol-conditioned. See the dashboard section "Suppression control".
- Paper: see `papers/quantum-security-ground-truth/review.md` C1.
