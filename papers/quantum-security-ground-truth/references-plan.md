# Bibliography & Literature Review Search Plan (Elicit.com & Deep Research Playbook)

**Target Citation Budget:** 34–48 authoritative, peer-reviewed or official standards references (tight and rigorous for a 6–8 page short article).  
**Aligned Outline:** `papers/quantum-security-ground-truth/outline-and-plan.md` (`1 Introduction`, `2 Background`, `3 Materials and Methods`, `4 Results`, `5 Discussion`, `6 Conclusions and Future Work`).  
**Scope Boundary:** Strictly empirical benchmarking, cloud QPU & error-management economics, public vendor roadmaps, bounded PQC standards, and software security infrastructure. **No QAQS / ML prediction models, no NIST IR 8547, no PQC mathematical proofs.**  
**Golden Rule:** Every reference in `references.bib` must be verified via DOI, Crossref, official standard ID (NIST/IETF/ISO), primary arXiv/IACR ID, or dated official pricing/roadmap URL.

---

## 1. Ready-to-Paste Master Literature Review Prompt (Deep Research / Elicit / Perplexity / Consensus)

Copy and paste the block below directly into a research tool to gather verified references across all external buckets in one pass:

```text
I am writing a short empirical research article (6–8 pages, IEEE/Springer style) evaluating quantum computing as a concrete threat vector against production software security infrastructure.

Core argument:
1. Public discourse swings between hype ("current quantum processors will soon break internet cryptography") and complacency ("current processors cannot reliably factor 15, so post-quantum migration can wait").
2. We decompose production software security into eight modules (transport layer TLS/VPN, long-term archives, identity/certificates/PKI, software/firmware signing, key management/HSMs, bulk data at rest, passwords/hashes, and application access control) to separate modules facing immediate "capture today, decrypt later" risk from modules facing multi-year migration bottlenecks and low-risk modules.
3. Our empirical dataset covers 2,907 real hardware jobs across IBM Heron r2 (156q), Rigetti Cepheus-1-108Q (108q), and IonQ Forte-1 (36q), focusing on the RSA-breaking stack (QFT, Phase Estimation, Shor N=15) plus Grover's search, alongside real cloud QPU billing (IBM Resource Units, Amazon Braket tariffs, Qiskit Functions, Q-CTRL Fire Opal, Qedma QESEM) and public vendor roadmaps (IBM, Rigetti, IonQ).

Please conduct a rigorous literature review and return ONLY verified, peer-reviewed papers (IEEE, ACM, Nature, Science, PRX Quantum, Quantum, Rev. Mod. Phys., IACR/ASIACRYPT/EUROCRYPT/CRYPTO) and official primary standards or vendor technical documentation (NIST FIPS, IETF RFC/drafts, NSA/BSI/ENISA, IBM/Rigetti/IonQ primary papers) organized into these 7 topic buckets:

1. Fault-Tolerant Cryptanalytic Resource Estimates (2016–2026): Latest logical/physical qubit counts, gate counts, and runtimes to break RSA-2048, ECC-256, and apply Grover's algorithm to AES-128/256 and SHA-256; plus Mosca's inequality for transition timelines.
2. Experimental Factoring & NISQ Application Benchmarking (2013–2026): Real-hardware demonstrations and critiques of Shor's algorithm (including compilation shortcuts / "oversimplifying factoring") and application-oriented QPU benchmarking showing why physical qubit count misleads compared to circuit-depth/success-rate decay.
3. Production Software Security Infrastructure, Crypto-Agility & Cryptographic Inventory (2020–2026): Frameworks and empirical studies on Cryptographic Bill of Materials (CBOM), cryptographic agility, and multi-year migration bottlenecks in TLS, PKI, code/firmware signing, and HSM/KMS layers.
4. Cloud QPU Economics & Quantum Error Mitigation Overhead (2021–2026): Fundamental exponential sampling/runtime overhead bounds of quantum error mitigation (QEM) and error suppression versus fault-tolerant error correction, plus studies analyzing commercial cloud QPU pricing and economic access barriers.
5. Standardized Post-Quantum Cryptography (PQC) Overview & Guidance (2022–2026): Finalized NIST FIPS 203 (ML-KEM), FIPS 204 (ML-DSA), FIPS 205 (SLH-DSA), NIST HQC selection (2025), IETF hybrid TLS 1.3 key exchange (e.g., X25519MLKEM768), and major agency guidance (NSA CNSA 2.0, BSI, ENISA).
6. Production PQC Deployment Overheads (2020–2026): Empirical measurements of hybrid ML-KEM and ML-DSA in real TLS 1.3, PKI, and certificate chains (key/signature sizes, handshake latency, packet fragmentation, constrained devices).
7. Fault-Tolerant Hardware & Error-Correction Roadmaps (2023–2026): Peer-reviewed QEC milestones (qLDPC / gross codes, below-threshold surface codes, modular superconducting couplers, trapped-ion photonic interconnects) backing IBM, Rigetti, and IonQ roadmaps.

Strict exclusions:
- Do NOT include NIST IR 8547 (deprecated / excluded from scope).
- Do NOT include machine-learning fidelity/cost prediction papers.
- Do NOT include deep lattice/code/hash cryptographic math tutorials.
- Do NOT include consulting blogs, press releases without primary papers, or unverified citations.

Required output format for EVERY reference:
- Bucket number (1–7)
- Exact authors / organization, title, venue, and year
- Exact verified DOI, arXiv/IACR ID, NIST/IETF standard ID, or primary URL
- One-sentence summary of the exact quantitative bound or engineering finding it supports
- Clean BibTeX entry
```

---

## 2. Eight Bibliographic Buckets Mapped to the 6-Section Outline

| Bucket | Paper Section(s) | Target # Refs | What Claims They Support |
|---|---|---:|---|
| **B1. Quantum Cryptanalysis & FTQC Resource Estimates** | Sec 1, 3.3, 4.4 | 7–9 | Shor & Grover foundations; Mosca's Inequality; Gidney & Ekerå 2021 vs. Gidney 2025 (<1M noisy physical qubits for RSA-2048); ECC-256 (Roetteler 2017, Häner 2020, Litinski 2023); AES Grover (Grassl 2016, Jaques 2020). |
| **B2. Experimental Factoring & NISQ Decay Benchmarking** | Sec 1, 3.2, 4.1–4.2 | 6–8 | Prior experimental Shor attempts & "oversimplifying factoring" critique (Smolin et al. 2013); application-oriented QPU benchmarks (QED-C / Lubinski et al., Quantum Volume / Cross et al., volumetric/mirror benchmarks / Proctor et al.). |
| **B3. Software Security Infrastructure, Crypto-Agility & CBOM** | Sec 2.1, 5.1 | 6–8 | Cryptographic inventory / CBOM (CycloneDX / NIST NCCoE), crypto-agility architectures, enterprise TLS/PKI/HSM/code-signing migration lead times. |
| **B4. Cloud QPU Economics & Error-Management Overhead** | Sec 3.3, 4.3, 5.2 | 5–6 | Official IBM Quantum RU & Qiskit Functions pricing docs; Amazon Braket pricing docs; Q-CTRL Fire Opal & Qedma QESEM papers/pricing; fundamental sampling overhead of quantum error mitigation (Quek et al. / Takagi et al. / Cai et al. *Rev. Mod. Phys.* 2023). |
| **B5. PQC Standards & Deployment Guidance** | Sec 1, 2.2, 5.1 | 5–6 | NIST FIPS 203 (ML-KEM), FIPS 204 (ML-DSA), FIPS 205 (SLH-DSA), NIST HQC selection (2025), NSA CNSA 2.0 / BSI / ENISA guidance, IETF hybrid TLS (`X25519MLKEM768`). **Exclude NIST IR 8547.** |
| **B6. PQC Production Performance & Engineering Trade-offs** | Sec 2.2, 5.1 | 4–5 | Real-world deployment measurements (TLS handshake latency, MTU/fragmentation, certificate-chain size, embedded/IoT limits — Cloudflare, Chrome, Paquin et al., Kampanakis et al.). |
| **B7. Fault-Tolerant Hardware & Vendor Roadmaps** | Sec 3.3, 4.4 | 4–6 | qLDPC gross code (Bravyi et al. *Nature* 2024), sub-threshold QEC demonstrations (Google Quantum AI *Nature* 2024/2025, trapped-ion QEC), primary IBM / Rigetti / IonQ roadmap & technical papers. |
| **B8. Author's Verified Prior Work & Dataset DOIs** | Sec 3.1–3.3, Declarations | 4–5 | Prior QWARD / vTP / CIbSE / IEEE DataPort / Zenodo citations + co-authored QEM benchmark context (checked against `skills/phd-thesis/references/research-map.md`). |

---

## 3. Individual Ready-to-Paste Queries for Elicit.com

In Elicit, run **"Find papers"** and add extraction columns: *Year, Venue, Hardware or Cryptographic Target, Quantitative Bound or Cost, Methodology/Limitations, DOI*.

### Bucket B1 — Cryptanalytic Resource Estimates
1. `What are the most recent fault-tolerant quantum resource estimates (logical qubits, physical qubits, gate count, runtime) for breaking RSA-2048 and 256-bit elliptic curve cryptography (ECC)?`
2. `What are the quantum circuit resource estimates and depth constraints for applying Grover's algorithm to AES-128, AES-256, and SHA-256?`
3. `How is Mosca's inequality applied to quantify harvest-now-decrypt-later (store-now-decrypt-later) risk and post-quantum migration timelines?`

### Bucket B2 — Experimental Shor & NISQ Decay Benchmarking
4. `What experimental demonstrations of Shor's algorithm and Grover's algorithm have been executed on real NISQ quantum processors, and what compilation shortcuts or noise limitations prevent cryptographic scaling?`
5. `Why is physical qubit count an unreliable metric for real quantum processor performance in application-oriented quantum benchmarking studies?`

### Bucket B3 — Software Security Infrastructure, Crypto-Agility & CBOM
6. `What frameworks, empirical studies, and architectural patterns exist for cryptographic agility, Cryptographic Bill of Materials (CBOM), and migrating production software systems (TLS, PKI, KMS, code signing) to post-quantum cryptography?`
7. `Which components of enterprise software systems and cloud microservices architectures have the longest migration lead times during post-quantum cryptography transitions?`

### Bucket B4 — Cloud QPU Economics & Quantum Error Mitigation Overhead
8. `What are the fundamental sampling overhead bounds and runtime costs of quantum error mitigation and error suppression techniques compared to fault-tolerant quantum error correction?`
9. `What studies analyze the economic cost, cloud pricing models, and operational accessibility of commercial cloud quantum processors (IBM Quantum, Amazon Braket, Rigetti, IonQ)?`

### Bucket B6 — Real-World PQC Deployment Trade-offs
10. `What are the measured latency, bandwidth, certificate size, and packet-fragmentation overheads of deploying hybrid ML-KEM and ML-DSA in production TLS 1.3 and PKI systems?`

### Bucket B7 — Fault-Tolerant QEC Progress & Roadmaps
11. `What recent experimental and architectural advances in quantum error correction (qLDPC codes, surface codes, modular superconducting chiplets, and trapped-ion photonic interconnects) reduce physical qubit overhead for fault-tolerant quantum computing?`

---

## 4. Boolean Search Strings (Google Scholar / IEEE Xplore / ACM DL / Semantic Scholar)

- **B1 (FTQC Resource Estimates):** `("RSA-2048" OR "elliptic curve" OR "AES-128") AND ("resource estimate" OR "noisy qubits" OR "logical qubits" OR "Toffoli") AND ("Shor" OR "Grover") AND (2020..2026)`
- **B2 (NISQ Factoring & Decay):** `("Shor's algorithm" OR "Grover's algorithm") AND ("real quantum" OR "NISQ" OR "superconducting" OR "trapped ion") AND ("benchmark" OR "decay" OR "fidelity" OR "oversimplifying")`
- **B3 (Software Crypto-Agility & CBOM):** `("post-quantum" OR "quantum-safe") AND ("cryptographic agility" OR "crypto-agility" OR "CBOM" OR "cryptographic inventory") AND ("software architecture" OR "enterprise" OR "migration")`
- **B4 (Cloud QPU Pricing & QEM Overhead):** `("quantum error mitigation" OR "Fire Opal" OR "Qiskit Functions" OR "Amazon Braket") AND ("sampling overhead" OR "pricing" OR "cost" OR "QPU time" OR "exponential")`
- **B6 (Production PQC Overhead):** `("ML-KEM" OR "Kyber" OR "ML-DSA" OR "Dilithium") AND ("TLS 1.3" OR "PKI" OR "X.509" OR "hybrid") AND ("latency" OR "overhead" OR "measurement" OR "deployment")`

---

## 5. Already-Verified Anchor References (Zero Search Needed)

### 5.1 Author's Prior Work & Data Availability (Checked Against `skills/phd-thesis/references/research-map.md`)
| Key | Citation | Verified Identifier | Claim Allowed in This Paper |
|---|---|---|---|
| `marquez2025cibse` | Marquez, Ojeda, Garcés (CIbSE 2025 poster) | `10.5753/cibse.2025.35330` | Motivates quality attributes and pre/post-runtime measurement for hybrid quantum–classical systems. |
| `marquez2025qward` | Marquez Barrios, Garcés, Sierra-Sosa (IEEE CHILECON 2025) | Paper `10.1109/CHILECON66915.2025.11476435`; Software `10.5281/zenodo.18773713` | QWARD circuit-metric toolkit used to extract transpiled gate/depth counts and compute output fidelity metrics (no ML modeling). |
| `marquez2025vtp` | Márquez, Sierra-Sosa, Garcés (*IEEE Access*, vol. 13, pp. 209266–209281, 2025) | `10.1109/ACCESS.2025.3639914` | Prior cross-provider benchmarking evidence (IBM Sherbrooke, Rigetti Ankaa-3) on structural decay. |
| `marquez2026dsr` | Marquez, Sierra, Garcés (*EPJ Quantum Technology*, **under review**) | Artifact `10.5281/zenodo.22679268` (no paper DOI) | Defines Differential Success Rate (DSR) for peak-dominance validation. **Must cite strictly as "under review".** |
| `sierra2026qem` | Sierra-Sosa, Garcia-Zapirain, Marquez, Garcés (co-authored manuscript) | Dataset `10.21227/z94n-8n82`; Code `10.5281/zenodo.22695798` | Contextual reference on practical error suppression/mitigation tools (Q-CTRL Fire Opal, Qedma QESEM on `ibm_pittsburgh`). |
| `marquez2026dataset` | `estimating-quantum-circuit` Zenodo archive | `10.5281/zenodo.24486377` | Data and code availability archive for the regenerated multi-provider dataset. |

*Note: Do **not** cite `on-limitation-metrics` (unpublished draft) unless submitted/public before finalization. Do **not** mention QAQS.*

### 5.2 Core External Standards & Landmark Papers (Verify Exact Bibliographic Fields Before Locking `.bib`)
- **Shor (1994 / 1997):** *SIAM J. Comput.* 26(5), 1484–1509 (1997).
- **Grover (1996):** *STOC 1996*, pp. 212–219.
- **Smolin, Smith, Vargo (2013):** "Oversimplifying quantum factoring," *Nature* 499, 163–165.
- **Mosca (2018):** "Cybersecurity in an Era with Quantum Computers: Will We Be Ready?" *IEEE Security & Privacy* 16(5), 38–41.
- **Roetteler, Naehrig, Svore, Lauter (2017):** "Quantum Resource Estimates for Computing Elliptic Curve Discrete Logarithms," *ASIACRYPT 2017*.
- **Jaques, Naehrig, Roetteler, Virdia (2020):** "Implementing Grover Oracles for Quantum Key Search on AES and LowMC," *EUROCRYPT 2020*.
- **Gidney & Ekerå (2021):** "How to factor 2048 bit RSA integers in 8 hours using 20 million noisy qubits," *Quantum* 5, 433.
- **Cai et al. (2023):** "Quantum error mitigation," *Rev. Mod. Phys.* 95, 045005 (fundamental sampling overhead of QEM).
- **Bravyi et al. (2024):** "High-threshold and low-overhead fault-tolerant quantum memory," *Nature* 627, 778–782 (IBM qLDPC foundation).
- **Gidney (2025):** "How to factor 2048 bit RSA integers with less than a million noisy qubits," *arXiv:2505.15917*.
- **NIST FIPS 203 (2024), FIPS 204 (2024), FIPS 205 (2024), NIST HQC Selection (2025).**

---

## 6. Workflow to Return Results & Build `references.bib`

1. Paste the **Master Prompt** (Section 1) into Deep Research / Perplexity / Consensus, and/or run the **11 Elicit queries** (Section 3).
2. Save Elicit CSV or BibTeX exports into `papers/quantum-security-ground-truth/bibliography/elicit-exports/` (or paste raw outputs back in chat).
3. Exclude consulting whitepapers with unsubstantiated "Q-Day" dates, secondary blogs without primary links, and NIST IR 8547.
4. Once returned, verify every DOI/URL and compile the clean `papers/quantum-security-ground-truth/references.bib` linked to `claim-evidence-matrix.md`.
