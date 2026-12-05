# First manuscript draft

Draft date: 5 December 2026. Working title: **Empirical Limits of Cloud Quantum Computing for Software Security**.

## Format and delivery

`main.tex` uses the standard `article` class, 10-point text, two columns, letter paper, and numbered `natbib` citations with BibTeX. This is a generic preprint format, not a journal-branded or arXiv-endorsed template. The revised author list follows the user's instruction: Daniel Sierra-Sosa first and Cristian Marquez last. Their ORCIDs, affiliations and contact addresses were checked against the DSR manuscript.

`scripts/build_manuscript.py` compiles the manuscript, selects only cited bibliography entries, copies the three included figure PDFs and two table sources, and checks an independent compilation in a temporary directory before producing `arxiv-source.tar.gz`. The archive is an upload artifact and is ignored by Git; its contents are listed in `build/submission-files.txt`. It contains no context PDFs, raw data, planning notes, private source material, or machine-specific absolute paths. Nothing has been submitted or published.

The source approach follows [arXiv's TeX submission guidance](https://info.arxiv.org/help/submit_tex.html), checked on the draft date: provide the sources and required figure/bibliography files and use a supported TeX processor. The bundle includes both cited `.bib` entries and the generated `main.bbl`. There are no custom class/style dependencies or shell-escape requirements. Suggested subject area for author consideration: `cs.CR`, with `quant-ph` cross-listing if appropriate; category assignment remains subject to arXiv moderation.

## Evidence decisions

- The manuscript uses the frozen 2,907-job export, with no new hardware executions and no pooling of older datasets.
- The selected QFT comparison is explicitly **round trip**, not an isolated forward transform.
- Figure widths are **unencoded circuit qubits**, not fault-tolerant logical qubits. Figure labels were corrected accordingly.
- Family summary intervals bootstrap backend–configuration means. The existing Shor detail intervals instead bootstrap repeated jobs within a fixed backend/configuration; the paper now distinguishes these estimands explicitly.
- Near-zero excess success does not prove a uniform output distribution. Negative values and intervals are retained, and no equivalence test is asserted.
- Costs are **tariff equivalents**, not paid invoices, total workflow costs, or attack-cost forecasts. The 404 IBM jobs lacking resource usage are excluded from cost totals.
- IonQ's ten 100-shot jobs are descriptive, with no provider-superiority or connectivity-causation claim.
- The architecture map now categorizes dependencies rather than asserting that some modules require “key-size hygiene only.”
- The paper discusses published fault-tolerance work and labeled resource-estimate preprints. It does not reproduce the planning figure's vendor-calendar projections as observed evidence.
- Private-document experimental results and unverified commercial middleware subscription figures are not used in the manuscript.
- Two foundational references (Mosca 2018 and Shor 1997) were checked against Crossref and primary publisher pages and placed in `manuscript-references.bib`. The original `Bib.bib` and its 63-entry audit remain unchanged. The additions also cover NCSC guidance, qWard's archive and installed version, the public error-management benchmark, and official IBM service documentation; the draft cites 51 sources in total.

## Claim provenance

| Manuscript claim | Evidence | Interpretation |
| --- | --- | --- |
| 2,907 jobs; five backends; provider counts | `artifacts/summary_metrics.json`; source exports | Completed-job cohort only |
| Hardware submission windows and recorded software versions | `g.submitted_at`, `g.version.*` in IBM manifest parts and Braket CSV | Submission dates, not continuous characterization |
| qWard 1.0.0 reproduction environment and updated quality-prediction API | Root `pyproject.toml`; qWard source revision `c603dd04c1928738a3de541cf96bf7c19b3246ab`, `docs/CHANGELOG.md` and `docs/qaqs.md` | Later software environment, separate from historical execution versions; no prediction-accuracy result in this paper |
| All 209 Shor jobs enable twirling and decoupling | `g.twirling_gates`, `g.dynamical_decoupling` grouped by algorithm | No matched unsuppressed Shor comparison |
| QFT 95.5% to 9.0%; phase estimation 96.0% to 27.8% | `plot_decay_wall` grouping in `scripts/build_qsec_ground_truth_artifacts.py` | Equal-weight backend–configuration means at observed widths |
| Selected cohort means and intervals | `tables/benchmark_selection.tex`, regenerated from `build_empirical_table` | Configuration bootstrap, 1,000 draws, seed 42 |
| Shor base counts, means and conditional intervals | `artifacts/shor_n15_detail.csv`; `tables/shor_selection.tex` | Fixed N=15; register precision varies |
| USD 7,292.55 IBM equivalent; USD 742.64 Shor subset | `artifacts/observed_cloud_pricing.csv`; `g.cost_rus`; IBM official pricing | Calculated from unrounded usage, not invoices |
| Rigetti and IonQ task costs | Same pricing artifact; official AWS pricing | Actual cohort shot counts; normalized IonQ 1,024-shot amount is hypothetical |
| Managed error reduction and relative QPU-time use | Public preprint `10.48550/arXiv.2608.05202`, version 1, also compared with the local manuscript copy | External evidence on another processor; no commercial-service results pooled into this corpus |
| Q-CTRL license charges of 0.5, 1, and 5 RUs per execution | IBM Functions catalog, checked December 5, 2026 | Small/medium/large function sizes; excludes classical and QPU usage |
| Illustrative license equivalents under Premium/Flex | Published starting prices USD 48/72 per QPU minute; IBM RU accounting documentation | Multiply license RUs by plan unit rate; minimum plan purchases and negotiated terms are not inferred |
| Migration and fault-tolerance discussion | Numbered primary-source citations in `main.tex` | Literature synthesis, separate from campaign results |

Input hashes and cohort counts are recorded in `artifacts/manuscript_provenance.json`. The detailed exported CSVs remain the supplementary numerical record; the manuscript is a selective synthesis rather than a replacement for those records.

The hardware and software tables distinguish the recorded execution environment from the December 5 reproduction environment. qWard 1.0.0 was verified on [PyPI](https://pypi.org/project/qiskit-qward/1.0.0/) after publication and installed from that release. The published prediction module and model files match the cited source revision. Offline checks loaded all 25 quality models and exercised IBM and Rigetti inference; these are software compatibility checks, not a prediction-accuracy evaluation. The existing export and Braket tests passed before and after the upgrade (70 tests in each run). Regenerating the empirical artifacts preserved input hashes, numerical table contents, and figure pixels. Installed analysis-package versions are now recorded in the provenance JSON; detailed local check results are under the ignored `build/` directory.

## Author review before submission

The qWard software citation includes its verified Zenodo concept DOI, `10.5281/zenodo.18773712`, and the PyPI link for the installed 1.0.0 release. At the December 5 check, Zenodo's latest record remains v0.18.0 (`10.5281/zenodo.18773713`); that version DOI must not be presented as the archive of v1.0.0. The citation's creator names follow the Zenodo record (Thecap and Juan Pablo Baldion). The project README's suggested author list differs from the archive metadata. A version-specific v1.0.0 archive citation can replace the concept citation after archival publication.

1. Approve the working title and framing. The revised two-author order has been applied; no contributor roles were invented.
2. Supply article-specific funding, competing-interest, contribution and acknowledgement statements. None were inferred from another paper. Decide on the appropriate disclosure of AI-assisted drafting and bibliographic work under the eventual venue policy.
3. Ensure a Zenodo release contains the exact public data and paper-specific code version before submission. The availability statement now uses only the project concept DOI, 10.5281/zenodo.24486377. Its metadata was verified through Zenodo and DataCite: at this check it resolves to release 1.0.0 (1 December 2026), version DOI 10.5281/zenodo.24723761. The current manuscript changes postdate that release; the concept DOI must not be mistaken for proof that these revisions have already been archived.
4. Review the targeted literature synthesis and the distinction between preprints, peer-reviewed papers, standards, and official documentation. Recheck changeable tariffs if submission occurs later.
5. Select the submission license and categories, inspect arXiv's generated preview, and obtain all coauthors' approval. The local bundle compilation verifies technical completeness, not arXiv acceptance or author approval.

The planning files may contain broader proposed claims and unselected material. They are not part of the submission archive. The manuscript's narrower claims and this provenance map define draft v1.

## Requested revision

The economic section now discusses Qiskit Functions (currently IBM Quantum Functions), Q-CTRL Fire Opal Performance Management, and Qedma QESEM. It distinguishes measured campaign costs, external performance evidence, and published service charges. The public benchmark supports different accuracy/resource tradeoffs, not a universal claim that suppression raises QPU usage. Its time figures are not monetary invoices. No QESEM license price was available in the public catalog, and none was invented. The conclusion states that costs compound the hardware gap and that no economically viable RSA-2048 attack is demonstrated on the considered cloud platforms; the manuscript does not compute an attack price or establish a safe migration delay.

The abstract now names the tested algorithm families without configuration-level Fourier-transform details. The introduction, discussion and conclusion state a position favoring immediate inventory, monitoring, implementation validation and staged migration over indiscriminate emergency replacement. Long-lived confidentiality and applicable deadlines can still require earlier action; the benchmark establishes no safe waiting period.

Testing post-quantum implementations on deployment hardware means classical processors, constrained devices, network endpoints and hardware security modules. It does not require waiting for a quantum computer to validate cryptographic security. RSA-4096 is discussed as a conditional interim classical-security measure, with operational testing required and no claim of post-quantum protection or a quantified extension of migration time. No RSA-4096 benchmark was performed.

Primary sources for the revised position: [NCSC migration timelines](https://www.ncsc.gov.uk/guidance/pqc-migration-timelines), [NCSC December 2026 statement](https://www.ncsc.gov.uk/news/ncsc-statement-on-recent-post-quantum-cryptography-research), and the already-cited Shor paper and NIST algorithm standards. Archive metadata was checked at the [Zenodo API](https://zenodo.org/api/records/24486377) and [DataCite API](https://api.datacite.org/dois/10.5281/zenodo.24486377).
