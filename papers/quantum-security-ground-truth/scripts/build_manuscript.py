#!/usr/bin/env python3
"""Compile the article and verify a minimal arXiv source bundle offline."""
import re
import shutil
import subprocess
import tarfile
import tempfile
from pathlib import Path

PAPER = Path(__file__).resolve().parents[1]


def compile_at(directory):
    subprocess.run(['latexmk', '-pdf', '-interaction=nonstopmode', '-halt-on-error',
                    '-file-line-error', '-outdir=build', 'main.tex'], cwd=directory, check=True)
    log = (directory / 'build/main.log').read_text(errors='replace')
    if 'There were undefined references' in log or 'There were undefined citations' in log:
        raise RuntimeError('Unresolved references or citations in final build')


def main():
    compile_at(PAPER)
    tex = (PAPER / 'main.tex').read_text()
    references = tex + ''.join(p.read_text() for p in (PAPER / 'tables').glob('*.tex'))
    keys = {key.strip() for group in re.findall(r'\\cite\w*\{([^}]+)\}', references)
            for key in group.split(',')}
    with tempfile.TemporaryDirectory(prefix='qsec-arxiv-') as temporary:
        stage = Path(temporary)
        shutil.copy2(PAPER / 'main.tex', stage / 'main.tex')
        shutil.copy2(PAPER / 'build/main.bbl', stage / 'main.bbl')
        for name in ['Bib.bib', 'manuscript-references.bib']:
            contents = (PAPER / name).read_text(encoding='utf-8-sig')
            entries = [m[0] for m in re.finditer(r'@\w+\{([^,]+),\n.*?\n\}', contents, re.S)
                       if m[1] in keys]
            (stage / name).write_text('\n\n'.join(entries) + '\n')
        includes = re.findall(r'\\(?:includegraphics(?:\[[^]]*\])?|input)\{([^}]+)\}', tex)
        for name in includes:
            source = PAPER / name
            if not source.is_file():
                raise FileNotFoundError(source)
            destination = stage / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
        # The submission is explicitly allowlisted; no context files or raw data.
        files = sorted(p.relative_to(stage) for p in stage.rglob('*') if p.is_file())
        compile_at(stage)
        archive = PAPER / 'arxiv-source.tar.gz'
        with tarfile.open(archive, 'w:gz') as bundle:
            for name in files:
                bundle.add(stage / name, arcname=str(name), recursive=False)
        shutil.copy2(PAPER / 'build/main.pdf', PAPER / 'main.pdf')
        (PAPER / 'build/submission-files.txt').write_text('\n'.join(map(str, files)) + '\n')
        print(f'Compiled {PAPER / "main.pdf"}; verified independent source build: {archive}')
        print(f'{len(keys)} cited sources; {len(files)} submission files.')


if __name__ == '__main__':
    main()
