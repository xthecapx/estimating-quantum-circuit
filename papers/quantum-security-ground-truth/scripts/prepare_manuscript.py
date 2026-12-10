#!/usr/bin/env python3
"""Prepare manuscript tables, figures and provenance from existing local exports.

Run with the repository environment: .venv/bin/python <this script>.
This script submits no jobs and makes no network requests.
"""
import hashlib
import importlib.metadata
import importlib.util
import json
from pathlib import Path

import pandas as pd

PAPER = Path(__file__).resolve().parents[1]
REPO = PAPER.parents[1]


def module(name, file):
    spec = importlib.util.spec_from_file_location(name, file)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def main():
    tables = PAPER / 'tables'
    artifacts = PAPER / 'artifacts'
    tables.mkdir(exist_ok=True)
    artifacts.mkdir(exist_ok=True)
    q = module('ground_truth', PAPER / 'scripts/build_qsec_ground_truth_artifacts.py')
    ibm, braket = q.load_ibm_dataset(), q.load_braket_dataset()
    assert len(ibm) == 2693 and len(braket) == 226
    braket['suppression'] = 'none'
    combined = pd.concat([ibm, braket], ignore_index=True)

    # Refresh derived numerical artifacts from the frozen exports.
    benchmark = q.build_empirical_table(combined)
    benchmark.to_csv(artifacts / 'empirical_benchmark_summary.csv', index=False)
    q.write_markdown_table(benchmark, artifacts / 'empirical_benchmark_summary.md')

    runtime = q.build_runtime_summary_table(ibm, braket)
    runtime.to_csv(artifacts / 'execution_time_summary.csv', index=False)
    q.write_runtime_summary_markdown(runtime, artifacts / 'execution_time_summary.md')

    shor = q.build_shor_detail(ibm)
    shor.to_csv(artifacts / 'shor_n15_detail.csv', index=False)
    shor_jobs = q.write_shor_by_protocol(ibm, artifacts / 'shor_n15_by_protocol.csv')

    summary = q.build_summary_metrics(combined, ibm, braket, shor_jobs)
    (artifacts / 'summary_metrics.json').write_text(json.dumps(summary, indent=2) + '\n')

    # Only the three active manuscript figures are rebuilt here.
    q.setup_plot_style()
    q.plot_decay_wall(combined)
    q.plot_shor_n15_reality(shor, shor_jobs)
    security = module('security', PAPER / 'scripts/build_qsec_security_diagrams.py')
    security.main()

    selections = [('ibm_fez', 'GHZ'), ('ibm_fez', 'BERNSTEIN-VAZIRANI'),
                  ('ibm_fez', 'GROVER'), ('ibm_kingston', 'GROVER'),
                  ('Cepheus-1-108Q', 'GROVER'), ('Forte-1', 'QFT')]
    names = {'ibm_fez': 'IBM Fez', 'ibm_kingston': 'IBM Kingston',
             'Cepheus-1-108Q': 'Rigetti Cepheus', 'Forte-1': 'IonQ Forte'}
    algorithms = {'GHZ': 'GHZ', 'BERNSTEIN-VAZIRANI': 'Bernstein--Vazirani',
                  'GROVER': 'Grover', 'QFT': 'QFT'}
    rows = []
    for backend, algorithm in selections:
        r = benchmark[(benchmark.backend == backend) & (benchmark.algorithm == algorithm)].iloc[0]
        interval = ('Descriptive only' if backend == 'Forte-1' else
                    f"[{100*r.success_ci_lo:.1f}, {100*r.success_ci_hi:.1f}]")
        rows.append(f"{names[backend]} & {algorithms[algorithm]} & {int(r.configs)} & {int(r.jobs)} & "
                    f"{int(r.qubits_min)}--{int(r.qubits_max)} & {100*r.success_mean:.1f} & {interval} \\")
    # Append a second backslash explicitly to avoid escaping ambiguity.
    rows = [row + '\\' for row in rows]
    (tables / 'benchmark_selection.tex').write_text(r'''\begin{table}[t]
\caption{Selected complete workload cohorts, not just their largest instances. Raw success is an unweighted mean of backend--configuration means. Intervals are 95\% percentile bootstrap intervals resampling configurations (1,000 draws, seed 42); IonQ is reported descriptively. QFT in the IonQ cohort consists of the three round-trip instances.}\label{tab:benchmarks}
\footnotesize\setlength{\tabcolsep}{3pt}
\begin{tabular*}{\textwidth}{@{\extracolsep\fill}llrrrrl}
\toprule
Backend & Workload & Configs. & Jobs & Width & Success (\%) & 95\% interval (\%)\\
\midrule
''' + '\n'.join(rows) + '\n' + r'''\botrule
\end{tabular*}
\end{table}''' + '\n')

    def fmt_pct(val: float) -> str:
        s = f"{100 * val:.1f}"
        return f"${s}$" if val < 0 else s

    rows = []
    for a, m in [(2, 3), (2, 6), (4, 3), (4, 6), (7, 3), (7, 6)]:
        r = shor[(shor.backend == 'ibm_fez') & (shor.base_a == a) & (shor.counting_M == m)].iloc[0]
        lo = f"{100 * r.norm_signal_ci_lo:.1f}"
        hi = f"{100 * r.norm_signal_ci_hi:.1f}"
        rows.append(f"{a} & {m} & {int(r.jobs)} & {fmt_pct(r.norm_signal_mean)} & "
                    f"$[{lo},\\, {hi}]$ " + r'\\')
    (tables / 'shor_selection.tex').write_text(r'''\begin{table}[t]
\caption{Selected IBM Fez Shor ($N=15$) configurations under the original campaign protocol. Normalized signal (\%) uses Eq.~\eqref{eq:signal} scaled by 100. Intervals are 95\% percentile bootstrap intervals resampling repeated jobs within each fixed configuration (1,000 draws, seed 42) and describe repeat variability rather than population scaling.}\label{tab:shor}
\begin{tabular*}{\textwidth}{@{\extracolsep\fill}rrrrl}
\toprule
$a$ & $M$ & Jobs & Signal (\%) & 95\% interval (\%)\\
\midrule
''' + '\n'.join(rows) + '\n' + r'''\botrule
\end{tabular*}
\end{table}''' + '\n')

    # Disjoint four-cohort execution-time summary table generated from the shared runtime summary.
    rt_rows = []
    for _, r in runtime.iterrows():
        cid = r['cohort_id']
        if cid == 'ibm_heron_ru':
            tot_qpu = f"{float(r['total_qpu_usage_s']):,.1f}~s"
            med_qpu = f"{float(r['median_qpu_usage_s']):.3f}~s"
            med_run = f"{float(r['median_active_run_s']):.2f}~s"
            med_elap = 'Not summarized'
        elif cid == 'ibm_fez_whole_s':
            tot_qpu = f"{int(round(float(r['total_qpu_usage_s']))):,}~whole~s"
            med_qpu = f"{int(round(float(r['median_qpu_usage_s'])))}~whole~s"
            med_run = f"{float(r['median_active_run_s']):.2f}~s"
            med_elap = 'Not summarized'
        else:
            tot_qpu = 'Not isolated'
            med_qpu = 'Not isolated'
            med_run = 'Not isolated'
            med_elap = f"{float(r['median_elapsed_s']):.1f}~s"
        rt_rows.append(
            f"{r['cohort']} & {int(r['jobs']):,} & {int(r['shots_per_job']):,} & "
            f"{tot_qpu} & {med_qpu} & {med_run} & {med_elap} " + r'\\'
        )
    (tables / 'runtime_summary.tex').write_text(r'''\begin{table}[t]
\caption{Recorded execution time and shot budgets across four disjoint cohorts summing to all 2,919 completed jobs. IBM reported QPU usage converts Resource Unit (RU) telemetry at 60~s per RU for the 2,289 RU records and reports whole seconds directly for the 404 older records on \backend{ibm\_fez}. Active job runtime measures provider running to finished timestamps. Amazon Braket elapsed time measures submission to completion in UTC, combining queueing, provider processing, and execution, and is not comparable to isolated IBM QPU usage or active runtime.}\label{tab:runtime}
\scriptsize\setlength{\tabcolsep}{3pt}
\begin{tabularx}{\textwidth}{@{}Lrrrrrr@{}}
\toprule
Cohort & Jobs & Shots/job & Total QPU & Med.\ QPU & Med.\ active & Med.\ elapsed\\
\midrule
''' + '\n'.join(rt_rows) + '\n' + r'''\botrule
\end{tabularx}
\end{table}''' + '\n')

    # Confirm the control subset used in Figure 3B matches expected counts.
    ctrl = q.select_shor_control_subset(shor_jobs)

    exports = REPO / 'experiments/dataset_out'
    manifest = json.loads((exports / 'dataset_manifest.json').read_text())
    inputs = [exports / 'dataset_manifest.json'] + [exports / p['file'] for p in manifest['parts']]
    inputs.append(exports / 'braket-repetitions-v1/dataset.csv')
    provenance = {
        'snapshot_date': '2026-12-06',
        'jobs': len(combined),
        'reproduction_software': {name: importlib.metadata.version(name) for name in
                                  ('qiskit-qward', 'qiskit', 'numpy', 'pandas', 'matplotlib')},
        'jobs_by_backend': combined.groupby('meta.backend_name').size().to_dict(),
        'runtime_cohorts': {r['cohort_id']: int(r['jobs']) for _, r in runtime.iterrows()},
        'shor_control': {
            'campaign_id': q.SHOR_CONTROL_CAMPAIGN_ID,
            'backend': q.SHOR_CONTROL_BACKEND,
            'config_id': q.SHOR_CONTROL_CONFIG_ID,
            'selected_jobs': int(len(ctrl)),
            'arms': ctrl.groupby('suppression').size().to_dict(),
        },
        'bootstrap': {
            'draws': q.BOOTSTRAP_DRAWS,
            'seed': q.BOOTSTRAP_SEED,
            'family_unit': 'backend-configuration mean',
            'shor_interval_unit': 'repeated job within fixed backend/configuration',
        },
        'input_sha256': {str(p.relative_to(REPO)): hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},
    }
    (artifacts / 'manuscript_provenance.json').write_text(json.dumps(provenance, indent=2) + '\n')
    print('Prepared three tables (benchmark_selection, shor_selection, runtime_summary), '
          'three figures, runtime summary artifacts, and provenance for 2,919 jobs.')


if __name__ == '__main__':
    main()
