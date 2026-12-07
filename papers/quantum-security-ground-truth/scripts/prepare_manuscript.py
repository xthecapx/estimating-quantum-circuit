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
    tables.mkdir(exist_ok=True)
    q = module('ground_truth', PAPER / 'scripts/build_qsec_ground_truth_artifacts.py')
    ibm, braket = q.load_ibm_dataset(), q.load_braket_dataset()
    assert len(ibm) == 2693 and len(braket) == 226
    combined = pd.concat([ibm, braket], ignore_index=True)
    benchmark = q.build_empirical_table(combined)
    shor = q.build_shor_detail(ibm)
    # Only the empirical figures used in this manuscript are rebuilt here.
    q.setup_plot_style()
    q.plot_decay_wall(combined)
    shor_jobs = ibm[ibm['meta.algorithm'] == 'SHOR'].copy()
    shor_jobs['shor_norm_signal'] = ((shor_jobs['f.fidelity.success_rate'] - shor_jobs['config.classical_random_prob'])
                                     / (0.5 - shor_jobs['config.classical_random_prob']))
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
    (tables / 'benchmark_selection.tex').write_text(r'''\begin{table*}[t]
\centering\small
\caption{Selected complete workload cohorts, not just their largest instances. Raw success is an equal-weight mean of backend--configuration means. Intervals resample configurations; IonQ is reported descriptively. QFT in the IonQ cohort consists of the three round-trip instances.}
\label{tab:benchmarks}
\begin{tabular}{llrrrrl}\toprule
Backend & Workload & Configs. & Jobs & Width & Success (\%) & 95\% interval (\%)\\\midrule
''' + '\n'.join(rows) + '\n' + r'\bottomrule\end{tabular}\end{table*}' + '\n')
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
\centering\small
\caption{Selected IBM Fez Shor ($N=15$) configurations. Normalized signal (\%) uses Eq.~\eqref{eq:signal} scaled by 100. Intervals bootstrap repeated jobs within each fixed configuration and describe repeat variability rather than population-level scaling.}
\label{tab:shor}
\begin{tabular}{rrrrl}\toprule
$a$ & $M$ & Jobs & Signal (\%) & 95\% interval (\%)\\\midrule
''' + '\n'.join(rows) + '\n' + r'\bottomrule\end{tabular}\end{table}' + '\n')
    # Kingston M=3 Shor jobs by suppression protocol, straight from the corpus.
    labels = {'none': ('off', 'off'), 'dd': ('off', 'on'), 'tw': ('on', 'off'), 'twdd': ('on', 'on')}
    order = ['none', 'twdd', 'dd', 'tw']
    ctrl = shor_jobs[(shor_jobs['meta.backend_name'] == 'ibm_kingston') & (shor_jobs['meta.config_id'].isin(['SHOR-N15-A2-M3', 'SHOR-N15-A4-M3']))]
    rows = []
    for a in (2, 4):
        for proto in order:
            g = ctrl[(ctrl['config.a'] == a) & (ctrl['suppression'] == proto)]
            if len(g):
                tw, dd = labels[proto]
                value = 100 * g['shor_norm_signal'].mean()
                text = f"${value:.1f}$" if value < 0 else f"{value:.1f}"
                rows.append(f"$a={a}$, $M=3$ & {tw} & {dd} & {len(g)} & {text} \\\\")
    (tables / 'shor_protocol.tex').write_text(r"""\begin{table}[t]
\centering\footnotesize\setlength{\tabcolsep}{4pt}
\caption{Shor ($N=15$) normalized signal on \backend{ibm\_kingston} at $M=3$ by suppression protocol. Signal is the normalized signal of Eq.~\eqref{eq:signal} scaled by 100, averaged over the jobs in each row. DD denotes dynamical decoupling. Rows with two jobs are descriptive.}
\label{tab:shor_protocol}
\begin{tabular}{lccrr}\toprule
Circuit & Twirling & DD & Jobs & Signal (\%)\\\midrule
""" + '\n'.join(rows) + '\n' + r"\bottomrule\end{tabular}\end{table}" + '\n')
    exports = REPO / 'experiments/dataset_out'
    manifest = json.loads((exports / 'dataset_manifest.json').read_text())
    inputs = [exports / 'dataset_manifest.json'] + [exports / p['file'] for p in manifest['parts']]
    inputs.append(exports / 'braket-repetitions-v1/dataset.csv')
    provenance = {'snapshot_date': '2026-12-06', 'jobs': len(combined),
                  'reproduction_software': {name: importlib.metadata.version(name) for name in
                                            ('qiskit-qward', 'qiskit', 'numpy', 'pandas', 'matplotlib')},
                  'jobs_by_backend': combined.groupby('meta.backend_name').size().to_dict(),
                  'bootstrap': {'draws': q.BOOTSTRAP_DRAWS, 'seed': q.BOOTSTRAP_SEED,
                                'family_unit': 'backend-configuration mean',
                                'shor_interval_unit': 'repeated job within fixed backend/configuration'},
                  'input_sha256': {str(p.relative_to(REPO)): hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}}
    (PAPER / 'artifacts/manuscript_provenance.json').write_text(json.dumps(provenance, indent=2) + '\n')
    print('Prepared three tables, three figures and provenance for 2,919 jobs.')


if __name__ == '__main__':
    main()
