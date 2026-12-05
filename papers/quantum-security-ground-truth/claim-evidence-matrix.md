# Claim-to-Evidence Tracking Sheet (Template)

Use this sheet during drafting to ensure every quantitative claim, security module risk tier, pricing figure, roadmap milestone, and PQC deadline traces to either (a) a reproducible local script output or (b) a verified bibliographic key / official dated URL in `references.bib`. **Zero QAQS / zero ML prediction claims.**

| Paper Section | Claim ID | Specific Claim | Evidence Type | Exact Source / Bib Key | Verified? |
|---|---|---|---|---|---|
| Sec 1 | C1.1 | Mosca's Inequality ($X + Y > Z$) governs transition urgency for quantum as a threat vector | Literature | `mosca2018` | [ ] |
| Sec 2.1 | C2.1 | Asymmetric key exchange + long-lived data create capture-today, decrypt-later exposure today (M1, M2, M5) | Standards / Lit | `mosca2018`, Elicit B3 | [ ] |
| Sec 2.1 | C2.2 | PKI / signing / HSM migration requires multi-year lead times (M3, M4, M5) | Literature | Elicit B3, B6 | [ ] |
| Sec 2.1 | C2.3 | AES-256 and SHA-384/512/SHA-3 remain quantum-resistant against Grover | Standards / Lit | `jaques2020`, Elicit B5 | [ ] |
| Sec 2.2 | C2.4 | NIST FIPS 203 (ML-KEM), FIPS 204 (ML-DSA), FIPS 205 (SLH-DSA), and HQC standardize PQC replacements | Standards | `nist_fips_203..205`, Elicit B5 | [ ] |
| Sec 2.2 | C2.5 | Hybrid ML-KEM/ML-DSA introduces measurable key/signature size & handshake overheads | Literature | Elicit B6 | [ ] |
| Sec 3.1 | C3.1 | Corpus totals 2,907 jobs across 3 providers (IBM 2,681; Rigetti 216; IonQ 10) | Local Data | `scripts/build_qsec_ground_truth_artifacts.py` | [x] |
| Sec 4.1 | C4.1 | Shallow controls (GHZ up to 20q, BV up to 15q) stay high while crypto primitives decay steeply (decay slopes) | Local Data | `artifacts/empirical_benchmark_summary.csv`, `report/*/decay/report.md` | [x] |
| Sec 4.1 | C4.2 | Grover collapses at 5q (~517 2Q gates) on IBM Heron and 4q on Rigetti Cepheus | Local Data | `artifacts/grover_scaling_detail.csv` | [x] |
| Sec 4.2 | C4.3 | Shor ($N=15$) $a=2, 7$ sit at uniform noise floor even with twirling + DD on IBM Heron | Local Data | `artifacts/shor_n15_detail.csv` | [x] |
| Sec 4.3 | C4.4 | Observed IBM billing across 2,277 jobs = 75.964 RU (~1.97 s median/job, ~\$3.15 PAYG; Shor 203 jobs = \$742.64 PAYG) | Local Data + Official Tariff | `artifacts/observed_cloud_pricing.csv`, IBM Pricing | [x] |
| Sec 4.3 | C4.5 | Exact AWS Braket costs: Rigetti Cepheus \$0.74/job (1,024 shots); IonQ Forte-1 \$8.30 (100 shots) / \$82.22 (1,024 shots) | Local Data + Official Tariff | `artifacts/observed_cloud_pricing.csv`, AWS Braket Pricing | [x] |
| Sec 4.3 | C4.6 | Qiskit Functions require Flex (\$28.8k/yr) / Premium (\$249.6k/yr) plans; Q-CTRL Fire Opal SaaS starts ~\$5k/mo; QEM carries steep runtime overhead | Official Pricing + Lit | IBM Docs, AWS Marketplace, `cai2023qem`, `context/g_Quantum_Error_Management_in_Practice.pdf` | [ ] |
| Sec 4.4 | C4.7 | RSA-2048 factoring requires <1M noisy physical qubits (<1 week); ECC-256 ~2,330 logical qubits | Literature | `gidney2025`, `roetteler2017`, `haner2020` | [ ] |
| Sec 4.4 | C4.8 | IBM Starling (2029: 200 logical, $10^8$ gates) and Blue Jay (2033+: 2,000 logical, $10^9$ gates) | Vendor Primary | IBM Roadmap + `bravyi2024` | [ ] |
| Sec 4.4 | C4.9 | Rigetti Cepheus-1-108Q (2026) → 300+ (mid-2028) → ~1,000 physical (~2029) | Vendor Primary | Rigetti Roadmap / SEC filings | [ ] |
| Sec 4.4 | C4.10 | IonQ Forte/Tempo → 10k–20k physical (2027–2028) → 2M physical / 40k–80k logical (2030) | Vendor Primary | IonQ Roadmap / Walking Cat | [ ] |
| Sec 5.1 | C5.1 | CBOM, crypto-agility, and hybrid-KEM-first sequencing mitigate capture-today, decrypt-later exposure and lock-in | Standards / Lit | Elicit B3, B5 | [ ] |
