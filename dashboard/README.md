# QPU Benchmark · QWARD dashboard

A static explorer for experiment results and historical QPU calibration, built with **Svelte 5, TypeScript and Vite**, with tree-shaken Apache ECharts 6. There is no backend: a Python step validates the exported tables into JSON, and Vite produces a static site for local use or GitHub Pages at `/estimating-quantum-circuit/dashboard/`.

## Automatic publication

[Dashboard checks](../.github/workflows/dashboard.yml) validate pull requests that touch this app or its exported data.
The [Pages workflow](../.github/workflows/_deploy-pages.yml) publishes the [dashboard](https://xthecapx.github.io/estimating-quantum-circuit/dashboard/) when those changes reach `main`.
See the [publication guide](../README.md#publish-the-website-on-github-pages) for triggers and manual rebuilds.
The static build requires no QPU credentials or QWARD installation.

## Quick start

From the **repository root**, with Python 3.11+ and Node.js 22.12+:

```sh
npm ci --prefix dashboard          # once, or after package-lock.json changes
python3 dashboard/build.py         # validate tables → dashboard/public/data/*.json
npm run dev --prefix dashboard     # http://localhost:5173 with live reload
```

For the production build, as deployed:

```sh
npm run build --prefix dashboard   # → dashboard/dist/
npm run preview --prefix dashboard # http://127.0.0.1:8774/
```

The page fetches its data, so it must be served over HTTP; opening `dist/index.html` from disk does not work. Rerun `build.py` after the exported tables change; the dev server reloads source edits automatically.

## Architecture

```
build.py (stdlib)            Validated tables → public/data/index.json (jobs + references)
                                              → public/data/calibrations.json (loaded on demand)
src/lib/data/                Typed, schema-checked JSON resources backed by Zustand vanilla
src/lib/domain/              Pure logic: scope/periods, sweep verdicts and boundary,
                             histogram binning, calibration merge/schematic, formatting
src/lib/stats/               Pure statistics (Wilson interval); add new estimators here
src/lib/state/               Zustand dashboard store, tab navigation, Explorer + CalibrationState
src/lib/ui/                  Select, Dialog, NavDrawer, Tabs, Metadata, Icon
src/lib/charts/              EChart wrapper (init, resize, dispose, reduced motion) + palette
src/views/{range,job,calibration}/   One folder per screen
tests/unit/                  Vitest for domain/stats/state (no DOM)
tests/e2e/                   Playwright for the browser flows below
```

Rules that keep the code consistent as features are added:

- **Calculations stay in `lib/domain` and `lib/stats`.** They are plain TypeScript with unit tests. Components only display results.
- **Shared settings belong to the dashboard store.** `lib/state/dashboard.ts` restores each tab from its URL and owns navigation and form updates. Its active `Explorer` uses Svelte runes for plot settings and derived values. Chart hover, focus and open disclosures stay local to the component.
- **Load exports through `lib/data/load.ts`.** The dashboard reads static JSON over HTTP. Each report store fetches on demand, shares in-flight requests, validates its schema and scope, and reuses successful responses until the page reloads. Returning to a failed report retries it.
- **Charts go through `EChart.svelte`.** A new chart type is registered once in `lib/charts/echarts.ts`, which keeps the bundle tree-shaken.
- **Heavy or publication statistics are computed in Python at build time** and shipped as data. The browser computes only what reacts to interaction (thresholds, filters, interval levels), so the numbers on the page match the thesis.
- **The URL hash holds the view state.** Each tab remembers its own settings across tab switches and reloads. Browser Back and Forward navigate between tabs. A shared link restores the active tab’s settings. Operating range opens in Overview. Use the switch beside the target to see individual jobs across all tested settings in Run details. Older links with filters and no section still open Operating range, e.g. `#a=GROVER&q=dsr&v=job&c=S4-1&r=<ref>:2`. Add new state fields in `lib/state/url.ts`.
- **Change data shapes in three places:** `build.py`, `src/lib/data/types.ts`, and `SCHEMA_VERSION` (bump it in both files). The page refuses data with a mismatched schema version.

## Data inputs

`build.py --tables DIR --data-out DIR` reads, by default, `experiments/dataset_out/`. The tables must all come from the **same export**:

| File | Contents |
| --- | --- |
| `dataset-001.csv`, `dataset-002.csv`, … | One row per completed job: circuit information, counts, metrics, timing, and execution calibration summaries |
| `dataset_manifest.json` | Ordered CSV parts, byte sizes, and per-part/total row counts |
| `references.csv` | Frozen accepted labels and ideal probabilities, joined by `run_id` |
| `calibrations.csv` | Used-qubit preparation properties, unique gate operations, and ordered measurement-to-classical-bit mappings, joined by `run_id` |

Exports split the dataset into files of at most 20 MB each. Every part repeats the column header, and no job row is split across parts. The builder reads every part named in the manifest. It refuses missing parts, inconsistent headers, and sizes or counts that don't match the manifest. A legacy `dataset.csv` is accepted when no manifest exists. It also checks that jobs are unique, that counts sum to the shot total, that accepted-set sizes match, that ideal probabilities sum to 1, and that calibration joins match their jobs and chip. Older exports without `calibrations.csv` still build; the calibration view then shows a message that calibration data is unavailable.

Only selected scientific fields are published. Raw journal paths, account details, batch IDs, and IBM job IDs are left out.

## Updating the measurements

Exporting and testing require the QWARD Python environment. If it is not already installed, create a development environment from the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]" pytest
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. Installation may need network access; building the dashboard from existing tables does not.

Once completed jobs have been recovered to the local experiment records, export and rebuild:

```sh
python -m experiments.dataset_export \
  --backend ibm_fez \
  --out experiments/dataset_out
python3 dashboard/build.py
```

If you use the campaign wrapper and have `uv` installed, the equivalent export command is:

```sh
./experiments/run_campaign.sh export
```

Export reads local journals and their `artifacts/.../prepared.json` files; it does not submit jobs or query IBM. Review `dataset_out/export_report.json` for errors and warnings. Keep all three tables together when committing updated data, then rerun `python3 dashboard/build.py`. The wrapper exports completed records across periods; it is not restricted to one campaign window.

For collecting and recovering new QPU results, follow the [IBM Fez experiment plan](../docs/ibm_fez_dataset_plan.md) and the [campaign driver](../experiments/run_campaign.sh). Those operations have their own IBM credentials and usage requirements. They are separate from running the dashboard.

### Refresh the IonQ scaling study

From the repository root, activate the existing environment. Check validation once per invocation. This is the only command here that contacts AWS.

```sh
source .venv/bin/activate
python scripts/run.py ionq recover --stage validation
```

Recovery exports completed rows. Once all four are complete, rebuild the CSV from local records and save the final scores and matched observations.

```sh
python scripts/run.py ionq export
python scripts/run.py ionq score
```

Preview at any stage with the following commands. Open [Operating range](http://localhost:5173/#section=range&mode=details&a=QFT&b=Forte-Enterprise-1) for raw jobs or [Held-out results](http://localhost:5173/#section=validation&vt=success) for the IonQ transfer charts. Stop Vite with Ctrl+C.

```sh
python scripts/run.py dashboard
npm run dev --prefix dashboard
```

For the production build, type checks, unit tests and browser checks, use the following command. Omit `--e2e` to skip Playwright.

```sh
bash scripts/refresh_dashboard.sh --ionq --e2e
```

The IonQ path reads `experiments/dataset_out/ionq-scaling-v1/dataset.csv` and the original Braket export. It verifies the hashes in `experiments/data/ionq-scaling-v1/`, matches archived jobs by task ARN and displays only recovered Enterprise measurements. The dashboard calculates errors directly from observations and frozen predictions. The separate `score` command writes analysis CSVs. The dashboard shows its usual 99% Wilson intervals for observed success. The analysis CSV uses 95%. The IonQ refresh preserves the original pooled model snapshots and skips training, re-stamping and IBM export. Keep the new export and frozen checkpoint together when publishing.

### Refresh model training, footprint and development validation

After exporting the IBM tables and `braket-repetitions-v1/dataset.csv`, run these commands from the repository root with the project’s ML dependencies installed.

```sh
python -m pip install -e ".[ml]"
python -m experiments.ml_estimation --include-braket
python3 dashboard/build.py
npm run build --prefix dashboard
```

The trainer reads IBM training campaigns and Braket rows marked `train`. It groups folds by circuit configuration across chips and keeps each chip’s collection windows separate. After fitting, it scores the saved predictors on reserved jobs for Model validation. Each row identifies the test chip and window and counts configurations previously seen by that model. The validation table and plots use these latest fitted models. Known configurations are identified from each model’s training scope. Larger configurations exceed that scope’s logical-qubit range for the same algorithm. Training snapshots are in `dashboard/experiments/training/`. Fitted models and score tables are in `report/ml_estimation/multi_provider/`.

## Verification during development

None of these submit IBM jobs. One-time setup, from the repository root:

```sh
npm ci --prefix dashboard
npx --prefix dashboard playwright install chromium   # browser for the e2e tests
```

Full check before pushing. These are the same steps CI runs:

```sh
cd dashboard
python3 build.py      # validate tables → public/data/*.json
npm run check         # svelte-check / TypeScript, warnings fail
npm test              # Vitest unit tests for domain, stats and URL state
npm run build         # production build → dist/
npm run e2e           # Playwright browser flows against dist/
cd ..
uv run -m pytest tests/test_calibration_tables.py tests/test_dataset_export.py -q
uvx black --check dashboard/build.py tests/
```

To reproduce the GitHub Pages layout, serve the build under the same subpath:

```sh
mkdir -p /tmp/pages/estimating-quantum-circuit
npm run build --prefix dashboard -- --outDir /tmp/pages/estimating-quantum-circuit/dashboard
python3 -m http.server 8790 --bind 127.0.0.1 --directory /tmp/pages
# open http://127.0.0.1:8790/estimating-quantum-circuit/dashboard/
```

`tests/e2e/flows.spec.ts` automates these flows. Any UI change should keep them passing:

1. Change the algorithm, question, and measurement period; open a job's histogram and return.
2. Search the experiment picker and select a result by keyboard. Escape keeps the previous selection and returns focus.
3. Change Chart detail and confirm omitted bitstrings are grouped while the metrics and the full table stay unchanged.
4. Open Inspect run calibration, change the property, expand to chip history, and return to the same run and chart settings.
5. Open Chip calibration history on its own, search components, and check there is no horizontal scroll at phone width.

## GitHub Pages deployment

The [shared build action](../.github/actions/build-app/action.yml) validates the exported tables, checks types, runs unit tests, and builds this app. The publisher combines both apps with the landing page in one deployment.

```text
_site/
  index.html           copied from site/index.html
  slides/              copied from site/slides/
  dashboard/           copied from dashboard/dist/, including generated data
  post-quantum/        copied from post-quantum/dist/
```

Vite's relative base keeps assets and data loading correctly at `/estimating-quantum-circuit/dashboard/`.
Commit source files, the npm lockfile, static pages, and complete exported tables;
`_site/`, `dashboard/dist/`, and `dashboard/public/data/` remain generated outputs.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| "The experiment data could not be loaded" | Run `python3 dashboard/build.py` before `npm run dev`/`build`, and serve over HTTP rather than opening the file directly. |
| Schema version error in the page | `build.py` and `src/lib/data/types.ts` disagree; bump `SCHEMA_VERSION` in both and rebuild. |
| Old results | Rerun `build.py`; with `preview`, also rerun `npm run build`. |
| Address already in use | Stop the previous server with Ctrl+C, or pass `--port`. |
| `npm install` fails with `Cannot read properties of null (reading 'edgesOut')` | Known npm 10 resolver bug for fresh installs; use `npm ci`, or `npx npm@11 install` when changing dependencies. |
| Missing CSV parts, `dataset_manifest.json`, or `references.csv` | Use the default committed export, or pass the correct directory with `--tables`. |
| Calibration unavailable | Check that the matching `calibrations.csv` was exported and included before rebuilding. Detailed data is limited to the preparation snapshots actually captured. |
| Invalid reference, calibration, or shot-total error | Re-export the tables together and inspect `export_report.json`; do not manually force mismatched joins. |
| Export cannot find a preparation artifact | Restore the local journal's associated artifact directory. Viewing an existing tabulated export does not require these raw records. |
| Preview works but published site is stale | Check the website workflow's build and deploy steps, the branch/ref, and the repository's Pages source. |

## Reading the results

Both plots start each newly selected Y-axis metric at its midpoint. Enter success rate as a percentage (0–100) and other scores on their 0–1 scale. Drag the dashed target line or its arrow to adjust it, use the arrow keys on the focused line, or clear the field to hide it. Shared URLs and calculations use normalized fractions. The graph initially shows every recorded job for the selected algorithm and chip across all periods. Select an individual collection in the Periods (UTC) selector to restrict it. Each success-rate point is one job’s accepted shots divided by its total shots. Hovering over a point highlights the job and opens a magnified view of its two-sided 99% Wilson interval based on the exact shot counts. Compare separate points for variation across repetitions. The target classification uses the observed rates. Hover a point for its interval, experiment, group, repetition and measurement date. Histogram run choices use a unique record/repetition identity, so runs numbered alike in different collections remain separately selectable. The combined summary counts experiments meeting the target. Choose a group to inspect its boundary. Boundaries describe observed jobs within the chosen chip, periods and circuit family; when all periods are selected, agreement is assessed across every included job. A setting needs at least two jobs and agreement across all its observed repetitions. Missing metrics, reversals and disagreements are shown in the sweep table. The two sides of a bracket identify tested configurations. Use X-axis below the plot to change their plotted coordinate. The Y-axis selector pairs each metric name with its measurement question.

Choose a question to select its supporting quantity. DSR compares the average accepted peak to the largest competing outcome. The counts-only question uses top-two contrast and the recorded rank test. Coarse TVD uses the campaign’s equal accepted-answer weights. Selecting an experiment or repetition updates its description, accepted outcomes and measured result against the active target. In the histogram, open Experiment to search the current plot’s experiments by configuration ID, group, or description. Select a result to change jobs; Escape keeps the current selection. The histogram exposes every recorded or expected outcome in its accompanying table, including zero-count expected labels. The chart combines omitted outcomes into a single probability-preserving bin.

## Calibration explorer

Use **Chip calibration history** below the Operating range chip selector for independent exploration, or **Inspect run calibration** below a histogram for that run's hardware. The latter preserves the experiment, run, chart detail and scroll position on return. A recorded run is one IBM job; its individual shots are repeated circuit executions. Chart detail controls the number of individual bitstrings drawn, not the shots included in metrics.

Readout, individual native gate types, and T1/T2 have separate views with explanatory schematics. Search for a physical qubit or an ordered pair, select it in the graph or selector, and inspect its recorded history. The connectivity drawing is a schematic of observed operations, not the physical geometry of the entire chip. The color domain stays fixed across dates for the selected property and operation; colors are relative, not pass/fail classifications. Snapshot dates are equally spaced in the history plot. Missing observations remain gaps and no interpolation or calibration uncertainty is invented.

Detailed values come from **preparation snapshots**, not execution-time per-element measurements. The job context shows both timestamps and exposes the saved execution summary under Data sources. Gate/readout execution means are weighted by instruction occurrence. Repeated uses of a component in the preparation map/history are deduplicated. Conflicting values at the same timestamp remain unavailable. Dynamic control-flow bodies were not expanded by the original capture, and repeated measurements can overwrite classical bits. Bit 0 is the rightmost bit after removing register-separating spaces from histogram labels.

## Suggestions to evaluate next

- Try the histogram → calibration → histogram path first: is the relationship between observed outcomes and hardware context clear without implying causation?
- Decide whether comparing two saved dates side by side is more useful than a component-by-date heatmap once more monthly samples exist.
- Preserve detailed execution-time snapshots in future collection. That would let the component view show the actual execution calibration rather than preparation details alongside execution summaries.

### Compare decay

The Compare decay tab loads the available chip reports when opened.
The dashboard build includes an experiment snapshot when its manifest, reference table and CSV
parts match the analysis input hashes. A chip without a matching report shows an availability message.
To refresh the snapshot after exporting new jobs, run from the repository root:

```sh
python scripts/run.py decay --decay-only --backend ibm_fez --out report/fez
python scripts/run.py decay --decay-only --backend ibm_kingston --out report/kingston
python dashboard/export_decay.py report/fez/decay
python dashboard/export_decay.py report/kingston/decay
python scripts/run.py decay --decay-only --no-plots --backend ibm_marrakesh --campaign marrakesh-validation-v1-2026-11-16 --out report/marrakesh-validation
python dashboard/export_decay.py report/marrakesh-validation/decay
python scripts/run.py dashboard
```

Choose an algorithm, a partner, and an outcome. Algorithms rank by the number of distinct partners with a repeated decay match for the selected outcome. Partners rank by the number of distinct resources with a repeated match on at least one chip. All data sums matching and eligible windows across available chip reports for each resource. Each fit uses shared levels within one chip and window. Select a cell to inspect the chip’s window counts, fits, rank correlations,
and full pair matrix. Shared URLs restore the pair, outcome, resource, chip and matrix view.

The [decay runbook](../docs/DECAY_ANALYSIS.md) describes the migrated runner,
source hashes, input provenance, and treatment of replacement campaigns.
