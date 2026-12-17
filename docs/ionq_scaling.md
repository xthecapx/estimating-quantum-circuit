# IonQ Forte execution guide for December 2026

Use `python scripts/run.py ionq` from the repository root. Either operator can prepare the campaign. Choose **one submitting checkout and AWS account** and keep them for all stages. Local locks cannot prevent a second computer from submitting an independent copy. If you switch operators, transfer the complete checkpoint and resume with the same account and bucket.

Only `submit` creates paid tasks. The earliest submission is **December 18, 2026 at 22:00 UTC (17:00 Bogotá)**, the expected maintenance end in the notice. The script checks for `ONLINE` before each submission. The two devices have independent availability. The [work plan](../report/thesis/work_plan_dec2026_jan2027.tex) sets December 23 as the analysis cutoff. Document late, failed or missing tasks and use the pilot fallback if needed.

| Stage | Braket device in us-east-1 | Tasks × 100 shots | Estimated QPU charge |
| --- | --- | ---: | ---: |
| `training` | Forte-1 | 20 | $166.00 |
| `validation` | Forte-1 | 4 | $33.20 |
| `enterprise` | Forte-Enterprise-1 | 5 | $41.50 |
| **Total** | | **29** | **$240.70** |

The [AWS Forte rate](https://aws.amazon.com/braket/pricing/) is $0.30 per task plus $0.08 per shot, or $8.30 at the [on-demand minimum of 100 shots](https://docs.aws.amazon.com/braket/latest/developerguide/braket-quotas.html). This excludes S3 and other account charges. Check current rates and funding before submission. Use the same starting QPU allowance on every invocation, including after recovery. The script checks the requested budget locally. It does not read the AWS credit balance.

## 1. Check the circuits offline

This checkout already has a Python environment. On a new machine, use Python 3.11 on macOS, Linux or WSL and run the following setup once.

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -c docs/braket-requirements.txt -e '.[aws,ml]'
```

For an existing environment, start here.

```sh
source .venv/bin/activate
python scripts/run.py ionq plan
python scripts/run.py ionq validate
```

Review [readiness.csv](../experiments/data/ionq-scaling-v1/readiness.csv). It records active and measured widths, gate counts, two-qubit counts, depth, ideal probabilities, accepted labels, error bounds and QWARD checks for all 29 requests. Validation uses a temporary directory until a real bucket is selected. Once a manifest exists, it checks the saved requests.

## 2. Select the operator and bucket before the QPUs return

Use an existing Braket results bucket in **us-east-1**. Enter the bare name without `s3://` or a path. To use a named profile, supply `--profile NAME` on every `prepare`, `preflight`, `submit` and `recover` command. Otherwise the runner uses the local AWS credential chain and the checkout's optional `.env`.

```sh
printf 'Braket results bucket in us-east-1: '
read -r BUCKET
python scripts/run.py ionq prepare --bucket "$BUCKET"
```

Preparation checks S3 bucket access and region, then reports the AWS account. A missing, inaccessible or wrong-region bucket stops preparation before any request is frozen. This check does not create a bucket or test writes. The account also needs Braket device and task reads, task creation and tagging, and access to the results in S3. Verify the account and bucket before proceeding. Repeating preparation with the same bucket preserves the client tokens. Keep the manifest and task directories together.

## 3. Run Forte-1 training after the maintenance window

Check the account and availability. Start with the scheduled 12-qubit BV task so that recovery checks the unmeasured ancilla before committing to the rest. This task counts toward the 20.

```sh
python scripts/run.py ionq preflight --stage training
python scripts/run.py ionq submit --stage training --available-usd 240.70 --first-per-device --wait-for-devices
python scripts/run.py ionq recover --stage training --wait
```

Confirm one completed task and 100 shots in the exported CSV. If recovery succeeded, submit the remaining 19.

```sh
python scripts/run.py ionq submit --stage training --available-usd 240.70 --wait-for-devices
python scripts/run.py ionq recover --stage training --wait
python scripts/run.py ionq export
```

## 4. Fit the Forte-1 models and commit predictions

```sh
python scripts/run.py ionq freeze-predictions
git add -- experiments/data/ionq-scaling-v1 ':(glob)experiments/*/data/qpu/aws/ionq-scaling-v1/**' experiments/dataset_out/ionq-scaling-v1/dataset.csv
git diff --cached --stat
```

Review the staged files, then commit the campaign checkpoint before either validation stage.

```sh
git commit --only -m "data(ionq): freeze Forte-1 predictions before validation on both chips" -- experiments/data/ionq-scaling-v1 ':(glob)experiments/*/data/qpu/aws/ionq-scaling-v1/**' experiments/dataset_out/ionq-scaling-v1/dataset.csv
```

The fit combines the original seven Forte-1 training tasks and up to 20 newly completed training tasks. It excludes the three previous tests, both prospective stages, the SR8 pilot and every other device. The script checks the actual usable rows per target across five configuration folds and three repeats with seed 11. Each fold must have at least 20 training and three evaluation rows. If all training tasks succeed, the folds have 21–23 training rows each.

The QAQS circuit-only procedure fits success rate, DSR, Hellinger fidelity and TVD. It evaluates each distinct held-out program once and freezes the same prediction for both chips. The manifest, training CSV and predictions are hash-checked. Both validation submissions require the saved predictions to match Git HEAD. The previous four small IonQ predictions in `braket-repetitions-v1` stay deferred and unchanged.

## 5. Run the two validation stages and score

Either stage can run first once predictions are committed. If one device is offline, run the other stage independently. The wait flags poll every 60 seconds. Interrupting a wait leaves the saved task ARNs available for recovery.

```sh
python scripts/run.py ionq preflight --stage validation
python scripts/run.py ionq submit --stage validation --available-usd 240.70 --wait-for-devices
python scripts/run.py ionq recover --stage validation --wait
```

```sh
python scripts/run.py ionq preflight --stage enterprise
python scripts/run.py ionq submit --stage enterprise --available-usd 240.70 --wait-for-devices
python scripts/run.py ionq recover --stage enterprise --wait
```

```sh
python scripts/run.py ionq export
python scripts/run.py ionq score
```

On completion, expect 29 unique task ARNs, 36 per-target score rows and 16 paired comparisons. Scores include the 95% Wilson interval for observed success from 100 shots. The paired table reports the difference in absolute error, Enterprise minus Forte-1. Positive values mean a larger error on Enterprise. Five Enterprise observations support a small transfer test. Treat the four matched comparisons and the one known-circuit anchor separately.

## Files and recovery

| Location | Contents |
| --- | --- |
| `experiments/data/ionq-scaling-v1/` | Readiness CSV, manifest, predictions and hash, scores.csv, matched_pairs.csv |
| `experiments/data/ionq-scaling-v1/training/` | Training-only dataset, fold assignments and fitted QAQS models |
| `experiments/<algorithm>/data/qpu/aws/ionq-scaling-v1/<key>/` | Logical and submitted QPY, action, request, prepared features, journal, preflight, profiles at submission and retrieval, task metadata, raw and evaluated results |
| `experiments/dataset_out/ionq-scaling-v1/dataset.csv` | One row per completed new task. Recovery refreshes it and offline export can rebuild it. The original export stays separate. |

After an interruption, run `recover` for that stage. Rerun the same `submit` command for requests still marked `prepared`. Failed and cancelled tasks stay in their journals. For a lost creation response, find the original ARN using the `qward-run-id` tag from that task's `prepared.json`. Replace the values of `STAGE`, `KEY` and `ARN` with the verified stage, task key and original ARN.

```sh
python scripts/run.py ionq recover --stage "$STAGE" --task "$KEY" "$ARN" --wait
```

## Scaling and transfer design

| Circuit family | Training widths including ancillas | Matched validation |
| --- | --- | --- |
| GHZ | 12, 24, 36 | GHZ30 |
| Bernstein–Vazirani | 12, 20, 28, 36 with all-ones secrets | BV11-ALT, 12 active |
| QFT round trip | 12, 14, 16 | SR18, extrapolation |
| Phase estimation | 12, 14, 16, 18 with phase 1/8 | |
| Parallel Grover searches | 12, 24, 36 | |
| Random mirrors | 12 and 24 with two forward layers, 36 with one | RV36-D2 |

Forte-Enterprise-1 covers **12, 18, 24, 30 and 36 active qubits**. The 24-qubit anchor repeats GHZ24 from Forte-1 training. The other four widths use identical validation programs on both devices. The `qubits` column in `scores.csv` and `matched_pairs.csv` gives the active width. Each width has one configuration, so differences in error can also reflect algorithm and depth.

This follows the [dashboard's unseen-chip design](../dashboard/src/views/findings/model.ts) for Marrakesh. The [validation snapshot](../dashboard/experiments/validation/current.json) has 42 Marrakesh configurations and 84 validation jobs. Its IBM circuit-only comparison uses the Fez and Kingston model. The four raw targets exclude the two Shor jobs. Enterprise contributes no training, tuning or model selection data.

Both [IonQ devices](https://docs.aws.amazon.com/braket/latest/developerguide/braket-submit-tasks.html) use 36 qubits at maximum width. The script counts wires touched by actual gates in the submitted OpenQASM. BV and phase estimation leave one work qubit unmeasured. GHZ36 and RV36 measure all 36. IonQ performs the final physical mapping. Grover scales the number of independent two-qubit searches, each with marked state 10. Each oracle has a fixed search space of four states. Increasing the width increases the number of searches running in parallel.

Compilation uses the portable Qiskit basis with optimization level 3, seed 11 and Braket adapter optimization level 0. Analytical references avoid enumerating 2³⁶ labels. Aer checks the emitted program with a matrix product state simulation, marginal error bounds and a seeded 100-shot sample. The maximum accepted probability error is 10⁻⁸. Phase estimation keeps the original ±1 success tolerance separate from its ideal output. Five QWARD metric groups are required on the logical and submitted circuits. The existing eight-qubit limit skips QuantumSpecific metrics for this sweep. The original IonQ tasks used QWARD 0.30.0. Replaying their raw counts with 1.0.0 reproduced all 40 historical target values.
