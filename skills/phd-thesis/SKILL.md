---
name: phd-thesis
description: Research context for Cristian Marquez's PhD thesis on QAQS (Quality-Aware Quantum Software), which predicts a quantum circuit's execution quality and billed cost from pre-runtime metrics. Covers the hypotheses H1–H4, prior papers (CIbSE mapping study, qWard/CHILECON, vTP/IEEE Access, DSR, representational analysis), the sibling repositories, the regenerated latest-chip IBM dataset and how to load it, the QWARD library, the QAQS model pipeline, and the dashboard. Use whenever a task touches the thesis, its data, its dashboard, QWARD metrics used by the thesis, or writing that draws on earlier thesis work. Use it even when the user names only a piece, such as "the footprint", "DSR", "Kingston data", "validation-v1", or "the Findings tab".
---

# PhD thesis: QAQS

This skill is the entry point for any session working on the thesis. It is written for any coding agent (Claude Code, Codex, Antigravity), so it uses plain paths and shell commands only.

## Thesis in one paragraph

**Pre-runtime Structural Analysis for Quantum Software Quality** (Universidad de los Andes, PhD; advisor Kelly Garcés, co-advisor Daniel Sierra-Sosa, Catholic University of America). The central question is whether a compact *circuit footprint* of pre-runtime metrics, computed by QWARD on the transpiled circuit, predicts execution quality (success rate, DSR, Hellinger fidelity, TVD) on real QPUs. A second model predicts billed QPU time. The framework is **QAQS**, and the methodology follows Fenton & Bieman's Goal-Based Measurement Framework with GQM.

| ID | Hypothesis | How it is tested now |
|---|---|---|
| H1 | The footprint predicts execution quality | Unseen-circuit validation; PASS requires the whole 95% CI to be at or above R² 0.80 |
| H2 | Models generalize to unseen configurations in the same paradigm | Scaling extrapolation, leave-algorithm-out, prospective `extrapolation` group |
| H3 | One footprint model transfers across providers | Compare circuit, calibration and mixed inputs where available. Separate transfer between chips from withholding IBM or Rigetti. |
| H4 | Paradigm circuits add signal beyond random-volumetric circuits | RV-only vs paradigm-only vs combined, with size-matched control and paired differences |

Paradigms: Fourier (QFT, phase estimation), Oracle (Grover, Bernstein–Vazirani), Entanglement (vTP, GHZ). Random volumetric is the H4 control. Shor is included for growth studies.

## Where things are

All repositories are siblings under `~/Documents/code/`. In this skill, `THESIS` means `estimating-quantum-circuit/`, the repository this skill lives in.

| Repository | Role | Read first |
|---|---|---|
| `estimating-quantum-circuit` | **Active.** Current data collection, regenerated dataset, QAQS models, reports, dashboard | `README.md`, `docs/EXPERIMENTS.md` |
| `qiskit-qward` | QWARD library: metrics, algorithms, `qward.qaqs` inference. Holds older paper data | `CLAUDE.md`, `AGENTS.md` |
| `dsr-quantum-validation` | DSR paper artifact (Zenodo 0.1.0); paper under review at EPJ Quantum Technology | `README.md`, `KNOWN_ISSUES.md` |
| `on-limitation-metrics` | Representational-analysis paper on success measures (EPJ QT target) | `HANDOFF.md`, `AGENTS.md`, `EXPERIMENTS.md` |
| `Quantum_Benchmark_26` | Co-authored cross-stack error-management benchmark (Sierra-Sosa et al.); outside the QAQS hypotheses | `main.tex` |

Load references on demand:

- `references/research-map.md`: hypotheses, objectives, publications with DOIs, and the evidence each one already establishes. Read before writing anything that cites earlier work.
- `references/data.md`: the dataset, column groups, campaign roles, joins, and the rule for old data. Read before any data analysis.
- `references/pipeline.md`: commands to collect, export, model, validate, and score cost, and the validation names to use.
- `references/dashboard.md`: dashboard tabs, build flow, data snapshots, and checks.
- `references/libraries.md`: QWARD modules, the `qward.qaqs` inference API, and environment setup.
- `references/rules.md`: integrity and workflow rules. **Read it before changing data, models, or git state.**

## Live state, not remembered state

Numbers in these references are a snapshot dated in each file. Before quoting a count or score, regenerate it:

```sh
cd ~/Documents/code/estimating-quantum-circuit
.venv/bin/python skills/phd-thesis/scripts/data_summary.py   # jobs per chip/algorithm/campaign/role
sed -n 1,40p report/ml_estimation/multi_provider/report.md    # current model verdicts
git log --oneline -10                                         # what changed recently
```

The report and dashboard snapshots are regenerated from the export, so they win over this skill when they disagree. Note the disagreement and update the reference file.

## Default workflow

1. Identify which repository owns the task, using the table above. Read that repository's own `AGENTS.md`, `CLAUDE.md`, or `HANDOFF.md`, which override this skill on local conventions.
2. For data or model work, read `references/data.md` and `references/rules.md`, then run `data_summary.py`.
3. For writing, read `references/research-map.md`. Use the thesis validation names: *unseen-circuit validation*, *calibration-cycle validation*, *prospective validation*.
4. Report results with their scope (chip, campaign role, target, validation type) and their interval, not as bare point estimates. Repeated runs of one configuration are not independent, so resample configurations rather than jobs.
5. Publication status matters in writing: the DSR paper is under review with no decision, and the representational-analysis paper is an unpublished draft. Never call either accepted or published.

## Install and maintain

The canonical copy is `estimating-quantum-circuit/skills/phd-thesis/`. Run `sh skills/phd-thesis/scripts/install.sh` to symlink it into `~/.claude/skills`, `~/.codex/skills`, and `~/.gemini/config/skills` (Antigravity). Any other agent can read this file directly. When a fact changes (new chip, provider, campaign, verdict, paper status), update the matching reference file and its snapshot date in the same change.

## Current status (snapshot 2026-12-19)

- The final QAQS paper in `papers/h2-h3/main.tex` covers H1 through H4 together. The dissertation in `report/thesis/compendium/main.tex` introduces each of four articles. See the research map for the distinction.
- Use `report/ml_estimation/multi_provider/` for the unified IBM, Rigetti, and IonQ analysis (`Forte-Enterprise-1` 25-job training replacing the old `Forte-1` pilot; `Forte-1` 10 jobs reserved as unseen within-provider transfer chip alongside `ibm_marrakesh`) and `report/ml_estimation/prospective/` for the frozen IBM predictions.
- For H1, Kingston meets the unseen-circuit CV criterion for TVD (`0.866`, pass); Fez, Cepheus, and Forte-Enterprise-1 do not pass unseen-circuit CV. On held-out jobs, Fez, Kingston, and Marrakesh meet R² ≥ 0.80 on success/HF/TVD; `Forte-Enterprise-1` achieves MAE 4.5 pp on its 4 prospective runs (`n=4`, no R² CI).
- For H2, scaling varies by paradigm. Compare the footprint, M2 alone and M2 with a learned residual. Check M2 coverage before comparing scores.
- For H3, within-provider transfer succeeds on IBM Marrakesh (R² 0.90, 95% CI [0.85, 0.94]) and achieves 4.2 pp MAE on unseen IonQ `Forte-1` (from `Forte-Enterprise-1`, 10 circuits, 2–10q, R² 0.40 [-0.32, 0.77]). Leave-one-provider-out fails for all three withheld providers (IBM, Rigetti, IonQ).
- For H4, the matched success rate contrast is inconclusive on Fez and Kingston and positive on Cepheus. The current paired estimate uses the first draw, while the matched regime score averages five draws.
