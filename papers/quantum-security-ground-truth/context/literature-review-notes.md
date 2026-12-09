> **Historical research record (December 5, 2026):** These notes archive background literature syntheses compiled for an earlier draft, including Q9 cloud pricing material removed from the active manuscript on December 9, 2026. Historical text is preserved for provenance only and does not describe the revised manuscript or Overleaf submission deliverables.

# Literature Review Notes (Questions, Answers, and Reference Links)
Consolidated archive of the 11 literature-review research questions, structured answers, primary-source links, and Elicit paper summaries compiled for *Empirical Limits of Cloud Quantum Computing for Software Security*.
Active manuscript bibliography lives in [`references.bib`](references.bib).

## Table of Contents
- [Q1: What are the most recent fault-tolerant quantum resource estimates (logical qubits, physical qubits, gate count, runtime) for breaking RSA-2048 and 256-bit elliptic curve cryptography (ECC)?](#q1)
- [Q2: What are the quantum circuit resource estimates and depth constraints for applying Grover's algorithm to AES-128, AES-256, and SHA-256?](#q2)
- [Q3: How is Mosca's inequality applied to quantify harvest-now-decrypt-later (store-now-decrypt-later) risk and post-quantum migration timelines?](#q3)
- [Q4: What experimental demonstrations of Shor's algorithm and Grover's algorithm have been executed on real NISQ quantum processors, and what compilation shortcuts or noise limitations prevent cryptographic scaling?](#q4)
- [Q5: Why is physical qubit count an unreliable metric for real quantum processor performance in application-oriented quantum benchmarking studies?](#q5)
- [Q6: What frameworks, empirical studies, and architectural patterns exist for cryptographic agility, Cryptographic Bill of Materials (CBOM), and migrating production software systems (TLS, PKI, KMS, code signing) to post-quantum cryptography?](#q6)
- [Q7: Which components of enterprise software systems and cloud microservices architectures have the longest migration lead times during post-quantum cryptography transitions?](#q7)
- [Q8: What are the fundamental sampling overhead bounds and runtime costs of quantum error mitigation and error suppression techniques compared to fault-tolerant quantum error correction?](#q8)
- [Q9: What studies analyze the economic cost, cloud pricing models, and operational accessibility of commercial cloud quantum processors (IBM Quantum, Amazon Braket, Rigetti, IonQ)?](#q9)
- [Q10: What are the measured latency, bandwidth, certificate size, and packet-fragmentation overheads of deploying hybrid ML-KEM and ML-DSA in production TLS 1.3 and PKI systems?](#q10)
- [Q11: What recent experimental and architectural advances in quantum error correction (qLDPC codes, surface codes, modular superconducting chiplets, and trapped-ion photonic interconnects) reduce physical qubit overhead for fault-tolerant quantum computing?](#q11)
- [Appendix: Elicit Exported Paper Summaries](#appendix-elicit-exported-paper-summaries)

---

<a id="q1"></a>
## Q1. What are the most recent fault-tolerant quantum resource estimates (logical qubits, physical qubits, gate count, runtime) for breaking RSA-2048 and 256-bit elliptic curve cryptography (ECC)?

The newest estimates are **architecture-dependent and not directly apples-to-apples**. For ECC, I interpret “256-bit” as the widely discussed secp256k1 discrete-log problem; for RSA, as factoring a 2048-bit modulus.

| Target and estimate | Logical resources / gate count | Physical resources / runtime | What the estimate assumes or omits |
|---|---|---|---|
| **RSA-2048 — Gidney (2025), surface code** | Abstract reports fewer than **1 million noisy physical qubits**; it does not give a logical-qubit or gate-count total in the available summary. | **Under one week**. | Square nearest-neighbor grid; 0.1% gate error, 1 μs surface-code cycle, 10 μs control reaction time. [^q1-1] |
| **RSA-2048 — Pinnacle architecture (2026), QLDPC** | The available estimate does not state logical qubits or gate count. | **Under 100,000 physical qubits**; runtime not stated in the available summary. | Conditional on 0.1% physical error, 1 μs code cycle, 10 μs reaction time. This is the newest striking *physical-qubit* headline I found, but it is not a complete four-metric estimate. [^q1-2] |
| **ECC-256 / secp256k1 — 2026 logical-circuit estimate** | Two reported trade-offs: **<1,200 logical qubits / <90 million Toffolis**, or **<1,450 logical qubits / <70 million Toffolis**. | On a superconducting, planar architecture: **minutes** and **<500,000 physical qubits**. | The two logical points trade width against Toffoli count; the physical/runtime claim is architecture-specific. [^q1-3] |
| **ECC-256 / secp256k1 — trapped-ion implementation (2026)** | About **1,450 logical qubits and 40 million Toffoli gates**. | **19,397 physical qubits; approximately 25.7 days**; estimated success probability 63%. [^q1-4] | Explicitly compiled for a trapped-ion architecture; slower clock/measurement schedule than the superconducting “minutes” estimate. [^q1-4] |

**How to read this:** The most useful current summary is “RSA: <100,000 physical qubits in one 2026 QLDPC proposal, versus <1 million and under a week in the better-specified 2025 surface-code estimate; ECC: around 1,200–1,450 logical qubits, with physical execution ranging from minutes on a fast-clock superconducting design to about 26 days on a trapped-ion design.” The ECC results give explicit Toffoli counts; the RSA summaries available here do **not** support a comparable gate-count figure. Those are estimates under different models—not forecasts that a machine can currently execute either attack. Also, estimates are sensitive to assumptions: a 2026 uncertainty analysis reports hardware median gate-error rates around 4×10⁻³ rather than the commonly assumed 10⁻³, and substantial spread across resource models. [^q1-5]

[^q1-1]: Gidney, 2025. How to factor 2048 bit RSA integers with less than a million noisy qubits.

[^q1-2]: Webster et al., 2026. The Pinnacle Architecture: Reducing the cost of breaking RSA-2048 to 100 000 physical qubits using quantum LDPC codes.

[^q1-3]: Babbush et al., 2026. Securing Elliptic Curve Cryptocurrencies against Quantum Vulnerabilities: Resource Estimates and Mitigations. IACR Cryptology ePrint Archive.

[^q1-4]: Häner et al., 2026. Computing 256-bit elliptic curve discrete logarithms in 26 days on a fault-tolerant trapped-ion quantum computer with 20,000 qubits.

[^q1-5]: Nasir & Ahmad, 2026. Standard estimators cannot represent fault-tolerant workloads at measured error rates: evaluated, evidence-based uncertainty for quantum resource estimation.

---

<a id="q2"></a>
## Q2. What are the quantum circuit resource estimates and depth constraints for applying Grover's algorithm to AES-128, AES-256, and SHA-256?

Grover changes the *search-query exponent*; the practical constraint is the cost and serial depth of a reversible oracle, repeated over the search. The figures below are therefore not all directly comparable: AES estimates are for **key recovery**, while SHA-256 can mean **preimage search** over messages.

| Target / attack | Published resource estimate | Depth constraint and interpretation |
|---|---|---|
| **AES-128 key search** | A recent best-known attack-complexity estimate is about **2^156.263** in that paper’s concrete resource model; the same work reports a minimum qubit × Toffoli-depth product of **121,920** for an AES implementation. [^q2-1] | NIST-style **MAXDEPTH** makes Toffoli depth, T-depth, and full circuit depth decision-relevant; the study explicitly notes that parallelization may be needed to satisfy the cap. [^q2-1] |
| **AES-256 key search** | The same estimate is about **2^286.073**; its reported qubit × Toffoli-depth product is **206,528**. [^q2-1] | Same constraint: a design with fewer qubits or gates may still be unsuitable if its serial depth exceeds MAXDEPTH. These are model-dependent concrete costs, **not** the bare Grover query count of roughly 2^128. [^q2-1] |
| **SHA-256 preimage search** | A SHA-256 circuit study reports a design at **799 qubits and T-depth 16,121**, reducing T-depth by about **85%** versus the cited prior 801-qubit design at T-depth 109,104; another design uses **768 qubits**. [^q2-2] | Those are circuit-level width/T-depth figures, not physical-qubit counts or total end-to-end Grover runtime. For an ideal 256-bit digest with one target, generic Grover search needs on the order of **2^128 oracle iterations**; circuit depth per iteration and any parallelization determine elapsed depth. The SHA-2 cost literature also emphasizes logical-qubit × surface-code-cycle depth as a resource metric. [^q2-3] |

**How to read this:** AES-128 versus AES-256 is principally a key-space distinction, but the reversible AES circuit and MAXDEPTH-driven parallelism add substantial implementation overhead; the reported attack exponents should not be mistaken for “half the key length” query counts. For SHA-256, 2^128 is the generic *query* scale for a full 256-bit preimage target, while the cited 768–799 qubits and T-depth quantify one hash-circuit construction—not a complete physical machine estimate. Depth limits trade more parallel hardware for fewer sequential layers, and published time–space analyses accordingly show depth–qubit trade-off curves rather than one universal resource number. [^q2-4]

**Scope caveat:** I did not locate a single directly comparable table giving complete logical/physical qubits, total Grover iterations, and depth for all three exact targets under one shared hardware/error-correction model. AES key search and SHA-256 preimage search also differ in oracle and success-condition design.

[^q2-1]: Jang et al., 2025. Quantum Analysis of AES. IACR Cryptology ePrint Archive.

[^q2-2]: Lee et al., 2022. T-depth Reduction Method for Efficient SHA-256 Quantum Circuit Construction. International Conference on Information Security and Cryptology.

[^q2-3]: Amy et al., 2016. Estimating the Cost of Generic Quantum Pre-image Attacks on SHA-2 and SHA-3. ACM Symposium on Applied Computing.

[^q2-4]: Kim et al., 2018. Time–space complexity of quantum search algorithms in symmetric cryptanalysis: applying to AES and SHA-2. Quantum Information Processing.

---

<a id="q3"></a>
## Q3. How is Mosca's inequality applied to quantify harvest-now-decrypt-later (store-now-decrypt-later) risk and post-quantum migration timelines?

Mosca’s inequality is a **screening rule for whether migration must start now**, not a prediction of when a cryptographically relevant quantum computer (CRQC) will arrive:

$$x + y > z$$

- **x** = how long the data must remain confidential (its sensitivity lifetime).
- **y** = the time needed to migrate the relevant cryptographic systems and dependencies to quantum-resistant protection.
- **z** = time until a CRQC—or another method—can break the deployed public-key cryptography.

Mosca’s original formulation says that when **x + y exceeds z**, data still protected by vulnerable cryptography during the migration window could be decrypted while it remains sensitive.[^q3-1]

For **harvest-now-decrypt-later (HNDL)**, the key point is that exposure can begin today: an adversary can copy ciphertext now and wait. So x should reflect how long the information remains sensitive—not merely how long the organization retains it. Long-lived records in transit, such as sensitive health, government, or trade-secret data, can therefore trigger the rule even when the quantum threat is years away.[^q3-2][^q3-3]

**Example:** if information must remain confidential for 12 years, migration takes 6 years, and the organization uses a 15-year planning estimate for CRQC capability, then **12 + 6 > 15**: the migration should begin immediately for that asset. The numbers are illustrative; the inequality does not establish that a CRQC will arrive in 15 years. If the inputs are uncertain, assess a range of z values or a probability timeline, rather than relying on a single “Q-day” estimate. Updated risk-assessment guidance explicitly treats z probabilistically and adapts the calculation to threat-actor access/use timing for HNDL scenarios.[^q3-2]

Operationally, apply it **asset by asset**: inventory where vulnerable cryptography protects sensitive data; estimate each data class’s confidentiality lifetime and each system’s migration duration, including dependencies and vendors; then prioritize cases with the largest positive **x + y − z** margin. The 2023 CISA/NSA/NIST guidance calls for inventories, risk assessment, vendor roadmaps, and prioritization of high-impact systems and long-term confidentiality needs.[^q3-4] Current federal deadlines can add a separate compliance constraint: NIST reports 2030 for federal high-value assets/high-impact systems’ key establishment and 2031 for digital signatures, alongside a broader 2035 target; these are policy timelines, not estimates of CRQC arrival.[^q3-3]

In practice, use the inequality to set **when to start and what to migrate first**, not as a stand-alone risk score or universal deadline. It simplifies important uncertainties: threat-actor capability and motivation, possible access delay after a CRQC exists, migration slippage, and the consequences of data exposure. Those factors should inform the inputs and the priority decision, not be hidden behind a single arithmetic result.[^q3-2]

[^q3-1]: Cybersecurity in an era with quantum computers: will we be ready?.

[^q3-2]: An Updated Methodology for Quantum Risk Assess.

[^q3-3]: Boutin, 2026. NIST Report Provides Guidelines for Transition to Post-Quantum Cryptography Standards | NIST.

[^q3-4]: seal. Quantum-Readiness: Migration to Post-Quantum Cryptography.

---

<a id="q4"></a>
## Q4. What experimental demonstrations of Shor's algorithm and Grover's algorithm have been executed on real NISQ quantum processors, and what compilation shortcuts or noise limitations prevent cryptographic scaling?

**Real processors have run both algorithms, but only on toy instances.** Shor demonstrations have factored small composites such as 15, 21, and 35. On IBM superconducting hardware, one compiled implementation used 5, 6, and 7 qubits for those cases; the N=35 run recovered the expected period only about 14% of the time as two-qubit-gate errors accumulated.[^q4-1] A later IBM-processor demonstration completely factored 21 with five qubits and verified entanglement between control and work registers—evidence beyond a purely classical simulation, but still a compiled, instance-specific experiment.[^q4-2]

Grover has likewise been executed on physical superconducting processors. A 2024 study ran three-qubit search (eight possible items) on IBM 127-qubit systems; for a single marked item, the observed average probability of measuring the answer was 51.19% on hardware, versus 78.39% in its noisy simulation. That is an algorithm demonstration, not a search over a cryptographically relevant keyspace.[^q4-3]

The headline qubit counts obscure the central issue: **the circuits were aggressively specialized to small instances.** Shor experiments compile the modular exponentiation and phase-estimation steps for selected N and bases, use semiclassical QFT to recycle the phase register, and, where hardware lacked mid-circuit measurement/reset/feed-forward, split the computation into separate circuits with classical reconstruction and state preparation between stages.[^q4-1] Grover’s oracle is also hand-built for the marked item(s); its multi-controlled gates must be decomposed into native two-qubit gates, with connectivity restrictions increasing depth. In the cited hardware study, a three-qubit Toffoli implementation required nine ECR gates.[^q4-3]

Those shortcuts are valid demonstrations of restricted instances, but they do not execute the general, scalable workloads relevant to cryptography. Shor requires coherent, fault-tolerant modular arithmetic at sizes tied to the cryptographic modulus; Grover’s quadratic query reduction still entails an enormous number of sequential oracle iterations for large keyspaces. In current NISQ devices, gate and readout errors compound with circuit depth: the small Shor experiment deteriorated sharply at N=35, while the three-qubit Grover study’s hardware success probability was well below its noisy-simulation result.[^q4-1] Thus, “factored 21” or “ran Grover on a 127-qubit processor” should not be read as cryptographic capability; neither result approaches a fault-tolerant, cryptographically scaled computation.



[^q4-1]: Amico et al., 2019. Experimental study of Shor's factoring algorithm using the IBM Q Experience. Physical Review A.

[^q4-2]: Skosana & Tame, 2021. Demonstration of Shor’s factoring algorithm for N \documentclass[12pt]{minimal} \usepackage{amsmath} \usepackage{wasysym} \usepackage{amsfonts} \usepackage{amssymb} \usepackage{amsbsy} \usepackage{mathrsfs} \usepackage{upgreek} \setlength{\oddsidemargin}{-69pt} \begin{document}$$=$$\end{document}= 2. Scientific Reports.

[^q4-3]: AbuGhanem, 2024. Characterizing Grover search algorithm on large-scale superconducting quantum computers. Scientific Reports.

---

<a id="q5"></a>
## Q5. Why is physical qubit count an unreliable metric for real quantum processor performance in application-oriented quantum benchmarking studies?

Physical qubit count is a **capacity ceiling, not a performance score**: it says how many physical two-level systems a device contains, but not how much useful computation it can deliver on a particular workload. Benchmarking reviews specifically caution that qubit-count-only comparisons can be misleading.[^q5-1]

In application-oriented studies, performance depends on several interacting factors:

- **Errors accumulate across the workload.** A processor may have many qubits but insufficient gate fidelity, coherence, or measurement quality for the depth and number of operations the application requires. Longer circuits become more noise-sensitive, so adding qubits can increase the nominal problem size without increasing the size that can be solved usefully.[^q5-2]
- **Connectivity and routing change the effective circuit.** If the hardware cannot directly implement the interactions an algorithm needs, compilation may add swaps and extra gates. That makes the circuit longer and noisier; application benchmarks have shown connectivity constraints reducing task performance.[^q5-2]
- **Hardware-level scores do not reliably predict application results.** Randomized gate tests and random-circuit benchmarks probe particular operations or circuit families; structured application circuits can be more error-sensitive, and their outcomes are not readily inferred from those scores alone.[^q5-2]
- **The software and execution pipeline matter.** Compilation, optimization, error mitigation, sampling, and classical optimization can change the result. A better compiler can improve an application score without changing the physical qubit count.[^q5-2]
- **“Performance” includes more than maximum width.** Application benchmark frameworks measure output fidelity across circuit width *and depth*, as well as quality and time-to-solution; other schemes separately score runtime, accuracy, scalability, and capacity.[^q5-3][^q5-4]

So application-oriented benchmarking asks not just *how many qubits are present?* but *what useful problem can the full hardware–software stack solve, at what accuracy, and in what time?* Qubit count remains relevant as a resource ceiling, but it does not capture effective qubits, workload-dependent errors, or end-to-end application utility.[^q5-2]

[^q5-1]: Wang et al., 2022. SoK: Benchmarking the Performance of a Quantum Computer. Entropy.

[^q5-2]: Martiel et al., 2021. Benchmarking Quantum Coprocessors in an Application-Centric, Hardware-Agnostic, and Scalable Way. IEEE Transactions on Quantum Engineering.

[^q5-3]: Lubinski et al., 2021. Application-Oriented Performance Benchmarks for Quantum Computing. IEEE Transactions on Quantum Engineering.

[^q5-4]: Donkers et al., 2022. QPack Scores: Quantitative performance metrics for application-oriented quantum computer benchmarking. arXiv.org.

---

<a id="q6"></a>
## Q6. What frameworks, empirical studies, and architectural patterns exist for cryptographic agility, Cryptographic Bill of Materials (CBOM), and migrating production software systems (TLS, PKI, KMS, code signing) to post-quantum cryptography?

### Cryptographic agility, CBOM, and post-quantum migration in production systems

#### Executive summary

The most defensible migration approach is an iterative control loop: discover cryptographic use and dependencies; prioritize by exposure, data lifetime, and replacement difficulty; create a machine-readable inventory (CBOM); establish crypto-agile interfaces and policy; test interoperability and performance; then migrate in staged, observable releases with rollback and key/certificate lifecycle plans. NIST NCCoE explicitly treats discovery/inventory and interoperability testing as paired workstreams, with inventory feeding risk-based prioritization rather than serving as a one-time spreadsheet exercise. [^q6-1]

Evidence is strongest for the process framework and TLS experimentation. Evidence for production-ready PKI, KMS, and code-signing migration is much thinner and more fragmented: architecture guidance and prototypes exist, but there is not a comparably mature body of independent, long-duration operational evaluations across these trust systems. A critical distinction is that public-key cryptography is the urgent PQC migration surface—key establishment and signatures—while symmetric encryption and hashes generally require different, less disruptive planning. [^q6-2]

#### 1. Frameworks and standards landscape

##### NIST/NCCoE and CISA: inventory-to-migration governance

NIST’s migration project frames two mutually reinforcing activities: cryptographic discovery to locate how cryptography is used and support risk prioritization, and interoperability testing to identify compatibility problems before production. Its scope explicitly includes internet protocols and digital-trust functions such as identity certificates and code signatures. [^q6-1] NIST also identifies CSWP 39, *Considerations for Achieving Crypto Agility: Strategies and Practices*, as its survey of approaches to crypto agility. [^q6-1]

CISA’s ACDI strategy operationalizes the inventory step for U.S. federal civilian agencies: automated cryptography discovery and inventory tools collect cryptographic characteristics, support inventories of systems containing quantum-vulnerable cryptography, and help assess transition progress. [^q6-3] These are governance and engineering frameworks, not turnkey product recipes: organizations still need asset ownership, dependency mapping, risk scoring, policy decisions, and migration gates.

##### CBOM: the inventory representation layer

CycloneDX CBOM represents cryptographic assets—including algorithms, keys, certificates—and their relationships to software components; its stated uses include identifying deprecated algorithms, certificate problems, quantum exposure, and upgrade dependencies. [^q6-4] In practice, CBOM is best understood as one structured evidence format within a wider cryptographic inventory program, not a complete scanner or proof of completeness. A useful record should connect the crypto primitive and parameters to the component, protocol/use, deployment environment, owner, data or trust purpose, lifecycle dates, and upstream/downstream dependencies. Keep provenance (tool, version, observation time, confidence) so discovered facts can be distinguished from inferred or manually supplied ones.

##### Algorithm standards and transition policy

For new implementations, align algorithm selection to current NIST-standardized PQC and applicable sector policy rather than embedding experimental candidates. The NCCoE describes its work as moving asymmetric cryptographic functions to NIST-standardized quantum-resistant algorithms, covering key exchange, identity verification, and signatures. [^q6-1] Hybrid operation has been valuable as a transitional deployment pattern, but its composition, downgrade behavior, security combiner, negotiation, and interoperability must be specified—not improvised at application level.

#### 2. What empirical deployment studies show

The most concrete production-like evidence comes from large TLS experiments. Google’s early Chrome experiment added a PQ key exchange alongside conventional elliptic-curve exchange for a small fraction of connections, explicitly preserving classical security if the experimental PQ primitive failed; the purpose included learning about larger protocol data structures in real traffic. [^q6-5]

Cloudflare and Google later deployed hybrid TLS 1.3 implementations on edge servers and Chrome Canary clients and measured millions of anonymized connections across a 53-day experiment. [^q6-6] The study found that handshake impact was not reducible to a single median: one candidate was faster for most users, but device-specific tail behavior differed, with some operating-system groups crossing over at very high latency percentiles. [^q6-6] In a per-client comparison, the faster configuration matched or beat the alternative for 80% of clients, while 99% had a latency difference within 70 ms. [^q6-6] The operational lesson is to benchmark end-to-end handshake size, CPU cost, packet fragmentation, middleboxes, resumption, client diversity, and tail latency—not only primitive throughput.

A separate NIST-hosted measurement paper likewise designed real-client, real-network TLS experiments and explicitly tracked handshake timing, message sizes, OS/CPU differences, and possible middlebox or lossy-link effects. [^q6-7] These studies are historically important engineering evidence, but early candidates included algorithms that are not the final standards; they demonstrate deployment failure modes and measurement methods, not direct performance predictions for every current standardized algorithm.

NIST NCCoE’s migration work is a broader applied testbed pattern: vendors test standardized PQC implementations against common protocols in a controlled, non-production environment to find and resolve interoperability issues before each organization repeats the same work. [^q6-1] This complements field telemetry: lab interoperability catches protocol and product incompatibilities, while staged live rollout reveals real client, network, and operational behavior.

#### 3. Reusable architecture patterns

##### A. Crypto abstraction and policy plane

Centralize algorithm choice behind maintained cryptographic libraries, protocol stacks, and service interfaces; avoid application-specific primitive calls and algorithm names scattered through business logic. A policy plane should select allowed algorithms, parameters, hybrid profiles, and deprecation dates by use case, environment, peer capability, and data sensitivity. Preserve crypto agility without allowing arbitrary runtime downgrade: negotiate only approved profiles, record the negotiated result, and fail closed or apply a governed fallback.

##### B. Discovery / CBOM / dependency graph

Run source, binary, configuration, network, certificate, and service discovery; merge results into a continuously refreshed CBOM; connect assets to software and hardware dependencies, owners, data flows, certificates, keys, endpoints, and external providers. Validate automated findings against runtime telemetry and owner attestation. NIST’s inventory-first approach makes these records inputs to prioritization, while CISA describes automated collection as a way to assess progress. [^q6-1][^q6-3]

##### C. Staged migration control loop

Prioritize first systems that protect long-lived confidential data (“harvest now, decrypt later”), long-lived trust anchors, firmware/update signing, and dependencies that cannot be replaced quickly. Establish baseline and target profiles; test in a lab; run compatibility and performance tests; pilot by cohort; expand through canary/region/service rings; monitor error rates, latency, handshake sizes, verification failures, and fallback rates; retain an explicit rollback path until the new path is stable. Repeat inventory and risk scoring after changes.

##### D. TLS

Prefer standardized hybrid key establishment when required by a transition profile; upgrade client/server libraries together; test handshake message-size limits, fragmentation, proxies and middleboxes, CPU budgets, session resumption, client-authentication, and old peers. Instrument negotiation and failures, and deploy by cohort with a rollback configuration. The field evidence directly supports measuring long tails and heterogeneous devices/networks rather than assuming a uniform latency penalty. [^q6-6]

##### E. PKI and certificates

Treat PKI as more than the TLS leaf certificate: migrate root/intermediate hierarchies, issuance and renewal workflows, path building and validation, revocation/status, trust-store distribution, certificate transparency/audit, and constrained devices. Plan for larger PQ signatures and certificates, ecosystem limits, dual/hybrid certificate approaches where standards support them, and staged root transition. The NIST scope explicitly names issuing and managing identity certificates for devices, users, and code signatures, but the evidence retrieved here does not establish a single broadly validated production PKI migration blueprint. [^q6-1]

##### F. KMS/HSM and key lifecycle

Separate algorithm agility in applications from actual key-generation and custody capability. Inventory KMS/HSM firmware, APIs, key types, backup/restore, replication, export/import controls, rotation, wrapping, escrow/recovery, audit, and vendor roadmaps. Test whether PQ key sizes and signing throughput fit hardware, quotas, latency, and disaster-recovery constraints; map which keys are used for TLS, data-key wrapping, identity, and signing. Roll out new key types through API-versioned abstractions and dual-capability periods, keeping private keys non-exportable where required. These are engineering design implications; evidence located in this search was less mature than the TLS field literature.

##### G. Code signing and software supply chain

Treat code-signing migration as a trust-chain and verifier-update problem, not merely changing the signer algorithm. Inventory signing keys, timestamping, build systems, package metadata, bootloaders, firmware verifiers, device trust stores, revocation, and offline/long-lived validators. Establish verifier support before signing with a new algorithm; dual-sign or use a transition envelope only where ecosystem policy and signature semantics are unambiguous; retain auditable provenance and a recovery route for devices that cannot update. NIST identifies code signatures as within scope, while the EV charging inventory illustrates how signatures, certificates, TLS, firmware updates, and device trust interlock in a real infrastructure domain. [^q6-1][^q6-2]

#### 4. Evidence-weighted conclusions and gaps

Three conclusions are well supported. First, inventory and interoperability testing are foundational, complementary migration activities—not optional documentation. [^q6-1] Second, TLS hybrid experiments show that key and ciphertext size, compute cost, network path, client diversity, and tail behavior can dominate the user-visible outcome; production migration requires telemetry and staged rollout. [^q6-6] Third, CBOM provides a useful structured representation of cryptographic assets and dependencies, but its utility depends on discovery coverage, provenance, ownership, and lifecycle integration. [^q6-4]

The retrieved evidence set was much stronger on general migration frameworks and TLS experiments than on complete production transitions of PKI hierarchies, HSM-backed KMS operations, code-signing chains, firmware verification, and long-lived constrained fleets; this is a limitation of the evidence assembled here, not proof that no such deployments exist. NIST’s project scope includes certificate management and code signatures, while its stated work centers on discovery and interoperability testing. [^q6-1] Accordingly, domain-specific deployment plans should be treated as testable migration hypotheses: require vendor interoperability evidence, realistic scale tests, staged pilots, and measured rollback/recovery performance before asserting production readiness.

#### Selected sources

- NIST NCCoE, *Migration to Post-Quantum Cryptography* project page. [^q6-1]
- CISA, *Strategy for Migrating to Automated Post-Quantum Cryptography Discovery and Inventory Tools*. [^q6-3]
- CycloneDX, *Cryptography Bill of Materials (CBOM)*. [^q6-4]
- Kwiatkowski et al., *The TLS Post-Quantum Experiment* (Cloudflare/Google field experiment). [^q6-6]
- Google Online Security Blog, *Experimenting with Post-Quantum Cryptography*. [^q6-5]
- Carroll et al., *Inventory of Public Key Cryptography in US Electric Vehicle Charging*. [^q6-2]


[^q6-1]: Migration to Post-Quantum Cryptography | NCCoE.

[^q6-2]: Carroll et al., 2023. Inventory of Public Key Cryptography in US Electric Vehicle Charging.

[^q6-3]: Strategy for Migrating to Automated Post-Quantum Cryptography Discovery and Inventory Tools | CISA.

[^q6-4]: Cryptography Bill of Materials (CBOM) | CycloneDX.

[^q6-5]: Google Online Security Blog: Experimenting with Post-Quantum Cryptography, 2016.

[^q6-6]: The TLS Post-Quantum Experiment | Cloudflare Blog, 2019.

[^q6-7]: Kwiatkowski. Measuring TLS key exchange with post-quantum KEM.

---

<a id="q7"></a>
## Q7. Which components of enterprise software systems and cloud microservices architectures have the longest migration lead times during post-quantum cryptography transitions?

### Components with the longest post-quantum migration lead times

#### Executive summary

**The strongest candidates for long migration lead times are shared trust infrastructure, hardware-bound cryptography, unsupported legacy applications, and systems whose peers are controlled by other organizations.** The literature supports these dependency-based bottlenecks more strongly than a universal ranking in years. Näther et al.'s systematic review identifies implementation effort, complexity, interoperability, hardware replacement, and incomplete software support as recurring obstacles; it does not establish measured migration-duration distributions for enterprise component classes. [^q7-1]

The table below is therefore an **engineering synthesis of the cited evidence**, not an empirical league table. A short-lived microservice certificate or container does not imply a short migration: its CA, HSM, verifier libraries, service mesh, and external peers may determine the critical path. Hasan et al.'s framework provides the relevant organizing principle: inventory cryptographic assets together with their security dependencies before assigning migration priorities. [^q7-2]

#### 1. Likely critical-path components

| Component | Why its transition can take a long time | What must be ready before completion |
|---|---|---|
| **Root/intermediate CAs, enterprise PKI, and distributed trust stores** | Issuers, enrollment systems, certificate profiles, validators, and relying parties must support compatible algorithms. Updating the CA alone leaves old clients unable to authenticate the new chain. PKI research also uses heterogeneous prototypes and evaluation methods, limiting generalization. [^q7-3][^q7-4] | Issuance and validation across the entire trust path; root distribution; renewal, revocation, and retirement of vulnerable trust paths. |
| **HSM-backed signing and key management** | Hardware capabilities, firmware, management software, vendor delivery, and assurance requirements constrain the transition. Interviews in four Dutch sectors identify dependence on cryptographic hardware and certificate-management software as practical bottlenecks. [^q7-3] | Supported algorithms and interfaces throughout the HSM–application path, operational key lifecycle procedures, and any required module certification. |
| **Firmware verification, secure boot, embedded/OT devices, and long-lived appliances** | Updating a signer is insufficient when deployed devices cannot verify its new signatures. Hardware limits, unavailable updates, and maintenance or replacement cycles create dependencies outside normal application releases. The EV-charging inventory illustrates the coupling of certificates, communications, and firmware-update mechanisms. [^q7-1][^q7-5] | Updatable verifiers or a replacement route, compatible trust anchors, and a transition that preserves the ability to deliver authenticated updates. |
| **Legacy applications, proprietary middleware, and cryptography embedded in protocols or formats** | Replacement may require application changes, data-format changes, or vendor work rather than a library update. Discovery is difficult when cryptographic use is dispersed or poorly documented. [^q7-1][^q7-2] | A verified inventory, supported implementations, interoperable formats, and regression-tested dependent applications. |
| **Federated identity, partner APIs, external mTLS, and managed cloud services** | An organization cannot schedule another party's upgrade. Migration must preserve service availability while providers and relying parties support different algorithm sets. Externally managed services are a distinct challenge in the HAPKIDO interviews. [^q7-2][^q7-3] | Compatible provider and partner capabilities, tested trust relationships, and explicit ownership of every connection and authentication boundary. |
| **Internal service meshes, gateways, ingress controllers, and workload identity** | Centralized proxies can simplify transport upgrades, but identity issuers, sidecars, clients, and application-level signatures remain separate dependencies. Applying the dependency literature to microservices suggests these shared platforms can hold up many otherwise independently deployable services. [^q7-1][^q7-2] | Compatible control/data-plane releases, issuance and validation support, and confirmation that each required traffic leg and signature use has migrated. |

#### 2. What the published timeline estimates actually establish

Campbell's *Computers* article proposes baseline organization-wide timelines of **5–7 years for small, 8–12 years for medium, and 12–15+ years for large enterprises**. Its phase estimates include discovery, infrastructure changes, application migration, and partner coordination. These are **scenario-based planning estimates**, not measurements from a cohort of completed PQC migrations; the article states that no new data were created or analyzed. They should not be cited as observed HSM, PKI, or microservice replacement durations, and overlapping phases should not simply be added together. [^q7-6]

For an article claim about *which components take longest*, use the systematic review, dependency framework, and PKI interview evidence first. If a numerical timeline is useful, attribute it explicitly to Campbell's assumptions and distinguish it from measured operational evidence. None of these sources establishes a universal date for a cryptographically relevant quantum computer. [^q7-1][^q7-2][^q7-3][^q7-6]

#### 3. Implication for the article

A defensible formulation is: **“Post-quantum migration lead time is governed by cryptographic dependencies and upgrade constraints, particularly shared PKI, hardware security modules, legacy verifiers, and externally managed services; rapid application deployment does not remove these bottlenecks.”** This is a synthesis, rather than a direct quotation or a measured ranking. [^q7-1][^q7-2][^q7-3]

Migration duration and exposure urgency are also different quantities. A centrally managed transport endpoint may be comparatively quick to upgrade yet protect information with a long confidentiality lifetime. Conversely, a difficult firmware-signing transition primarily concerns continuing authenticity. An inventory should record the security function, dependency owners, update path, and estimated completion conditions separately. [^q7-2][^q7-5]

#### Selected sources

Journal papers are the principal references below; the TNO and national-laboratory reports add explicitly identified operational evidence. Citation keys refer to `../Bib.bib`. Sources checked on **2026-12-05**.

[^q7-1]: Christian Näther, Daniel Herzinger, Stefan-Lukas Gazdag, Jan-Philipp Steghöfer, Simon Daum, and Daniel Loebenberger, 2024. *Migrating Software Systems Toward Post-Quantum Cryptography—A Systematic Literature Review*. **IEEE Access 12**, 132107–132126. [DOI: 10.1109/ACCESS.2024.3450306](https://doi.org/10.1109/ACCESS.2024.3450306). Systematic review. BibTeX key: `18ee61406e8ab6be15287d3340211ecb`.

[^q7-2]: Khondokar Fida Hasan et al., 2024. *A Framework for Migrating to Post-Quantum Cryptography: Security Dependency Analysis and Case Studies*. **IEEE Access 12**, 23427–23450. [DOI: 10.1109/ACCESS.2024.3360412](https://doi.org/10.1109/ACCESS.2024.3360412). Framework and case studies. BibTeX key: `hasan2024migration`.

[^q7-3]: M. J. H. Marcus and A. Amadori, 2025. *D6.2 Hybrid PKI Migration Challenges and Solutions*. **TNO report 2025 R12487**, HAPKIDO, 1 August 2025, especially Sections 3–4. [Primary report](https://hapkido.tno.nl/publish/pages/7993/tno_2025_r12487_d6-2_hybrid_pki_migration_challenges_and_solutions.pdf). Interview-informed technical report, not a journal article. BibTeX key: `marcus2025hybridpki`.

[^q7-4]: Maya Thabet, Antonia Tsili, Konstantinos Krilakis, and Dimitris Syvridis, 2026. *Post-Quantum PKI: A Survey of Applications and Benchmarking Practices*. **Cryptography 10**(1), 11. [DOI: 10.3390/cryptography10010011](https://doi.org/10.3390/cryptography10010011). Journal survey. BibTeX key: `thabet2026pki`.

[^q7-5]: Thomas E. Carroll, Lindsey M. Redington, Addy M. Moran-Schmoker, and Andrew J. Murray, 2023. *Inventory of Public Key Cryptography in US Electric Vehicle Charging*. **PNNL-34843**, Pacific Northwest National Laboratory. [DOI: 10.2172/2204867](https://doi.org/10.2172/2204867). Sector-specific inventory, not an enterprise migration-duration study. BibTeX key: `18ee61142a1cbaba53257662205a4130`.

[^q7-6]: Robert Campbell, 2026 issue; published online December 2025. *Enterprise Migration to Post-Quantum Cryptography: Timeline Analysis and Strategic Frameworks*. **Computers 15**(1), 9. [DOI: 10.3390/computers15010009](https://doi.org/10.3390/computers15010009). Scenario analysis; see Section 3.2, Table 2, and the Data Availability Statement. The journal is **Computers**, not *De Computis*. BibTeX key: `18ee61406e60d917f1ae0438aa303dc8`.

---

<a id="q8"></a>
## Q8. What are the fundamental sampling overhead bounds and runtime costs of quantum error mitigation and error suppression techniques compared to fault-tolerant quantum error correction?

### Sampling and runtime overhead of error mitigation, suppression, and correction

#### Executive summary

**Quantum error mitigation trades repeated experiments and classical processing for reduced estimation bias; it does not generally preserve a quantum state throughout a long computation.** Error suppression reduces the noise experienced by a circuit through control techniques. Fault-tolerant error correction instead encodes information and repeatedly extracts error syndromes. These approaches can be combined, but their resource costs and guarantees differ. [^q8-1][^q8-5][^q8-6]

The central limitation is conditional but strong: broad mitigation protocols require **exponentially increasing samples for specified noisy circuit families**. This is not a theorem that every shallow application, observable, or suppression technique has the same exponential overhead. The noise model, circuit family, permitted operations, target accuracy, and estimator bias all matter. [^q8-2][^q8-3][^q8-4]

#### 1. Fundamental bounds and practical mechanisms

| Evidence | Result supported | Conditions and interpretation |
|---|---|---|
| **Takagi et al., 2022, npj Quantum Information** | Bounds relate mitigation accuracy to estimator spread; for layered circuits with local depolarizing noise, the required sampling overhead grows exponentially with depth. The paper also establishes optimality of probabilistic error cancellation for a specified local-dephasing setting. [^q8-2] | Applies to the defined general protocol class and noise assumptions. It does not establish a hardware-independent multiplier for arbitrary workloads. |
| **Takagi, Tajima, and Gu, 2023, Physical Review Letters** | Direct lower bounds on sample number for a requested accuracy and success probability, expressed through distinguishability of noisy states. Applications include exponential depth dependence under local depolarizing noise. [^q8-3] | A necessary resource bound, not a measured cloud execution time; stronger assumptions are needed to convert sample counts to seconds or dollars. |
| **Quek et al., 2024, Nature Physics** | Stronger worst-case bounds introduce circuit-width dependence as well as depth; their hard circuit families can be much shallower than those in earlier bounds. [^q8-4] | The result rules out generally efficient mitigation within the modeled setting, not useful mitigation of every structured circuit. Do not replace its hypotheses with an unconditional “all QEM is exponential in qubit count.” |
| **Probabilistic error cancellation (PEC)** | In quasiprobability sampling, a coefficient norm \(\gamma=\sum_i \lvert q_i\rvert\) produces a sampling cost scaling as \(\gamma^2\); layerwise norms multiply. [^q8-1][^q8-5] | Cancellation is exact only for the assumed noise model and available operations. Learning a sparse model can be tractable while the sampling cost of inverting it remains large. |
| **Zero-noise extrapolation (ZNE)** | Estimates from several noise levels are combined; coefficients can amplify variance, while noise stretching also changes the duration of individual circuits. [^q8-1] | Reporting the number of noise factors alone understates cost. Extrapolation bias, shot allocation, and total executed circuit duration must be considered. |
| **Dynamical decoupling (DD)** | Control-pulse sequences suppress suitable system–environment interactions. [^q8-6] | DD is not intrinsically a quasiprobability estimator and does not inherit PEC's sampling multiplier. Pulse errors, timing, and the noise spectrum limit its benefit; it does not supply a general fault-tolerance guarantee. |

For a linear estimator \(\hat\mu=\sum_j a_j\bar X_j\) with independent sample means, its variance is

$$
\operatorname{Var}(\hat\mu)=\sum_j\frac{a_j^2\sigma_j^2}{N_j}.
$$

This elementary statistical identity explains why small bias alone is insufficient: a correction that increases variance may need many additional samples to reach the same mean-squared error. For the equal-variance case, optimal shot allocation gives the familiar coefficient-norm-squared dependence. This is an explanatory derivation, not an additional empirical result. [^q8-1]

#### 2. From sampling overhead to runtime

A useful **accounting model**, rather than a universal scaling theorem, is

$$
T_{\mathrm{QPU}}=T_{\mathrm{calibration}}+
\sum_j N_j\bigl(t_{\mathrm{reset},j}+t_{\mathrm{circuit},j}+t_{\mathrm{readout},j}\bigr).
$$

End-to-end elapsed time additionally includes compilation, queueing, communication, and classical processing, with possible overlap and parallel execution. PEC needs noise-learning data and sampled circuit variants; the sparse Pauli–Lindblad work demonstrates how to learn and invert a structured model, while retaining an explicit sampling-overhead cost. Charge calibration to the evaluated workload or state how it is amortized. [^q8-5]

**Illustrative arithmetic:** if an estimator requires 100 times the shots and each shot takes the same QPU time, its sampling component uses approximately 100 times the QPU time. This does not imply 100 times the wall-clock time when parallelism or queues differ, or exactly 100 times the invoice when task fees and subscriptions apply. See answer 9 for billing units.

#### 3. Comparison with fault-tolerant QEC

Below threshold, increasing code distance can suppress logical errors, paying in physical qubits, syndrome cycles, decoding, and logical-gate resources. Google's surface-code experiment measured an error-suppression factor of **2.14 ± 0.02 per distance increase of two**, reaching **0.143% ± 0.003% logical error per cycle** for its distance-7 memory. These are measured memory results, not a complete cryptanalytic computer. [^q8-7]

For a computation with many logical operations, the logical error budget must be small enough for the whole algorithm. Thus QEC overhead depends on algorithm size and target failure probability; it is not a universal “physical qubits per logical qubit” constant. Likewise, ordinary sampling may still be necessary to estimate an observable after error correction. The relevant comparison is **total resources at matched task, accuracy, and success probability**, including logical operations and state preparation, rather than QEM shots versus QEC qubits in isolation. [^q8-1][^q8-7]

**Implication for the article:** mitigation and suppression can extend the useful range of noisy devices, but evidence of improved output quality does not establish scalable execution of Shor's algorithm. The lower-bound papers support limits on general mitigation, while QEC experiments support a distinct route toward progressively lower logical error. [^q8-2][^q8-3][^q8-4][^q8-7]

#### Selected sources

All references below are journal publications. Citation keys refer to `../Bib.bib`; sources checked on **2026-12-05**.

[^q8-1]: Zhenyu Cai et al., 2023. *Quantum error mitigation*. **Reviews of Modern Physics 95**, 045005, especially Sections II–III and the QEM/QEC comparison. [DOI: 10.1103/RevModPhys.95.045005](https://doi.org/10.1103/RevModPhys.95.045005); [open author manuscript](https://arxiv.org/abs/2210.00921). BibTeX key: `cai2023mitigation`.

[^q8-2]: Ryuji Takagi, Suguru Endo, Shintaro Minagawa, and Mile Gu, 2022. *Fundamental limits of quantum error mitigation*. **npj Quantum Information 8**, 114. [DOI: 10.1038/s41534-022-00618-z](https://doi.org/10.1038/s41534-022-00618-z). BibTeX key: `takagi2022limits`.

[^q8-3]: Ryuji Takagi, Hiroyasu Tajima, and Mile Gu, 2023. *Universal Sampling Lower Bounds for Quantum Error Mitigation*. **Physical Review Letters 131**, 210602. [DOI: 10.1103/PhysRevLett.131.210602](https://doi.org/10.1103/PhysRevLett.131.210602). BibTeX key: `takagi2023sampling`.

[^q8-4]: Yihui Quek, Daniel Stilck França, Sumeet Khatri, Johannes Jakob Meyer, and Jens Eisert, 2024. *Exponentially tighter bounds on limitations of quantum error mitigation*. **Nature Physics 20**, 1648–1658. [DOI: 10.1038/s41567-024-02536-7](https://doi.org/10.1038/s41567-024-02536-7). BibTeX key: `quek2024bounds`.

[^q8-5]: Ewout van den Berg, Zlatko K. Minev, Abhinav Kandala, and Kristan Temme, 2023. *Probabilistic error cancellation with sparse Pauli–Lindblad models on noisy quantum processors*. **Nature Physics 19**, 1116–1121. [DOI: 10.1038/s41567-023-02042-2](https://doi.org/10.1038/s41567-023-02042-2). BibTeX key: `vandenberg2023pec`.

[^q8-6]: Lorenza Viola, Emanuel Knill, and Seth Lloyd, 1999. *Dynamical Decoupling of Open Quantum Systems*. **Physical Review Letters 82**, 2417–2421. [DOI: 10.1103/PhysRevLett.82.2417](https://doi.org/10.1103/PhysRevLett.82.2417). Foundational suppression paper. BibTeX key: `viola1999decoupling`.

[^q8-7]: Google Quantum AI and Collaborators, 2025 issue; published online 9 December 2024. *Quantum error correction below the surface code threshold*. **Nature 638**, 920–926. [DOI: 10.1038/s41586-024-08449-y](https://doi.org/10.1038/s41586-024-08449-y). BibTeX key: `google2025belowthreshold`.

---

<a id="q9"></a>
## Q9. What studies analyze the economic cost, cloud pricing models, and operational accessibility of commercial cloud quantum processors (IBM Quantum, Amazon Braket, Rigetti, IonQ)?

### Cloud quantum computing: economic cost, pricing, and access

#### Executive summary

**The literature supports evaluating useful output, execution time, and financial cost together.** It does not support treating access to a large-qubit cloud device as access to a cryptographically capable computer. For this question, journal benchmarks and cloud-workload studies explain the cost mechanisms; **dated official provider documentation** supplies current tariffs. Historical papers cannot establish today's prices. [^q9-1][^q9-2][^q9-3]

#### 1. Studies worth citing

| Study and evidence type | Relevant finding | Appropriate use and limitation |
|---|---|---|
| **Kordzanganeh et al., 2023, Advanced Quantum Technologies** — hardware/software benchmark and cost estimates | Compares simulated and physical processors, including IBM Falcon r5.11, Rigetti Aspen M-2, IonQ Harmony, and OQC Lucy. It analyzes how per-task/per-shot versus runtime pricing affects quantum and hybrid workloads. [^q9-1] | Strong journal reference connecting performance and cost across providers. Its devices, prices, circuit families, and execution assumptions are historical. |
| **Alvarado-Valiente et al., 2024, Software Quality Journal** — provider comparison and API-gateway proposal | Examines differences in provider technologies, SDKs, interfaces, and available backend information; the proposed selection process includes cost constraints. [^q9-2] | Supports portability and operational-access claims. It is not a controlled ranking of current devices by cost at equal output quality. |
| **Ravi et al., IISWC 2021** — empirical cloud-workload analysis | Studies over **6,000 jobs**, **600,000 circuit executions**, and almost **10 billion shots** across more than **20 IBM machines** over two years, examining compilation, execution, queues, and utilization. [^q9-3] | Supports separating queue time and end-to-end turnaround from processor execution. It is a peer-reviewed conference paper, not a journal article or a contemporary price survey. |

The first study's training-cost estimates assume **100 epochs, 100 training samples, and 1,000 shots per expectation value**. Its large IBM estimate changes markedly when parameterized execution amortizes setup; the authors give an alternative estimate of **USD 212,800** under their stated setup/shot-time assumptions. These are workload-specific estimates, not paid invoices or a general price for quantum advantage. This is useful evidence that execution organization can change cost without changing the algorithm's nominal qubit count. [^q9-1]

#### 2. Official pricing snapshot

The following public list prices were checked on **2026-12-05**. They concern named access channels and exclude negotiated discounts, credits, taxes, and additional services. [^q9-4][^q9-5]

| Access channel | Published billing model | Illustrative consequence |
|---|---|---|
| **IBM Quantum Pay-As-You-Go** | Starts at **USD 96/minute**, billed per second; minimum purchase of one second. [^q9-5] | At that starting rate, 2 seconds of billable usage costs **USD 3.20**. Shot count alone does not determine the bill. |
| **IBM Flex / Premium** | Starting rates **USD 72/minute / USD 48/minute**; minimum purchases **400 / 5,200 minutes**, respectively. [^q9-5] | Starting-rate purchase arithmetic gives **USD 28,800 / USD 249,600**. These are commitment thresholds, not per-experiment costs. |
| **Rigetti Cepheus through Amazon Braket** | **USD 0.30/task + USD 0.000425/shot**. [^q9-4] | One 1,024-shot task: **USD 0.7352**; one 10,000-shot task: **USD 4.55**. |
| **IonQ Forte through Amazon Braket** | **USD 0.30/task + USD 0.08/shot**. [^q9-4] | One 1,024-shot task: **USD 82.22**; one 10,000-shot task: **USD 800.30**. |
| **Reserved Braket Direct access** | Listed hourly rates include **USD 4,100 for Rigetti Cepheus** and **USD 7,000 for IonQ Forte**. [^q9-4] | Reservation cost depends on booked duration, not the on-demand task-plus-shot formula. |

These examples are **arithmetic from published tariffs**, not new hardware measurements. They compare invoices for sample counts, not equivalent scientific accuracy: differing native gates, noise, connectivity, compilation, and circuit runtime can change how many samples or repetitions are useful. The Rigetti and IonQ rows are specifically **Braket prices**, not claims about every direct or reseller contract. [^q9-1][^q9-2][^q9-4]

#### 3. Cost and operational accessibility

For on-demand task/shot pricing, an accounting expression is

$$
C_{\mathrm{QPU}}=\sum_{j=1}^{J}(c_{\mathrm{task},j}+N_jc_{\mathrm{shot},j}).
$$

For time-based access, use the provider's **billable usage** and applicable rate. In both cases, keep classical compute, storage, middleware, and reserved capacity as explicit additional items. AWS's cost tracker estimates device/simulator charges but warns that discounts, credits, and other services can make the actual charge differ. [^q9-6]

Three access constraints deserve separate treatment:

- **Budget access:** free access exists—IBM's page lists up to **10 minutes per month** on its Open Plan—but it is distinct from sustained paid workloads and contractual capacity. [^q9-5]
- **Time access:** a short QPU circuit can still have a long turnaround because of queueing and orchestration. The IBM workload study provides empirical support for this distinction. [^q9-3]
- **Useful computational access:** a successful API submission does not guarantee an output of adequate quality. Provider comparison and benchmarking are needed at the actual application level. [^q9-1][^q9-2]

**Implication for the article:** report backend, access route, pricing date, billing unit, shots and circuit variants, billable usage, and achieved quality separately. Error mitigation may increase both sample charges and the number of submitted tasks; suppression can change circuit duration. Neither effect can be priced reliably from physical qubit count alone. Current NISQ tariffs also do not establish the future cost of a fault-tolerant cryptanalytic attack.

#### Selected sources

Citation keys refer to `../Bib.bib`. Provider pages are mutable primary documentation, not peer-reviewed studies; their access date is **2026-12-05**.

[^q9-1]: Mohammad Kordzanganeh et al., 2023. *Benchmarking Simulated and Physical Quantum Processing Units Using Quantum and Hybrid Algorithms*. **Advanced Quantum Technologies 6**(8), 2300043, especially Section 3.1 and Figure 3. [DOI: 10.1002/qute.202300043](https://doi.org/10.1002/qute.202300043). BibTeX key: `kordzanganeh2023benchmarking`.

[^q9-2]: Jaime Alvarado-Valiente, Javier Romero-Álvarez, Enrique Moguel, José García-Alonso, and Juan M. Murillo, 2024 issue; published online 2023. *Technological diversity of quantum computing providers: a comparative study and a proposal for API Gateway integration*. **Software Quality Journal 32**, 53–73. [DOI: 10.1007/s11219-023-09633-5](https://doi.org/10.1007/s11219-023-09633-5). BibTeX key: `alvarado2024providers`.

[^q9-3]: Gokul Subramanian Ravi, Kaitlin N. Smith, Pranav Gokhale, and Frederic T. Chong, 2021. *Quantum Computing in the Cloud: Analyzing job and machine characteristics*. **IEEE International Symposium on Workload Characterization (IISWC)**, 39–50. [DOI: 10.1109/IISWC53511.2021.00015](https://doi.org/10.1109/IISWC53511.2021.00015); [open author manuscript, posted 2022](https://arxiv.org/abs/2203.13121). BibTeX key: `ravi2021cloud`.

[^q9-4]: Amazon Web Services. *Amazon Braket Pricing*. [Official pricing page](https://aws.amazon.com/braket/pricing/), accessed 2026-12-05. BibTeX key: `aws2026braketpricing`.

[^q9-5]: IBM. *IBM Quantum products & services*, access-plan comparison. [Official plans and prices](https://www.ibm.com/quantum/products), accessed 2026-12-05. BibTeX key: `ibm2026quantumplans`.

[^q9-6]: Amazon Web Services. *Cost tracking and saving*, Amazon Braket Developer Guide. [Official documentation](https://docs.aws.amazon.com/braket/latest/developerguide/braket-pricing.html), accessed 2026-12-05. BibTeX key: `aws2026costtracking`.

---

<a id="q10"></a>
## Q10. What are the measured latency, bandwidth, certificate size, and packet-fragmentation overheads of deploying hybrid ML-KEM and ML-DSA in production TLS 1.3 and PKI systems?

### Measured TLS 1.3 and PKI overheads of ML-KEM and ML-DSA

#### Executive summary

**The clearest recurring cost is larger handshake traffic; latency depends on the implementation, baseline, certificate chain, and network.** Journal experiments now measure finalized ML-KEM/ML-DSA, but laboratory TLS measurements, vendor deployment reports, and Internet-wide production telemetry are different evidence types. They should not be pooled into one “PQC overhead percentage.” [^q10-1][^q10-2][^q10-3]

Also distinguish **hybrid key establishment** (for example, X25519MLKEM768) from **post-quantum authentication** (ML-DSA certificates/signatures). Deploying the first does not automatically deploy the second. “Hybrid ML-DSA” would require a separately specified classical/PQ signature construction; it is not another name for an ordinary ML-DSA certificate. RFC 10024 specifies hybrid **key agreement**, not a composite certificate-signature scheme. [^q10-4][^q10-5]

#### 1. Fixed sizes: useful baselines, not latency measurements

| Primitive/profile | Public material relevant to transport | Meaning |
|---|---|---|
| **ML-KEM-768** | Encapsulation key **1,184 bytes**; ciphertext **1,088 bytes**. [^q10-4][^q10-6] | Raw algorithm objects; excludes TLS framing. |
| **X25519MLKEM768** | Client share **1,216 bytes**; server share **1,120 bytes**. [^q10-4] | Each includes the corresponding 32-byte X25519 share. Relative to X25519 alone, the two shares add **2,272 bytes** in total, before other message changes. |
| **ML-DSA-44** | Public key **1,312 bytes**; signature **2,420 bytes**. [^q10-5] | Neither number is the size of an entire X.509 certificate. |
| **ML-DSA-65** | Public key **1,952 bytes**; signature **3,309 bytes**. [^q10-5] | A same-parameter key plus issuer signature contributes **5,261 bytes** before certificate metadata and encoding. |
| **ML-DSA-87** | Public key **2,592 bytes**; signature **4,627 bytes**. [^q10-5] | A larger authentication footprint than ML-DSA-44/65. |

Certificate size depends on subject/issuer algorithms, names, extensions, and encoding. Chain length and the separate TLS CertificateVerify signature add further traffic. A raw signature-size table cannot establish total PKI or handshake bandwidth. The PKI survey by Thabet et al. documents how varying architectures and benchmark methods undermine direct comparisons between published evaluations. [^q10-3][^q10-5]

#### 2. Measurements and their boundaries

**Dubetskyy and Cano's journal experiment** used two x86-64 systems, OpenSSL 3.4.1/OQS and 3.5.0, fresh connections, one self-signed leaf, and no enforced certificate validation. It is a controlled deployment study, not a validated production PKI. Selected measurements are: [^q10-1]

| Metric | Measured result |
|---|---|
| Median TTFB, hybrid X25519MLKEM768 | **6.5–7.5%** overhead with 3.4.1; **1.2–1.3%** with 3.5.0, relative to the respective classical configurations. |
| DER certificate | RSA-2048: **749 bytes**; ML-DSA-65: **5,478 bytes**. |
| Server handshake flight, OpenSSL 3.5.0 | X25519/RSA: **1,305 bytes**; hybrid/RSA: **2,393 bytes**; ML-KEM-768/ML-DSA-65: **10,143 bytes**. |
| Server payload TCP segments, MTU 1,500 | **4**, **5**, and **11**, respectively. |

The TTFB measurement includes client-process initialization. The full-PQC row uses **ML-KEM-768**, not X25519MLKEM768; it is not a measurement of hybrid key exchange plus ML-DSA. Cross-release results compare complete software configurations. [^q10-1]

**Demir, Gorgulu, and Onbaşli's IEEE Access study** separately evaluates microbenchmarks and TLS traces at low RTT. It reports approximately **8–15 kB of server-to-client handshake traffic** for its PQC configurations, compared with a few kilobytes for its classical configurations. Latency was modestly higher at the study's lowest comparison level but lower than its P-384/P-521 baselines at higher levels. Those comparisons are configuration-specific, and the paper's nominal classical “security levels” should not be interpreted as security equivalence against quantum attackers. The useful finding is that bandwidth can increase even when computation remains competitive. [^q10-2]

**AWS's vendor measurement report** provides complementary operational context: between two Graviton4 hosts in one Availability Zone, switching from a P-256/RSA-2048 baseline to X25519/ML-KEM-768 hybrid key exchange added about **12 μs** to connection setup. The comparison changes the classical curve as well as adding ML-KEM. For its ML-DSA certificate configurations, server handshake messages grew from **4–7 kB to 17–24 kB**; within that network, the report observed no additional network round trip. These are provider-reported measurements, not an independent journal study or a prediction for lossy Internet paths. [^q10-7]

#### 3. Packetization, production, and PKI interpretation

**TCP segmentation is not the same as IP fragmentation.** A large TLS record can span several TCP segments without producing IP fragments. Therefore the segment counts above support a packetization claim, not a measured IP-fragmentation rate. Loss recovery, path MTU, congestion windows, and message boundaries determine the resulting latency; report the observed layer explicitly.

Paquin, Stebila, and Tamvada's reproducible TLS network-emulation study found significant degradation above approximately **3–5% packet loss** for candidates whose messages span many packets. This is historical evidence about transport sensitivity, **not a measured loss threshold for finalized ML-KEM or ML-DSA**. [^q10-8]

For authentication, Sikeridis et al. evaluated signature candidates, server load, and mixed-algorithm certificate chains. The work establishes why chain composition and verification/signing costs must be measured together, but its pre-standardization results should not be relabeled ML-DSA measurements. [^q10-9] Google's documented switch from Kyber to ML-KEM in Chrome 131 explicitly notes their incompatibility; the deployment history supports keeping algorithm versions distinct. [^q10-10]

**Implication for the article:** cite fixed byte counts from standards; cite latency and packet counts with their exact experimental configuration; and label vendor measurements separately. The sources assembled here do not establish one representative production overhead for hybrid ML-KEM plus ML-DSA across public WebPKI, enterprise mTLS, HSM-backed CAs, and constrained devices. Evidence for one endpoint or self-signed TLS test does not establish completion or performance of the entire PKI migration. [^q10-3][^q10-7][^q10-9]

#### Selected sources

Citation keys refer to `../Bib.bib`. Sources checked on **2026-12-05**. The first three are journal articles; conference papers, standards, and vendor reports are labeled separately.

[^q10-1]: Volodymyr Dubetskyy and Maria-Dolores Cano, 2026. *A Systems-Level Performance Study of Post-Quantum TLS with ML-KEM and ML-DSA in Modern OpenSSL*. **Information 17**(11), 1098, especially Sections 3.3–3.4 and Table 6. [DOI: 10.3390/info17111098](https://doi.org/10.3390/info17111098). BibTeX key: `dubetskyy2026tls`.

[^q10-2]: Elif Dicle Demir, Idil Gorgulu, and Mehmet Cengiz Onbaşli, 2026. *Micro and Transport Layer Security Benchmarking of Post-Quantum Versus Classical Cryptography*. **IEEE Access 14**, 56099–56111. [DOI: 10.1109/ACCESS.2026.3682760](https://doi.org/10.1109/ACCESS.2026.3682760). BibTeX key: `demir2026tls`.

[^q10-3]: Maya Thabet et al., 2026. *Post-Quantum PKI: A Survey of Applications and Benchmarking Practices*. **Cryptography 10**(1), 11. [DOI: 10.3390/cryptography10010011](https://doi.org/10.3390/cryptography10010011). BibTeX key: `thabet2026pki`.

[^q10-4]: Krzysztof Kwiatkowski, Panos Kampanakis, Bas E. Westerbaan, and Douglas Stebila, 2026. *Post-Quantum Traditional (PQ/T) Hybrid Key Agreement Mechanisms for TLS 1.3*. **RFC 10024**, August 2026, Sections 4.1–4.2. [Published RFC](https://www.rfc-editor.org/rfc/rfc10024.html). Standards-track specification; supersedes the `draft-ietf-tls-ecdhe-mlkem` citation. BibTeX key: `rfc10024`.

[^q10-5]: National Institute of Standards and Technology, 2024. *Module-Lattice-Based Digital Signature Standard*. **FIPS 204**, Table 2. [DOI: 10.6028/NIST.FIPS.204](https://doi.org/10.6028/NIST.FIPS.204). Standard. BibTeX key: `nist2024fips204`.

[^q10-6]: National Institute of Standards and Technology, 2024. *Module-Lattice-Based Key-Encapsulation Mechanism Standard*. **FIPS 203**. [DOI: 10.6028/NIST.FIPS.203](https://doi.org/10.6028/NIST.FIPS.203). Standard. BibTeX key: `nist2024fips203`.

[^q10-7]: Amazon Web Services, 2026. *Make post-quantum cryptography updates routine with AWS-LC*. **AWS Security Blog**, especially “What it costs to move” and Figure 2. [Provider measurement report](https://aws.amazon.com/blogs/security/make-post-quantum-cryptography-updates-routine-with-aws-lc/), accessed 2026-12-05. BibTeX key: `aws2026awslcpqc`.

[^q10-8]: Christian Paquin, Douglas Stebila, and Goutam Tamvada, 2020. *Benchmarking Post-quantum Cryptography in TLS*. **PQCrypto 2020**, LNCS 12100, 72–91. [DOI: 10.1007/978-3-030-44223-1_5](https://doi.org/10.1007/978-3-030-44223-1_5). Peer-reviewed conference paper. BibTeX key: `paquin2020tls`.

[^q10-9]: Dimitrios Sikeridis, Panos Kampanakis, and Michael Devetsikiotis, 2020. *Post-Quantum Authentication in TLS 1.3: A Performance Study*. **NDSS 2020**. [DOI: 10.14722/ndss.2020.24203](https://doi.org/10.14722/ndss.2020.24203). Peer-reviewed conference paper. BibTeX key: `sikeridis2020tls`.

[^q10-10]: David Adrian, David Benjamin, Bob Beck, and Devon O'Brien, 2024. *A new path for Kyber on the web*. **Google Security Blog**, 13 September 2024. [Primary deployment announcement](https://security.googleblog.com/2024/09/a-new-path-for-kyber-on-web.html). Documents the Kyber/ML-KEM transition, not a latency benchmark. BibTeX key: `adrian2024mlkem`.

---

<a id="q11"></a>
## Q11. What recent experimental and architectural advances in quantum error correction (qLDPC codes, surface codes, modular superconducting chiplets, and trapped-ion photonic interconnects) reduce physical qubit overhead for fault-tolerant quantum computing?

### QEC and modular-hardware advances toward lower-overhead fault tolerance

#### Executive summary

**There are three distinct forms of progress:** codes that encode more logical information per physical qubit; experiments that demonstrate lower logical error as error-correction resources increase; and interconnects that make larger machines physically buildable. Only the first directly establishes a coding-overhead advantage. Better physical fidelity can reduce the code distance needed for a target logical error, while modularity can improve integration without itself reducing the qubits required by a code. [^q11-1][^q11-2][^q11-3][^q11-4]

The following peer-reviewed results are useful anchors. **Simulated memories, experimental memories, logical-gate proposals, and physical interconnect demonstrations should remain separate categories.**

#### 1. Quantitative results and evidence status

| Advance | Published result | What it establishes—and what remains outside the result |
|---|---|---|
| **Bivariate-bicycle qLDPC memory — Bravyi et al., Nature 2024** | Under the paper's circuit-noise model, a **0.8% threshold**; at **0.1% physical error**, **12 logical qubits using 288 physical qubits**, compared with nearly **3,000** for the surface-code memory comparison. The example preserves information for nearly **one million syndrome cycles**. [^q11-1] | **Code construction and circuit-level simulations.** The physical count includes syndrome ancillas. About a tenfold memory-space advantage in this comparison is not a tenfold reduction for every complete algorithm. |
| **Below-threshold surface-code memory — Google Quantum AI, Nature 2025** | Increasing distance by two suppresses logical error by **2.14 ± 0.02**. The distance-7 implementation uses **101 physical qubits** and reaches **0.143% ± 0.003% error per QEC cycle**; memory lifetime exceeds the best constituent physical qubit by **2.4 ± 0.3**. [^q11-2] | **Hardware experiment.** Demonstrates favorable error scaling and break-even memory. Larger code distance still consumes more qubits; it is not a demonstration of cryptographically sufficient logical fidelity or universal computation. |
| **Efficient qLDPC logical Clifford operations — Malcolm et al., Nature Communications 2026** | Introduces **SHYPS codes** and a construction implementing arbitrary \(m\)-qubit Clifford operations in **\(O(m)\)** syndrome-extraction rounds; circuit-level simulations of **depth-126 logical circuits** show performance close to memory operation. [^q11-3] | **Architecture, compilation theory, and simulation.** Addresses the gap between storing logical qubits and computing with them. Universal computation additionally requires non-Clifford resources and their costs. |
| **Superconducting chip-to-chip tunable coupling — Field et al., Physical Review Applied 2024** | Demonstrates multichip tunable-coupler designs using vacuum-gap capacitors or indium bonds, including a zero-coupling condition and two-qubit gate performance comparable to the on-chip reference. [^q11-4] | **Physical-device experiment, at Rigetti.** Supports modular integration without an observed coherence penalty from the tested bonds. It does not measure logical-error suppression or a complete QEC qubit saving. |
| **Detachable superconducting links — Mollenhauer et al., Nature Electronics 2025** | Demonstrates an interconnect between interchangeable devices, with intermodule **SWAP efficiencies at the 99% level in less than 100 ns**. [^q11-5] | **Physical-interconnect experiment.** The reported transfer efficiency must not be relabeled as arbitrary logical-gate fidelity. A useful building block, not a fault-tolerant computer. |
| **Photonic trapped-ion interconnect — Main et al., Nature 2025** | Two modules separated by approximately **2 m** implement a teleported controlled-Z gate at **86% fidelity** and a distributed Grover demonstration at **71% success**. [^q11-6] | **Hardware experiment.** Heralded remote entanglement enables repeatable distributed operations. The reported circuit qubits are not error-corrected logical qubits, and the result does not demonstrate lower total physical-qubit overhead. |

#### 2. Why qLDPC savings depend on the architecture

Bravyi et al.'s memory construction requires a particular degree-six connectivity graph and depth-seven syndrome-extraction circuit. Its high encoding rate is therefore an opportunity for an appropriate architecture, rather than a drop-in replacement on every nearest-neighbor processor. Routing, added couplers, measurement faults, and decoding can change the resource balance. Use the **final paper's nearly-one-million-cycle/nearly-3,000-qubit comparison**; earlier talks and versions report different figures. [^q11-1]

Malcolm et al. make a complementary contribution: logical-gate implementation is part of code design, rather than an unspecified cost attached to an efficient memory. Their simulated logical circuits support this architectural direction; they are not experimental executions on a commercial QPU. [^q11-3]

For an end-to-end resource estimate, an appropriate **accounting checklist** includes data and syndrome qubits, logical-operation ancillas, non-Clifford-state production, routing, and communication buffers. These are bookkeeping categories, not an additive universal formula: an implementation can reuse qubits, and rates/latencies can exchange space for time. Consequently, quote memory overhead at its stated error model and algorithm overhead from an algorithm-specific architecture. [^q11-1][^q11-3]

#### 3. What modularity and photonics contribute

The superconducting experiments support assembling processors from separately fabricated components and connecting modules with high-quality physical operations. They demonstrate integration and transport capabilities; **the retrieved papers do not supply a common measured reduction in physical qubits per logical qubit**. [^q11-4][^q11-5]

Similarly, Main et al.'s teleported gate is deterministic after successful heralded entanglement preparation, while the entanglement-generation process is probabilistic. A scalable design must accommodate link preparation, memory waiting, and the quality of remote operations. Remote connectivity may make otherwise expensive interactions possible, but its net QEC saving requires a code-and-network resource model. The Oxford experiment is relevant evidence for trapped-ion modular computing; it is **not a demonstration on an IonQ commercial system**. [^q11-6]

**Implication for the article:** present these results as evidence that fault-tolerant resource requirements and hardware feasibility are improving, while keeping present cryptanalytic capability separate. A high-rate simulated memory, a below-threshold physical memory, and a remote physical gate do not constitute interchangeable milestones or establish a date for breaking RSA/ECC. No single experiment in this selected set combines all of these capabilities at cryptographic scale.

#### Selected sources

All references below are journal publications. Citation keys refer to `../Bib.bib`; sources checked on **2026-12-05**.

[^q11-1]: Sergey Bravyi, Andrew W. Cross, Jay M. Gambetta, Dmitri Maslov, Patrick Rall, and Theodore J. Yoder, 2024. *High-threshold and low-overhead fault-tolerant quantum memory*. **Nature 627**, 778–782. [DOI: 10.1038/s41586-024-07107-7](https://doi.org/10.1038/s41586-024-07107-7); [updated author manuscript](https://arxiv.org/abs/2308.07915). BibTeX key: `bravyi2024memory`.

[^q11-2]: Google Quantum AI and Collaborators, 2025 issue; published online 9 December 2024. *Quantum error correction below the surface code threshold*. **Nature 638**, 920–926. [DOI: 10.1038/s41586-024-08449-y](https://doi.org/10.1038/s41586-024-08449-y). BibTeX key: `google2025belowthreshold`.

[^q11-3]: Alexander J. Malcolm et al., 2026. *Computing efficiently in QLDPC codes*. **Nature Communications 17**, 7286. [DOI: 10.1038/s41467-026-73061-9](https://doi.org/10.1038/s41467-026-73061-9); [open full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC13402826/). BibTeX key: `malcolm2026qldpc`.

[^q11-4]: Mark Field et al., 2024. *Modular superconducting-qubit architecture with a multichip tunable coupler*. **Physical Review Applied 21**, 054063. [DOI: 10.1103/PhysRevApplied.21.054063](https://doi.org/10.1103/PhysRevApplied.21.054063). BibTeX key: `field2024multichip`.

[^q11-5]: Michael Mollenhauer, Abdullah Irfan, Xi Cao, Supriya Mandal, and Wolfgang Pfaff, 2025. *A high-efficiency elementary network of interchangeable superconducting qubit devices*. **Nature Electronics 8**, 610–619. [DOI: 10.1038/s41928-025-01404-3](https://doi.org/10.1038/s41928-025-01404-3). BibTeX key: `mollenhauer2025network`.

[^q11-6]: D. Main et al., 2025. *Distributed quantum computing across an optical network link*. **Nature 638**, 383–388. [DOI: 10.1038/s41586-024-08404-x](https://doi.org/10.1038/s41586-024-08404-x). BibTeX key: `main2025distributed`.

---

<a id="appendix-elicit-exported-paper-summaries"></a>
## Appendix: Elicit Exported Paper Summaries

Total extracted records: **4** (from original Elicit export).

### 1. Cybersecurity in an era with quantum computers: will we be ready?
- **URL:** https://eprint.iacr.org/2015/1075.pdf

##### Cybersecurity in an era with quantum computers: will we be ready?

#### Michele Mosca∗

Institute for Quantum Computing and Department of Combinatorics and Optimization, University of Waterloo, Waterloo, Ontario , Canada

Perimeter Institute for Theoretical Physics, Waterloo, Ontario, Canada

Canadian Institute for Advanced Research, Toronto, Ontario, Canada

###### 1 The Problem

Cyber technologies are becoming an increasingly important part of all facets of our lives. Consequently, 
cybersecurity is a fundamental and growing part of what it means for us to be safe. One of the most 
fundamental pillars of cybersecurity is cryptography. Most of the cryptography tools we use today rely 
on computational assumptions, such as the hardness of factoring 2048 bit numbers. These computational 
problems are sometimes broken (e.g. [Tut00], [BFMV84], [FMS01], [WY05]) by algorithmic advances or 
increased computing power. 
Two decades ago, we learned that the quantum paradigm implies that essentially all the deployed public 
key cryptography will be completely broken by a quantum computer [Sho94] and that brute force attacks of 
symmetric ciphers can also be sped up by roughly a quadratic factor [Gro96, BBHT98]. 
Most new paradigms are not initially greeted with great acceptance, as described nicely in the Max 
Planck quote [Kuh70]: “A new scientific truth does not triumph by convincing its opponents and making 
them see the light, but rather because its opponents eventually die, and a new generation grows up that is 
familiar with it.” There has been much skepticism about the prospect of a large scale quantum computer 
in the forseeable future (or ever) capable of implementing Shor’s algorithms or quantum searching. People 
naturally ask if they can continue to delay taking action, since there are many other urgent and serious 
matters at hand. Whether one can continue to delay roughly depends on three questions. 
• Firstly, how long do you need your cryptographic keys to be remain secure? Denote this number by x, the security shelf-life. We may have x = 0 years for applications requiring only real-time security. Or maybe x = 10, 20, 100 years when protecting your personal health information, trade secrets, or national security information. The value of x is in general a personal or business or policy decision. 
• Next, how long will it take to deploy a set of tools that are quantum-safe? Denote this number by y, the migration time. For example, we may have y = 0 years if this is simply a matter of deploying an auto-update that replaces AES-128 with AES-256 within a system fully controlled by a single vendor. However, we may have y ≥ 15 years if it involves a relatively untested public-key encryption method that has to be adapted for a constrained environment with many players who must agree on a standard. 
• Lastly, how long will it be before a quantum computer, or some other method, breaks the currently deployed public-key cryptography tools? Let z denote this number, the collapse time. 

If x + y > z, we have a serious problem today [Mos13] , since information protected by quantum vulnerable tools at the end of the next y years can be broken by quantum attacks in less than x years from then. So what is z? In 2011, colleagues at IBM [SDCTK11] stated “Rapid improvements in experimental quantum hardware suggest that a threshold for the design and the construction of fault-tolerant systems may be reached in the next five years”. Colleagues at Yale [DS13] nicely laid out seven stages to building a large-scale quantum computer, and report that several implementations, including superconducting qubits, have reached stage 3 and are working on stage 4. Impressive developments toward reaching stage 4 continue ∗mmosca@uwaterloo.ca Supported by NSERC, CIFAR, ORF, CFI and ONR. IQC and Perimeter Institute are supported in part by the Government of Canada and the Province of Ontario.

worldwide (e.g. [CMS+15] [RPH+15] [KBF+15]). The last 3 stages will involve an intense focused engi 
neering effort to scale fault-tolerant designs of quantum computing systems. While it is hard to predict how 
long these final stages will take, there is no reason for cybersecurity experts to be confident that it will take 
much more than a decade or so. 1 
At present, as I also stated at NIST earlier this year [NIST15], I estimate a 1/7 chance of breaking 
RSA-2048 by 2026 and a 1/2 chance by 2031. 
This estimate roughly follows from projections of some key values, such as: 
• When will we reach the design of a fault-tolerant scalable qubit? For example, IARPA [IARPA15] have recently issued a broad agency announcement for proposals to build “a logical qubit from a number of imperfect physical qubits by combining high-fidelity multi-qubit operations with extensible integration” with a target end date in 2021. 
• How many physical qubits will we need to break RSA-2048? This depends on a number of issues, including the efficiency of fault-tolerant error correcting codes, the physical error models and error rates of the physical quantum computer, optimizations in quantum factoring algorithms, and the efficiency of the synthesis of factoring algorithms into fault-tolerant gates. Current estimates range from tens of millions to a billion physical qubits. 
• How long will it take to scale the scalable design to the size sufficient to break RSA-2048? At some point, we can expect some sort of Moore’s Law scaling, with new tools and methods to allow further scaling being developed in a manner similar to what has happened with conventional computing technologies. However, before we reach this point, the rate of scaling may be hard to predict. Some of the required tools will already be available thanks to decades of scaling of conventional computing technologies. And some of the required tools are being developed in anticipation of the need to scale. 

On a related note, very recently, the NSA has announced preliminary plans for transitioning to quantum resistant algorithms [NSA15].

###### 2 The solutions

There are two complementary families of possible solutions. 
One family of solutions is sometimes known as post-quantum cryptography, and refers to conventional 
ciphers based on mathematical problems other than factoring and discrete logarithms, and that we believe are 
secure against quantum attack. These solutions have the convenience of working on conventional hardware. 
With these solutions we are still in the situation of computational security based on the hypothesized hardness 
of some problem. 
Another family of solutions is known as quantum cryptography. A downside is that one needs a quantum 
channel – a means for sending quantum bits between locations. While in the short term, such quantum 
channels are available from point to point over relatively short distances, in the medium and long term 
satellite quantum communication and quantum repeaters will enable global distance QKD. A big advantage 
is that there are no computational assumptions. 
It is very important to emphasize that the cryptographic ecosystem is strongest if and when both families 
of solutions are available. For example, some users will benefit from “good enough” security at lower cost, 
while others will appreciate a highly reliable method for providing long-term confidentiality. Furthermore, 
together they can achieve security tools with useful properties that can cannot be achieved by either family 
of solutions on its own. For example [IM12], one can use post-quantum signatures based on hash-functions 
together with QKD-based key establishment in order to obtain, in a public-key setting, cryptographic keys 

1It is important, for the purposes of dealing with the quantum threat to cybersecurity, to distinguish progress along this well-defined roadmap to a full-fledged large-scale quantum computer, from other research results that have been announced over the years. Once we reach stage 7 in the Devoret-Schoelkopf stages of building a fault-tolerant quantum computer, it will be valuable to ask the question “How big of a number has been factored?”, or “How many logical qubits do you have?”. Until then, these are not the right benchmarks for people concerned about quantum cryptanalysis. We should be asking about achieving the benchmarks needed for a scalable fault-tolerant quantum computer. Large-scale factorizations will be implemented on logical qubits composed of many physical qubits. In contrast, several proof of concept implementations of quantum factorization reported to date were implemented at the physical system level. Such experiments at best indirectly demonstrate some degree of control relevant to stages 1, 2 and 3, however, in most cases, these have been done in systems where there are no clear plans to achieve stages 4 through 7. Other implementations are even less relevant to gauging progress towards quantum factorization of large numbers (e.g. as discussed in [SSV13]). Furthermore it is also worth distinguishing between experimental efforts aiming to achieve full-fledged large-scale quantum computation, which is known to be a threat to cryptography, from other efforts that may aim to capture some of the computa tional power of quantum physics, but that essentially bypass the critical step of achieving a fault-tolerant scalable design that can implement Shor’s algorithm.

that are cryptographically unbreakable provided that the hash-function used is not broken at the time the key is established. The only known way to achieve this with only conventional cryptography, without adding additional assumptions (like bounded memory assumptions), is to use public-key encryption to establish the keys. In this case, for the keys to remain secure, the public-key encryption must not be broken. Complexity theory gives us much greater confidence in the short-term security of a hash function than in the long-term security of a public-key encryption scheme (which requires more mathematical structure). While in principle we have solutions, how ready are we to quantum-proof in practice? What is y, the migration time? Can we do this quickly or will it take decades?

###### 3 Next steps

A wide range of research, ranging from fundamental to applied, still needs to be done to take QKD from 
its current state to one where it is a widely deployed global solution that can be reliably certified and be 
a part of major standards. In the short term, it is a feasible point-to-point and trusted repeater solution 
that organizations may take advantage of (in addition to the best available conventional cryptography) in 
order to have the most secure quantum-safe cryptography solutions available today. While this potential 
market may be relatively small at present, it will grow immensely once satellite QKD and untrusted quantum 
repeaters are widely deployed. It is important that we design the next-generation cryptography standards 
to be compatible with these solutions. 
Post-quantum cryptography also requires a wide range of research from fundamental studies of their 
resistance to quantum attacks, to studies of their efficiencies under various resources constraints, to studies 
of their side-channel resistance. 
Practical deployments of both quantum and post-quantum cryptography sooner rather than later will 
enable the applied cryptography and security community to battle-test these solutions under real-world 
conditions and better prepare them for “show-time” when the current cryptography tools are no longer able 
to provide the required security. 
Appropriate standards and practices will need to be in place, and it has been encouraging to see major 
standards organizations such as ETSI, NIST, NICT, and IETF involved in the quantum-safe cryptography 
space for a number of years. 
We will also need a new generation of cryptographers who understand how conventional cryptography 
works, who understand the landscape of the quantum-safe cryptography options, and who understand how 
to take new cryptography tools into practical applications. 
We are still many years away from the widespread deployment of reliable quantum-safe cryptography. 
There is no quick fix and we cannot quickly make up lost time. While a large-scale quantum computer is a 
medium-term threat, given the wide and deep range of work to be done in order to widely deploy quantum 
safe cryptography in practice, it is unfortunately not clear that y < z, that the migration time is less than 
the collapse time. 
Despite the many technical and scientific challenges to deploying quantum-safe cryptography, the main 
challenges in my opinion are the business and policy decisions that would drive the adoption of quantum-safe 
cryptography. If we have an opportunity to inform and influence such decisions, this would be very helpful. 
For example, one can ask people and organizations to articulate their plan for managing the risk associated 
with the quantum threat. 
Harnessing the power of quantum mechanics in large-scale quantum computers will allow us to solve many 
valuable problems for humanity, but we must first take the catastrophic impact of breaking cybersecurity off 
the table by developing and deploying a suite a quantum-safe cryptographic tools before quantum computers 
arrive. 
Quantum-safe cryptography is a necessary part of cybersecurity in an era with quantum computers. 
There are many important and difficult research challenges we need to tackle so that we may be ready. 

###### References

[BBHT98] Michel Boyer, Gilles Brassard, Peter Høyer, Alain Tapp, “Tight bounds on quantum searching,” 
Fortschritte der Physik 56(5-5) (1998), 493-505. 
[BFMV84] I. F. Blake, R. Fuji-Hara, R. C. Mullin, S. A. Vanstone, “Computing logarithms in finite fields 
of characteristic two”, SIAM J. Algebraic Discrete Methods 5 (2), 276285, 1984. 
[CMS+15] A. D. C´orcoles , E. Magesan, S. J. Srinivasan, A. W. Cross, M. Steffen, J. M. Gambetta, and J. M. 
Chow. “Demonstration of a quantum error detection code using a square lattice of four superconducting 
qubits.” Nature Communications 6, 2015. 

[DS13] M. Devoret and R. J. Schoelkopf, “Superconducting circuits for quantum information: an outlook”, 
Science, 339, no. 6124, 1169-1174, 2013. 
[FMS01] S. R. Fluhrer, I. Mantin and A. Shamir, “Weaknesses in the Key Scheduling Algorithm of RC4”, 
In Selected Areas in Cryptography 2001, Springer, 1 24, 2001. 
[Gro96] L. Grover, “A fast quantum mechanical algorithm for database search” Proceedings of the 28th 
Annual ACM Symposium on the Theory of Computing (STOC 1996), 212-219, 1996. 
[IARPA15] http://www.iarpa.gov/index.php/research-programs/logiq 
[IM12] L. Ioannou, M. Mosca, “A new spin on Quantum Cryptography: Avoiding trapdoors and embrac 
ing public keys”, In Proceedings of the 4th International Conference on Post-Quantum Cryptography 
(PQCrypto 2011), Lecture Notes in Computer Science, Vol. 7071, 255-274, Springer, 2011. 
[KBF+15] J. Kelly, R. Barends, A. G. Fowler, A. Megrant, E. Jeffrey, T. C. White, D. Sank, H. Wang, J. 
Wenner, M. Steffen, A. N. Cleland and J. M. Martinis, “State preservation by repetitive error detection 
in a superconducting quantum circuit.” Nature 519, no. 7541, 66-69, 2015. 
[Kuh70] Thomas Kuhn, “The Structure of Scientific Revolutions”, p. 150, 1970. 

[Mos13] M. Mosca, “Setting the Scene for the ETSI Quantum-safe Cryptography Workshop”, e-proceedings of 1st Quantum-Safe-Crypto Workshop, Sophia Antipolis, 26-27 September 2013.

[NIST15] NIST Workshop on Cybersecurity in a Post-Quantum World, April 2015. http://nist.gov/itl/csd/ct/post-quantum-crypto-workshop-2015.cfm

[NSA15] NSA Information Assurance web page. https://www.nsa.gov/ia/programs/suiteb cryptography/index.shtml, accessed Aug. 2015.

[RPH+15] D. Rist`e, S. Poletto, M-Z. Huang, A. Bruno, V. Vesterinen, O-P. Saira, and L. DiCarlo. “Detecting bit-flip errors in a logical qubit using stabilizer measurements.” Nature Communications 6, 2015.

[Sho94] Peter Shor, “Algorithms for Quantum Computation: Discrete Logarithms and Factoring,” Proceed ings of the 35th Annual Symposium on Foundations of Computer Science (1994), 124-134.

[SSV13] John A. Smolin, Graeme Smith, and Alexander Vargo “Oversimplifying quantum factoring”, Nature, Vol. 499, Number 7457, (2013) 163–165.

[SDCTK11] M. Steffen, D. P. DiVincenzo, J. M. Chow, T. N. Theis, and M. B. Ketchen, “Quantum com puting: An IBM perspective.”, IBM Journal of Research and Development 55, no. 5, paper 13, 2011.

[Tut00] W. T. Tutte, “Fish and I”. Springer Berlin Heidelberg, 2000. 
[WY05] X. Wang and H. Yu. “How to break MD5 and other hash functions.” In Advances in Cryptology - 
EUROCRYPT 2005, Springer, 19-35, 2005.

### 2. An Updated Methodology for Quantum Risk Assess
- **URL:** https://globalriskinstitute.org/mp-files/pdf-an-updated-methodology-for-quantum-risk-assessment.pdf/

SEPTEMBER 2025

##### AN UPDATED METHODOLOGY FOR QUANTUM RISK ASSESSMENT

Authors Dr. Michele Mosca, CEO and co-founder, evolutionQ John Mulholland, Director, Quantum Risk Management, evolutionQ

###### An Updated Methodology for Quantum Risk Assessment

Dr. Michele Mosca, John Mulholland

August 2025

Introduction 
In 2017, when “A Methodology for Quantum Risk Assessment” 1 was published, the issues 
related to the quantum threat were not widely understood or appreciated within the 
cybersecurity community. For many, the requisite development of mature quantum 
computers was uncertain, or at least too far in the future to be an immediate concern. 
Others had not considered the combination of factors that could make sensitive data 
vulnerable to exploitation well in advance of the emergence of a Cryptographically Relevant 
Quantum Computer (CRQC). 
One major goal of the original Quantum Risk Assessment (QRA) process was to address 
these issues by increasing awareness of the quantum threat and of the time required by 
most organizations to address it. 
Since the publication of the original paper, dozens of assessments have been conducted 
using this methodology with organizations in a variety of industries in many parts of the 
world. Adapting the methodology to organizations of different size, geographic distribution 
and technological makeup have caused it to evolve in several important aspects. But the 
most important impact on the QRA has come from changes in quantum technology, and 
increasing awareness of the impact this will have. 
While notably less common than a decade ago, there remain significant groups within 
technology and cybersecurity who feel the quantum threat does not require immediate 
attention. Recent publication by the National Institute of Standards and Technology (NIST) 
of standards for Post Quantum Cryptography (PQC) algorithms, as well as their adoption 
into Transport Layer Security (TLS) and other security protocols are changing these 
attitudes, and it is far more common to find organizations are interested in quantum-safe 
solutions and are seeking a roadmap to achieve quantum safety. 
The original QRA process focused on analyzing threats and vulnerabilities but provided 
rather generic suggestions of how to address them. This was not because it was 
unimportant but because there were too many elements missing for the QRA to 
recommend solutions or specific products. Products were being marketed as quantum 
safe during this period, but with no accepted standards or certification processes these 

1 A Methodology for Quantum Risk Assessment”; Michele Mosca and John Mulholland; Global Risk Institute, January 2017; https://globalriskinstitute.org/publication/a-methodology-for-quantum-risk-assessment/

could lead to solutions that would need to evolve as quantum technology matured. 
Instead, the QRA recommended taking action on fundamental issues that would prepare 
the organization for the migration to quantum safety. These recommendations required 
little capital investment but were intended to focus attention on the influence cryptography 
has on the organization’s security policy, infrastructure, processes and operations. 
The 2024 publication by NIST 2 of standards for PQC marks a significant evolution in 
cryptography, and in the potential for products to offer interoperable quantum-safe 
products. Globally, regulatory bodies in government and industry are establishing 
requirements or recommendations that include timelines for migrating to quantum-safe 
cryptography. 
In this environment, the QRA methodology has evolved. It continues to address quantum 
risk as the core issue but puts greater emphasis on establishing the organization’s current 
state of readiness to undertake their quantum migration process. More broadly, it also 
examines how organizational resilience is affected by cryptographic risk factors, and how 
dependencies can cause the failure of a significant cryptographic algorithm to cascade 
throughout the infrastructure. 
With this information, an organization can not only begin planning their roadmap for 
migration to quantum safety, but also to improving their overall cryptographic resilience. 
Strategic Considerations 
The quantum migration process also represents an opportunity to address strategic 
security issues that should concern organizations that protect valuable information or 
critical infrastructure. The quantum threat currently being addressed exemplify the 
difficulty of dealing with threats that affect fundamental systems design and architecture. 
We have known of the quantum threat since the mid 1990’s, and we hope to have solutions 
in place for critical systems by the early 2030’s. It has taken more than thirty years to 
address this problem, yet there are still security practitioners who do not see a difference 
between this problem and a typical cybersecurity attack. 
As we plan migration strategies to address the current threat, we recommend attention to 
strategic issues such as cryptographic resilience and management of cryptographic trust. 
Sufficient cryptographic agility can reduce migration times in the future. However, agility 
doesn’t protect the long-term confidentiality of recorded transmissions and doesn’t 
guarantee ongoing security when there isn’t sufficient advanced warning of a problem. 

2 NIST Post-Quantum Cryptography Project; https://www.nist.gov/pqcrypto

PQC is the main focus for many organizations, but alternative methods, using symmetric keys for example, could be employed to diversify security strategies. Defence-in-depth approaches that reduce dependence on a single point of failure will buy time to address future architectural issues. We might not get a thirty-year warning the next time this happens.

Revised QRA Methodology 
The QRA methodology continues to focus on identifying quantum vulnerabilities and 
prioritizing the organizational assets that will be impacted by them. The process does not 
require direct access to systems or data; rather it relies on interviews with Subject Matter 
Experts (SMEs) to obtain the details required to conduct the analysis. 
The goal of these interviews is to gather information about cryptography in the context of 
the applications and infrastructure that rely on it. This approach does not furnish the 
exhaustive lists of cryptographic algorithms that can be detected by automated inventory 
tools, but it does uncover the capabilities that receive the most attention from SMEs and 
operations staff and is valuable in establishing operational context. A comprehensive 
cryptographic inventory can be created by using elements from both approaches, and 
many international authorities include a QRA in their “best practices”. 
The most important asset protected by cryptography is usually information, and one of the 
outcomes of a QRA is to predict the quantum risk associated with sensitive information. 
We accomplish this using the Mosca Inequality (x + y > z ?) which states if the sensitive 
lifetime of your information (x) plus the time required to complete your quantum migration 
(y) is greater than the time before a CRQC is developed, then you will be unable to 
guarantee protection of your sensitive information. 
A growing concern is that for some organizations with a large, distributed infrastructure, the 
migration time alone is approaching the period where there is a reasonable risk of a CRQC 
being developed. Organizations in this state will need to prioritize their migration efforts to 
ensure protection of their most critical assets. 
Phase 1: Identify Assets 
There is an old adage that you cannot manage what you cannot measure, so identification 
of cryptographic assets remains a top priority for organizations contemplating PQC 
migration. 
This first phase identifies cryptographic assets and other assets impacted by or dependent 
on cryptography, works to consolidate this data and to identify missing information (gaps) 
that will be important during quantum migration. By combining the knowledge of their 
SMEs with existing procurement or management records, most organizations find they 
have considerable asset information already available. 
There are commercial inventory tools that can furnish and maintain a comprehensive view 
of cryptography in the enterprise, and these can provide valuable input to PQC migration 
planning. However, cryptographic risk can often be assessed using information already 
available from existing management processes; there is usually little need to wait for the 
evaluation and integration of new inventory tools to begin the process. They provide a 
comprehensive view of cryptographic assets that will strengthen and validate an 
assessment, but they are not a prerequisite to initiating effective risk assessment and 
mitigation. 
The goals of this phase of the QRA: 
▪ Identify the nature and the context for cryptography that is currently in use, including 
the security provided and how it will be impacted by quantum technology. This 
process should also identify the roots of trust that are the foundation of cryptographic 
trust; 
▪ List assets that have some dependence on cryptography (policy, information, 
infrastructure, applications, processes), and identify desired changes or outcomes; 
▪ Identify cryptographic artifacts stored or distributed in the enterprise that must be 
preserved or transitioned during the migration to PQC (signed or encrypted 
documents, distributed certificates, long term root keys); 
▪ Evaluate current cryptographic capabilities to identify quantum vulnerabilities, and 
establish how these impact the security of organizational assets; 
▪ Identify the vendors / sources of assets that will be affected by the quantum migration 
process. 
Phase 2: State of Quantum technologies 
QRA’s have generally focused on discussing the current state of quantum computing 
technologies during this phase. This continues to be important in order to identify “z”, the 
factor in the Mosca Inequality that establishes the probability timeline for the emergence of 
a CRQC. 
Increasingly, PQC related security policy is being driven by external sources. In 2025 
statements have been issued by government, industry or regulatory agencies in many 

countries that furnish recommendations or guidance on timelines for PQC adoption. So far, most of these stop short of creating mandatory requirements that apply to non-government entities. Nonetheless, many organizations are influenced by such statements, and their quantum migration schedule is being established to meet these timelines. While security policy may be driven by external forces, a risk analysis is driven by the likelihood and impact of a threat, and for a QRA this threat is the emergence of quantum computers. We know that the impact of this threat will be huge, essentially nullifying the cryptographic security used in most of our digital infrastructure. It is much more difficult to predict the likelihood, since no one can say for certain when a CRQC will emerge. Since 2019 the Global Risk Institute (GRI) has published an annual report estimating the timeline of the threat posed to cybersecurity by quantum computers. The most recent data was published in 2024 3, and gathered the opinions of a wide range of experts in the field of quantum computing research. It provides a rich source of information for those interested in the current state of quantum technology, a discussion of physical and logical qubits, error correction, fault tolerance and many other areas related to quantum technology. It also contains the results of a survey of quantum technology experts, who were asked to respond to the question: “Please indicate how likely you estimate that a quantum computer, able to factorize a 2048-bit number in less than 24 hours, will be built within the next 5 years, 10 years, 15 years, 20 years, and 30 years.” While no one can say with certainty when a CRQC will emerge, this report represents the collected opinions of leading experts in quantum technology. In a QRA this information becomes the basis for the Quantum Risk Timeline which represents “z” in the Mosca Inequality. The probabilistic nature of “z” requires it to be presented as a timeline showing increased likelihood that a quantum computer will emerge over time.

3 2024 Quantum Threat Timeline Report; Dr. Michele Mosca, evolutionQ Inc. & Dr. Marco Piani, evolutionQ Inc; Global Risk Institute; November 2024. https://globalriskinstitute.org/publications/2024-quantum-threat timeline-report/

2024 2029 2034 2039 2044 2049 2054 0% <10% 25% 50% 70% 80% 85% Quantum Risk Timeline: a probabilistic estimate of the time required for the development of a CRQC capable of defeating current asymmetric cryptography.

Phase 3: Identify Threats 
The development of a CRQC does not represent a threat per se; it is their use by a threat 
actor that creates the threat. 
The QRA investigates current threat actors currently of concern to an organization and 
considers the likelihood that they have the motivation and resources to effectively employ 
quantum computers in their attacks. 
This is a factor when considering the probability of attacks such as Harvest-Now-Decrypt 
Later (HNDL). Not all threat actors have the resources to undertake such a strategic attack, 
or the motivation that leads to the long-term planning that this requires. However, if an 
organization is the target of a threat that can plan and execute an HNDL attack, it radically 
changes the timeline for the quantum threat. Sensitive information with long lifetimes in 
transit today over public networks is at risk in this scenario. 
After evaluating the threat actors likely to employ quantum computers, we consider how 
long will it likely take for them to access and effectively use the technology after the 
development of a CRQC and call this value z’. 
Phase 4: Evaluate Risk Factors 
The QRA interviews are designed to uncover quantum vulnerable cryptography, as well as 
its impact on the infrastructure, applications, and processes used by the organization. 
While these uncover specific risk factors, they also reveal the complexity of the 
environment and the nature of the sensitive information and assets being protected. 
This phase identifies specific risks related to quantum vulnerable cryptography but also 
seeks to uncover secondary risks related to the introduction of new cryptography that may 
affect migration costs or timelines. 
This phase also quantifies the other factors needed to calculate the Mosca Inequality: 
▪ x = information lifetime, how long does sensitive information remain sensitive? This is 
not the same as the retention period, since we do not know how long an attacker 
might retain quantum-vulnerable information. 
▪ y = migration time, what is the time required to migrate cryptography, applications, 
infrastructure and processes to a quantum-safe state? This is often broken into the 
time required to migrate critical assets, and time needed to migrate the entire 
environment. 
Phase 5: Calculate Quantum Risk 
Having identified the quantum vulnerable assets, we now estimate the time until a threat 
actor will be able to exploit them. 
Using the factors gathered in the previous phases, we adapt the Mosca Inequality to 
produce an offset to the Quantum Risk Timeline (offset = x + y – z’) that is used to calculate 
the Quantum Migration Timeline. This predicts the increasing risk to sensitive information 
and assets, based on when the organization begins their quantum migration process. It 
illustrates that while a CRQC is likely years away, the risk to organizational assets is present 
today. 
Phase 6: Acting to address Quantum Risk 
We have established the quantum risks for the organization and estimated the timeframe 
when they should be addressed by undertaking a migration to quantum safety. The last 
phase of the QRA evaluates the organization’s current state of readiness to undertake this 
migration. 
Information gathered during the QRA is reorganized into streams of information required or 
work to be undertaken in preparation for migration. This is then used to produce a series of 
metrics representing the current state of the organisation, and their readiness to begin their 
migration. 
The migration process is not addressed in the QRA, but the current state analysis does use 
the same workstream metrics that are employed when developing a Quantum Roadmap. 
These workstreams, and the evaluation process used to produce metrics are described 
below. 

2020 2025 2030 2035 2040 25% 50% 70% 80% 85% Quantum Migration Timeline: Estimates the increasing quantum risk based on the date the quantum migration begins. This example has an offset of 14 based on assumptions of x=10, y=6, z’=2

Current State Workstreams: 
A wide range of organizational functions are examined when analyzing current state or 
developing a quantum roadmap. We combine these functions into workstreams, specific 
areas of work that will be addressed during the quantum migration process. 
Information gathered during the QRA is used to examine the organization’s current state in 
each workstream, and the following briefly summarises these workstreams. 
A: Policy & Governance: Considers the policy framework that establishes the 
organization’s expectations for development of technical infrastructure, and governance 
processes used in its management. 
B: Stakeholders: Activities that identify or collaborate with those involved with or 
impacted by the quantum migration. Stakeholders could be internal or external to the 
organization. 
C: Supply Chain: Investigates those who supply current cryptographic products, their 
plans and timelines for incorporating PQC, and potentially alternative sources of supply. 
D: Infrastructure, Applications, Operations: Operational activities related to installing, 
using, managing or maintaining systems, networks, applications and related services. 
The focus is to understand which of these are dependent on cryptography or implicated 
in delivering cryptographic security. 
E: Asset Inventory, Discovery, Provenance: Activities conducted to compile thorough 
inventories of critical assets, which could be systems, applications, information, 
processes, and cryptography. Inventories already exist to some degree in most 
organizations, but tools may be needed to deliver comprehensive inventories. Relating 
inventory items to cryptographic dependency can be critical to prioritizing PQC 
migration activities. 
F: Baseline Performance Tracking: Capturing statistics related to current operational 
performance should begin before commencing any migration related activities. This 
performance baseline will assist in identifying the impacts as PQC is introduced and 
may be able to assist in troubleshooting during the migration process. 
G: PQC Maturity, Standards, Availability: The state of quantum cryptography continues to 
evolve, and this will continue during the migration process. Quantum standards, their 
degree of adoption, certification and industry acceptance will all play a role in the 
timeline and availability of PQC products. 
H: Prioritized System Migration Plan: Information from the previous workstreams will be 
gathered, collated and used to assemble the quantum migration plan. This is not 
evaluated until information from prior workstreams is available to create the migration 
plan. 
I: Quantum Migration Process: These are the activities related to the actual quantum 
migration, including review, validation, feedback and reporting procedures. This 
workstream is not relevant until the organization begins executing their quantum 
migration plan. 
Current State Analysis 
The information gathered during the QRA process is evaluated to establish the current state 
of an organization in these workstreams. Organizations are often in different states for each 
workstream. In some cases, they may already be undertaking migration related activities 
while in others they may still be gathering relevant information. Taken together the 
information from these workstreams can be used to establish the current state of migration 
readiness and to indicate where more attention must be focused. 
The following model is used to establish a qualitative measure of the current state for each 
workstream. 

| 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- |
| Learning | Discovering | Prioritizing | Mitigating | Transitioning | Validating |

When assigning a state score to a workstream, we apply the following considerations to it: 1- Learning: Is the organization learning the nature or impact of the quantum threat for activities related to this workstream? 2- Discovering: Is the organization actively gathering or collating information related to this workstream? (gathering inventory data or processing statistics, following technology or Industry developments) 3- Prioritizing: Is the organization using cryptographic dependencies and organizational priorities to evaluate risks or impacts of the quantum threat? Such information will be used to prioritize migration activities while constructing the migration plan. 4- Mitigating: Has the organization’s understanding of migration risks, impacts and/or dependencies matured to the point where steps can be taken to address them? (influencing stakeholders, conducting evaluations, proof-of-concept testbeds, limited deployments)

5- Transitioning: Is the organization undertaking migration activities, or actions that are prerequisite for PQC migration in this workstream? (implementing policy changes, updating network protocols, changing operational processes, implementing PQC) 6- Validating: Is the organization evaluating the impact or results of migration related changes? (feedback from testbeds or proof-of-concept installations, reviews of policy updates or operational process changes) The scores from each workstream are combined to calculate a current state metric that measures the organization’s overall preparedness to begin the quantum migration process. There are more than 50 organizational functions that are examined when developing a quantum roadmap, and the QRA process produces data relevant to many of these. This information is used to produce the current state score for each workstream, and these results are combined to create an overall state score. When an organization achieves the Mitigating state with an overall current state score of 4 or higher, it is ready to begin quantum migration.

Conclusion 
The QRA process is designed to examine, analyze and identify quantum vulnerabilities and 
the risk they pose to an organization’s sensitive assets and information. It also provides 
insights into the time required to address these vulnerabilities before they can be exploited 
due to the development of a CRQC. It provides insights intended to turn a potential crisis 
into something more akin to a lifecycle management project. 
The QRA process is very focused on the current environment and concludes with an 
analysis of the organization’s current state using a set of metrics that are highly relevant to 
any organization planning their PQC migration. It is an excellent way for an organization to 
obtain specific information about the impact of the quantum threat on their own 
infrastructure, and their readiness to address it. 
The next step for many organizations will be to develop a Quantum Roadmap, which 
focuses on planning the migration to the desired future state, one of quantum safety while 
managing the costs and operational impacts. 
While planning the process to achieve this goal, thought should be given to improving the 
overall robustness and resilience of our digital environments. One lesson learned from 
dealing with this quantum challenge is that some problems do not have quick or easy 
solutions, and the best way to address them is to forestall them before they emerge. 
Implementing layered, agile security solutions using diverse security strategies (PQC and 

symmetric key, for example) may improve our resistance to daily cyber events as well as preparing us to handle large scale challenges such as the one represented by the quantum threat.

© 2025 evolutionQ. This “An Updated Methodology for Quantum Risk Assessment” published under license by the Global Risk Institute in Financial Services (GRI). The views, and opinions expressed by the authors are not necessarily the views of GRI. “An Updated Methodology for Quantum Risk Assessment” is available at www.globalriskinstitute.org. Permission is hereby granted to reprint the “An Updated Methodology for Quantum Risk Assessment” on the following conditions: the content is not altered or edited in any way and proper attribution of the authors and GRI is displayed in any reproduction.

### 3. NIST Report Provides Guidelines for Transition to Post-Quantum Cryptography Standards | NIST
- **Authors:** Chad Boutin | **Date:** 2026-10-27 | **URL:** https://www.nist.gov/news-events/news/2026/10/nist-report-provides-guidelines-transition-post-quantum-cryptography

NIST Report Provides Guidelines for Transition to Post-Quantum Cryptography Standards | NIST

#### NIST Report Provides Guidelines for Transition to Post-Quantum Cryptography Standards

October 27, 2026 

- A finalized report will help organizations transition to NIST’s post-quantum standards, which are necessary to withstand attacks by future quantum computers.
- The report identifies existing quantum-vulnerable cryptographic standards and the quantum-resistant standards that are designed to replace them. 
- This report describes the timelines and migration activities for federal agencies, and it can serve as a key resource for technology providers and organizations that are developing their quantum-readiness road maps.

 Credit: J. Wang/NIST and Shutterstock 

In August 2024, the National Institute of Standards and Technology (NIST) released post-quantum cryptography (PQC) standards made to withstand the assault of a future quantum computer. Now, the agency has released its high-level road map to help organizations switch to these standards. 

The report, Transition to Post-Quantum Cryptography Standards (NISTIR 8547), outlines NIST’s official approach and timelines for transitioning away from quantum-vulnerable algorithms to quantum-resistant standards. It is the core technical document meant to inform federal agencies, industry partners and standards organizations about what needs to change and when during the migration to PQC standards — a cryptographic modernization with details that will vary by organization but timelines that apply broadly.

“The report describes different use cases and says why one migration might take longer than another,” said NIST mathematician Dustin Moody, who heads the PQC standardization project. “We understand there’s not one strategy that fits all use cases, and we want to help people handle their migration while staying abreast of what’s changing.”

While quantum computers are still in development, a sufficiently powerful device — known as a cryptanalytically relevant quantum computer — would threaten the encryption methods that protect our confidential electronic information, from email messages to financial statements. Even though the transition to PQC is beginning before such a device appears, today’s encrypted data is already at risk from the “harvest now, decrypt later” threat, where adversaries collect sensitive data now with the intention of decrypting it when quantum technology matures. This threat is one of the main reasons why the transition to PQC is urgent, driving the need to make changes on a well-considered schedule.

National Security Memorandum 10 established the year 2035 as the primary target for completing the migration to PQC across federal systems. Executive Order 14412 accelerated this timeline, requiring federal high-value assets and high-impact systems to migrate by 2030 for key establishment and 2031 for digital signatures. NISTIR 8547 supports these migration timelines. While the memorandum applies specifically to federal systems, many organizations that work with the federal government will be affected as well. 

The NIST report identifies quantum-vulnerable algorithms among NIST’s existing cryptographic standards. The report then provides the transition plan for the quantum-vulnerable algorithms in these standards, referencing the post-quantum algorithm standards NIST published in 2024.

“We lay out how certain encryption algorithms people are using today will get phased out,” Moody said. “It’s important to know how a given algorithm might be disallowed in federal systems after a certain date, for instance, or whether it will be allowed but at the user’s own risk. Factors like this can help an organization plan.”

Because migration is a logistically complex undertaking, the report also helps delineate the numerous factors that organizations should consider to complete the process. Not only are an organization’s own system components important, but also its entire cryptographic supply chain. 

Some actions may take priority over others, Moody said. For example, because of the “harvest now, decrypt later” threat, organizations might prioritize migrating to the PQC key establishment standard (FIPS 203) for data that is particularly sensitive or needs to be kept secure for a long time.

The report also discusses the option of taking a hybrid approach, in which an organization hedges its bets by combining conventional encryption with PQC, akin to using two padlocks on a door instead of one. NIST accommodates this option, which has the advantage of being more conservative from a security standpoint but also demands more computational resources. 

The publication’s contents complement the migration to PQC guidelines project at NIST’s National Cybersecurity Center of Excellence (NCCoE). The project has established a cross-sector collaboration focused on the use of the NIST PQC standards — working on demonstrations of cryptographic visibility and risk management practices to prioritize migration to PQC. The project aims to highlight considerations of cryptographic agility and demonstrations of PQC implementations to support migration timelines.

“The new report can help you understand the standards and requirements of the migration,” Moody said, “while the NCCoE project can show you the practical tools and blueprints to get the job done.”

##### Media Contact

- Chad Boutin

 charles.boutin@nist.gov 

 (301) 975-4261 

###### HEADQUARTERS

 100 Bureau Drive Gaithersburg, MD 20899 301-975-2000

### 4. Quantum-Readiness: Migration to Post-Quantum Cryptography
- **Authors:** Cybersecurity and Infrastructure Security Agency (CISA) seal | **URL:** https://www.nccoe.nist.gov/sites/default/files/2023-08/quantum-readiness-fact-sheet.pdf

This document is marked TLP:CLEAR. Recipients may share this information without restriction. Information is subject to standard copyright rules. For more information on the Traffic Light Protocol, see https://www.cisa.gov/tlp.

As of August 17, 2023

TLP:CLEAR

cisa.gov central@cisa.gov @CISAgov @CISACyber @cisagov

TLP:CLEAR

##### QUANTUM-READINESS: MIGRATION TO POST-QUANTUM CRYPTOGRAPHY

###### BACKGROUND

The Cybersecurity and Infrastructure Security Agency (CISA), the National Security Agency (NSA), and the National Institute of Standards and Technology (NIST) created this factsheet to inform organizations — especially those that support Critical Infrastructure — about the impacts of quantum capabilities, and to encourage the early planning for migration to post quantum cryptographic standards by developing a Quantum-Readiness Roadmap. NIST is working to publish the first set of post-quantum cryptographic (PQC) standards, to be released in 2024, to protect against future, potentially adversarial, cryptanalytically-relevant quantum computer (CRQC) capabilities. A CRQC would have the potential to break public-key systems (sometimes referred to as asymmetric cryptography) that are used to protect information systems today.

###### WHY PREPARE NOW?

A successful post-quantum cryptography migration will take time to plan and conduct. CISA, NSA, and NIST urge organizations to begin preparing now by creating quantum-readiness roadmaps, conducting inventories, applying risk assessments and analysis, and engaging vendors. Early planning is necessary as cyber threat actors could be targeting data today that would still require protection in the future (or in other words, has a long secrecy lifetime), using a catch now, break later or harvest now, decrypt later operation. Many of the cryptographic products, protocols, and services used today that rely on public key algorithms (e.g., Rivest-Shamir-Adleman [RSA], Elliptic Curve Diffie-Hellman [ECDH], and Elliptic Curve Digital Signature Algorithm [ECDSA]) will need to be updated, replaced, or significantly altered to employ quantum-resistant PQC algorithms, to protect against this future threat. Organizations are encouraged to proactively prepare for future migration to products implementing the post-quantum cryptographic standards. This includes engaging with vendors around their quantum-readiness roadmap and actively implementing thoughtful, deliberate measures within their organizations to reduce the risks posed by a CRQC.

###### ESTABLISH A QUANTUM-READINESS ROADMAP

While the PQC standards are currently in development, the authoring agencies encourage organizations to create a quantum-readiness roadmap by first establishing a project management team to plan and scope the organization’s migration to PQC. Quantum-readiness project teams should initiate proactive cryptographic discovery activities that identify the organization’s current reliance on quantum-vulnerable cryptography. Systems and assets with quantum vulnerable cryptography include those involved in creating and validating digital signatures, which also incorporates software and firmware updates. Having an inventory of quantum-vulnerable systems and assets enables an organization to begin the quantum risk assessment processes, demonstrating the prioritization of migration. Lead by an organization’s Information Technology (IT) and Operational Technology (OT) procurement experts, the inventory should include engagements with supply chain vendors to identify technologies that need to migrate from quantum-vulnerable cryptography to PQC.

Commercial Routing Assistance QUANTUM-READINESS: MIGRATION TO POST-QUANTUM CRYPTOGRAPHY cisa.gov central @cisa.dhs.gov @CISA.gov @CISACyber @cisa.gov As of August 17, 2023

TLP:CLEAR

TLP:CLEAR

Organizations are often unaware of the breadth of application and functional dependencies on public-key cryptography that exist within the products, applications, and services widely deployed within their operational environments, leading to a lack of visibility. The project team should lead the creation of such an inventory. The team should also include the organization’s cybersecurity and privacy risk managers who can prioritize the assets that would be most impacted by a CRQC, and that would expose the organization to greater risk.

###### PREPARE A CRYPTOGRAPHIC INVENTORY

• Having an inventory of quantum-vulnerable technology and associated criticality of the data enables an organization to begin planning for risk assessment processes to prioritize its migration to PQC. This cryptographic inventory will: o Help an organization become quantum-ready — a state where a CRQC is not a threat, o Help an organization prepare a transition to zero trust architecture, o Help identify or correlate outside access to datasets, as those are more exposed and at higher risk, and o Inform future analysis by identifying what data may be targeted now and decrypted when a CRQC is available. 
• Organizations should create a cryptographic inventory that offers visibility into how the organization leverages cryptography in its IT and OT systems. Cryptographic discovery tools should be used to identify quantum vulnerable algorithms in: o Network protocols, used to identify quantum-vulnerable algorithms in network protocols that allow traceability o Assets on end user systems and servers, including applications and associated libraries, both within application functionality and for firmware and software updates, and o Cryptographic code or dependencies in the continuous integration/continuous delivery development pipeline. Note: Discovery tools may not be able to identify embedded cryptography used internally within products, hindering discoverability or documentation. Organizations should ask vendors for lists of embedded cryptography within their products. 
• Organizations should include in their inventory when and where quantum-vulnerable cryptography is being leveraged to protect the most sensitive and critical datasets and include estimates on length of protection for these datasets. Organizations should: o Correlate cryptographic inventory with inventories available from existing programs, such as Asset Inventory, Identity, Credential, and Access Management, (ICAM), Identity & Access Management (IdAM), Endpoint Detection and Response (EDR), and Continuous Diagnostics and Mitigation (CDM), o Understand which systems and protocols are being used to move or access their most sensitive and critical datasets, and o Identify quantum-vulnerable cryptography that protects critical processes, especially for Critical Infrastructure. 
• Organizations should feed the quantum-vulnerable inventory into their risk assessment process, allowing risk officials to prioritize where to ensure use of PQC as soon as it is available. 

DISCUSS POST-QUANTUM ROADMAPS WITH TECHNOLOGY VENDORS CISA and the authoring agencies encourage organizations to start engaging with their technology vendors to learn about vendors’ quantum-readiness roadmaps, including migration. Solidly built roadmaps should describe how vendors plan to migrate to PQC, charting timelines for testing PQC algorithms and integration into products. This applies to both on premises commercial-off-the-shelf (COTS) and cloud-based products. Ideally, vendors will publish their own PQC roadmap, framing their commitment to implementing post-quantum cryptography. The authoring agencies also urge organizations to proactively plan for necessary changes to existing and future contracts. Considerations should be in place ensuring that new products will be delivered with PQC built-in, and older products will be upgraded with PQC to meet transition timelines.

Commercial Routing Assistance QUANTUM-READINESS: MIGRATION TO POST-QUANTUM CRYPTOGRAPHY cisa.gov central @cisa.dhs.gov @CISA.gov @CISACyber @cisa.gov As of August 17, 2023

TLP:CLEAR

TLP:CLEAR

SUPPLY CHAIN QUANTUM-READINESS 
Organizations should develop an understanding of their reliance/dependencies on quantum-vulnerable cryptography in 
systems and assets, as well as how the vendors in their supply chain will be migrating to PQC. As noted above, 
understanding your organization’s dependencies on quantum-vulnerable cryptography involves discovering where 
quantum-vulnerable algorithms are used in current IT and OT systems and devices (custom-built or COTS) and in the 
organization’s reliance on cloud services, ensuring that plans will reduce as much quantum risk as feasible and meet the 
organization’s transition strategy. 

Organizations should also begin to ask their vendors how they are addressing quantum-readiness and supporting migration to PQC. Additional considerations:

• Prioritization should be given to high impact systems, industrial control systems (ICSs), and systems with long term confidentiality/secrecy needs. 
• If an organization discovers quantum-vulnerable cryptography in its custom-built technologies, it should identify the risk to data or functions that rely on those technologies. The organization could either migrate to PQC within those technologies or develop system security upgrades that mitigate the risk of their continued use. Custom built products, especially those in older systems, will likely require the most effort to make quantum-resistant. 
• For COTS products, engagement with vendors on their PQC roadmap is critical. Migration to PQC should be viewed as an IT/OT modernization effort. An organization’s quantum-readiness roadmap should include details of when and how each COTS vendor plans to deliver updates or upgrades to enable the use of PQC, as well as the expected cost associated with migration to PQC. 
• For cloud-hosted products, organizations should engage with their cloud service providers to understand the provider’s quantum-readiness roadmap. Once PQC standards are available, engagements should evolve to focus on how to enable the use of PQC, for example through configuration changes or application updates. 

###### TECHNOLOGY VENDOR RESPONSIBILITIES

Technology manufacturers and vendors whose products support the use of quantum-vulnerable cryptography should begin planning and testing for integration. CISA, NSA, and NIST encourage vendors to review the NIST-published draft PQC standards, which contain algorithms, with the understanding that final implementation specifics for these algorithms are incomplete. Ensuring that products use post-quantum cryptographic algorithms is emblematic of Secure by Design principles. Vendors should prepare themselves to support PQC as soon as possible after NIST finalizes its standards.

