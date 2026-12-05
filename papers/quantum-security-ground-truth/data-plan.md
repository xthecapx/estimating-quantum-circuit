# Data & Pricing Analysis Plan (Strictly Empirical — No Prediction Models)

**Snapshot Date:** 2026-12-04  
**Core Rules:**
1. **No QAQS and no ML prediction models** in this paper. Do not use `report/ml_estimation/` quality or cost regression models.
2. **Zero new paid QPU executions required.** All empirical evidence comes from existing local exports, decay analyses, and verified public cloud/middleware tariffs.
3. **No pooling of legacy data.** Never pool older Sherbrooke / Brisbane / Rigetti Ankaa-3 runs with the regenerated multi-provider corpus (cite older work only via published DOIs).

---

## 1. Authoritative Local Data Sources

| Source | File Path(s) | Scope & Counts (Verified 2026-12-04) | Role in This Paper |
|---|---|---|---|
| **IBM Heron r2 Corpus** | `experiments/dataset_out/dataset-001.csv` … `dataset-016.csv` (`dataset_manifest.json`) | **2,681 jobs** across 3 chips: `ibm_fez` (1,340 jobs, 215 configs), `ibm_kingston` (1,257 jobs, 211 configs), `ibm_marrakesh` (84 jobs, 42 configs). 8 algorithms, 1,024 shots, opt level 3, seed 11. | Primary empirical ground truth for Shor ($N=15$), Grover (2–5q), QFT (2–13q), Phase Estimation (3–11q), shallow controls (GHZ up to 20q, BV up to 15q), RV, plus **observed IBM RU usage (`g.cost_rus`)**. |
| **IBM Calibrations** | `experiments/dataset_out/calibrations.csv` & `c.*` columns | Per-run qubit properties at submission. | Report actual median 1Q/2Q gate errors, readout errors, and $T_1/T_2$ coherence times during collection. |
| **AWS Braket Corpus** | `experiments/dataset_out/braket-repetitions-v1/dataset.csv` | **226 jobs**: `Rigetti Cepheus-1-108Q` (216 jobs, 1,024 shots, 6 algorithms) and `IonQ Forte-1` (10 exploratory jobs, 100 shots, 4 algorithms). | Cross-provider ground truth (modular superconducting chiplet + trapped-ion contrast) + exact Braket on-demand billing audit. |
| **Decay Benchmark Reports** | `report/fez/decay/report.md`, `report/kingston/decay/report.md`, `report/braket-decay/Cepheus-1-108Q/decay/report.md` | Matched-width and matched-2Q-gate empirical decay slopes (percentage points per qubit / per gate) with configuration-clustered bootstrap intervals. | Quantifies why shallow benchmarks (GHZ/BV: ~2–3 pp/qubit) hide the rapid collapse of cryptographic primitives (Grover: ~27–41 pp/qubit; QPE: ~8–19 pp/qubit). |
| **Verified Braket Tariffs** | `experiments/aws_campaign.py` + official AWS Braket pricing | `\$0.30/task + \$0.000425/shot` (Rigetti `Cepheus-1-108Q`); `\$0.30/task + \$0.08000/shot` (IonQ `Forte-1`). | Exact dollar cost per job and total campaign cost across Braket providers. |
| **IBM RU & Middleware Pricing** | Official IBM Quantum plans, Qiskit Functions docs, AWS Marketplace (Q-CTRL Fire Opal) | Public RU rates (PAYG \$96/RU, Flex \$72/RU, Premium \$48/RU) + enterprise middleware tiers. | Grounds real-world economic access barriers (Qiskit Functions, Q-CTRL Fire Opal, Qedma QESEM). |

**Total Canonical Empirical Corpus:** **2,907 completed QPU jobs** across **3 providers** (IBM, Rigetti, IonQ) and **5 commercial QPUs**.

---

## 2. Verified Empirical Hardware Findings (Decay & Ground Truth)

### 2.1 Hardware Calibration Baselines (IBM Heron r2, 156 physical qubits)
- `ibm_fez`: median 2Q error `0.186%`, 1Q error `0.014%`, readout error `0.635%`, $T_1 = 149\;\mu\text{s}$, $T_2 = 121\;\mu\text{s}$.
- `ibm_kingston`: median 2Q error `0.138%`, 1Q error `0.014%`, readout error `0.537%`, $T_1 = 253\;\mu\text{s}$, $T_2 = 170\;\mu\text{s}$.
- `ibm_marrakesh`: median 2Q error `0.165%`, 1Q error `0.013%`, readout error `0.830%`, $T_1 = 203\;\mu\text{s}$, $T_2 = 102\;\mu\text{s}$.

### 2.2 Decay Slope Contrast (Why Qubit Count Misleads)
From matched-width decay reports (`report/fez/decay/report.md`, `report/braket-decay/Cepheus-1-108Q/decay/report.md`):
- **Shallow controls (IBM Fez):** GHZ decays only `-1.7` to `-2.6 pp/qubit`; Bernstein–Vazirani `-1.3` to `-3.2 pp/qubit` (retaining ~84–87% median success up to 15–20 qubits).
- **Cryptographic primitives (IBM Fez):** Grover plunges **`-26.8` to `-35.8 pp/qubit`**; Phase Estimation `-8.1` to `-12.8 pp/qubit`; QFT `-6.2` to `-11.0 pp/qubit`.
- **Rigetti `Cepheus-1-108Q`:** Grover plunges **`-36.6` to `-40.8 pp/qubit`**; Phase Estimation `-12.3` to `-19.3 pp/qubit`; QFT `-4.8` to `-13.1 pp/qubit`.

### 2.3 Shor's Algorithm ($N=15$) — IBM Heron r2 (With Twirling + Dynamical Decoupling)
209 jobs across 13 configs (`ibm_fez` 88, `ibm_kingston` 119, `ibm_marrakesh` 2). Ideal continued-fraction success = `0.50`; normalized signal = `(observed - uniform) / (0.50 - uniform)`.
- **$a=7$ (order 4, 1,096–1,167 2Q gates, depth 3,922–4,038):** Uniform noise floor (`-0.036` to `+0.007`, DSR $\le 0.002$).
- **$a=2$ (order 4, 153–225 2Q gates, depth 489–630):** Uniform noise floor (`-0.023` to `+0.044`, DSR $\le 0.002$).
- **$a=4$ (order 2, compiled shallow permutation, 59–115 2Q gates, depth 197–322):** Only family above chance (`0.071–0.395` normalized signal).

### 2.4 Grover, QFT & Phase Estimation Across Providers
- **Grover:** Collapses by **5 qubits** (~517 2Q gates, depth ~1,437) on IBM Heron (`0.04–0.17` chance-corrected) and **4 qubits** (84 pre-routing 2Q gates) on Rigetti `Cepheus-1-108Q` (`0.013` chance-corrected, DSR `0.000`).
- **QFT & Phase Estimation:** Degrade steeply by 10–11q on IBM Heron (`0.02–0.41`) and hit near-zero signal by 5–8q on Rigetti Cepheus.
- **IonQ `Forte-1` (exploratory, $n=10$, 100 shots):** High small-scale fidelity (QFT `SR6` `0.99`, `GHZ10` `0.93`, `RV5-D10` `1.00`; 3q Grover `0.63–0.82`) thanks to all-to-all connectivity, contrasted with 36-qubit scale and high per-shot cost.

---

## 3. Observed Cloud QPU & Error-Management Pricing (No Cost Model)

### 3.1 Observed IBM Quantum RU Usage (2,277 Jobs With RU Reports; 404 Without RU Excluded)
- **Total observed RU:** `75.964 RU` (`4,557.8 s` billed QPU time across 2,277 jobs at 1,024 shots).
- **Published IBM RU rates:** Pay-As-You-Go `\$96/RU` (`\$1.60/s`); Flex `\$72/RU` (`\$1.20/s`, `\$28,800/yr` min); Premium `\$48/RU` (`\$0.80/s`, `\$249,600/yr` min); Open Plan free up to `10 min / 28 days`.
- **Per-job cost observed:**
  - Standard workloads (BV, GHZ, QFT, QPE, Grover, VTP, RV): median **`0.0328–0.0330 RU` (`1.97 s`)** → **`\$3.15/job` PAYG** (`\$1.58` Premium). Actual circuit execution is `~0.27 s` (~86% per-job overhead).
  - Shor ($N=15$, with twirling + DD, 203 RU-reported jobs): median **`0.0350 RU` (`2.10 s`)**, mean `2.29 s`, max `2.83 s` → **`\$3.36–\$4.53/job` PAYG** (`7.736 RU` / **`\$742.64` PAYG total**).
  - Full 2,277-job IBM cohort equivalent: **`\$7,292.55` PAYG** (`\$3,646.28` Premium).

### 3.2 Exact Amazon Braket On-Demand Tariffs (Observed Campaign + Normalized 1,024-Shot Comparison)
Formula: `\$0.30/task + (per-shot rate × shots)`.
- **Rigetti `Cepheus-1-108Q` (`\$0.000425/shot`):**
  - Observed (216 jobs × 1,024 shots): **`\$0.735/job`**, total **`\$158.80`**.
  - At 10,000 shots: **`\$4.55/task`**.
- **IonQ `Forte-1` (`\$0.08000/shot`):**
  - Observed (10 exploratory jobs × 100 shots): **`\$8.30/job`**, total **`\$83.00`**.
  - Normalized to 1,024 shots: **`\$82.22/job`** (**112× Rigetti** per 1,024-shot job; **26× IBM PAYG**).
  - At IonQ's 2,500-shot error-mitigation minimum: **`\$200.30/job`**; at 10,000 shots: **`\$800.30/job`**.

### 3.3 Commercial Error-Management & Managed Functions (Grounded in `context/g_Quantum_Error_Management_in_Practice.pdf` + Public Listings)
- **IBM Qiskit Functions Catalog:** Requires enterprise Flex (`\$28.8k/yr` floor) or Premium (`\$249.6k/yr` floor) plan; consumes RUs across **both quantum and classical orchestration compute**.
- **Q-CTRL Fire Opal / Performance Management (`q-ctrl/performance-management`):** Available via Qiskit Functions (enterprise agreement) or standalone SaaS (AWS Marketplace listings starting around **`\$5,000/month` / `\$60,000/yr`** plus QPU runtime). On `ibm_pittsburgh` (Heron r3, `context/g_Quantum_Error_Management_in_Practice.pdf`), Q-CTRL kept QPU time at `20–29 s` (Sampler, 32,768 shots) and `28 s` vs `20 s` raw (TFIM Estimator, `+8 s`), improving QPE at 30 counting qubits from `0.000%` to `12.69%`—proving suppression helps significantly yet still cannot reach cryptographic depth.
- **Qedma QESEM (`qedma/qesem`):** Enterprise Estimator-only function (does not return sampled bitstrings needed by Shor/QPE); consumed **`211–311 s` per job (`7.5×–11.1×` Q-CTRL's QPU time)** on `ibm_pittsburgh`, demonstrating the steep runtime cost of unbiased mitigation.

### 3.4 Primary Metric Definitions (Aligned With `context/g_Quantum_Error_Management_in_Practice.pdf`, Section 2.2.6)
- **Success Rate ($P_{\text{exact}}$ / $P_{\text{success}}$):** For single-target circuits (QFT `SR`, QPE, BV), $P_{\text{exact}} = C(s^*) / N_{\text{shots}}$, the fraction of shots exactly matching the ideal target bitstring $s^*$ (a single flipped bit disqualifies the shot). For multi-outcome accepted sets (Shor continued-fraction order recovery), $P_{\text{success}} = \sum_{s \in S^*} C(s) / N_{\text{shots}}$. Displayed directly as `Success Rate (%)` on `decay_wall`.
- **Normalized Quantum Signal (used in `shor_n15_reality`):** Because Shor's continued-fraction post-processing recovers the true period by chance for a non-zero fraction $P_{\text{random}}$ of uniformly random $M$-bit outputs (falling from `25%` at $M=3$ to `3.125%` at $M=6$ for order-4 cases) and achieves an ideal noiseless single-shot ceiling of $P_{\text{ideal}} = 50\%$, raw success rate drops with $M$ even when the QPU outputs pure noise. Removing that shrinking baseline gives:
  $$\text{Normalized Signal} = \frac{P_{\text{observed}} - P_{\text{random}}}{P_{\text{ideal}} - P_{\text{random}}}$$
  where `0%` represents pure uniform random guessing regardless of $M$, and `100%` represents an ideal noiseless QPU. Draft paragraph to include in Section 3:
  > *Evaluating Shor's algorithm with raw success rate alone can mislead readers: when an $M$-qubit counting register (total circuit width $M + 4$ qubits for $N=15$) is post-processed with continued fractions, even pure random noise recovers the true period $r$ for a shrinking fraction $P_{\text{random}}$ of bitstrings (25% at $M=3$ down to 3.1% at $M=6$ for order-4 cases), while an ideal noiseless execution succeeds with probability $P_{\text{ideal}} = 50\%$. To separate genuine quantum computation from chance, we report the normalized signal $(P_{\text{observed}} - P_{\text{random}}) / (P_{\text{ideal}} - P_{\text{random}})$, averaged across the IBM Heron r2 processors so that 0% corresponds to uniform random guessing at every register size and 100% corresponds to an ideal noiseless QPU. Across the three tested bases—all executed with gate twirling and dynamical decoupling active—both general order-4 families ($a=2$ with 153–225 transpiled two-qubit gates and $a=7$ with 1,096–1,167 two-qubit gates) sit flat at the 0% random baseline, whereas only the shallow compiled order-2 family ($a=4$, 59–115 two-qubit gates) retains 9%–34% signal.*

---

## 4. Visuals, Tables & Reproducible Script (Semantic Names — No Hardcoded Numbering)

Isolated paper-specific script:
- `papers/quantum-security-ground-truth/scripts/build_qsec_ground_truth_artifacts.py`
  - Outputs strictly to `papers/quantum-security-ground-truth/artifacts/` and `figures/`.
  - Generates (using semantic names so figure/table order can change freely during iteration):
    - `artifacts/empirical_benchmark_summary.{csv,md}` (config-clustered means & 95% bootstrap CIs across 5 QPUs)
    - `artifacts/observed_cloud_pricing.{csv,md}` (observed IBM RU/USD, exact Braket Rigetti/IonQ costs, and middleware tiers)
    - `artifacts/shor_n15_detail.csv`, `artifacts/grover_scaling_detail.csv`, `artifacts/qft_qpe_scaling_detail.csv`, `artifacts/summary_metrics.json`
    - `figures/decay_wall.{pdf,png}`, `figures/shor_n15_reality.{pdf,png}`, `figures/capability_gap_roadmap.{pdf,png}`
- `papers/quantum-security-ground-truth/scripts/build_qsec_security_diagrams.py`
  - Generates Section 2 architecture diagram: `figures/security_infrastructure_map.{pdf,png}` (plain-English M1–M8 risk map).
