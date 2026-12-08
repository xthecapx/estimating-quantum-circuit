---
name: quantum-paper-writing
description: >-
  Academic writing style, English grammar structures, and standard section taxonomy for
  empirical quantum computing and software engineering papers. Use whenever outlining,
  drafting, revising, or reviewing a research article, short paper, or preprint to enforce
  standard reviewer-friendly section headings (Introduction, Background, Materials and Methods,
  Results, Discussion, Conclusions and Future Work), disciplined prose, explicit scoping,
  and anti-hype tone.
---

# Academic Paper Writing Style (Empirical Quantum Computing & Software Systems)

This skill encodes the grammar structures, rhetorical discipline, and standard section taxonomy expected in peer-reviewed empirical quantum computing and software engineering manuscripts. Load `references/exemplar-patterns.md` for reusable sentence templates and section-mapping blueprints.

---

## 1. Standard Section Taxonomy (Community of Practice)

Use conventional, immediately recognizable section headings so peer reviewers can locate every methodological and empirical element without friction. **Never use creative, journalistic, or clickbait headings** (avoid metaphors, rhetorical questions, em-dash subtitles, or magazine slogans in section titles).

### 1.1 Standard Short-Article Structure (6–8 Pages / 4,000–5,500 Words)

1. **`Abstract`** — Single cohesive paragraph (150–250 words): problem context → exact hardware/scope tested → core quantitative findings → explicit boundary/implication (no citations, no hype).
2. **`1 Introduction`** — Motivation and domain tension → gap in independent/empirical evidence → concise statement of scope and contributions → explicit statement of what the paper does *not* claim → closing roadmap paragraph (*"The remainder of the paper is organized as follows..."*).
3. **`2 Background`** *(or `2 Background and System Model` / `2 Background and Security Architecture`)* — Concise technical foundation for readers from adjacent fields (software/security engineers or domain scientists): problem decomposition, relevant cryptographic or algorithmic primitives, and bounded overview of standards/prior concepts. Keep subsections plain and descriptive (`2.1 ...`, `2.2 ...`).
4. **`3 Materials and Methods`** — Exact reproducibility specification:
   - `3.1 Hardware and Execution Protocol` (chips, qubit counts, shots, compilation/transpiler settings, dates/calibration snapshots)
   - `3.2 Workloads and Evaluation Metrics` (circuits, exact metric formulas, baselines, why each workload was chosen)
   - `3.3 Cost and External Data Sources` *(when applicable: official RU/tariff schedules, public roadmap sources)*
   - `3.4 Statistical Analysis` (clustering/aggregation unit, confidence intervals, bootstrap/Wilson/sign-test rules)
5. **`4 Results`** — Objective empirical reporting organized cleanly by experiment or dimension (`4.1 ...`, `4.2 ...`, `4.3 ...`). Introduce every table and figure neutrally before interpreting it; report intervals and sample sizes alongside means; report null or floor results prominently.
6. **`5 Discussion`** — Synthesis, practical implications, and disciplined boundaries:
   - `5.1 Practical Implications` *(or `5.1 Requirements for ...`)* — Actionable engineering takeaways tied directly to Results
   - `5.2 Scope of Claims` *(what the data support vs. what the data do not support)*
   - `5.3 Limitations` *(or `Threats to Validity`)* — Concrete, candid hardware, sample-size, confounder, and projection limits
7. **`6 Conclusions and Future Work`** — Concise synthesis of empirical findings (no new numbers) → explicit non-claims restated briefly → concrete, evidence-driven future research directions (*"Several directions follow naturally."*).
8. **`Declarations`** *(or `Data and Code Availability`, `Competing Interests`, `Funding`, `Acknowledgements`)* — Exact Zenodo / IEEE DataPort / GitHub links and provenance notes.

### 1.2 Heading Rules
- Use **sentence case** or standard journal title case consistently (`Materials and methods` for Springer; `Materials and Methods` for IEEE).
- Keep headings **2 to 6 plain words** (`Hardware and execution protocol`, `Success metrics`, `Limitations`).
- Never use colons, em-dashes, or rhetorical questions in section headings (`"Between Hype and Complacency"` → `"Introduction"`; `"What Current QPUs Actually Execute"` → `"Results"`).

---

## 2. English Grammar, Tense, and Voice Rules

1. **Consistent American English:** Standardize spelling on American English (`organized`, `characterize`, `factorization`, `optimization`, `modeling`) throughout the manuscript.
2. **Person and Voice:**
   - Use **active first-person plural (`we`)** for methodological choices, framing, and scoping: *"We present..."*, *"We selected..."*, *"We report this prominently rather than burying it..."*, *"We are explicit about what this work does not claim."*
   - Avoid awkward passive circumlocutions (*"It was decided by the authors that..."*). Use clean passive voice only where the apparatus/process is the natural subject (*"All circuits were executed on..."*, *"Every instance was transpiled with..."*).
3. **Tense Discipline:**
   - **Present tense** for established technical facts, definitions, paper structure, and what tables/figures display: *"Table 2 summarizes..."*, *"Figure 1 shows..."*, *"Each two-qubit gate fails with a probability of..."*, *"Shor's algorithm reduces factoring to order finding."*
   - **Simple past tense** for completed hardware runs, data collection, and observed campaign outcomes: *"All experiments were executed on..."*, *"The processor returned a mean success rate of..."*, *"Twenty-nine jobs matched fourteen calibration snapshots."*
   - **Present perfect** sparingly for prior literature trends or opening the Conclusions: *"We have presented..."*, *"Quantum processors have crossed the one-hundred-qubit mark."*
4. **Paragraph and Sentence Architecture:**
   - Open every paragraph with a **clear, declarative topic sentence** (often concise and sharp), followed by mechanism, quantitative evidence, and interpretive boundary.
   - Write in **connected academic prose paragraphs (4–7 sentences)** rather than slide-deck bullet lists. Use numbered or inline transitions (*"First, ... Second, ... Finally, ..."* or *"Three regularities organize the numbers:"*) instead of bullets; reserve short bold lead-in paragraphs strictly for compact enumerations (e.g., limitations or contributions).
   - **No em dashes in prose:** Do not use em dashes (`—` or `---`) in body text or captions (reserve `---` only for empty LaTeX table cells). Replace parenthetical or explanatory dashes with commas, parentheses, colons, or separate sentences. If a sentence genuinely requires an em dash, validate it with the user before keeping it.
   - Avoid repetitive `"Phrase: explanation"` sentence crutches and avoid clumsy `word1-word2` noun-stack compounds.
5. **Neutral Figure and Table Integration:**
   - Introduce every table and figure explicitly in prose using neutral verbs: *"Table 2 collects..."*, *"Figure 3 displays..."*, *"Table 3 summarizes..."*.
   - Never write filler phrases such as *"As can be clearly seen in Fig. 2..."* or *"It is obvious from Table 1 that..."*.
   - Keep plots minimal; place definitions, caveats, and exact numeric breakdowns in the surrounding paragraph and caption.

---

## 3. Epistemic Discipline and Anti-Hype Tone

The defining signature of this community of practice is **calm, verifiable precision**:

1. **Explicit Non-Claims:** State plainly in both the Introduction and Discussion what the paper does *not* claim (e.g., *"This paper does not claim general superiority for any provider"*, *"No workload in this study constitutes a claim of quantum advantage"*, *"These results characterize the tested devices within this execution campaign"*).
2. **Scope Every Quantitative Result:** Attach backend/provider, sample size (configurations and jobs), shot count, and uncertainty interval (95% bootstrap or Wilson interval) to empirical claims. Never present bare point estimates or unclustered job-level p-values across repeated runs.
3. **Report Null, Floor, and Negative Results Prominently:** Treat noise-floor outcomes, small exploratory cohorts, and protocol confounders (such as error suppression enabled on only one workload) as primary scientific findings rather than hiding them in footnotes.
4. **Zero Hype Vocabulary:** Ban promotional or dramatic adjectives in author voice (`revolutionary`, `groundbreaking`, `game-changing`, `devastating`, `unprecedented`, `mind-blowing`, `break the internet`). If referencing public hype, attribute it neutrally (*"Public commentary frequently suggests..."*).
5. **Minimal-Acronym Plain English:** Spell out every abbreviation on first use. Keep total abbreviations small and universally recognized in the target venue; avoid opaque shorthand contractions or internal jargon in prose and figures. Avoid outdated buzzword labels such as `NISQ`; prefer concrete descriptions such as `current cloud QPUs`, `unencoded physical processors`, or `live hardware`.

---

## 4. Short-Article Compression Rules

When writing a short article (6–8 pages, 4,000–5,500 words):
- Merge `Literature Review` into a concise `1 Introduction` + focused `2 Background` (do not write a sprawling survey section).
- Keep `3 Materials and Methods` tight and table-backed (put hardware parameters, workload counts, and tariffs in compact tables rather than multi-page prose).
- Keep `4 Results` anchored to 3–4 essential figures and 3–4 tables—every paragraph must advance a concrete empirical finding.
- Keep `5 Discussion` structured cleanly into practical implications, explicit scope of claims, and concrete limitations.
- Close with a brisk `6 Conclusions and Future Work` (300–450 words): 2–3 paragraphs synthesizing verified findings + 1 tight paragraph of concrete future work.

---

## 5. Pre-Submission Style Audit Checklist

Before locking any outline or manuscript draft, verify:
- [ ] Every section heading is plain, standard, and reviewer-friendly (no creative titles, colons, or questions).
- [ ] `Introduction` ends with *"The remainder of the paper is organized as follows..."* and states explicit non-claims.
- [ ] `Materials and Methods` specifies exact hardware, software versions, shots, compilation policy, metric formulas, and statistical intervals.
- [ ] `Results` reports exact scopes, intervals, and noise-floor/negative outcomes neutrally.
- [ ] `Discussion` separates what the data support from what they do not support, and lists concrete `Limitations`.
- [ ] `Conclusions and Future Work` introduces no new results and names concrete next studies.
- [ ] American English is consistent; prose uses connected paragraphs rather than bullet dumps; jargon contractions and clumsy `word1-word2` compounds are removed.
- [ ] Zero unapproved em dashes (`—` / `---`) appear in headings, captions, or body prose (any exception explicitly validated with the user).
- [ ] Every DOI, standard ID, and pricing/roadmap citation is primary-source verified.
