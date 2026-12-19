# IonQ Forte execution guide for December 2026

Use `python scripts/run.py ionq` from the repository root. Choose **one submitting checkout and AWS account per campaign** and keep them for all stages. Local locks cannot prevent a second computer from submitting an independent copy. To resume an interrupted campaign with another operator, transfer the complete checkpoint and use the same account and bucket. For an intentional second experiment, see [Planning a second collection](#planning-a-second-collection).

**December 19 revision.** Run all 29 new jobs on `arn:aws:braket:us-east-1::device/qpu/ionq/Forte-Enterprise-1`. Use eight archived Forte-1 tasks for retrospective evaluation. The original [work plan](../report/thesis/work_plan_dec2026_jan2027.tex) sets December 23 as the analysis cutoff. Record exclusions and retain the pilot fallback if the data are incomplete. This schedule replaces the earlier 24 Forte-1 and five Enterprise requests. It removes the dependency on Forte-1 availability and the separate `enterprise` stage.

Only `submit` creates paid tasks. It requires the Enterprise QPU to be online. If another checkout already has a manifest for the previous design, stop and reconcile any submissions before preparing this schedule. Keep existing journals and predictions intact.

| Purpose | Device | Tasks at 100 shots | New QPU charge |
| --- | --- | ---: | ---: |
| `training`, width sweep | Forte-Enterprise-1 | 20 | $166.00 |
| `training`, archived programs | Forte-Enterprise-1 | 5 | $41.50 |
| `validation`, prospective | Forte-Enterprise-1 | 4 | $33.20 |
| Retrospective transfer | Forte-1 | 8 archived | $0.00 |
| **Total** | | **29 new** | **$240.70** |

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

## 2. Select the operator and bucket

Use an existing Braket results bucket in **US East (N. Virginia), us-east-1**. For the standard regional buckets, select the name beginning with `amazon-braket-us-east-1-` in the submitting account. Northern California (`us-west-1`) is the wrong region for this QPU. Enter the full name without `s3://` or a path. To use a named profile, supply `--profile NAME` on every `prepare`, `preflight`, `submit` and `recover` command. Otherwise the runner uses the local AWS credential chain and the checkout's optional `.env`.

```sh
printf 'Braket results bucket in us-east-1: '
read -r BUCKET
python scripts/run.py ionq prepare --bucket "$BUCKET"
```

Preparation checks S3 bucket access and region, then reports the AWS account. A missing, inaccessible or wrong-region bucket stops preparation before any request is frozen. This check does not create a bucket or test writes. The account also needs Braket device and task reads, task creation and tagging, and access to the results in S3. Verify the account and bucket before proceeding. Repeating preparation with the same bucket preserves the client tokens. Keep the manifest and task directories together.

## 3. Run Enterprise training

The commands below make one pass. Keep the terminal open while `submit` checks availability and saves the task ARNs. Once it returns, you can close the terminal while Braket runs the tasks. If the QPU is unavailable, the command exits and leaves unsent tasks prepared. Resume later with the same command from this checkout and AWS account.

To queue all 25 training tasks now ($207.50), run the following. The runner checks availability during submission and skips tasks with saved ARNs. The budget argument covers both stages.

```sh
python scripts/run.py ionq submit --stage training --available-usd 240.70
```

For an optional single-task check before the batch, append `--first-per-device` to that command on the first invocation. This sends just BV11-ONES ($8.30). To check its unmeasured ancilla first, recover it later, confirm one completed job and 100 shots, then use the full command above for the remaining 24.

Whenever you want an update, run this once from the repository root with the virtual environment active.

```sh
python scripts/run.py ionq recover --stage training
```

Recovery checks pending jobs once, downloads completed results and refreshes the CSV when results exist. Repeat it later for queued or running jobs. If tasks remain `prepared`, resume submission. Proceed to fitting only when recovery reports `{'completed': 25}`.

## 4. Fit the Enterprise models and commit predictions

```sh
python scripts/run.py ionq freeze-predictions
git add -- experiments/data/ionq-scaling-v1 ':(glob)experiments/*/data/qpu/aws/ionq-scaling-v1/**' experiments/dataset_out/ionq-scaling-v1/dataset.csv
git diff --cached --stat
```

Review the staged files, then commit the campaign checkpoint before validation.

```sh
git commit --only -m "data(ionq): freeze Enterprise predictions before validation" -- experiments/data/ionq-scaling-v1 ':(glob)experiments/*/data/qpu/aws/ionq-scaling-v1/**' experiments/dataset_out/ionq-scaling-v1/dataset.csv
```

The QAQS circuit-only procedure fits success rate, DSR, Hellinger fidelity and TVD using only the 25 Enterprise training results. No Forte-1 outcome enters feature selection, tuning or fitting. The three repeats of five balanced configuration folds (seed 11) check data sufficiency. Each fold needs 20 usable training rows and holds out five. **One missing or unusable training result blocks the fit.** Recover pending jobs and document failures. Keep the four earlier small IonQ predictions in `braket-repetitions-v1` deferred and unchanged.

The runner freezes 12 predictions per target, four prospective and eight retrospective. The manifest records the archived task ARNs, original splits and hashes. Validation submission checks the manifest, training CSV, prediction hashes and the committed predictions against Git HEAD.

## 5. Run Enterprise validation and score

After committing predictions, queue the four validation tasks ($33.20). The command returns after submission.

```sh
python scripts/run.py ionq submit --stage validation --available-usd 240.70
```

Check once whenever convenient. Repeat later if any jobs are still pending.

```sh
python scripts/run.py ionq recover --stage validation
```

When recovery reports `{'completed': 4}`, generate the complete score tables. Earlier calls to `score` can include only the archived tasks and any recovered validation results.

```sh
python scripts/run.py ionq score
```

On completion, expect 29 new task ARNs, 48 score rows (16 prospective and 32 retrospective) and 20 matched observations. Scores include a 95% Wilson interval for observed success. Keep `evaluation` and `group` separate when reporting errors. The matched table gives the difference in measured values, Enterprise training minus archived Forte-1. Comparing two out-of-sample errors would require held-out observations on both devices.

## Refresh the dashboard

From the repository root, run `bash scripts/refresh_dashboard.sh --ionq --e2e`, then `npm run dev --prefix dashboard`. See the [dashboard commands](../dashboard/README.md#refresh-the-ionq-scaling-study) for a faster preview during validation. The Enterprise plots use the frozen circuit-only predictions and stay separate from the original pooled models.

## Planning a second collection

The first fit has 25 distinct training configurations across six families and 13 widths. At 100 shots each, the 2,500 training shots produce 25 rows per target. The four prospective validation circuits cover BV, QFT, GHZ and random mirrors. Phase estimation and Grover have no prospective holdout in this run.

- To improve coverage, prioritize new configurations at different depths and widths. Include prospective validation for phase estimation and Grover. Reserve some exact repeats to measure changes across collection dates.
- To measure repeatability alone, repeating the entire schedule gives 50 training observations across the same 25 configurations. Keep all observations of a configuration in the same fold. Preserve the four validation configurations as holdouts and keep Forte-1 outcomes outside the fit.

The current runner handles one campaign. Rerunning `submit` resumes pending work, and `prepare` rejects a bucket change on a frozen manifest. A planned second collection needs a distinct campaign identity, checkpoint and export, plus the second operator's own bucket. Preserve the original predictions. The current fit accepts exactly 25 unique training configurations and cannot pool two exports directly. Keep later results separate from the December 23 analysis if they arrive after the cutoff.

## Files and recovery

| Location | Contents |
| --- | --- |
| `experiments/data/ionq-scaling-v1/` | Readiness CSV, manifest, predictions and hash, scores.csv, matched_pairs.csv |
| `experiments/data/ionq-scaling-v1/training/` | Training-only dataset, fold assignments and fitted QAQS models |
| `experiments/<algorithm>/data/qpu/aws/ionq-scaling-v1/<key>/` | Logical and submitted QPY, action, request, prepared features, journal, preflight, profiles at submission and retrieval, task metadata, raw and evaluated results |
| `experiments/dataset_out/ionq-scaling-v1/dataset.csv` | One row per completed new task. Recovery refreshes it and offline export can rebuild it. The original export stays separate. |

After an interruption, run `recover` for that stage. Rerun the same `submit` command for requests still marked `prepared`. Failed and cancelled tasks stay in their journals. For a lost creation response, find the original ARN using the `qward-run-id` tag from that task's `prepared.json`. Replace the values of `STAGE`, `KEY` and `ARN` with the verified stage, task key and original ARN.

```sh
python scripts/run.py ionq recover --stage "$STAGE" --task "$KEY" "$ARN"
```

## Scaling and transfer design

| Circuit family | Enterprise training widths, including work qubits | Enterprise validation |
| --- | --- | --- |
| GHZ | 10, 12, 24, 36 | GHZ30 |
| Bernstein–Vazirani | 12, 20, 28, 36 with all-ones secrets | BV11-ALT, 12 active |
| QFT round trip | 6, 12, 14, 16 | SR18, extrapolation |
| Phase estimation | 12, 14, 16, 18 with phase 1/8 | |
| Grover | 3 for S3-1, then 12, 24, 36 for parallel searches | |
| Random mirrors | 2, 5, 12, 24, 36 | RV36-D2 |

| Archived Forte-1 group | Configurations in order of active width | Qubits | Interpretation |
| --- | --- | --- | --- |
| `seen_config` | RV2-D2, S3-1, RV5-D10, SR6, GHZ10 | 2, 3, 5, 6, 10 | The same programs enter Enterprise training. Only the device is unseen. |
| `unseen_config` | H3-2, SR4, RV4-D8 | 3, 4, 4 | Both the device and the configurations are unseen during fitting. |

The five matches cover five distinct widths across four families from the original training split. GHZ3 and SR3 would repeat the three-qubit width and are omitted. The other three are the original test split. The SR8 pilot stays separate. Like the [Marrakesh comparison](../dashboard/src/views/findings/model.ts), the target chip contributes no training outcomes. The Forte-1 outcomes already existed when the study was revised, so this comparison is retrospective. Device differences and execution dates are confounded. The archive supports transfer only through ten qubits. All evidence at 12–36 qubits comes from Enterprise.

Both [IonQ devices](https://docs.aws.amazon.com/braket/latest/developerguide/braket-submit-tasks.html) use 36 qubits at maximum width. The script counts wires touched by actual gates in the submitted OpenQASM. BV and phase estimation leave one work qubit unmeasured. GHZ36 and RV36 measure all 36. IonQ performs the final physical mapping. The parallel Grover circuits scale the number of independent two-qubit searches, each with marked state 10. Each oracle has a fixed search space of four states. Increasing the width increases the number of searches running in parallel.

Compilation uses the portable Qiskit basis with optimization level 3, seed 11 and Braket adapter optimization level 0. For the five small matches, the runner reloads the archived QPY and requires identical OpenQASM, measurement order, ideal references and accepted labels. It checks the small circuits with the Braket local simulator and computes current QWARD features for both groups. For the large sweep, analytical references avoid enumerating 2³⁶ labels. Aer checks the emitted program with a matrix product state simulation, marginal error bounds and a seeded 100-shot sample. The maximum accepted probability error is 10⁻⁸. Phase estimation keeps the original ±1 success tolerance separate from its ideal output. Five QWARD metric groups are required on the logical and submitted circuits. The sweep omits QuantumSpecific metrics, including on the small matches. The original IonQ tasks used QWARD 0.30.0. Replaying their raw counts with 1.0.0 reproduced all 40 historical target values.
