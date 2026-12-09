> **Historical review record (December 6, 2026):** This file documents an earlier manuscript revision before commercial cloud pricing was removed and replaced with execution time reporting on December 9, 2026. It is preserved verbatim for provenance and does not describe the current active manuscript or submission deliverables.

# Review round 1: "Empirical Limits of Cloud Quantum Computing for Software Security"

Reviewed: `main.tex` (13-page PDF, built 2026-12-06), `tables/`, `figures/`, `artifacts/`, `scripts/`, `references.bib`, `context/literature-review-notes.md`, and the raw exports in `experiments/dataset_out/` (2,681 IBM rows plus 226 Braket rows).
Lenses: the `quantum-paper-writing` skill (structure, tone, epistemic rules), the `phd-thesis` skill (data rules, interval rules, leakage), and an adversarial journal-reviewer read.
Nothing in the paper was edited. Each finding has an ID so you can reply "fix C1, M2, skip M5".

---

## 0. Verdict

The measured numbers are solid. The claims built on them are not always supported. I recomputed almost every number from the raw exports and they match (section 1). Remaining risk sits in four places:

1. The headline Shor result (a=2 and a=7 at chance) has no control that rules out a circuit or compilation artifact (C1).
2. The paper says every deterministic task has |S|=1, but the data say phase estimation has |S|=3 and GHZ has |S|=2. Several raw success figures are therefore reported without their guessing floor (C2).
3. The security conclusions mostly come from the literature and Mosca's inequality, not from the benchmark. The title, the word "refute", and the economic-viability sentence overreach, and they contradict the paper's own non-claims (C3).
4. The reproducibility story has loose ends: qWard's stated role, a stale provenance file, and Zenodo metadata (M8).

I would not submit before C1 to C3 are resolved. Most of M1 to M9 are text or table fixes. Only C1 and one optional M-item need new compute.

Open question for you: **which journal?** Nothing in the repo names one. Template, length (13 pages and about 7,800 words including tables and references, against the skill's 6 to 8 page target), reference style, and required declarations all depend on it.

---

## 1. What I verified (no action needed)

Recomputed from `experiments/dataset_out/` and the Braket CSV:

- Job counts: 2,681 IBM (Fez 1,340, Kingston 1,257, Marrakesh 84), 216 Rigetti, 10 IonQ, 2,907 total. Shots: 1,024 everywhere except IonQ (100).
- Submission windows (Table 1), configuration counts (215, 211, 42, 82, 10), and the software versions in Table 2 (Qiskit 2.4.1 and 2.6.2, Runtime 0.47, 0.51, 0.52, qWard 0.28.2, 0.29.1, 0.30.0, opt level 3, seed 11).
- Twirling and dynamical decoupling: exactly the 209 Shor jobs have both on, and all 2,472 others have both off. Shor splits 60 / 81 / 68 across a=2 / 4 / 7.
- Calibration medians (2q error 0.186, 0.138, 0.165%; readout 0.537 to 0.830%; T1 149 to 253 µs).
- Cost: 2,277 jobs with RU data, 75.964 RU, 4,557.8 s, US$7,292.55 at US$96/RU, median 1.972 s and US$3.15. Shor subset: 203 jobs, 464.2 s, US$742.64, median US$3.36. Rigetti US$158.80, IonQ US$83.00. The ratios 112x and 26x are right.
- Every number quoted in Section 4: QFT round-trip IBM 95.5 / 52.8 / 9.0%, Rigetti 91.3 / 1.15 / 0.44%, min-max envelopes 12 to 46% at 8q and 2 to 22% at 10q, phase estimation 96.0 and 27.8%, Grover 5q 9.6 / 19.3 / 6.9%, Rigetti Grover 4q 10.4%, and Table 4, Table 5, Table 6, the Shor ranges (-3.6 to +4.4 for a=2,7; 7.1 to 39.5 for a=4), and gate and depth ranges.
- Bibliography: 57 cited keys equal 57 entries, with none missing or unused. All DOIs resolve (HTTP 200, 202, or 403; the 403s are publisher bot-blocks, and none returned 404). Spot-checked live: Häner et al. (arXiv 2609.05625: 19,397 qubits, about 25.7 days, 63% success), the companion benchmark (arXiv 2608.05202: 7.5 to 11.1x), and RFC 10024. All match the text.
- LaTeX log: no undefined references and no overfull boxes. Only underfull-hbox warnings remain.
- No leakage issue under the thesis rules: the paper trains nothing, and the README states zero QAQS models.

**Not verified.** (a) Live vendor pages (IBM US$96/RU, Braket Rigetti US$0.000425/shot, IonQ US$0.08/shot, Q-CTRL RU tiers). I did not fetch them, and the paper cites them as verified 2026-12-05. (b) Whether each of the 57 references supports the sentence it is attached to (see M9).

---

## 2. Critical (resolve before submission)

### C1. The Shor a=2 / a=7 "no signal" result has no control for a circuit or compilation artifact (resolved)
**Where:** Abstract, 4.2, Table 6, Conclusions.
**Evidence from the data:**
- `SHOR-N15-A2-M3` has 153 two-qubit gates and depth about 490 on Fez, and it gives uniform output (signal 0.044, Hellinger 0.52, and 0.50 is exactly what a uniform output scores).
- On the same chips, Grover 4q (113 two-qubit gates, depth about 450) keeps 38 to 60% chance-corrected success.
- QFT-SR at 6q (92 gates, depth about 246) keeps 50 to 70%.
- With a median 2q error of 0.14 to 0.19%, 153 gates alone predict roughly 70% survival, not zero.

So a=2 at chance is much worse than comparable depth elsewhere. A reviewer will ask whether this reflects hardware or a mismatch between the circuit, the success labelling, and the continued-fraction post-processing. `docs/shor_growth_campaign_evaluation.md` lists "validate noiseless references/success labels" as a checklist item, but the paper reports no such validation.
**Resolved 2026-12-06 (hardware result, now in the paper):** 12 further Shor jobs on `ibm_kingston` varied twirling and dynamical decoupling. They are part of the corpus (2,919 jobs) and drive Table 6, Figure 3 and the Results, Discussion and Conclusions text. a=2 M3 gives 72.1% signal with both options off (4 jobs), 69.3% with DD only, 43.8% with twirling only, and -2.1% with both on (11 jobs, 2 new). a=4 M3 gives 91.0% off against 25.5% on. So the near-zero a=2 result is a property of the execution settings and not of the circuit, labels or chip. The old wording "even with twirling and dynamical decoupling" was backwards and is removed. Simulations (`docs/shor_sim_check.md`) showed the circuits and labels are correct and that calibration noise alone predicts about 0.76 for a=2, consistent with the unsuppressed hardware result. Remaining limits, stated in Limitations: one chip, one day, two circuits, two to four jobs per protocol, a=7 and wider M not run without suppression, and twirling-on jobs also use the server-side sampler path.
**Original suggested fix (needs no QPU):** report a noiseless Aer simulation of the exact transpiled a=2 and a=7 circuits (expect p_I = 0.5), and a noisy `FakeFez` simulation at the same gate count (expect a small positive signal if the hardware result is real physics). State both in 3.2 or 4.2. If the noisy simulation predicts a clear signal that hardware lacks, say so plainly and diagnose it. If it predicts about zero, the claim is strengthened a lot.
**Optional (done):** the unsuppressed a=2 M3 cohort ran as part of the 12 jobs. M1 (Figure 2A mixing protocols) is partly addressed because Figure 3 now separates the protocols; Figure 2A still averages only standard-protocol Shor runs.

### C2. Success-set and guessing-floor errors
**Where:** 3.2 (text under Eq. 1), 4.1, Figure 2A, Table 4, Table 6.
**Facts from the export (`g.success_set_size`):** QFT-SR is 1, phase estimation is 3, GHZ is 2, Grover is 1 to 4, Shor is 1 to 3. The text says "|S| = 1 (QFT SR, phase estimation, GHZ, Bernstein-Vazirani)". That is wrong for phase estimation and GHZ.
**Consequences:**
- Phase estimation at 3 qubits has 2 measured bits and accepts 3 of 4 outcomes, so its guessing floor is 75%. The reported "96.0% at 3 qubits" is only 21 points above guessing. Your own artifact `qft_qpe_scaling_detail.csv` already holds the chance-corrected value (0.81), but the paper quotes the raw one.
- Grover floors range from 25% at 2q to 3% at 5q. Table 4 averages raw Grover success across 2 to 5 qubits (58.2%) and compares it with GHZ (2 to 20 qubits) and Bernstein-Vazirani (3 to 15). These cohorts have different widths and different floors, so "Grover is worse than shallow controls" is partly a width-mix and floor effect.
- The paper's own rule ("scope every result", Section 3 of the skill) says to report floors.
**Suggested fix:** correct the |S| sentence. Report p_U (or the chance-corrected value) beside every raw percentage in 4.1, or switch the headline numbers to chance-corrected success. Either compare cohorts at matched widths in Table 4, or add a width column to the text and say the cohort means are not comparable across rows.

### C3. The conclusions go beyond what the data show
**Where:** Title, Intro, 5.1, Conclusions.
- Title: "Empirical Limits of Cloud Quantum Computing for Software Security". The experiments are a small-circuit benchmark. Everything about software security comes from the literature and the M1 to M8 decomposition.
- 5.1: "these measurements refute panic-driven claims that current cloud hardware threatens live authentication...". Nobody claims 10-qubit circuits threaten TLS, so this is a straw man. The same paragraph says a few lines later that small-circuit failure "supplies no numerical value for Z", so the data do not bear on Mosca's inequality.
- Conclusions: "neither raw cloud access nor commercial error management approaches an economically viable cryptographic attack" (4.3), and "no economically or physically viable quantum attack ... has been demonstrated". The first contradicts the Intro non-claim "we do not ... extrapolate fault-tolerant attack costs from noisy-circuit measurements". The second is true but trivial, and it is a new claim in a conclusions section that should add none.
- The migration recommendations (inventory, hybrid ML-KEM for M1/M2/M5, staged rollout) follow from Mosca and the cited migration literature, not from the benchmark.
**Suggested fix (pick one):** (a) keep the title and reframe the abstract and Intro honestly: "benchmark of current cloud QPUs plus a literature-based migration analysis, with the benchmark used only to bound present-day threat"; (b) retitle to something closer to the data (for example, "Cross-Provider Benchmarking of Order-Finding Building Blocks on Cloud Quantum Processors, and Implications for Cryptographic Migration"). Either way: drop "refute", drop or soften the economic-viability sentence, and move the trivial sentence out of the conclusions.

---

## 3. Major

### M1. Figure 2A mixes families run under different protocols
Shor (twirling and DD on) and QFT/phase estimation (both off) share axes, and the caption does not say so. The text acknowledges the confound only in 3.1 and 5.x. Figure 2A also plots raw Shor success, which at 10 qubits (3.0%) sits on its own floor (3.1%).
**Fix:** add a caption sentence and mark Shor lines visually, or plot Shor as normalized signal on a second panel. Add floor markers.

### M2. "0% = uniform" is not the right null for hardware noise
Relaxation biases output toward all zeros, and the all-zero string fails continued-fraction recovery, so a noisy device can sit below the uniform baseline. That is probably why some intervals are significantly negative (Fez a=7 M6: [-1.0, -0.4]; Kingston a=7 M3 mean -3.6%, interval [-6.4, -0.35]). 4.2 hedges ("prevent asserting formal statistical equivalence") but the physical reading is more specific. Mention the biased-null explanation and tie it to the noisy-simulation control in C1.

### M3. Interval semantics and cohort selection
- Table 4 intervals bootstrap over a designed grid of configurations spanning many widths. The spread mostly reflects the width mix, not sampling variability, so "95% interval" overstates what the interval means. Rigetti Grover has only 12 configurations, with 2 to 4 jobs each. Config-level means ignore job counts.
- Shor intervals (Table 5) are percentile bootstraps over 6 jobs, which is low for that method. Say so, or use a small-sample method.
- Table 4 shows 6 of 34 cohorts under the caption "complete workload cohorts". The criterion is not stated. The omissions matter: Rigetti GHZ (45.8%) and Bernstein-Vazirani (47.2%) are far below IBM (81.8 and 76.4), and IonQ GHZ is 95.5%. A reviewer can read the selection as favourable. Table 5 shows 6 of 28 Shor rows.
**Fix:** state the selection rule, put the full cohort table (`empirical_benchmark_summary.csv`) and full Shor table (`shor_n15_detail.csv`) in a supplementary table or appendix, and rename the caption.

### M4. Cross-provider comparisons are not like for like
- Abstract: IBM goes to 10 qubits, Rigetti to 8. At 8 qubits IBM is 25.5%. Quote same-width pairs.
- Table 6 reports "84 to 517 two-qubit gates" mixing Rigetti submitted counts (pre-adapter) with IBM post-transpile counts. Section 3.1 says these are not interchangeable.
- The IBM mean in Figure 2 and 4.1 changes composition across widths: Marrakesh contributes only at 2, 8, and 10 qubits (and at M3 in Figure 3, where its 2-job 38.0% moves the a=4 M3 mean from 31.5 to 33.7).
- IBM data are Oct 29 to Nov 23 and Rigetti Nov 25 to Dec 1 (calibration drift is not modeled). The IBM chip-to-chip spread is partly time.
- IonQ: 3 jobs at 100 shots, and the abstract still reports them. The caveat is in 4.1, not the abstract.
**Fix:** same-width tables, a per-chip breakdown of Figure 2, and an abstract caveat for IonQ.

### M5. Economic section
- "Audit observed billing" (Intro) and the artifact name `observed_cloud_pricing` overstate. Every dollar figure is tariff arithmetic (`g.estimated_usd` for Braket). Use AWS Cost Explorer actuals for the 226 Braket jobs if available, or drop "observed".
- The 404 jobs without RU are omitted. They do carry whole-second data (`g.quantum_seconds`, 816 s total). At US$1.60/s that is about US$1,306, roughly 18% on top of US$7,292.55. Include it as a labelled estimate or state the size of the omission.
- The artifact `observed_cloud_pricing.md` lists annual commitments (IBM Flex floor about US$28.8k/yr, Premium about US$249.6k/yr; Q-CTRL AWS Marketplace about US$5k/month). The paper quotes only the cheaper per-RU rates (US$48 and US$72) and says commitments are "additional". Those floors are the real access cost behind those rates and strengthen your point.
- The IonQ US$82.22 is a hypothetical 1,024-shot normalization. The abstract does not say so.
- Table 7 cites `ibm2026functions` while the text cites `qctrl2026performance` for the same RU numbers. Make consistent.
- Re-verify Braket Rigetti US$0.000425/shot and the Q-CTRL tiers against archived pages (Wayback or PDF) at submission time.

### M6. The fault-tolerant comparison is selective
- Table 6 and 5.3 cite only the trapped-ion ECC estimate (about 26 days), the slowest design. Your own literature notes (Q1) record a 2026 superconducting ECC-256 estimate of under 500,000 physical qubits in minutes (Babbush et al.). It is not in `references.bib`. Since the benchmark is on superconducting hardware, omitting it looks like cherry-picking and weakens the "capability gap" paragraph.
- Table 6 drops the 63% success probability and the logical-qubit count (about 1,450) for the ECC row, and the rows mix RSA and ECC.
- Not in the paper: NIST IR 8547 deprecation dates (RSA/ECC 2030/2035), CNSA 2.0 timelines, and the HQC selection and FN-DSA (FIPS 206) status. NIST's timelines are the strongest external anchor for the migration argument (X + Y > Z). Check whether you want them.

### M7. The M1 to M8 decomposition has no stated source
Section 2.1 presents it as "a representative production software system". No system, survey, or taxonomy is cited or described. A reviewer will ask who chose the modules, on what basis, and whether they cover the cases the paper's recommendations depend on. Add a sentence on provenance (your own synthesis from the cited migration literature is fine if said plainly).
Internal inconsistencies:
- Table 1 and 2.1 mark M1, M2, and M5 as capture-today exposure, but Figure 1 colours M5 as "trust infrastructure migration".
- In Figure 1, the dashed arrow from M4 stops short and points at empty space under M2.

### M8. Reproducibility claims
- 3.1 says the pinned qWard 1.0.0 is used "to regenerate all manuscript tables, figures, and provenance hashes". The scripts do not import qWard. They read the CSV exports with pandas, and `prepare_manuscript.py` only records the package version. Table 2's "qWard (offline reproduction)" row and the 25-model validation record in `manuscript_provenance.json` add nothing for a reader and invite questions. Either drop them, or state that qWard was used only at data-collection time.
- `manuscript_provenance.json` is stale: it says 51 cited sources (paper has 57) and lists submission files that do not exist (`Bib.bib`, `manuscript-references.bib`). The README says 57. Regenerate it.
- Zenodo concept DOI 10.5281/zenodo.24486377: the record is typed software, authors are "Thecap" and "Daniel Sierra-Sosa" (Cristian Marquez is missing and the GitHub alias is used), the description is GitHub release notes (PR titles), and the 1.0.0 release is dated 2026-12-01, before the manuscript. The provenance file already notes that revisions need a later release. Add a `.zenodo.json` with the correct authors, cut a release that includes the submitted manuscript, and confirm the archive contains the exact files listed in `input_sha256`.
- The text cites the 2025 CHILECON paper for "qWard 1.0.0". Cite the software DOI (10.5281/zenodo.18773712) for the version and the paper for the method.
- The Data Availability paragraph should name the release tag or commit that reproduces the tables.

### M9. Citation support has not been checked claim by claim
The literature notes were compiled with Elicit summaries (AI-assisted). I confirmed that the DOIs resolve and that four sources match their stated numbers, but I did not read each of the 57 papers against the sentence that cites it. Do a pass on the numeric or specific claims: Chrome's Kyber to ML-KEM transition, the SHA-2/SHA-3 Grover cost cites, the EV-charging inventory cite, the sampling-overhead bounds, and Q-CTRL RU scaling by "mapped active qubits and two-qubit depth". Several 2026 sources are preprints or very recent; label preprints as preprints in the text where claims depend on them (already done for the three resource estimates).

---

## 4. Minor

- **m1 Abstract.** About 215 words (inside the 150 to 250 range). Fix the same-width and IonQ caveats (M4, M5).
- **m2 Declarations.** Missing: Funding, Author Contributions, and (for most journals) an AI-assistance disclosure. `Competing Interests` is good. Consider a one-line note on the advisor and co-author relationship between the thesis campaigns and this paper (the companion benchmark lists Garcés and Garcia-Zapirain; this paper does not). That is your call.
- **m3 Figure 2B.** IBM QFT-SR has no width-9 point, yet the line passes through 9. The caption says lines "do not interpolate untested sizes". Either use markers or fix the caption.
- **m4 Figure 3.** No intervals, unlike the paper's own interval discipline. Add them, or say the figure is descriptive.
- **m5 Table 2.** "Shots/job" for IonQ is 100; consider a footnote that this is why IonQ cost per task is so high (shot budget is not matched).
- **m6 Conclusions.** The skill says no new claims. See C3.
- **m7 Bibliography.** `nccoe2026migration` and `owasp2026cbom` are `year = {n.d.}` with 2026 keys. The OWASP entry points to cyclonedx.org. Vendor pages are "accessed Dec 5, 2026"; archive them.
- **m8 `\date`.** Hard-coded to December 5, 2026. Use `\today` or the submission date.
- **m9 Companion benchmark.** The 7.5 to 11.1x QPU-time factor is for Estimator jobs on `ibm_pittsburgh` (Heron r3), not Heron r2. Say "Estimator" in 4.3 so it is not read as general.
- **m10 Acronyms.** NISQ is never spelled out (only in the Table 6 caption and label). `SR` is an internal config prefix used in prose and in the Figure 2 legend (skill: no opaque shorthand). ECDHE and SHA are not expanded in Table 1.

---

## 5. Style (against the `quantum-paper-writing` skill and your paper rules)

- **Missing "Scope of claims".** The skill's Discussion structure is 5.1 Practical implications, 5.2 Scope of claims, 5.3 Limitations. The paper has Limitations but no subsection that says what the data support and do not support. This is the natural place to repair C3.
- **Tense.** Observed campaign outcomes are mostly in present tense ("falls", "drops", "retains", "records"). The skill wants simple past for completed hardware runs and present only for what tables and figures show.
- **Tone.** "panic-driven claims", "refute", "misrepresents hardware readiness" (this last one reads as an accusation at unnamed prior authors), "sharp collapse", "steeply", "markedly". Attribute public hype neutrally and soften accusations.
- **Hyphen compounds** (your standing rule against word1-word2 stacks): `inventory-driven` (2), `panic-driven`, `capture-today`, `shot-intensive`, `fixed-instance` (3), `fixed-modulus`, `single-job` (2), `small-modulus`, `cross-stack`, `long-term` (2), `polynomial-time`, `low-level`. Several are legitimate; `capture-today`, `shot-intensive`, `panic-driven`, and `inventory-driven` are the ones to rewrite.
- **Em dashes.** About 15 lines use them for asides. Fine in moderation; thin them where a comma or period works.
- **Length.** About 7,800 words in the PDF (including tables and references) against the 4,000 to 5,500 target. Section 2.1 and the 5.1 to 5.3 prose are the best places to cut if the journal has a limit.
- **Good as is:** standard IMRaD headings, the non-claims paragraph and roadmap sentence in the Intro, reporting of negative and floor results, the 3.1 disclosure of the protocol difference, and the Limitations section.

---

## 6. Suggested order of work

1. **C1** noiseless and noisy simulation of the a=2 and a=7 circuits (offline, small). Decide on the optional unsuppressed QPU control.
2. **C2** fix the |S| sentence, add floors and chance-corrected values, rework Table 4 comparisons.
3. **C3** retitle or reframe, rewrite 5.1 and the conclusions, add "Scope of claims".
4. **M3, M4, M1** table and figure changes (supplementary full tables, same-width comparisons, protocol marking).
5. **M5, M6** economics and fault-tolerant selection fixes; re-verify vendor prices.
6. **M7, M8, M9** decomposition provenance, qWard wording, provenance JSON, Zenodo release, citation spot-check.
7. Minor and style items last, after the journal and its template are known.

## 7. Decisions I need from you

- [ ] Target journal and template (drives length, style, declarations).
- [ ] C3: keep the title and reframe, or retitle?
- [ ] C1: noisy and noiseless simulation only, or also an unsuppressed QPU control (I will not submit QPU jobs unless you ask)?
- [ ] M5: include the 404 older jobs as a labelled estimate? Pull AWS Cost Explorer actuals?
- [ ] M6: add Babbush et al. (superconducting ECC) and NIST IR 8547 dates?
- [ ] M8: drop the qWard offline-reproduction row, or keep it with a corrected description?
- [ ] Should I apply any of these edits (I can make local edits and leave them staged, with a ready commit message, per your git rules)?
