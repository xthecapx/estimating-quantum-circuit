# IonQ Forte-Enterprise-1 Verbatim Campaign (`ionq-scaling-v2`)

## 1. Why `v2` is needed (Evidence from `v1`)

In `ionq-scaling-v1` (29 non-verbatim runs on `Forte-Enterprise-1`), every OpenQASM 3.0 program was submitted without barriers (`barrier = False`) or verbatim compilation (`verbatim = False`). Because IonQ's cloud compiler performs opaque server-side optimization (returning `compiledProgram: ""`), it silently collapsed mirror and round-trip circuits before execution.

Using `Forte-Enterprise-1`'s published calibration from `v1` (`2Q fidelity = 0.9859`, `1Q fidelity = 0.9998`, `SPAM = 0.996`), the discrepancy between submitted gates and observed success rate is directly measurable:

| Circuit (`v1`) | Family | Submitted 2Q gates | Expected if executed ($0.9859^{N_{2Q}}$) | Observed in `v1` | Root cause |
| --- | --- | ---: | ---: | ---: | --- |
| `GHZ36` | GHZ | 35 | ~61% | **69%** | Executed as submitted (cannot cancel) |
| `PAR18-S2-10` | Grover | 36 | ~60% | **61%** | Executed as submitted (cannot cancel) |
| `RV36-D2` | Random Volumetric ($U \cdot U^\dagger$) | **216** | ~4.6% | **100%** (100/100) | **Collapsed to identity by IonQ cloud compiler** |
| `SR18` | QFT round-trip ($\text{QFT} \cdot \text{QFT}^\dagger$) | **588** | ~0.02% | **83%** | **Mostly collapsed by IonQ cloud compiler** |
| `PE-T17` | Phase estimation ($T^8 = I$) | **271** | ~2.1% | **84%** | **Powers $T^{2^k}$ ($k \ge 3$) pruned by cloud compiler** |

**Consequence for QAQS in `v1`:**
- Pre-runtime `submitted.*` features reported `216–588` 2Q gates achieving `83%–100%` success while `35–36` 2Q gates achieved `61%–69%`, inverting the true circuit-size-to-quality relationship (`CV R² = 0.61`, `Forte-Enterprise-1` minimum observed success `61%`).
- Every Random Volumetric circuit returned `100%`, leaving **no H4 random-circuit control signal** on IonQ.
- Only **4 prospective validation circuits** were run (missing Grover and Phase Estimation), below the `n >= 5` threshold required for a 95% cluster-bootstrap confidence interval on the dashboard Findings tab.

---

## 2. How `v2` fixes this and what we expect

`Forte-Enterprise-1` explicitly supports `#pragma braket verbatim` with native gates **`gpi`**, **`gpi2`**, and **`zz`** (verified in `profile_at_submission.json`). In `ionq-scaling-v2`:

1. Every circuit is compiled locally to IonQ native `gpi`, `gpi2`, and exact maximally entangling **`zz(pi/2)`** gates while preserving Qiskit barriers, then wrapped in `#pragma braket verbatim box { ... }` on physical qubits `$0 .. $N-1`.
2. **Submitted metrics equal executed hardware gates 1-to-1** (matching IBM ISA `b.*`).
3. Native `ZZ` counts are calibrated to **`5–144` gates** (total native gates `41–1,050`, well under IonQ's 2,000-gate limit) so observed fidelity spans **`~10%` to `~90%`** smoothly across all 6 algorithm families.

| Thesis goal / evaluation | `v1` (non-verbatim, 25 + 4 = 29 tasks) | Expected in `v2` (verbatim, 25 + 8 = 33 tasks) |
| --- | --- | --- |
| **Dynamic quality range** | Compressed (`61%–100%`; RV flat at `100%`) | Full operating range (`~10%–90%`) across all 6 families |
| **H1 (Unseen-circuit CV)** | `R² = 0.61` (corrupted by compiler collapse) | Clean monotonic signal; `submitted.* == executed.*`; expected substantial R² gain toward IBM/Rigetti levels |
| **H1 / H2 (Prospective validation)** | `n = 4` (no 95% CI on Findings; missing Grover & PE) | **`n = 8`** (`6 new` covering all 6 families + `2 extrapolation`), unlocking a genuine **95% cluster-bootstrap CI** on Findings |
| **H4 (RV vs paradigm control)** | Impossible on IonQ (all RV collapsed to `100%`) | Real trapped-ion H4 test (`RV` decays from `~67%` to `~16%` across `4–36` qubits) |
| **Compare Decay** | Only 1 non-trivial pair (`GHZ`/`Grover`); RV flat | Aligned shared widths (`6, 12, 24, 36q` for GHZ/Grover/RV; `6, 7, 8q` for QFT/PE) with genuine decay curves |
| **Compiler-opacity finding** | Indirect hypothesis | Direct controlled comparison: **non-verbatim `v1` vs verbatim `v2`** on the same `Forte-Enterprise-1` QPU |

---

## 3. Complete 33-Circuit Schedule & Budget (`USD 273.90`)

Pricing at AWS Braket on-demand Forte rate (`$0.30/task + $0.08/shot = $8.30` at 100 shots):
- **Stage 1 (Training):** 25 verbatim tasks = **`$207.50`**
- **Stage 2 (Prospective validation, frozen predictions committed first):** 8 verbatim tasks = **`$66.40`**
- **Total:** 33 tasks = **`$273.90`** (excluding minor S3 storage charges)

All 33 circuits passed offline verification (`python scripts/run.py ionq-v2 validate`, max probability error `≤ 1.11e-13`; see [readiness.csv](../experiments/data/ionq-scaling-v2/readiness.csv)).

### Stage 1: Training (25 tasks, `$207.50`)

| Family | Config | Qubits | Measured | Native `ZZ(π/2)` | Native 1Q (`gpi`/`gpi2`) | Total gates | Depth | Est. success | Cost |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GHZ | `GHZ6` | 6 | 6 | 5 | 36 | 41 | 27 | 90.3% | $8.30 |
| GHZ | `GHZ12` | 12 | 12 | 11 | 72 | 83 | 51 | 80.4% | $8.30 |
| GHZ | `GHZ24` | 24 | 24 | 23 | 144 | 167 | 99 | 63.7% | $8.30 |
| GHZ | `GHZ36` | 36 | 36 | 35 | 216 | 251 | 147 | 50.4% | $8.30 |
| BV | `BV6-ONES` | 7 | 6 | 6 | 78 | 84 | 31 | 88.3% | $8.30 |
| BV | `BV20-ONES` | 21 | 20 | 20 | 246 | 266 | 87 | 66.1% | $8.30 |
| BV | `BV35-ONES` | 36 | 35 | 35 | 426 | 461 | 147 | 48.6% | $8.30 |
| Grover | `S3-1` | 3 | 3 | 24 | 162 | 186 | 103 | 68.0% | $8.30 |
| Grover | `S4-1` | 4 | 4 | 84 | 528 | 612 | 343 | 26.9% | $8.30 |
| Grover | `PAR6-S2-10` | 12 | 12 | 12 | 144 | 156 | 15 | 78.1% | $8.30 |
| Grover | `PAR12-S2-10` | 24 | 24 | 24 | 288 | 312 | 15 | 61.0% | $8.30 |
| Grover | `PAR18-S2-10` | 36 | 36 | 36 | 432 | 468 | 15 | 47.6% | $8.30 |
| QFT | `SR4` | 4 | 4 | 24 | 165 | 189 | 90 | 67.7% | $8.30 |
| QFT | `SR6` | 6 | 6 | 60 | 390 | 450 | 154 | 38.5% | $8.30 |
| QFT | `SR7` | 7 | 7 | 84 | 540 | 624 | 186 | 26.5% | $8.30 |
| QFT | `SR8` | 8 | 8 | 112 | 711 | 823 | 218 | 17.1% | $8.30 |
| PE | `PE-T5` | 6 | 5 | 25 | 189 | 214 | 78 | 66.2% | $8.30 |
| PE | `PE-T6` | 7 | 6 | 35 | 255 | 290 | 86 | 56.4% | $8.30 |
| PE | `PE-T7` | 8 | 7 | 47 | 333 | 380 | 95 | 46.7% | $8.30 |
| PE | `PE-T9` | 10 | 9 | 77 | 525 | 602 | 127 | 29.1% | $8.30 |
| RV | `RV4-D2` *(smoke check)* | 4 | 4 | 24 | 192 | 216 | 61 | 67.4% | $8.30 |
| RV | `RV6-D2` | 6 | 6 | 36 | 288 | 324 | 61 | 55.3% | $8.30 |
| RV | `RV12-D1` | 12 | 12 | 36 | 288 | 324 | 31 | 54.0% | $8.30 |
| RV | `RV24-D1` | 24 | 24 | 72 | 576 | 648 | 31 | 29.1% | $8.30 |
| RV | `RV36-D1` | 36 | 36 | 108 | 864 | 972 | 31 | 15.7% | $8.30 |

### Stage 2: Prospective Validation (8 tasks, `$66.40` — predictions frozen & committed first)

| Group | Family | Config | Qubits | Measured | Native `ZZ(π/2)` | Native 1Q | Total gates | Depth | Est. success | Cost |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `new` | GHZ | `GHZ18` | 18 | 18 | 17 | 108 | 125 | 75 | 71.5% | $8.30 |
| `new` | BV | `BV18-ALT` | 19 | 18 | 9 | 168 | 177 | 43 | 79.2% | $8.30 |
| `new` | Grover | `PAR2-S3-1` | 6 | 6 | 62 | 408 | 470 | 214 | 37.3% | $8.30 |
| `new` | QFT | `SR5` | 5 | 5 | 40 | 264 | 304 | 122 | 52.7% | $8.30 |
| `new` | PE | `PE-T8` | 9 | 8 | 61 | 423 | 484 | 111 | 37.4% | $8.30 |
| `new` | RV | `RV12-D2` | 12 | 12 | 72 | 576 | 648 | 61 | 30.6% | $8.30 |
| `extrapolation` | QFT | `SR9` | 9 | 9 | 144 | 906 | 1050 | 250 | 10.4% | $8.30 |
| `extrapolation` | PE | `PE-T11` | 12 | 11 | 115 | 765 | 880 | 159 | 16.0% | $8.30 |

---

## 4. Execution Steps (Professor's AWS Account in `us-east-1`)

Use **one checkout and one AWS account** with an existing Braket S3 bucket in **`us-east-1`** (`amazon-braket-us-east-1-...`). Add `--profile NAME` to `prepare`, `preflight`, `submit`, and `recover` if using a named AWS profile.

### Step 1: Offline check (free)

```sh
source .venv/bin/activate
python scripts/run.py ionq-v2 plan
python scripts/run.py ionq-v2 validate
```

### Step 2: Prepare requests against S3 bucket (free; verifies bucket & freezes tokens)

```sh
printf 'Braket results bucket in us-east-1: '
read -r BUCKET
python scripts/run.py ionq-v2 prepare --bucket "$BUCKET"
```

### Step 3: Single-task verbatim smoke check (`$8.30` — recommended before full batch)

This submits ONLY `training-RV4-D2-r1` (`24` native `ZZ(π/2)` gates, expected success ~67%). Recovering it confirms both verbatim syntax acceptance by IonQ Forte-Enterprise-1 and that mirror circuits no longer collapse to `100%`:

```sh
python scripts/run.py ionq-v2 submit --stage training --available-usd 273.90 --first-per-device
python scripts/run.py ionq-v2 recover --stage training
```

### Step 4: Submit and recover remaining 24 training tasks (`$199.20`, total Stage 1 `$207.50`)

```sh
python scripts/run.py ionq-v2 submit --stage training --available-usd 273.90
python scripts/run.py ionq-v2 recover --stage training
```

Repeat `recover --stage training` until it reports `{'completed': 25}`.

### Step 5: Fit verbatim models and commit pre-registered predictions (offline)

```sh
python scripts/run.py ionq-v2 freeze-predictions
git add -- experiments/data/ionq-scaling-v2 ':(glob)experiments/*/data/qpu/aws/ionq-scaling-v2/**' experiments/dataset_out/ionq-scaling-v2/dataset.csv
git commit --only -m "data(ionq-v2): freeze verbatim Enterprise predictions before validation" -- experiments/data/ionq-scaling-v2 ':(glob)experiments/*/data/qpu/aws/ionq-scaling-v2/**' experiments/dataset_out/ionq-scaling-v2/dataset.csv
```

### Step 6: Submit and recover 8 prospective validation tasks (`$66.40`), then score

```sh
python scripts/run.py ionq-v2 submit --stage validation --available-usd 273.90
python scripts/run.py ionq-v2 recover --stage validation
```

Once recovery reports `{'completed': 8}`:

```sh
python scripts/run.py ionq-v2 export
python scripts/run.py ionq-v2 score
```
