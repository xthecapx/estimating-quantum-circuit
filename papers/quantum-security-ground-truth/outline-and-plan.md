# Manuscript Outline and Execution Plan

**Style Skill:** `skills/quantum-paper-writing/SKILL.md` (community-of-practice standard headings, disciplined empirical prose, minimal acronyms, American English)  
**Target Length:** 4,000–5,200 words (approx. 6–8 two-column pages, short article)  
**Scope Boundary:** Strictly empirical benchmarking (success-rate decay and Shor order-finding analysis), observed cloud QPU and error-management pricing, public vendor roadmaps, bounded post-quantum cryptography overview, and software security infrastructure requirements. **No QAQS, no ML prediction models, no NIST IR 8547.**  
**Planned Visuals (semantic names):** `security_infrastructure_map`, `decay_wall`, `shor_n15_reality`, `capability_gap_roadmap`  
**Planned Tables (semantic names):** `security_risk_matrix`, `empirical_benchmark_summary`, `observed_cloud_pricing`, `roadmaps_vs_thresholds`

---

## 1. Standard Section-by-Section Outline

### Abstract (~180–220 words)
Single cohesive paragraph following the `g_Quantum_Error_Management_in_Practice.pdf` pattern:
- Tension between public claims that quantum computers will imminently break internet cryptography and the noisy reality of current cloud processors.
- Exact empirical scope: 2,907 completed hardware jobs across five commercial quantum processing units (QPUs) from three providers (IBM Heron r2, Rigetti `Cepheus-1-108Q`, and IonQ `Forte-1`), paired with real cloud billing data and public vendor roadmaps.
- Core quantitative results (RSA-breaking building blocks decay sharply on superconducting chips; Shor `N=15` order-4 circuits sit at the random guessing baseline despite error suppression; observed per-job and middleware pricing bounds; roadmap gaps against ECC-256 and RSA-2048).
- Practical software-engineering takeaway: which security modules require action now versus multi-year planning, and explicit scope statement (no claim of provider superiority or quantum advantage).

---

### 1 Introduction (~500 words)
- **Context and problem tension:** Cloud-accessible superconducting and trapped-ion processors now advertise dozens to more than one hundred qubits, prompting urgent calls to migrate all software immediately to post-quantum cryptography (PQC). At the same time, noisy intermediate-scale quantum (NISQ) hardware remains far below fault-tolerant scale, leading some engineering teams to postpone migration indefinitely.
- **Framing quantum computing as a threat vector:** Security engineering evaluates a threat vector jointly across target system exposure, physical execution capability, operational cost, and arrival timeline (Mosca's inequality). Evaluating only nominal qubit counts obscures where real risk sits in production software.
- **Contributions (concise prose or brief bold lead-ins, no bullet sprawl):**
  1. A module-level decomposition of security in real software systems (eight modules, M1–M8) classifying capture-today-decrypt-later exposure, multi-year migration bottlenecks, and low-risk modules.
  2. Multi-provider empirical hardware benchmarks (2,907 jobs across IBM, Rigetti, and IonQ) focusing on the RSA-breaking algorithm stack (Quantum Fourier Transform, Quantum Phase Estimation, and Shor's algorithm) alongside observed cloud QPU and error-management pricing.
  3. A grounded comparison of public IBM, Rigetti, and IonQ hardware roadmaps against published fault-tolerant cryptanalytic thresholds, paired with a bounded overview of standardized PQC replacements and concrete engineering requirements.
- **Explicit non-claims:** State plainly that this work does not introduce predictive models, does not claim general superiority for any hardware or middleware vendor, and does not provide a mathematical tutorial on post-quantum cryptographic schemes.
- **Closing roadmap sentence:** *"The remainder of the paper is organized as follows. Section 2 reviews software security infrastructure and post-quantum cryptography standards. Section 3 details the hardware, benchmark workloads, pricing sources, and statistical methods. Section 4 reports the empirical hardware results, execution costs, and roadmap comparisons. Section 5 discusses migration requirements, scope of claims, and limitations. Finally, Section 6 presents the conclusions and directions for future work."*

---

### 2 Background (~1,050 words)

#### 2.1 Security Architecture in Production Software Systems (~650 words)
Decompose a typical cloud and microservices software stack into **eight distinct security modules (`M1–M8`)** shown visually in `security_infrastructure_map` and summarized in `security_risk_matrix`:

| ID | Security Module | Typical Primitives | Quantum Attack Vector | Capture Today, Decrypt Later? | Migration Lead Time | Risk Alert Tier |
|---|---|---|---|---|---|---|
| M1 | **Transport Layer** (TLS 1.3, VPN) | Elliptic-curve Diffie–Hellman, RSA key exchange | Shor | **Yes** (if captured traffic has long secrecy value) | Medium (1–3 yr) | **Critical — Act now** |
| M2 | **Long-Term Archives** (backups, regulated records) | Asymmetric key wrapping + AES-256; archival signatures | Shor | **Yes** (10–30+ yr confidentiality horizon) | High | **Critical — Act now** |
| M3 | **Identity and Certificates** (certificates, login tokens, SSH) | RSA-2048/3072, ECDSA, Ed25519 | Shor | No (ephemeral authentication cannot be retroactively forged) | **Very high** (3–7 yr) | **High — Plan early** |
| M4 | **Software Signing** (code, containers, firmware) | RSA, ECDSA, Ed25519 | Shor | No (except encrypted firmware payloads) | **Very high** (5–15 yr for hardware roots) | **High — Plan early** |
| M5 | **Key Management** (key wrapping, vaults, hardware security modules) | RSA/ECC key wrapping, AES-256 envelope keys | Shor | **Yes** (if wrapped keys or backups are exfiltrated) | **Very high** (hardware refresh cycles) | **High — Architectural bottleneck** |
| M6 | **Bulk Data at Rest** (database, disk encryption) | AES-256, ChaCha20 | Grover (quadratic speedup only) | No (with 256-bit keys and safe key wrapping) | Low | **Low–Moderate — Hygiene** |
| M7 | **Passwords and Hashes** (password hashing, SHA-3, MACs) | Argon2id, bcrypt, SHA-256/384/512, SHA-3 | Grover / collision bounds | No | Low | **Low — Hygiene** |
| M8 | **App Access and State** (roles, sessions, access control) | Symmetric MACs, random session tokens | None directly (inherits M1/M3 trust) | No | Low | **Low — No direct rewrite** |

- Explain in plain English (one concise paragraph, no jargon contractions) why confidentiality modules (`M1`, `M2`, `M5`) face risk *today* when recorded ciphertext must remain secret past the arrival of fault-tolerant quantum computers, whereas signing and certificate modules (`M3`, `M4`, `M5`) require early planning solely because replacing trust roots and hardware modules takes years.
- **Visual & Table:** `security_infrastructure_map`, `security_risk_matrix`.

#### 2.2 Post-Quantum Cryptography Standards (~400 words)
*Strictly bounded overview — no mathematical constructions or lattice/code proofs.*
- Summarize NIST's finalized standards replacing Shor-vulnerable asymmetric cryptography: **FIPS 203 (ML-KEM)** for key establishment (priority for protecting confidentiality), **FIPS 204 (ML-DSA)** for primary digital signatures, **FIPS 205 (SLH-DSA)** as a stateless hash-based signature backup, and **HQC** selected as a code-based key-encapsulation backup.
- Explain hybrid key exchange (combining classical elliptic-curve exchange with ML-KEM, such as `X25519MLKEM768`) as the practical transition bridge, and note that symmetric AES-256 and modern SHA-384/512/SHA-3 hashes do not require wholesale replacement.
- Note concrete software-engineering trade-offs measured in production deployments: larger public keys, ciphertexts, and signatures (kilobytes rather than dozens of bytes), which increase handshake payloads, certificate-chain sizes, and memory overhead on constrained devices.

---

### 3 Materials and Methods (~850 words)

#### 3.1 Hardware and Execution Protocol
- Describe the canonical multi-provider corpus of **2,907 completed QPU jobs** executed in late 2026 across three cloud providers and five commercial processors:
  - **IBM Quantum (Heron r2, 156 physical qubits, controlled-Z native gate):** `ibm_fez` (1,340 jobs), `ibm_kingston` (1,257 jobs), and `ibm_marrakesh` (84 jobs), executed at 1,024 shots with Qiskit optimization level 3 and fixed transpiler seed. Report observed median calibration properties (two-qubit gate error `0.138%–0.186%`, readout error `0.537%–0.830%`, $T_1 = 149\text{–}253\;\mu\text{s}$).
  - **Rigetti via Amazon Braket (`Cepheus-1-108Q`, 108-qubit modular chiplet superconducting QPU):** 216 jobs at 1,024 shots.
  - **IonQ via Amazon Braket (`Forte-1`, 36-qubit trapped-ion, all-to-all connectivity):** 10 exploratory jobs at 100 shots providing a small-sample architectural and economic contrast.
- Note explicitly that Shor ($N=15$) circuits on IBM Heron r2 ran with **gate twirling and dynamical decoupling enabled**, whereas all other workloads ran unmitigated; note that pre-runtime transpiled circuit counts and post-runtime metrics were computed with the QWARD toolkit.

#### 3.2 Benchmark Workloads and Success Metrics
- **Workload selection rationale:** Focus primary analysis on the three-layer **RSA-breaking algorithm stack**: (1) **Quantum Fourier Transform (QFT)** roundtrip (`SR2–SR10`, the period-extraction engine and the only RSA-stack workload executed with identical circuits across all three providers), (2) **Quantum Phase Estimation (QPE)** (`3–11` qubits, eigenphase recovery), and (3) **Shor's order-finding algorithm** for $N=15$ (`6–10` qubits, three bases $a \in \{4, 2, 7\}$ across counting widths $M \in \{2..6\}$). Retain Grover's search (`2–5` qubits) and shallow baselines (GHZ, Bernstein–Vazirani) concisely in `empirical_benchmark_summary` to contrast symmetric search and shallow-circuit decay.
- **Success Rate definition (aligned with `g_Quantum_Error_Management_in_Practice.pdf`, Section 2.2.6):** For single-target circuits, $P_{\text{exact}} = C(s^*) / N_{\text{shots}}$ counts the exact fraction of shots matching the ideal bitstring $s^*$. For Shor order finding, $P_{\text{success}} = \sum_{s \in S^*} C(s) / N_{\text{shots}}$ counts shots whose continued-fraction post-processing recovers the true order $r$.
- **Normalized Signal for Shor ($N=15$):** Define $(P_{\text{observed}} - P_{\text{random}}) / (P_{\text{ideal}} - P_{\text{random}})$ with $P_{\text{ideal}} = 0.50$ and exact uniform-noise baseline $P_{\text{random}}$ (25% at $M=3$ down to 3.125% at $M=6$ for order-4 bases), placing random guessing at 0% and ideal execution at 100%.

#### 3.3 Cloud Pricing, Error Management, and Roadmap Sources
- **Observed cloud billing (no cost-prediction model):** Extract actual IBM Resource Unit (RU) usage (`g.cost_rus`, 1 RU = 60 s QPU time) across the 2,277 IBM jobs reporting RU telemetry and convert using published IBM plan rates (Pay-As-You-Go \$96/RU, Flex \$72/RU, Premium \$48/RU). Compute exact Amazon Braket charges using the published per-task (\$0.30) plus per-shot tariffs (\$0.000425/shot for Rigetti `Cepheus-1-108Q`; \$0.08000/shot for IonQ `Forte-1`).
- **Error-management middleware context:** Ground Qiskit Functions, Q-CTRL Performance Management (`q-ctrl/performance-management`), and Qedma QESEM (`qedma/qesem`) using published plan/marketplace tiers alongside the empirical QPU-time measurements from our cross-stack benchmark on `ibm_pittsburgh` (`g_Quantum_Error_Management_in_Practice.pdf`).
- **Public roadmaps and cryptanalytic baselines:** Compile primary published vendor roadmaps (IBM, Rigetti, IonQ) against peer-reviewed fault-tolerant resource estimates (Gidney 2025 for RSA-2048; Roetteler et al. 2017 / Häner et al. 2020 for ECC-256; Jaques et al. 2020 for AES-128).

#### 3.4 Statistical Analysis
- Repeated executions of one circuit configuration are not independent. Aggregate repetitions within each configuration (`meta.config_id`) first, and compute 95% percentile bootstrap confidence intervals (1,000 resamples, fixed seed 42) over configurations. Report observed minimum-to-maximum job envelopes alongside provider means in `decay_wall` Panel B to expose run-to-run and chip-to-chip variability.

---

### 4 Results (~1,150 words)

#### 4.1 Multi-Provider Decay of RSA-Breaking Building Blocks
- Present `decay_wall` and `empirical_benchmark_summary`:
  - Across all three IBM Heron r2 chips (156 physical qubits), Phase Estimation decays from ~96% mean success at 3 qubits to ~28% at 11 qubits; matched full QFT (`SR`) decays from ~95% at 2 qubits to ~9% at 10 qubits. Adding modular arithmetic for $N=15$ drops raw success even further despite error suppression.
  - Across providers on the matched `QFT (SR)` suite (`decay_wall` Panel B), Rigetti `Cepheus-1-108Q` decays from 91% (2q) to <1.2% by 6–8 qubits; IBM Heron r2 spans wide chip-to-chip variability (e.g., 12%–46% at 8q, 2%–22% at 10q); IonQ `Forte-1` holds 98%–99% at 3–6 qubits (single-job exploratory runs) thanks to all-to-all trapped-ion connectivity, bounded by 36 physical qubits.
  - Note concisely from `empirical_benchmark_summary` that Grover's symmetric search collapses by 5 qubits (~517 2Q gates, 7%–19% raw success on IBM Heron) and 4 qubits on Rigetti (11.6% raw), whereas shallow controls (GHZ up to 20q, BV up to 15q) retain ~76%–83% mean success—demonstrating why physical qubit count misleads on cryptographic risk.

#### 4.2 Shor Order-Finding Analysis ($N=15$)
- Present `shor_n15_reality` with the explanatory paragraph on raw success vs. normalized signal:
  - Both general order-4 bases (`a=2`: 153–225 2Q gates; `a=7`: 1,096–1,167 2Q gates, depth ~3,922–4,038) sit flat at **0% normalized signal** across $M=3..6$ on IBM Heron r2 despite gate twirling and dynamical decoupling active.
  - Only the shallow compiled order-2 family (`a=4`, 59–115 2Q gates) retains 9%–34% normalized signal.
  - Emphasize the metric-interpretation pitfall: raw Shor success falls from ~25% to ~3% even for pure noise because $P_{\text{random}}$ shrinks with $M$.

#### 4.3 Cloud Execution Cost and Error-Management Overhead
- Present `observed_cloud_pricing`:
  - **IBM Quantum (2,277 RU-reported jobs, 1,024 shots):** `75.964 RU` (`4,557.8 s`) total = **\$7,292.55** PAYG equivalent (\$3,646 at Premium \$48/RU). Standard job median `1.97 s` (**\$3.15 PAYG**), with ~86% per-job overhead (`~0.27 s` circuit runtime). Shor `N=15` (203 RU-reported jobs) consumed `7.736 RU` (**\$742.64 PAYG**, median `2.10 s`, max `2.83 s`, \$3.36–\$4.53/job) merely to confirm noise-floor outputs for `a=2, 7`.
  - **Amazon Braket:** Rigetti `Cepheus-1-108Q` cost **\$0.74/job** at 1,024 shots (**\$158.80** across 216 jobs). IonQ `Forte-1` cost **\$8.30/job** at 100 shots (**\$83.00** across 10 jobs), scaling to **\$82.22/job** at 1,024 shots and **\$200.30** at its 2,500-shot mitigation floor (~112× Rigetti per 1,024-shot job).
  - **Commercial error management (Qiskit Functions, Q-CTRL, Qedma):** Enterprise catalog access requires Flex (\$28.8k/yr floor) or Premium (\$249.6k/yr floor) plans; standalone Q-CTRL Fire Opal listings start near \$5,000/month (\$60k/yr) plus QPU runtime. Citing `g_Quantum_Error_Management_in_Practice.pdf` on `ibm_pittsburgh` (Heron r3), Q-CTRL rescued QPE at 30 counting qubits from 0.000% to 12.69% at ~20–29 s QPU time, whereas unbiased mitigation (QESEM) applies only to expectation-value estimation (not bitstring sampling needed for Shor) and required 211–311 s per job (7.5×–11.1× Q-CTRL).

#### 4.4 Public Hardware Roadmaps and Cryptographic Thresholds
- Present `capability_gap_roadmap` and `roadmaps_vs_thresholds`:
  - Contrast the 2026 empirical NISQ ceiling (0 fault-tolerant logical qubits, ~50–500 usable 2Q gates) against IBM (`Starling` 2029: 200 logical qubits / $10^8$ gates; `Blue Jay` 2033+: 2,000 logical qubits / $10^9$ gates), Rigetti (`Cepheus-1-108Q` → 300+ physical mid-2028 → ~1,000 physical ~2029), and IonQ (`Forte-1` → 10k–20k physical 2027–2028 → 2M physical / 40k–80k logical 2030 target).
  - Compare directly against published fault-tolerant attack thresholds: **ECC-256** (~2,330 logical qubits, ~$10^{11}$ Toffoli ops; falls before RSA-2048), **RSA-2048** (Gidney 2025: <1M noisy physical qubits / <1 week, a 20× reduction from Gidney & Ekerå 2021), and **AES-128 Grover** (~2,953 logical qubits, ~$2^{81}$ ops — practically infeasible).

---

### 5 Discussion (~950 words)

#### 5.1 Engineering Requirements for Securing Real Software Systems
Translate Sections 2 and 4 into a prioritized, sequenced engineering checklist tied back to Modules `M1–M8` (written in disciplined prose with bold lead-ins):
1. **Cryptographic inventory (Cryptographic Bill of Materials):** Discover every asymmetric key, certificate, transport endpoint, key-wrapping path, and signing root across repositories and infrastructure.
2. **Confidentiality triage:** Rank `M1`, `M2`, and `M5` data flows by secrecy shelf-life to identify data exposed to capture-today-decrypt-later attacks.
3. **Cryptographic agility:** Decouple application logic from fixed algorithms and remove fixed key/signature buffer assumptions in databases, headers, and network protocols.
4. **Hybrid key establishment first (`M1`, `M2`):** Deploy hybrid key exchange (`X25519MLKEM768`) on external gateways, VPNs, and high-sensitivity links, and re-wrap long-lived archived keys.
5. **Symmetric and hash hygiene (`M6`, `M7`):** Standardize on 256-bit symmetric ciphers (AES-256) and modern hashes (SHA-384/512, SHA-3).
6. **Multi-year certificate, signing, and hardware-module transition (`M3`, `M4`, `M5`):** Schedule 3–7 year refresh cycles for certificate authorities, firmware/software signing roots, and hardware security modules.
7. **Benchmark-driven risk monitoring:** Track verified fault-tolerant logical-qubit demonstrations and access economics annually rather than reacting to nominal physical-qubit headlines.

#### 5.2 What the Data Support and Do Not Support
Separate conclusions supported by the measurements from claims outside their scope:
- **Supported:** Today's cloud QPUs cannot threaten production cryptography; physical qubit count is an invalid proxy for cryptographic capability; cloud pricing and error-management overheads confirm first-mover cryptanalytic threats remain restricted to nation-state or hyperscale fault-tolerant programs; yet multi-year migration lead times and algorithmic compression (such as Gidney 2025) justify starting prioritized PQC migration now.
- **Not supported:** These measurements do not establish general superiority among IBM, Rigetti, or IonQ, do not extrapolate NISQ decay curves across the fault-tolerant error-correction threshold, and do not predict an exact arrival year for cryptographically relevant quantum computers.

#### 5.3 Limitations
State the limitations of the measurements and comparisons explicitly:
- **Compilation and error-suppression confounders:** Shor $N=15$ circuits used Qiskit transpilation with gate twirling and dynamical decoupling enabled; $M$-sweeps vary counting precision at fixed $N=15$ rather than factoring larger integers.
- **Cross-provider sample imbalance:** IBM Heron r2 (2,681 jobs) and Rigetti `Cepheus-1-108Q` (216 jobs) support multi-width scaling, whereas IonQ `Forte-1` (10 jobs, 100 shots) serves strictly as an exploratory architectural and cost contrast.
- **Non-linear fault-tolerance discontinuity:** Below-threshold quantum error correction changes scaling qualitatively relative to NISQ decay.
- **Roadmap and pricing volatility:** Public vendor milestones are forward-looking projections, and cloud/marketplace pricing schedules evolve over time.

---

### 6 Conclusions and Future Work (~400 words)
- **Conclusions (2–3 crisp paragraphs):** Synthesize the empirical ground truth (2,907 jobs across three providers), real cloud/middleware economics, and software security module map without introducing new numbers. Restate why neither panic nor complacency serves engineering teams.
- **Future work (1 concise paragraph, *"Several directions follow naturally."*):**
  1. Expanding matched multi-provider benchmarks across deeper trapped-ion, neutral-atom, and next-generation superconducting processors (including early logical-qubit demonstrations as they reach cloud availability).
  2. Measuring end-to-end operational overhead (latency, packet fragmentation, certificate-chain size, and hardware security module throughput) of hybrid ML-KEM and ML-DSA deployments across production microservices architectures.
  3. Tracking fault-tolerant resource compression alongside empirical error-correction benchmarks to maintain an open, continuously updated empirical baseline for post-quantum transition planning.

---

### Declarations / Data and Code Availability
- Cite Zenodo repository archive (`10.5281/zenodo.24486377`), QWARD software DOI (`10.5281/zenodo.18773713`), and cross-stack QEM dataset DOI (`10.21227/z94n-8n82`) where referenced. State competing interests, funding, and reproducibility instructions.

---

## 2. Fast-Track 14-Day Sprint Plan

| Phase | Days | Deliverable | Rigor Gate |
|---|---|---|---|
| **Phase 1: Bibliography & Primary-Source Audit** | Days 1–3 | Run Elicit.com searches (`references-plan.md`); verify all DOIs, official IBM/Braket/Q-CTRL pricing pages, and primary vendor roadmaps | Zero unverified DOIs; dated primary URLs |
| **Phase 2: Lock Visuals & Tables** | Days 4–5 | Freeze `security_infrastructure_map`, `decay_wall`, `shor_n15_reality`, `capability_gap_roadmap`, and generated tables | Clean minimal style; zero unexplained acronyms; config-clustered CIs |
| **Phase 3: Draft Manuscript in LaTeX** | Days 6–9 | Draft Sections 1–6 following `skills/quantum-paper-writing/SKILL.md` in target IEEE/Springer template | Standard headings; 4,000–5,200 words; consistent American English |
| **Phase 4: Style & Evidence Audit** | Days 10–12 | Run `quantum-paper-writing` checklist + `claim-evidence-matrix.md` audit + finalize title (`title.md`) with advisor | Every claim traced; every non-claim explicit |
| **Phase 5: Preprint + Submission** | Days 13–14 | Post arXiv (`cs.CR` + `quant-ph`) + submit to target venue | Camera-ready PDF + clean BibTeX |
