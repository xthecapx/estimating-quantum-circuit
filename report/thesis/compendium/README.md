# Editing the dissertation

Edit `main.tex` for the framing chapters, four introductions, discussion and research outputs. Search for `\insertarticle` to find the end of each introduction. The proposal in `../main.tex` is independent.

Edit [the QAQS manuscript](../../../papers/h2-h3/main.tex) for the last article. Its original Springer source was recovered from commit `4afe836`. The directory name predates the decision to test H1 through H4 in one paper.

From the repository root, run `make -C report/thesis/compendium` with a TeX installation that provides pdfLaTeX, BibTeX and latexmk.

| Target | Result |
| --- | --- |
| `make -C report/thesis/compendium outline` | `outline.pdf` contains the dissertation text without article PDFs. It works without the sibling repositories. |
| `make -C papers/h2-h3` | Rebuilds the standalone QAQS article from its LaTeX and bibliography. |
| `make -C report/thesis/compendium thesis` | Rebuilds QAQS and assembles the four manuscripts in `main.pdf`. |

## Manuscript copies

The full build initializes missing copies from the sources listed in the [Makefile](Makefile). For qWard it uses the IEEE PDF eXpress submission `paper_199.pdf` in the local CHILECON folder. On another machine, place the manuscript in `articles/qward.pdf` or set `QWARD_SOURCE` to its path when running make. The build preserves existing copies. The article copies and combined PDF are ignored by Git.

| Chapter | Local PDF | Edition in the working draft |
| --- | --- | --- |
| 3 | `articles/qward.pdf` | CHILECON paper 199, IEEE PDF eXpress certified author manuscript. [IEEE Xplore 11476435](https://ieeexplore.ieee.org/document/11476435), pp. 1–11. |
| 4 | `articles/teleportation.pdf` | IEEE Access author manuscript. Its first page still has template date and DOI fields. The introduction gives the publication DOI. |
| 5 | `articles/dsr.pdf` | Springer manuscript under review. The Zenodo identifier is for the research artifact. |
| 6 | `../../../papers/h2-h3/main.pdf` | Current editable QAQS paper. |

## Review notes

The [annotated plan](../../../docs/work_plan_dec2026_jan2027.pdf) revises the [original work plan](../work_plan_dec2026_jan2027.tex). Chapter 1 introduces the [CIbSE mapping study](https://sol.sbc.org.br/index.php/cibse/article/view/35330) and qWard as preliminary studies. Chapter 3 reproduces qWard in full. The mapping study and co-authored studies also appear in the contributions record. The current paper focuses on execution quality, leaving billed time separate. The example in `papers/h2-h3/context/outliner.md` provides a table of contents only.

Before submission, check the final data cutoff, author contributions, funding, acknowledgements and archived versions. The matched H4 comparison in `experiments/qaqs_kfold.py` currently pairs only the first sampled training set with the random control, while the standalone matched score averages five draws. Keep this contrast provisional until the analysis uses a consistent estimator. Search the two manuscripts for `TODO` to find the relevant sections.
