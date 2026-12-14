# PhD work plan | December 14, 2026 to January 12, 2027

*Pre-runtime Structural Analysis for Quantum Software Quality*  
Cristian Marquez (c.marquezb@uniandes.edu.co) · Prof. Kelly Garcés (Uniandes) and Prof. Daniel Sierra-Sosa (CUA)

By **Tuesday, January 12**, I plan to send you the full QAQS paper draft and a first draft of the dissertation. In the closing chapter, I’ll explain when a circuit’s structure helps predict the quality of its results and how that changes with the algorithm, problem size and provider.

## 1. Where things stand

- [x] I’ve collected **2,693 IBM runs, 216 Rigetti runs and 10 IonQ runs**. Seven IonQ runs are for training and three for testing.
- [x] I’ve tested the model on unseen circuits. On IBM Kingston, it met the accuracy target for Hellinger fidelity and total variation distance, but fell short for differential success rate (DSR).
- [x] I’ve tested transfer across providers. The model struggled to predict success rates when I left IBM or Rigetti out of training.

### What I’d like to decide with you this week

- [ ] **Could we budget an extra USD 199.20 for IonQ?** Eight of the ten small circuits succeeded on at least 93 of 100 shots. I’d like to see whether the results vary more on larger circuits. At USD 8.30 per 100-shot run, we could add 20 training runs and four new validation runs. I’d defer the four smaller tests and keep their original predictions.
- [ ] **Does the chapter structure below work for you?** I’d use my five first-author papers as the main chapters, put the two co-authored studies in an appendix and leave the representational analysis for later.
- [ ] **Which journal would you suggest for the QAQS paper?** I’d like to cover all four hypotheses in one article, with a separate section on IBM’s billed QPU time.

## 2. How I’ll use the next four weeks

- **Dec 14 to 17** · Check larger circuits offline.
- **Dec 14 to 23** · Draft the methods section.
- **Dec 18 to 23** · Run the IonQ training and validation circuits if feasible.
- **Dec 21 to 27** · Finish the analysis by Dec 27.
- **Dec 26 to Jan 3** · Complete the QAQS paper draft by Jan 3.
- **Jan 4 to 10** · Write the introductions and synthesis.
- **Jan 11 to 12** · Check both drafts and send them on Jan 12.

**Holiday breaks** · Dec 24 to 25 and Dec 31 to Jan 1.

If the new IonQ results aren’t in by **December 23**, I’ll treat IonQ as a pilot and finish the paper with the results we have.

## 3. How the papers fit together

| ID | Paper or chapter | Authorship and status | Role in the thesis |
|---|---|---|---|
| P1 | Systematic mapping study (CIbSE 2025) | First author · Published | Ch. 2 · Research gap and taxonomy (O1) |
| P2 | qWard toolkit (IEEE CHILECON 2025) | First author · Published | Ch. 3 · Measuring the footprint (O1) |
| P3 | Teleportation variant (IEEE Access 2025) | First author · Published | Ch. 4 · Early evidence for H1 |
| P4 | Differential success rate (EPJ Quantum Technology) | First author · Under review | Ch. 5 · Measuring outcomes (O1, O2) |
| P5 | QAQS predictions of quality and billed time | First author · Draft due Jan 3 | Ch. 6 · Tests of H1 to H4 (O1 to O4) |
| C1 | Q-CTRL and Qedma benchmark | Third author · Manuscript | Proposed appendix on error management |
| C2 | Scalability of cryptanalytic algorithms | Fourth author · Manuscript | Proposed appendix on scalability |
| C3 | Representational analysis of success measures | First author · Draft | I suggest deferring this paper |
| S1 | Thesis introduction and closing chapter | Draft due Jan 12 | Chs. 1 and 7 · Answer to the research question |

## 4. My weekly checklist

### Week 1 · Dec 14 to 20 | Prepare the IonQ runs and start writing

- [ ] Select GHZ, BV, QFT, phase estimation, Grover and random circuits of varying depth, aiming for **12 to 36 qubits**.
- [ ] Set aside four new circuits for validation and keep the previously recorded predictions for the smaller tests intact.
- [ ] Extend the offline checks beyond 12 measured bits. Use known analytical outputs where full simulation is impractical.
- [ ] By **Dec 17**, check the gate counts, expected outputs and qWard metrics for each proposed circuit.
- [ ] Start the training runs on **Dec 18** if the checks pass, we have funding and Forte-1 is available.
- [ ] Set up the journal template and start the methods section this week.

**By Dec 20** · I’ll have started the methods section and recorded which IonQ circuits are ready to run.

### Week 2 · Dec 21 to 27 | Finish the analysis

- [ ] Collect the new results and check that each training fold has at least 20 usable runs for the IonQ model.
- [ ] If the IonQ model is ready, save its predictions before submitting the four validation circuits.
- [ ] Run those circuits and report each prediction error along with the uncertainty in the success rate from 100 shots.
- [ ] Apply the **Dec 23 cutoff** and record which runs I used, which I excluded and why.
- [ ] Refit the quality models using only training data. Keep test, validation and exploratory runs out of model selection.
- [ ] Check the IBM billed-time estimates against usage reports. Keep the Braket task fees separate.
- [ ] Prepare tables and figures with 95% confidence intervals by resampling circuit configurations.
- [ ] Update the dashboard and check that its numbers match the tables.

**By Dec 27** · I’ll have the analysis, figures and tables ready for the paper, including any limits on the IonQ results.

### Week 3 · Dec 28 to Jan 3 | Complete the QAQS paper

- [ ] Finish the methods. Explain how I separated earlier datasets, selected the footprint and tested it on unseen circuits, later calibration cycles and new runs with predictions recorded in advance.
- [ ] **H1** · Show which quality measures meet the accuracy target and how much repeated runs vary. Explain the DSR results.
- [ ] **H2** · Test larger circuits within each family. Compare the analytical estimate with and without the learned correction.
- [ ] **H3** · Separate transfer between IBM chips from transfer to a provider left out of training. Compare circuit, calibration and combined inputs where the data allow.
- [ ] **H4** · Compare random circuits, algorithm families and both together. Repeat the comparison with equal training sizes.
- [ ] Report how accurately the model estimated billed QPU time on IBM hardware.
- [ ] Write the introduction and background.
- [ ] Discuss the findings and limitations, then finish the conclusion and abstract.
- [ ] Compile the paper and check the figures, tables and references.

**By Jan 3** · I’ll have a complete PDF draft of the QAQS paper with a conclusion for each hypothesis.

### Week 4 · Jan 4 to 10 | Bring the dissertation together

- [ ] Assemble the dissertation and rewrite Chapter 1 around the research question and what I found.
- [ ] Address the committee’s first comment by comparing our work with studies of quality and cost in cloud computing.
- [ ] For the second, build a table linking the thesis question, objectives (O1–O4) and hypotheses (H1–H4) to the evidence.
- [ ] Introduce each paper in one or two pages covering my contribution, the data and the link to the thesis.
- [ ] Answer the thesis question in the closing chapter. Explain where predictions work, where they fail and why.
- [ ] Document the limits of the evidence and any threats to validity.
- [ ] List the qWard release, DataPort and Zenodo records, dashboard and three undergraduate theses I co-supervised.

**By Jan 10** · I’ll have one dissertation PDF with the paper introductions, supporting material and closing chapter.

### Jan 11 to 12 | Check both drafts and send them for review

- [ ] Verify the numbers, confidence intervals and figures against the analysis in both drafts.
- [ ] Check authorship, venues, DOIs and publication status for every paper.
- [ ] Send both PDFs and links to the results for review on **Tuesday, January 12**.

Would **January 13 to 26** work for feedback before I revise the dissertation for the jury?
