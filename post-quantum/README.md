# Post-Quantum Interactive Light Version (`post-quantum/`)

Live site: **https://xthecapx.github.io/estimating-quantum-circuit/post-quantum/**

This is the **interactive light version** (science-communication companion) of the manuscript **"Measuring the scalability of cryptanalytic algorithm components for risk assessment"** (`papers/quantum-security-ground-truth/`).

## Data Lineage & Scope

- **Single source of truth:** All empirical figures, intervals, runtime cohorts, and SHA-256 provenance records are read offline by `post-quantum/build.py` directly from `papers/quantum-security-ground-truth/artifacts/`, with the manuscript title synced from `papers/quantum-security-ground-truth/main.tex` and the compiled PDF copied from `papers/quantum-security-ground-truth/main.pdf`.
- **Strict manuscript scope:** Zero QPU calls, zero QAQS or ML prediction models, zero commercial pricing, zero general provider rankings, and zero Q-Day countdown predictions.
- **Bilingual:** Built-in English (`EN`) and Spanish (`ES`) toggle in the top navigation bar.

## Quick Start

From the repository root (Node >= 22.12, Python 3.11+ with stdlib only):

```sh
npm ci --prefix post-quantum
python3 post-quantum/build.py
npm run dev --prefix post-quantum       # http://localhost:5174
```

## Verification

```sh
python3 post-quantum/build.py
npm run check --prefix post-quantum
npm test --prefix post-quantum
npm run build --prefix post-quantum
npm run e2e --prefix post-quantum
```

## Activating the Live Journal Link Upon Publication

Edit `post-quantum/src/lib/data/publication.ts`:

```ts
status: "published",
journalUrl: "https://www.nature.com/articles/...",
journalDoi: "10.1038/...",
```

Once updated, the header, hero, and footer automatically display the live *npj Quantum Information* article link alongside the bundled PDF and Zenodo archive.
