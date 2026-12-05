# Public Hardware Roadmaps & Cryptographic Resource Fact Sheet

**Baseline Verification Date:** 2026-12-04  
**Important Rule:** Before final submission, verify each vendor figure directly against the official primary roadmap page, technical whitepaper, or SEC/investor deck—never cite a secondary blog or media summary as a primary reference. Clearly distinguish **demonstrated hardware**, **public vendor targets**, and **peer-reviewed fault-tolerant resource estimates**.

---

## 1. Public Vendor Roadmaps (IBM, Rigetti, IonQ)

### 1.1 IBM Quantum (Superconducting Transmon + qLDPC Fault-Tolerant Architecture)
- **Empirical Hardware Tested in Our Dataset (2026):** IBM Heron r2 (`ibm_fez`, `ibm_kingston`, `ibm_marrakesh` — 156 physical qubits, tunable-coupler heavy-hex architecture, CZ native gate, median 2Q gate error ~0.14%–0.19%).
- **2025 — Loon:** Architectural testbed demonstrating "c-couplers" and reset primitives required for quantum Low-Density Parity-Check (**qLDPC** / gross code) error correction, targeting major physical-qubit overhead reduction versus standard surface codes.
- **2026 — Nighthawk & Kookaburra:**
  - *Nighthawk:* Square-lattice utility-scale processor engineered for deeper noisy circuits (scaling toward ~7,500 gates across modular setups in 2026, up to ~15,000 gates by 2028).
  - *Kookaburra:* First modular fault-tolerant building block combining a Logical Processing Unit (LPU) with quantum memory.
- **2027 — Cockatoo:** Links two Kookaburra modules via universal adapters to prove multi-module entanglement/interconnects.
- **2028:** Fault-tolerant ISA prototyping and multi-module magic-state distillation.
- **2029 — Starling (Flagship FTQC Target):** Target of **200 logical qubits** executing **100 million ($10^8$) fault-tolerant gates** at IBM's Poughkeepsie quantum data center.
- **2033+ — Blue Jay:** Target of **2,000 logical qubits** and **1 billion ($10^9$) gates** via modular cryogenic scaling.
- **Primary Sources to Cite:** IBM Quantum Development Roadmap (ibm.com/roadmaps/quantum), Bravyi et al. *Nature* 2024 ("High-threshold and low-overhead fault-tolerant quantum memory", qLDPC gross code), IBM Starling architecture whitepapers (2025–2026).

### 1.2 Rigetti Computing (Modular Chiplet Superconducting Architecture)
- **Empirical Hardware Tested in Our Dataset (2026):** `Cepheus-1-108Q` via Amazon Braket — 108 physical qubits built by tiling **twelve 9-qubit chiplets** in a 3×4 grid using inter-module couplers, CZ-optimized gates, ~50–70 ns gate speed, reported ~99.5% median 2Q gate fidelity. (Prior generation: monolithic `Ankaa-2` / `Ankaa-3` 84-qubit systems.)
- **2025–2026 — Cepheus Generation:** `Cepheus-1-36Q` (four 9-qubit chiplets, 2025) → `Cepheus-1-108Q` (GA Spring 2026, accessible via Rigetti QCS and Amazon Braket; UK NQCC on-premises deployments paired with Riverlane QEC decoding).
- **Mid-2028 Target:** **300+ physical qubits**, targeting **~99.7% median 2Q gate fidelity** and <60 ns gate speeds.
- **~2029 (~3-year) Target:** **~1,000 physical qubits**, targeting **~99.9% median 2Q gate fidelity** and <50 ns gate speeds, supported by CHIPS Act R&D funding and real-time QEC decoding partnership with Riverlane.
- **Cryptographic Takeaway:** Rigetti's published near-term roadmap remains firmly in the hundreds-to-1,000 *physical* qubit regime through ~2029—focused on modular yield, gate fidelity, and early QEC integration—not yet specifying a CRQC-scale logical-qubit machine.
- **Primary Sources to Cite:** Rigetti press releases / SEC Form 10-K & 10-Q filings (2025–2026), Rigetti `Cepheus-1-108Q` technical briefs, Amazon Braket device documentation.

### 1.3 IonQ (Trapped-Ion + Photonic Interconnects + 2D Electronic Control)
- **Empirical Hardware Tested in Our Dataset (2026):** `Forte-1` via Amazon Braket (36 physical qubits, all-to-all connectivity; 10 exploratory jobs at 100 shots).
- **Architectural Pillars:** High native two-qubit gate fidelity (demonstrations reaching 99.9%+ / 99.99% on targeted setups), all-to-all connectivity within chains/zones, vertical integration via acquisitions (**Oxford Ionics** electronic-control 2D ion traps; **Lightsynq** memory-buffered photonic interconnects), and the published **"Walking Cat"** fault-tolerant architecture blueprint.
- **Public Milestone Trajectory (2025–2030) — *Verify Exact Investor Deck Numbers Before Submission*:**
  - *2025–2026:* Commercial Forte / Tempo (`#AQ 64`) transition into 2D wafer-fabricated traps and initial multi-logical-qubit demonstrations (public investor materials target ~12 logical qubits in initial QEC phase and physical scaling toward ~256 qubits).
  - *2027 Target:* High-density integrated chip architecture targeting **10,000 physical qubits** (and ~800–1,600 logical qubits depending on code rate—**verify exact 2026 investor deck figure; do not mix physical and logical columns!**).
  - *2028 Target:* Clustered modular networking via photonic interconnects targeting **20,000 physical qubits** (logical error rate target $<10^{-7}$).
  - *2030 Target:* **2,000,000 physical qubits** and **40,000–80,000 logical qubits** (logical error rate target $<10^{-12}$).
- **Cryptographic Takeaway:** IonQ publishes the most aggressive fault-tolerant timeline of the three vendors (crossing ECC-256 and RSA-2048 logical-qubit thresholds by 2030 *if* 2D trap scaling, photonic interconnects, and sub-threshold decoding all succeed on schedule). However, current cloud-accessible hardware (`Forte-1`) remains at 36 physical qubits with slow trapped-ion gate/shot turnaround—creating the widest gap between current cloud reality and 2030 projections.
- **Primary Sources to Cite:** IonQ official technology roadmap & Q3/Q4 2025–2026 investor presentations (SEC filings / ionq.com), IonQ "Walking Cat" fault-tolerant architecture preprint/paper, Amazon Braket `Forte-1` documentation.

---

## 2. Fault-Tolerant Cryptanalytic Resource Thresholds (Benchmark Targets)

| Target Cryptographic Primitive | Quantum Attack | Estimated Logical Qubits | Estimated Physical Qubits (Surface-Code Assumptions) | Estimated Gate / Runtime Budget | Primary Reference |
|---|---|---|---|---|---|
| **RSA-2048** (current baseline) | Shor's factoring (optimized spacetime + Chevignard ideas) | ~1,400–2,000+ logical (effective active + routing) | **<1,000,000 noisy physical qubits** ($10^{-3}$ gate error, 1 µs cycle) | **< 1 week** (~$10^9$–$10^{10}$ Toffoli/logical ops) | Gidney (May 2025), *arXiv:2505.15917* |
| **RSA-2048** (classic reference) | Shor's factoring (speed-optimized) | ~4,098+ logical | **~20,000,000 noisy physical qubits** ($10^{-3}$ gate error) | **~8 hours** (~$2.7 \times 10^9$ Toffoli gates) | Gidney & Ekerå (2021), *Quantum* 5, 433 |
| **ECC P-256 (256-bit ECDLP)** | Shor's discrete logarithm | **~2,330 logical qubits** | **~300,000–13,000,000 physical qubits** (varies sharply with error rate & target runtime: 1 day vs. 1 hour) | **~$1.26 \times 10^{11}$ Toffoli gates** (Roetteler 2017; optimized further by Häner et al. 2020 / Litinski 2023) | Roetteler et al. (2017); Häner et al. (2020); Litinski (2023) |
| **AES-128** (symmetric block cipher) | Grover's search | **~2,953 logical qubits** | Millions+ physical qubits | **~$2^{81}$–$2^{86}$ T-depth / $O(2^{64})$ sequential oracle calls** (impractical under realistic max-depth bounds like MAXDEPTH $2^{40}$–$2^{64}$) | Grassl et al. (2016); Jaques et al. (2020); NIST PQC security categories |
| **AES-256** (recommended symmetric) | Grover's search | **~6,681 logical qubits** | Tens of millions+ physical qubits | **$O(2^{128})$ sequential oracle calls** (infeasible physically) | Grassl et al. (2016); Jaques et al. (2020) |
| **Today's Observed NISQ Ceiling (Our Data, 2026)** | Shor $N=15$, Grover 5q, QFT/QPE 10–11q | **0 fault-tolerant logical qubits** (6–20 noisy logical-circuit qubits) | **36–156 physical qubits** | **~50–500 useful 2Q gates** (general Shor $N=15$ at ~1,100 2Q gates sits at noise floor) | This study (2,907 jobs across IBM, Rigetti, IonQ) |

---

## 3. Synthesis: The Four-Order-of-Magnitude Reality Check

1. **Today (2026):** Usable cryptographic circuit depth on public cloud QPUs is ~2–3 orders of magnitude in qubits and **6–8 orders of magnitude in reliable gate operations** below breaking ECC-256 or RSA-2048.
2. **Near Term (2026–2029):** IBM Starling (200 logical qubits, $10^8$ gates) and Rigetti's ~1,000 physical qubits represent historic scientific milestones in QEC, yet **still fall short of ECC-256 (~2,330 logical qubits) and RSA-2048**.
3. **Medium Term (2030–2033+):** IBM Blue Jay (2,000 logical qubits, $10^9$ gates) approaches the ECC-256 neighborhood, while IonQ's 2030 target (40k–80k logical qubits) would exceed both ECC-256 and RSA-2048 if delivered on schedule.
4. **Security Implication:** Because **ECC-256 requires fewer logical qubits than RSA-2048**, and because **algorithmic compression (e.g., Gidney 2025 cutting RSA-2048 physical qubits 20× in six years)** continues to lower the threshold from above while QEC hardware climbs from below, organizations cannot wait for a 2029–2033 hardware announcement to start a 5-year software/PKI migration.
