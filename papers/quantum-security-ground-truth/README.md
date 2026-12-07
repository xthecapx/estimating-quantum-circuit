# Quantum Computing Today: Cross-Provider Benchmarks and Post-Quantum Migration Priorities

**Authors:** Daniel Sierra-Sosa, Juan G. Lalinde Pulido, Kelly Garces, Cristian Marquez  
**Writing Style Skill:** `skills/quantum-paper-writing/SKILL.md`  
**Scope:** Strictly empirical multi-provider QPU benchmarking (2,919 jobs across IBM Heron r2, Rigetti `Cepheus-1-108Q`, and IonQ `Forte-1`), published cloud and error-management pricing, production software security architecture (`M1–M8`), and conditional fault-tolerant cryptanalytic estimates. Zero QAQS / ML prediction models; zero pooling of legacy datasets.

## Editing Workflow (Overleaf)

The manuscript has been uploaded to Overleaf for advisor review. **All manuscript edits (`main.tex`, `references.bib`, and manual table updates) are now synced manually between this folder and Overleaf** — do not generate `.zip` or `.tar.gz` upload bundles.

**Files to copy to Overleaf after the December 6, 2026 update (corpus of 2,919 jobs):** `main.tex`, the new `tables/shor_protocol.tex` (`\input` by `main.tex`), and the regenerated `figures/shor_n15_reality.pdf` and `figures/decay_wall.pdf`. `tables/benchmark_selection.tex`, `tables/shor_selection.tex`, `figures/security_infrastructure_map.pdf` and `references.bib` have no content change.

## Folder Contents

| Path | Role |
|---|---|
| `main.tex` | Manuscript LaTeX source (standard IMRaD structure, 57 verified citations) |
| `main.pdf` | Local compiled 15-page manuscript PDF snapshot |
| `references.bib` | Single verified bibliography (`unsrtnat`, 0 BibTeX warnings) |
| `context/literature-review-notes.md` | Bundled archive of the 11 literature-review Q&As, source links, and Elicit paper summaries |
| `figures/` | Active manuscript figures (`security_infrastructure_map`, `decay_wall`, `shor_n15_reality`) |
| `tables/` | Generated LaTeX tables (`benchmark_selection.tex`, `shor_selection.tex`, `shor_protocol.tex`) |
| `artifacts/` | Derived numerical CSVs/JSONs and SHA-256 input provenance (`manuscript_provenance.json`) |
| `scripts/` | Offline figure/table/provenance regeneration (`prepare_manuscript.py` and plot scripts) |

## Regenerate Figures, Tables & Provenance Offline (Zero QPU Calls)

```bash
.venv/bin/python papers/quantum-security-ground-truth/scripts/prepare_manuscript.py
```
