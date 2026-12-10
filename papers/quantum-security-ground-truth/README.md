# Quantum Computing Today: Cross-Provider Benchmarks and Post-Quantum Migration Priorities

**Authors:** Daniel Sierra-Sosa, Juan G. Lalinde Pulido, Kelly Garces, Cristian Marquez  
**Writing Style Skill:** `skills/quantum-paper-writing/SKILL.md`  
**Scope:** Strictly empirical multi-provider QPU benchmarking (2,919 completed jobs across IBM Heron r2, Rigetti `Cepheus-1-108Q`, and IonQ `Forte-1`), recorded execution time and shot budgets across four disjoint cohorts, contextualization against published implementations of the tested algorithms, production software security architecture (`M1-M8`), and conditional fault-tolerant cryptanalytic estimates. Commercial pricing and vendor rate cards are outside scope. Zero QAQS or ML prediction models; zero pooling of legacy datasets.

## Editing Workflow (Overleaf)

The manuscript is synced manually between this folder and Overleaf for advisor review. Do not generate `.zip` or `.tar.gz` upload bundles.

**Active Overleaf submission files to copy (2,919-job corpus):**
- `main.tex`
- `references.bib`
- `tables/benchmark_selection.tex`
- `tables/shor_selection.tex`
- `tables/runtime_summary.tex` *(new; replaces removed pricing tables)*
- `figures/security_infrastructure_map.pdf`
- `figures/decay_wall.pdf`
- `figures/shor_n15_reality.pdf` *(updated Panel A scope and four-configuration Panel B control plot)*

**Obsolete Overleaf file to delete:**
- `tables/shor_protocol.tex` *(removed from the manuscript; full Shor protocol evidence remains in `artifacts/shor_n15_by_protocol.csv`)*

Exclude `review.md`, `context/`, and `artifacts/` from Overleaf submission uploads.

## Folder Contents

### Active Manuscript Deliverables

| Path | Role |
|---|---|
| `main.tex` | Manuscript LaTeX source (standard IMRaD structure, 62 verified citations) |
| `main.pdf` | Local compiled 17-page manuscript PDF snapshot |
| `references.bib` | Single verified bibliography (`unsrtnat`, 62 entries, 0 BibTeX warnings) |
| `figures/` | Active manuscript figures (`security_infrastructure_map`, `decay_wall`, `shor_n15_reality`) |
| `tables/` | Generated LaTeX tables (`benchmark_selection.tex`, `shor_selection.tex`, `runtime_summary.tex`) |
| `artifacts/` | Derived numerical CSVs/JSONs (`empirical_benchmark_summary`, `execution_time_summary`, `shor_n15_detail`, `shor_n15_by_protocol`, `grover_scaling_detail`, `qft_qpe_scaling_detail`, `summary_metrics.json`) and SHA-256 input provenance (`manuscript_provenance.json`) |
| `scripts/` | Offline figure, table, runtime summary, and provenance regeneration (`prepare_manuscript.py`, `build_qsec_ground_truth_artifacts.py`, `build_qsec_security_diagrams.py`) |

### Historical Research and Review Records (Not Active Submission Deliverables)

| Path | Role |
|---|---|
| `review.md` | Historical round-1 review record (December 6, 2026) from before commercial pricing was removed; preserved for auditability only |
| `context/literature-review-notes.md` | Historical archive of 11 literature-review Q&As (including archived Q9 tariff notes from before pricing removal); preserved for research provenance only |
| `context/*.pdf` | Companion and reference papers used during literature synthesis |

Note: Raw frozen exports in `experiments/dataset_out/` retain their original provider telemetry columns (`g.cost_rus`, `g.estimated_usd`) as historical source data, even though commercial pricing is excluded from the active manuscript and derived paper artifacts.

## Regenerate Figures, Tables, Runtime Artifacts, and Provenance Offline (Zero QPU Calls)

```bash
.venv/bin/python papers/quantum-security-ground-truth/scripts/prepare_manuscript.py
```
