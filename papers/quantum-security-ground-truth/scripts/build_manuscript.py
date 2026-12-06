#!/usr/bin/env python3
"""Compile the article and verify minimal arXiv (.tar.gz) and Overleaf (.zip) source bundles offline."""
import os
import re
import shutil
import subprocess
import tarfile
import tempfile
import zipfile
from pathlib import Path

PAPER = Path(__file__).resolve().parents[1]


def tex_env() -> dict[str, str]:
    env = os.environ.copy()
    texbin = '/Library/TeX/texbin'
    if Path(texbin).is_dir() and texbin not in env.get('PATH', '').split(':'):
        env['PATH'] = f"{texbin}:{env.get('PATH', '')}"
    return env


def compile_at(directory: Path) -> str:
    subprocess.run(
        [
            'latexmk',
            '-pdf',
            '-interaction=nonstopmode',
            '-halt-on-error',
            '-file-line-error',
            '-outdir=build',
            'main.tex',
        ],
        cwd=directory,
        env=tex_env(),
        check=True,
    )
    log = (directory / 'build/main.log').read_text(errors='replace')
    if 'There were undefined references' in log or 'There were undefined citations' in log:
        raise RuntimeError('Unresolved references or citations in final build')
    return log


def main() -> None:
    log = compile_at(PAPER)
    overfull = re.findall(r'Overfull \\hbox.*', log)
    blg = (PAPER / 'build/main.blg').read_text(errors='replace')
    bib_warnings = [l for l in blg.splitlines() if l.startswith('Warning--')]

    tex = (PAPER / 'main.tex').read_text()
    references = tex + ''.join(p.read_text() for p in (PAPER / 'tables').glob('*.tex'))
    keys = {
        key.strip()
        for group in re.findall(r'\\cite\w*\{([^}]+)\}', references)
        for key in group.split(',')
    }

    bib_names = [
        name.strip() + '.bib'
        for group in re.findall(r'\\bibliography\{([^}]+)\}', tex)
        for name in group.split(',')
    ]

    with tempfile.TemporaryDirectory(prefix='qsec-bundle-') as temporary:
        stage = Path(temporary)
        shutil.copy2(PAPER / 'main.tex', stage / 'main.tex')
        shutil.copy2(PAPER / 'build/main.bbl', stage / 'main.bbl')
        for name in bib_names:
            contents = (PAPER / name).read_text(encoding='utf-8-sig')
            entries = [
                m[0]
                for m in re.finditer(r'@\w+\{([^,]+),\n.*?\n\}', contents, re.S)
                if m[1] in keys
            ]
            (stage / name).write_text('\n\n'.join(entries) + '\n')
        includes = re.findall(r'\\(?:includegraphics(?:\[[^]]*\])?|input)\{([^}]+)\}', tex)
        for name in includes:
            source = PAPER / name
            if not source.is_file():
                raise FileNotFoundError(source)
            destination = stage / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)

        # Verify independent compilation in staged clean directory
        files = sorted(p.relative_to(stage) for p in stage.rglob('*') if p.is_file())
        compile_at(stage)

        # 1) arXiv source tarball (includes main.bbl)
        arxiv_archive = PAPER / 'arxiv-source.tar.gz'
        with tarfile.open(arxiv_archive, 'w:gz') as bundle:
            for name in files:
                bundle.add(stage / name, arcname=str(name), recursive=False)

        # 2) Clean Overleaf .zip (includes main.tex, references.bib, figures/*, tables/*; excludes main.bbl so Overleaf runs BibTeX cleanly)
        overleaf_files = [f for f in files if f.name != 'main.bbl']
        overleaf_zip = PAPER / 'overleaf-quantum-security-v2.zip'
        with zipfile.ZipFile(overleaf_zip, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
            for name in overleaf_files:
                zf.write(stage / name, arcname=str(name))

        # Verify Overleaf zip compiles cleanly from scratch without prebuilt .bbl
        with tempfile.TemporaryDirectory(prefix='qsec-overleaf-test-') as ov_tmp:
            ov_dir = Path(ov_tmp)
            with zipfile.ZipFile(overleaf_zip, 'r') as zf:
                zf.extractall(ov_dir)
            compile_at(ov_dir)

        shutil.copy2(PAPER / 'build/main.pdf', PAPER / 'main.pdf')
        (PAPER / 'build/submission-files.txt').write_text('\n'.join(map(str, files)) + '\n')
        print(f'Compiled {PAPER / "main.pdf"}')
        print(f'Verified arXiv bundle:    {arxiv_archive} ({len(files)} files)')
        print(f'Verified Overleaf bundle: {overleaf_zip} ({len(overleaf_files)} files)')
        print(f'Cited sources: {len(keys)} | Overfull hboxes: {len(overfull)} | BibTeX warnings: {len(bib_warnings)}')
        for w in overfull[:10]:
            print('  OVERFULL:', w)
        for w in bib_warnings[:10]:
            print('  BIBWARN:', w)


if __name__ == '__main__':
    main()
