# Shor suppression control on Kingston: plan (not submitted)

Status: **run and recovered December 6, 2026. Results: [shor_protocol_results.md](shor_protocol_results.md).** The 12 jobs are part of the paper corpus (2,919 jobs). The text below is the plan as written before submission.
Context: [shor_sim_check.md](shor_sim_check.md). Source of the question: `papers/quantum-security-ground-truth/review.md`, item C1.

## Why this run

Noiseless simulation of the exact hardware circuits gives success of about 0.50, so the circuits and success labels are correct. Noisy simulation from calibration predicts clear signal for a=2 (0.76), a=4 (0.88) and a=7 (0.62). Hardware gives 0.02, 0.25 and -0.01. The same simulator is within 0.02 of hardware on 71 Grover, QFT and phase-estimation circuits. The Shor gap (0.26 in success probability) is therefore Shor-specific.

Every Shor job ran with gate twirling and dynamical decoupling on. No other family did. The data cannot separate the two. This run varies only the suppression options.

## Design: 12 jobs on `ibm_kingston`

Same circuits, 1,024 shots, optimization level 3, transpiler seed 11, ALAP scheduling and the same Heron r2 chip as the existing Shor data. Only `runtime_options` differ between arms.

| Arm | Circuit | Twirling (gates) | Dynamical decoupling | Jobs | Question it answers |
| --- | --- | --- | --- | ---: | --- |
| A, none | `SHOR-N15-A2-M3` | off | off | 4 | Does a=2 recover signal without suppression? Primary contrast. |
| B, both | `SHOR-N15-A2-M3` | on | on (`XpXm`) | 2 | Same-day re-baseline of the existing protocol, so the A vs B contrast is not a comparison against November data. |
| C, DD only | `SHOR-N15-A2-M3` | off | on (`XpXm`) | 2 | Is dynamical decoupling the harmful component? |
| D, twirling only | `SHOR-N15-A2-M3` | on | off | 2 | Is gate twirling the harmful component? |
| E, none | `SHOR-N15-A4-M3` | off | off | 2 | Direction check on a circuit that already works (existing Kingston signal 0.37 with both on). Shows that the none path itself is healthy. |

Why a=2 M3: 153 two-qubit gates, depth about 490, the smallest circuit that sits at chance, and the largest simulator gap. Why M3 only: 7 qubits, the most signal available. a=7 is not included. If suppression turns out to be the cause for a=2, a=7 follows as a separate small run.

Existing Kingston reference data with both on (not new jobs): a=2 M3 has 9 jobs (success 0.16 to 0.31), a=4 M3 has 11 jobs.

### Run order

One Batch. The manifest's seeded `job_order` runs repetition 1 of every arm before repetition 2, which spreads arms across the window and limits calibration drift bias. Keep the arm label in the plan so the order is auditable.

### Cost

About 2.1 s of QPU time per job (existing Kingston a=2 M3 median 2.10 s, US$3.36 at US$96/RU). 12 jobs is about 25 s, roughly US$40 at the pay-as-you-go rate. Unsuppressed jobs should bill slightly less.

## Decision rule, fixed before any job runs

Signal is `(p - 0.25) / (0.5 - 0.25)` for a=2 M3. Compare arm A (none, 4 jobs) with arm B (both, 2 jobs, same day) and with the 9 earlier Kingston both-on jobs.

| Outcome | Reading |
| --- | --- |
| A mean signal at or above 0.30, and A minus B at or above 0.20 | Suppression suppresses signal on these circuits. The paper's wording "even with twirling and dynamical decoupling" is wrong and the Shor result is a protocol effect. Follow with arms C and D to attribute it. |
| A mean signal below 0.10 | Suppression is not the cause. The a=2 result is Shor-specific on this hardware or in the stack, and the paper's claim stands with a real control. |
| Between those | Inconclusive. Do not extend the claim either way. Consider a larger run only if the paper depends on it. |
| E (a=4 none) mean signal below 0.15 | The none path is unhealthy in this setup. Stop and check the sampler path before interpreting A. |

Per-job spread for a=2 M3 on Kingston is about 0.05 in success probability (0.06 to 0.08 in signal). Four jobs resolve a difference of 0.20 in signal. Arms C and D at two jobs each are descriptive only. Say so in any write-up.

## Known confounds

- **Sampler implementation.** `sampler_class` in `experiments/ibm_campaign.py` forces the server-side sampler when twirling is on, and uses the client-side executor sampler otherwise. Arms A, C and E therefore also change the implementation. This is the same path every non-Shor job used, so arm A is the right comparison for the question "why do other families work". It is not a pure single-factor test. State it.
- **Drift.** Kingston calibration changes. Arm B and interleaving are the mitigation.
- **Sample size.** Twelve jobs. Effects near 0.1 will not be resolved.
- **Runtime version.** The installed Runtime is 0.52.0. November Kingston Shor jobs ran on 0.51.0 and 0.52.0, with the two giving a=2 signals of 0.04 and -0.09, both near zero.

## Code changes made (offline, tested)

1. **Plan arms.** `Campaign.prepare_plan` now accepts an optional `arm` label and a per-item `runtime_options` override. Uniqueness is on `(config, arm)`, so one config may repeat only with distinct arms; a plain repeat still fails with the old message. The override merges over the runner's own options (Shor's twirling and DD on) and the defaults. The arm is frozen in `prepared.json` as `payload.arm`, and the manifest item carries it. `RecordStore.prepare` takes the same two arguments. Plans without these fields behave exactly as before. Files: `experiments/ibm_campaign.py`, tests in `tests/test_ibm_campaign.py`.
2. **Dataset role.** Any campaign ID containing `-suppression-control-v` is `exploratory` (`EXPLORATORY_CAMPAIGN_MARKERS` in `experiments/ml_dataset.py`), so the date can be chosen later without another edit. Test in `tests/test_ml_estimation.py`.
3. **Verified offline on `FakeKingston` with the real Shor runner:** the five-arm plan prepares 12 jobs; each arm freezes its intended twirling and DD settings (the none arm overrides Shor's default-on); both a=2 arms share one `isa_circuit_hash` (153 two-qubit gates); a=4 has 59.

Tests run: `tests/test_ibm_campaign.py` and `tests/test_ml_estimation.py` (65 passed), plus campaign submit, resume, replacement, export, CI, progress and matrix tests (121 passed).

Still true:
- **Paper corpus stays frozen.** Do not re-export into `experiments/dataset_out/` with the new jobs before the paper is submitted. The exporter reads `g.twirling_gates` and `g.dynamical_decoupling` from each record, so new rows are labeled correctly, but `payload.arm` is not exported as a column. The two-arm distinction (dd_only vs tw_only) is recoverable from those two columns.
- **Identity.** Campaign ID `kingston-shor-suppression-control-v1-<YYYY-MM-DD>`, window the same date, `order_seed` fixed in the plan.

## Suggested plan file (for approval, not created)

```json
{
  "backend": "ibm_kingston",
  "campaign_id": "kingston-shor-suppression-control-v1-<YYYY-MM-DD>",
  "window": <YYYYMMDD as integer>,
  "shots": 1024,
  "optimization_level": 3,
  "seed_transpiler": 11,
  "order_seed": 0,
  "planned_executions": 12,
  "purpose": "Shor N=15 a=2 and a=4 M3 on Kingston with suppression varied; controls the twirling and DD confound",
  "items": [
    {"config": "SHOR-N15-A2-M3", "arm": "none",    "runs": 4, "runtime_options": {"twirling": {"enable_gates": false}, "dynamical_decoupling": {"enable": false}}},
    {"config": "SHOR-N15-A2-M3", "arm": "both",    "runs": 2, "runtime_options": {"twirling": {"enable_gates": true},  "dynamical_decoupling": {"enable": true, "sequence_type": "XpXm"}}},
    {"config": "SHOR-N15-A2-M3", "arm": "dd_only", "runs": 2, "runtime_options": {"twirling": {"enable_gates": false}, "dynamical_decoupling": {"enable": true, "sequence_type": "XpXm"}}},
    {"config": "SHOR-N15-A2-M3", "arm": "tw_only", "runs": 2, "runtime_options": {"twirling": {"enable_gates": true},  "dynamical_decoupling": {"enable": false}}},
    {"config": "SHOR-N15-A4-M3", "arm": "none",    "runs": 2, "runtime_options": {"twirling": {"enable_gates": false}, "dynamical_decoupling": {"enable": false}}}
  ]
}
```

`order_seed` is a placeholder, to be fixed when the campaign date is chosen. The `window` is an integer like the existing plans.

## Steps from here

1. Pick the date. I write the plan file, then run `--prepare-plan` (reads IBM calibration, submits nothing) and check each arm's frozen options and ISA hashes.
2. You submit with `--submit-plan` and later `--recover-plan`. I do not run either.
3. Score against the decision rule above, in a short note beside this file.
4. Stage the files for your commit. I do not push.
