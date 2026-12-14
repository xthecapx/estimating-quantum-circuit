# Measuring the scalability of cryptanalytic algorithm components for risk assessment

**Target Journal:** *npj Quantum Information* (Nature Portfolio / Springer Nature; Article)  
**Authors:** Daniel Sierra-Sosa\*, Juan G. Lalinde-Pulido, Kelly Garces, Cristian Marquez (\*corresponding author: `sierrasosa@cua.edu`)  
**Template:** Official Springer Nature LaTeX Authoring Template (`sn-jnl.cls` v3.1, Dec 2024; `sn-nature` / `sn-nature.bst`)  
**Writing Style Skill:** `skills/quantum-paper-writing/SKILL.md`  
**Scope:** Strictly empirical multi-provider QPU benchmarking (2,919 completed jobs across IBM Heron r2, Rigetti `Cepheus-1-108Q`, and IonQ `Forte-1`), recorded execution time and shot budgets across four disjoint cohorts, contextualization against published implementations of the tested algorithms, production software security architecture (`M1-M8`), and conditional fault-tolerant cryptanalytic estimates. Commercial pricing and vendor rate cards are outside scope. Zero QAQS or ML prediction models; zero pooling of legacy datasets.

## Interactive Light Version (`post-quantum/`)

An accessible, bilingual (`EN` / `ES`) **interactive light version** of this manuscript is published at **[https://xthecapx.github.io/estimating-quantum-circuit/post-quantum/](https://xthecapx.github.io/estimating-quantum-circuit/post-quantum/)** (source in [`post-quantum/`](../../post-quantum/)).

- All empirical numbers, scaling curves, Shor $N=15$ protocols, runtime cohorts, and SHA-256 provenance records in `post-quantum/` come directly from `papers/quantum-security-ground-truth/artifacts/` (with title parity from `main.tex` and bundled PDF download from `main.pdf`).
- The [Pages workflow](../../.github/workflows/_deploy-pages.yml) publishes changes to `post-quantum/` or the manuscript deliverables when they reach `main`. Do not upload `post-quantum/` to Overleaf or Snapp.

## Editing & Submission Workflow (Overleaf and Snapp)

The manuscript is synced manually between this folder and Overleaf for advisor review. Do not generate `.zip` or `.tar.gz` upload bundles here.

**Active Overleaf / LaTeX source files (single self-contained `.tex`, zero `\input{}`):**
- `main.tex`
- `sn-jnl.cls`
- `sn-nature.bst`
- `references.bib`
- `figures/security_infrastructure_map.pdf`
- `figures/decay_wall.pdf`
- `figures/shor_n15_reality.pdf`

**Notes for *npj Quantum Information* submission (`submission.springernature.com`, Snapp):**
- **Initial submission:** Upload the compiled single PDF (`main.pdf`, figures and legends embedded inline) plus cover letter and the mandatory Nature Portfolio Editorial Policy Checklist.
- **Pre-submission portal reminders:**
  1. Link the corresponding author's ORCID (`0000-0003-1326-0867`) in the Springer Nature / Snapp profile prior to acceptance.
  2. Upload cover letter and the mandatory Nature Portfolio Editorial Policy Checklist alongside `main.pdf`.
  3. Note that `references.bib` currently contains 63 references (`npj Quantum Information` recommends up to 60 as a soft guideline).
- **Acceptance-stage TeX package (Snapp):** Place `main.tex`, `sn-jnl.cls`, `sn-nature.bst`, `references.bib` (or paste `build/main.bbl` directly into `main.tex`), and the three figure `.pdf` files in a flat directory (`\includegraphics` already uses bare filenames with `\graphicspath{{./}{figures/}}`), and upload high-resolution figures separately as required at acceptance.

Exclude `review.md`, `context/`, `tables/`, and `artifacts/` from Overleaf/Snapp submission uploads (`tables/*.tex` remain generated references synchronized with the inline tables in `main.tex`).

## Folder Contents

### Active Manuscript Deliverables

| Path | Role |
|---|---|
| `main.tex` | Self-contained *npj Quantum Information* Article LaTeX source (`sn-jnl` + `sn-nature`, 139-word abstract, Introduction / Results / Discussion / Methods / Back matter, 63 verified citations) |
| `sn-jnl.cls` | Official Springer Nature LaTeX document class (v3.1, Dec 2024) |
| `sn-nature.bst` | Official Nature Portfolio BibTeX style file (v1.1, Jul 2024) |
| `main.pdf` | Local compiled manuscript PDF snapshot |
| `references.bib` | Single verified bibliography (`sn-nature`, 63 entries, 0 BibTeX errors/warnings) |
| `figures/` | Active manuscript figures (`security_infrastructure_map`, `decay_wall`, `shor_n15_reality`; Helvetica/Arial sans-serif, lowercase bold `a`/`b` panels, 300 dpi, vector PDF) |
| `tables/` | Generated LaTeX table references (`benchmark_selection.tex`, `shor_selection.tex`, `runtime_summary.tex`; mirrored inline in `main.tex`) |
| `artifacts/` | Derived numerical CSVs/JSONs (`empirical_benchmark_summary`, `execution_time_summary`, `shor_n15_detail`, `shor_n15_by_protocol`, `grover_scaling_detail`, `qft_qpe_scaling_detail`, `summary_metrics.json`) and SHA-256 input provenance (`manuscript_provenance.json`) |
| `scripts/` | Offline figure, table, runtime summary, and provenance regeneration (`prepare_manuscript.py`, `build_qsec_ground_truth_artifacts.py`, `build_qsec_security_diagrams.py`) |

### Historical Research and Review Records (Not Active Submission Deliverables)

| Path | Role |
|---|---|
| `review.md` | Historical round-1 review record (December 6, 2026) from before commercial pricing was removed; preserved for auditability only |
| `context/literature-review-notes.md` | Historical archive of 11 literature-review Q&As (including archived Q9 tariff notes from before pricing removal); preserved for research provenance only |
| `context/*.pdf` | Companion and reference papers used during literature synthesis |

Note: Raw frozen exports in `experiments/dataset_out/` retain their original provider telemetry columns (`g.cost_rus`, `g.estimated_usd`) as historical source data, even though commercial pricing is excluded from the active manuscript and derived paper artifacts.

## Regenerate Figures, Tables, Runtime Artifacts, and Compile PDF Offline (Zero QPU Calls)

```bash
.venv/bin/python papers/quantum-security-ground-truth/scripts/prepare_manuscript.py
cd papers/quantum-security-ground-truth
pdflatex -output-directory=build main.tex
BIBINPUTS=. BSTINPUTS=. bibtex build/main
pdflatex -output-directory=build main.tex
pdflatex -output-directory=build main.tex
cp build/main.pdf main.pdf
```
