# Exemplar Grammar and Structural Patterns

Reusable section mappings and English sentence blueprints for empirical quantum computing and software engineering articles across three common paper archetypes:
- **Archetype A (Cross-Stack Hardware Benchmark):** Multi-provider or multi-tool empirical evaluation on cloud quantum processors.
- **Archetype B (Applied Interdisciplinary Study):** Quantum computing paper addressed to software engineers, security practitioners, or domain specialists outside quantum physics.
- **Archetype C (Methodological + Hardware Validation):** Formal protocol, metric, or algorithmic analysis validated on real quantum hardware.

---

## 1. Section Structure Comparison Across Archetypes

| Role | Archetype A (Hardware Benchmark) | Archetype B (Applied Interdisciplinary) | Archetype C (Method + Hardware) | Short-Article Standard |
|---|---|---|---|---|
| Opening | `1 Introduction` | `1 Introduction` | `1 Introduction` | `1 Introduction` |
| Domain Context | Integrated in Sec 1 & 2 | `2 Literature Review` / `3 System Model` | `2 Theory` / `2 Background` | `2 Background` *(plain descriptive)* |
| Protocol & Metrics | `2 Materials and Methods` (Hardware, Workloads, Success Metrics, Statistical Analysis) | `4 Computational Experiment` | `4 Computational Details` (Hardware, Statistics, Reproducibility) | `3 Materials and Methods` |
| Empirical Findings | `3 Results` (Setup, Outcomes, Cost/Runtime, Statistical Robustness) | `5 Results` (`5.1`, `5.2`) | `5 Results` (`5.1–5.N`, incl. Resource Accounting) | `4 Results` |
| Synthesis & Bounds | Integrated in Discussion/Conclusions | Integrated in Discussion/Conclusions | `6 Discussion` (Relation to Prior Work, What the Data Support, What the Data Do Not Support, Limitations) | `5 Discussion` (Implications, Scope of Claims, Limitations) |
| Closing | `4 Conclusions` | `6 Conclusions` (incl. future lines of research) | `7 Conclusions` (incl. *"Several directions follow naturally."*) | `6 Conclusions and Future Work` |
| Transparency | `Declarations` (Data/Materials, Competing Interests, Funding, Contributions) | `Declarations` (Data, Code Availability) | `Data and Code Availability`, `Acknowledgements` | `Declarations` / `Data and Code Availability` |

---

## 2. Reusable Sentence-Structure Patterns (Grammar Blueprints)

### Opening an Introduction (Tension Between Capability and Reality)
- **Hardware-vs-ideal contrast:** *"Superconducting processors with more than one hundred qubits are available through the cloud, and circuits acting on all of those qubits can be compiled and executed in seconds. Yet, the results of such circuits are never what an ideal quantum computer would return."*
- **Concise claim-tension opener:** *"[Short declarative contrast sentence]. [Precise technical elaboration of the mismatch]."*
- **Addressing interdisciplinary readers:** *"As this article is addressed to practitioners outside quantum computing, we briefly describe [foundational concepts] before presenting the empirical protocol."*

### Explicit Non-Claims and Scope Boundaries
- **Direct non-claim pair:** *"We are explicit about what this work does not claim. ... The claim we do make concerns..."*
- **Campaign-bounded empirical scope:** *"These results characterize the tested services on [hardware] during [campaign] under the workloads defined here. They establish that [narrow empirical claim], and they are not a claim of general superiority for any provider."*
- **Anti-overclaim framing:** *"This paper does not intend to convince the reader that [overclaim]. The goal of the paper is to show that [precise contribution]."*
- **Quantum-advantage boundary:** *"No workload in this study is intended as, or constitutes, a claim of quantum advantage."*

### Paper Roadmap Paragraph (End of Section 1)
- **Standard closing transition:** *"The remainder of the paper is organized as follows. Section 2 describes [background and system architecture]. Section 3 details [hardware, workloads, metrics, and statistical protocol]. Section 4 presents [empirical results and cost analysis]. Section 5 discusses [practical implications, scope of claims, and limitations]. Finally, Section 6 presents the conclusions and directions for future work."*

### Explaining Metrics and Statistical Protocols (Materials and Methods)
- **Operational metric definition:** *"For families whose ideal output is a single bitstring $s^*$, success is the empirical probability of observing it, $P_{\text{exact}} = C(s^*) / N_{\text{shots}}$, where $C(s^*)$ counts the shots that returned $s^*$ and $N_{\text{shots}}$ is the shot budget. This is the most demanding sampling metric available, because a single flipped bit anywhere in the register disqualifies a shot."*
- **Bootstrap clustering statement:** *"Confidence intervals are bootstrap percentile intervals over [clustering unit] with [N] resamples and a fixed random seed."*

### Presenting Results Neutrally
- **Table/figure lead-in + organizing regularities:** *"Table X collects the [metric] of all [conditions] across all [N] instances, and Figure Y displays them by [dimension]. Three regularities organize the numbers: [finding 1], [finding 2], and [finding 3]."*
- **Highlighting null or negative results:** *"We report this prominently rather than burying it, because it determines the correct framing of [claim]."*
- **Separating measured cost from unmeasured overhead:** *"These timings measure billed device time per job. Third-party licensing, queueing delay, classical orchestration, and end-to-end wall-clock time are [evaluated separately / outside the scope of this measurement]."*

### Structuring Discussion, Limitations, and Future Work
- **Supported vs. unsupported claims:** *"Several statements are supported by the results. First, ... Second, ... Several statements are not supported, and we do not make them."*
- **Candid limitations opener:** *"Several limitations bound the generality of these conclusions. [Concrete limitation 1]. [Concrete limitation 2]."*
- **Evidence-driven future work:** *"Several directions follow naturally. [Next step 1 tied directly to a measured bottleneck]. [Next step 2]."*
- **Community-preparedness closer:** *"These avenues for further research allow [target community] to prepare systematically as quantum hardware matures."*
