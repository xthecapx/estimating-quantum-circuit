# Quantum Security Ground Truth: Paper Context & Master Brief

**Folder:** `papers/quantum-security-ground-truth/`  
**Updated:** 2026-12-04  
**Status:** Brainstorming & planning (fast-track short article; strictly empirical benchmarking + economics + security architecture — **no ML prediction models and no QAQS framework**)  
**Primary Author Context:** Cristian Marquez Barrios (empirical multi-provider QPU corpus in `estimating-quantum-circuit`)

---

## 1. Core Thesis & Motivation

Public and executive discourse around quantum computing and cybersecurity is polarized into two engineering failures:

1. **Unbounded hype ("quantum breaks the internet tomorrow")**, driven by equating nominal physical qubit counts (156 qubits on IBM Heron, 108 qubits on Rigetti Cepheus, high-fidelity trapped-ion systems from IonQ) with cryptographically relevant capability. This leads organizations to misallocate security budgets or rush brittle, uncoordinated cryptographic replacements.
2. **Complacency ("current QPUs cannot even factor 15 reliably, so PQC can wait")**, which ignores Mosca's Inequality ($X + Y > Z$), Harvest-Now-Decrypt-Later (HNDL) exposure on long-lived data, multi-year enterprise PKI/HSM migration lead times, and finalized NIST Post-Quantum Cryptography standards (FIPS 203, 204, 205).

**This short article treats quantum computing as a concrete security threat vector** and grounds the discussion in four verifiable pillars—with **zero speculative forecasting models**:

1. **Real Software Security Infrastructure (Module-Level Risk Map):** Decompose a modern software stack into eight security modules (M1–M8) to identify which modules face immediate HNDL exposure, which carry long migration lead times, and which are unaffected.
2. **Empirical QPU Ground Truth via Decay Benchmarking:** Report first-hand measurements from **2,907 completed QPU jobs** across **three commercial providers and five processors** (IBM Heron r2: `ibm_fez`, `ibm_kingston`, `ibm_marrakesh`; Rigetti `Cepheus-1-108Q`; IonQ `Forte-1` exploratory contrast), using algorithm-by-algorithm **decay profiles** to show exactly what today's hardware can and cannot run.
3. **Real Cloud QPU & Middleware Economics:** Quantify actual execution pricing today—observed IBM Resource Unit (RU) billing across our jobs, Amazon Braket per-task/per-shot tariffs (Rigetti vs. IonQ), and commercial error-management layers (**IBM Qiskit Functions**, **Q-CTRL Fire Opal**, **Qedma QESEM**)—evaluating quantum as an economic attack vector alongside physical capability.
4. **Public Vendor Roadmaps, Bounded PQC Overview & Infrastructure Hardening Plan:** Compare IBM, Rigetti, and IonQ public roadmaps against fault-tolerant cryptanalytic thresholds, provide one concise non-mathematical PQC standards overview, and define a sequenced checklist to harden real software infrastructure.

---

## 2. Target Format & Fast-Track Publication Strategy

Because the topic is timely and the empirical dataset is already collected and validated, the recommended strategy is **dual-track rapid publication**:

1. **Immediate Preprint Timestamp (Week 2–3):** Release on **arXiv** (`cs.CR` primary, `quant-ph` and `cs.SE` cross-list) with reproducible analysis scripts and Zenodo data citation (`10.5281/zenodo.24486377`).
2. **Fast-Track Peer-Reviewed Short Article Target (pick one before drafting):**
   - **Option A — *IEEE Security & Privacy* (Feature / Practice article, ~4,000–5,500 words, 6–8 pages):** Strongest fit for software security infrastructure + quantum threat-vector benchmarking + cloud pricing + PQC hardening plan.
   - **Option B — *IEEE Software* (Practitioner/Research Feature, ~3,500–4,500 words):** Best fit if emphasizing software architecture decomposition and crypto-agility engineering.
   - **Option C — *Communications of the ACM* (Contributed Article / Viewpoint, ~3,500–5,000 words) or *IEEE Computer*:** Broad computing/systems audience.
   - **Option D — *IEEE Access* (Short/Regular Article) or *EPJ Quantum Technology* (Perspective/Short Report):** Fast open-access peer review.

---

## 3. Working Titles

Tracked in `title.md` (pending final selection with advisor). Current frontrunners (short, colon-free):

1. **Empirical Limits of Current QPUs Against Software Cryptography**
2. **Separating Quantum Hype from Real Software Security Risk**

---

## 4. Scientific Integrity & Scope Guardrails

These rules are mandatory throughout drafting, data analysis, and citation:

1. **Strictly empirical — NO QAQS, NO ML prediction models:** Do not mention QAQS, do not include quality-prediction or cost-prediction models, and do not cite `report/ml_estimation/` verdicts. Keep this paper cleanly separated from the thesis modeling papers. Use **empirical decay benchmarks** and **observed/published cloud pricing** only.
2. **No pooling of legacy data:** All primary empirical claims come from the regenerated multi-provider corpus (`experiments/dataset_out/`, 2,681 IBM Heron r2 jobs; `experiments/dataset_out/braket-repetitions-v1/dataset.csv`, 226 Braket jobs = **2,907 total jobs**). Older IBM Sherbrooke / Brisbane / Rigetti Ankaa-3 datasets may only be cited as *prior published evidence* via their DOIs, never pooled into new tables or figures.
3. **Scope and uncertainty on every claim:** Report backend, cohort role, sample size (configurations and jobs), and 95% configuration-clustered bootstrap intervals—never bare point estimates or job-level p-values that ignore repeated runs.
4. **Honest confounder disclosure:**
   - Shor ($N=15$) ran **with gate twirling and dynamical decoupling enabled** on IBM Heron r2. State this explicitly: even *with* error suppression active, $a=2$ and $a=7$ sit at the uniform-noise floor.
   - IonQ `Forte-1` has **10 exploratory jobs (100 shots each)** in the exported Braket cohort. Present it strictly as a small-sample architectural and pricing contrast, never as a statistical scaling study.
   - Shor's $M$-sweep varies counting qubits ($M \in \{2..6\}$) at fixed $N=15$; never describe it as factoring progressively larger integers.
   - Commercial middleware pricing (Qiskit Functions enterprise plans, Q-CTRL Fire Opal marketplace tiers) must be verified against official public pricing pages at submission time and clearly labeled with access date.
5. **Accurate status of author's prior work:**
   - Cite CIbSE 2025, IEEE CHILECON 2025 (qWard), IEEE Access 2025 (vTP), and IEEE DataPort 2025/2026 datasets with verified DOIs.
   - Cite the DSR paper strictly as **"under review"** (never "accepted" or "published").
   - Do **not** cite the unpublished representational-analysis draft (`on-limitation-metrics`) unless public/submitted before finalization.
6. **Zero new paid QPU runs required:** All empirical evidence comes from existing, already-recovered local datasets.
7. **Bounded PQC scope:** Do not explain lattice/code/hash cryptographic internals. Keep PQC to one concise orientation section covering NIST standards, timelines, and software-engineering impacts.
8. **Clean, minimal visual design rule:** Plots show the empirical trend cleanly (color-coded lines, minimal or no point markers, consistent visual grammar across curves, no crowded floating explanation boxes). Detailed interpretation, caveats, and exact numeric breakdowns live in the accompanying prose, caption, and tables—never inside the plot canvas. Use the complete multi-chip IBM Heron r2 dataset (mean values across `ibm_fez`, `ibm_kingston`, `ibm_marrakesh`) rather than cherry-picking a single chip.
9. **Plain-English writing rule (minimal acronyms):** Avoid opaque contractions like `HNDL`, `CRQC`, `AuthZ`, `DEK`, or `TDE` in visuals and prose—write out plain phrases ("capture today, decrypt later", "cryptographically relevant quantum computer") unless an acronym is universally standard (`RSA`, `AES`, `TLS`, `QPU`, `PQC`, `QFT`) and defined on first use. Never create a diagram that is just text boxes belonging in a paragraph.
10. **Standard community-of-practice writing style (`skills/quantum-paper-writing/SKILL.md`):** Follow the IMRaD structure (`Abstract`, `1 Introduction`, `2 Background`, `3 Materials and Methods`, `4 Results`, `5 Discussion`, `6 Conclusions and Future Work`, `Declarations`) and English academic grammar patterns distilled from the exemplar papers in `context/g_*.pdf`. Do not use creative, playful, or magazine-style section titles.

---

## 5. Folder Structure

| File | Purpose |
|---|---|
| `README.md` | This master brief: core thesis, venue options, and integrity guardrails |
| `skills/quantum-paper-writing/SKILL.md` | Reusable academic writing-style skill distilled from `context/g_*.pdf` (standard section taxonomy, grammar patterns, anti-hype discipline) |
| `title.md` | Working title shortlist (pending advisor decision) and colon-free candidates |
| `outline-and-plan.md` | Section-by-section blueprint (~4,500–5,500 words), software security module map, pricing analysis, and sprint schedule |
| `data-plan.md` | Exact mapping of the 2,907-job repository dataset, decay reports, and observed IBM/Braket/middleware pricing to figures and tables |
| `roadmaps-fact-sheet.md` | Verified Dec 2026 baseline of IBM, Rigetti, and IonQ public roadmaps vs. FTQC cryptanalysis thresholds |
| `references-plan.md` | Elicit.com and multi-model bibliography search strategy, bucketed queries, and verified DOIs |
| `claim-evidence-matrix.md` | Claim-to-source verification tracker |
| `scripts/build_qsec_ground_truth_artifacts.py` | Isolated script generating empirical tables, pricing audits, and data plots (`decay_wall`, `shor_n15_reality`, `capability_gap_roadmap`) |
| `scripts/build_qsec_security_diagrams.py` | Isolated script generating the Section 2 architecture diagram (`security_infrastructure_map`) |
