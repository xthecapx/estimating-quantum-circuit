# Bibliography existence and metadata audit

Checked **5 December 2026** against the 63 records in `papers/quantum-security-ground-truth/Bib.bib`.

## Result

**All 63 entries matched an identifiable DOI-registry record, primary publication, repository record, or official institutional source. No fabricated reference was found.** This is an existence and bibliographic-metadata audit; it does not certify scientific claims, reproducibility, journal reputation, indexing, or peer-review quality.

- **46 original DOI entries verified:** 44 through Crossref and 2 through DataCite. Each DOI was matched to its title and authors where the registry supplied them, rather than accepted solely because it resolved.
- **17 entries without a DOI verified** through primary sources. Four Semantic Scholar-only entries now link directly to their matching arXiv records.
- **32 entries corrected or completed.** All 63 citation keys were preserved; no entry was deleted or replaced with a different work.
- **No unresolved existence checks.** Two official web pages remain undated; their access dates are recorded explicitly.

| Source category | Records |
| --- | ---: |
| Journal articles | 34 |
| Conference papers / contributions | 8 |
| arXiv preprints | 6 |
| Institutional reports / standards | 6 |
| Official web documentation / blog posts | 9 |
| **Total** | **63** |

The six preprints are QPack Scores, Gidney's RSA estimate, the Pinnacle Architecture, the elliptic-curve cryptocurrency estimate, the trapped-ion elliptic-curve estimate, and the estimator-uncertainty paper (records 24–29 below). Their existence is verified; the cited arXiv versions must not be presented as journal publications. Conference contributions, standards and vendor blogs likewise have different evidential roles from journal papers.

## Significant corrections

| Record | Correction |
| --- | --- |
| Skosana and Tame | Corrupted title restored to **N = 21**, not N = 2. |
| AbuGhanem, Grover characterization | Publication year **2025**, not 2024. |
| Lubinski et al., application-oriented benchmarks | Journal year **2023**, not the preprint's 2021. |
| Jang et al., Quantum Analysis of AES | Published in **IACR Communications in Cryptology**, not merely the ePrint archive. |
| Lee et al., SHA-256 T-depth reduction | **IET Information Security**, issue year **2023**; online date 2022 retained in a note. |
| Amy et al., SHA-2 / SHA-3 attacks | **Selected Areas in Cryptography – SAC 2016**, published **2017**; the original ACM Symposium on Applied Computing venue was wrong. |
| Hybrid framework in IRJMETS | Missing authors recovered from the publisher PDF, along with volume, issue and pages. |
| CISA discovery/inventory strategy | Institutional report dated **15 August 2024**; official PDF supplies the missing metadata. |
| PNNL charging inventory | Valid DOI confirmed via Crossref and OSTI; failed PDF URL replaced. PDF byline “Addy” retained despite registry variant “Addison.” |
| DMPedia review | Classified as an **IMPACT-26 conference contribution** according to the publisher, overriding Crossref's journal-article label. |

## Record-by-record evidence

Every row below has status **verified**. The linked title opens the DOI or primary source supporting identification; supplemental links resolve metadata gaps and disagreements. Numbering follows the order in `Bib.bib` at audit time.

| # | Citation key | Verified work and evidence | Category | Findings / changes |
| ---: | --- | --- | --- | --- |
| 1 | `18ee61406e60d917f1ae0438aa303dc8` | [Enterprise Migration to Post-Quantum Cryptography: Timeline Analysis and Strategic Frameworks](https://doi.org/10.3390/computers15010009) | Journal article | Verified. Retained 2026 issue year and the note that online publication was 24 December 2025. |
| 2 | `18ee61406e640a3c951d3599951ac87b` | [Policy-Governed Post-Quantum Migration for Legacy Microservices Using Ephemeral Sidecar Architectures](https://doi.org/10.23919/ICCMSOCPS00092.2026.00051) | Conference paper | Reclassified as a conference paper; added pages 237–242 and replaced the preprint PDF URL with the published DOI. |
| 3 | `18ee61406e65521ede96415126778517` | [Crypto-Agile migration to Hybrid Post-Quantum Cryptography in Enterprise TLS PKI VPN and Cloud-Native Systems and services](https://doi.org/10.51594/gjcs.v2i2.216) | Journal article | Reclassified as a journal article; completed volume, issue and pages. |
| 4 | `18ee61406e6ba6731f07a08ddabf2d3b` | [Mythos-Class Frontier Models and the Compression of Post-Quantum Cryptography Migration Timelines](https://doi.org/10.3390/cryptography10030041) | Journal article | Expanded the journal name to Cryptography; completed volume, issue and article number. |
| 5 | `18ee61406e62b15a8e21a29203c5edaa` | [Post-quantum readiness and cryptographic transition planning for enterprise cloud](https://doi.org/10.1186/s42400-026-00579-2) | Journal article | Expanded the journal name to Cybersecurity; completed volume and article number. |
| 6 | `18ee61406e677688b7a1b3d8bfa470a7` | [Post-Quantum Cryptography Migration for Enterprise Security](https://doi.org/10.63090/ijitrs/3139.3209.0032) | Journal article | Completed article type, author-name formatting and journal metadata. |
| 7 | `18ee61406e71b2d4cd7c0696470a28b5` | [Architectural Integration and Strategic Risk Management of Post-Quantum Cryptography in Hybrid Enterprise Networks: A Systematic Review of Crypto-Agility, Implementation, and Policy Compliance.](https://doi.org/10.65890/dmp.lnmr.impact26.91); [primary metadata](https://digitalmanuscriptpedia.com/conferences/index.php/DMP-LNMR/article/view/91) | Conference paper | Publisher identifies a conference-proceedings series (IMPACT-26, volume 1), although Crossref labels it a journal article; used the publisher classification. |
| 8 | `18ee61406e8ab6be15287d3340211ecb` | [Migrating Software Systems Toward Post-Quantum Cryptography-A Systematic Literature Review](https://doi.org/10.1109/ACCESS.2024.3450306) | Journal article | Metadata already matched the registered journal article. |
| 9 | `18ee61406e8e121b95e7f81c71fb4bd0` | [HYBRID POST-QUANTUM CRYPTOGRAPHIC FRAMEWORK FOR SECURE AND SCALABLE NEXT-GENERATION NETWORKS](https://doi.org/10.56726/irjmets100540); [primary metadata](https://www.irjmets.com/upload_newfiles/irjmets80600083774/paper_file/irjmets80600083774.pdf) | Journal article | Recovered all three authors, volume 8, issue 6 and pages 3543–3566 from the publisher PDF; removed the HTML entity in the journal name. Third author retained as printed: Dhaval Sir Chandarana. |
| 10 | `18ee61406e7f02024d2011d28fab99d4` | [A Capability-Driven Framework for Prioritizing Post-Quantum Cryptography Migration in Enterprise Architectures](https://doi.org/10.5220/0015138600004103) | Conference paper | Corrected publication type and full SECRYPT proceedings title; expanded authors and added pages. |
| 11 | `https:__www_nccoe_nist_gov_applied-cryptography_mi` | [Migration to Post-Quantum Cryptography](https://www.nccoe.nist.gov/applied-cryptography/migration-to-pqc) | Official web source | Official NIST/NCCoE project page; added corporate author and access date. No publication date established. |
| 12 | `https:__blog_cloudflare_com_the-tls-post-quantum-e` | [The TLS Post-Quantum Experiment](https://blog.cloudflare.com/the-tls-post-quantum-experiment/) | Official web source | Added byline (Kris Kwiatkowski and Luke Valenta) and publication date, 30 October 2019. |
| 13 | `18ee61142a1cbaba53257662205a4130` | [Inventory of Public Key Cryptography in US Electric Vehicle Charging](https://doi.org/10.2172/2204867); [primary metadata](https://www.osti.gov/api/v1/records/2204867) | Report / standard | DOI confirmed through Crossref and OSTI. Replaced a failing PNNL PDF URL with the OSTI record. Retained Addy M. Moran-Schmoker as printed on the report; registry metadata instead uses Addison. |
| 14 | `https:__www_cisa_gov_resources-tools_resources_str` | [Strategy for Migrating to Automated Post-Quantum Cryptography Discovery and Inventory Tools](https://www.cisa.gov/sites/default/files/2024-09/Strategy-for-Migrating-to-Automated-PQC-Discovery-and-Inventory-Tools.pdf) | Report / standard | Official CISA PDF confirms publication on 15 August 2024. Added institutional author, date and report type; replaced the inaccessible landing page with that PDF. |
| 15 | `https:__cyclonedx_org_capabilities_cbom_` | [Cryptography Bill of Materials (CBOM)](https://cyclonedx.org/capabilities/cbom/) | Official web source | Official CycloneDX documentation; added OWASP Foundation and access date. No publication date established. |
| 16 | `https:__security_googleblog_com_2016_07_experiment` | [Experimenting with Post-Quantum Cryptography](https://security.googleblog.com/2016/07/experimenting-with-post-quantum.html) | Official web source | Added author Matt Braithwaite and publication date, 7 July 2016. |
| 17 | `https:__csrc_nist_gov_CSRC_media_Events_Second-PQC` | [Measuring TLS key exchange with post-quantum KEM](https://csrc.nist.gov/CSRC/media/Events/Second-PQC-Standardization-Conference/documents/accepted-papers/kwiatkowski-measuring-tls.pdf); [primary metadata](https://csrc.nist.gov/presentations/2019/measuring-tls-key-exchange-with-post-quantum-kem) | Conference contribution | Recovered the five-author byline from the paper and the 2019 event date from NIST. Conference contribution; no journal publication asserted. |
| 18 | `18ee603d3509a69687ff7ef39ca59ee0` | [Experimental study of Shor's factoring algorithm using the IBM Q Experience](https://doi.org/10.1103/PhysRevA.100.012305) | Journal article | Completed author names and Physical Review A volume/article number; linked the published DOI. |
| 19 | `18ee603d34fb9fcf0a20fc58c3cf77db` | [Demonstration of Shor's factoring algorithm for N = 21 on IBM quantum processors](https://doi.org/10.1038/s41598-021-95973-w) | Journal article | Replaced corrupted LaTeX and the incorrect N = 2 ending with the actual N = 21 title; expanded Mark Tame and completed article metadata. |
| 20 | `18ee6042eadd2f66858b0530b5aff9d0` | [Characterizing Grover search algorithm on large-scale superconducting quantum computers](https://doi.org/10.1038/s41598-024-80188-6) | Journal article | Corrected publication year from 2024 to 2025: DOI text contains 2024, but publication was 8 January 2025. |
| 21 | `18ee60556694ce4ac3b3bf3409d40120` | [SoK: Benchmarking the Performance of a Quantum Computer](https://doi.org/10.3390/e24101467) | Journal article | Normalized author names against the publisher-deposited record, including Shan, Zheng; completed journal metadata. |
| 22 | `18ee605566847c3f4b279abc0e0d3458` | [Benchmarking Quantum Coprocessors in an Application-Centric, Hardware-Agnostic, and Scalable Way](https://doi.org/10.1109/TQE.2021.3090207) | Journal article | Expanded authors and completed volume/pages for the IEEE journal article. |
| 23 | `18ee60556682c838b319c4173dcd21b0` | [Application-Oriented Performance Benchmarks for Quantum Computing](https://doi.org/10.1109/TQE.2023.3253761) | Journal article | Corrected journal year from 2021 to 2023; 2021 belongs to the earlier preprint. Completed author names and volume/pages. |
| 24 | `18ee605566867a06bd57197d46e91925` | [QPack Scores: Quantitative performance metrics for application-oriented quantum computer benchmarking](https://doi.org/10.48550/arXiv.2205.12142) | Preprint | Verified arXiv:2205.12142; expanded authors and explicitly labeled the cited version as a preprint. |
| 25 | `18ee5fc2c0082f9d6397c94cbdfddee5` | [How to factor 2048 bit RSA integers with less than a million noisy qubits](https://arxiv.org/abs/2505.15917) | Preprint | Replaced Semantic Scholar with arXiv:2505.15917; expanded Craig Gidney. Verified preprint, not an established journal citation. |
| 26 | `18ee5fc2c0163553b4e2fba5e528e267` | [The Pinnacle Architecture: Reducing the cost of breaking RSA-2048 to 100 000 physical qubits using quantum LDPC codes](https://arxiv.org/abs/2602.11457) | Preprint | Replaced Semantic Scholar with arXiv:2602.11457; verified the eight-author byline. Cited as a preprint. |
| 27 | `18ee5fc2c679d838d0777f09f1de7421` | [Securing Elliptic Curve Cryptocurrencies against Quantum Vulnerabilities: Resource Estimates and Mitigations](https://doi.org/10.48550/arXiv.2603.28846) | Preprint | The existing DOI identifies arXiv:2603.28846. Replaced the mismatched IACR venue label and Semantic Scholar link with the verified arXiv version. |
| 28 | `18ee5fc2c6761c27b1c1c7d419f6e4b4` | [Computing 256-bit elliptic curve discrete logarithms in 26 days on a fault-tolerant trapped-ion quantum computer with 20,000 qubits](https://arxiv.org/abs/2609.05625) | Preprint | Replaced Semantic Scholar with arXiv:2609.05625; normalized the 14-author byline from arXiv. Cited as a preprint. |
| 29 | `18ee5fc2c3162f6e95dc0b07f2b64811` | [Standard estimators cannot represent fault-tolerant workloads at measured error rates: evaluated, evidence-based uncertainty for quantum resource estimation](https://arxiv.org/abs/2610.10490) | Preprint | Replaced Semantic Scholar with arXiv:2610.10490; expanded Sher Jeel Ahmad. Cited as a preprint; did not add the DOI shown as pending registration by arXiv. |
| 30 | `18ee5ffd93afba15204a4b390729f4ac` | [Quantum Analysis of AES](https://doi.org/10.62056/ay11zo-3y); [primary metadata](https://cic.iacr.org/p/2/1/25) | Journal article | Corrected venue from IACR Cryptology ePrint Archive to the published journal IACR Communications in Cryptology, volume 2, issue 1. |
| 31 | `18ee5ffd9a52308dd8d17d57d635e7f2` | [T-depth reduction method for efficient SHA-256 quantum circuit construction](https://doi.org/10.1049/ise2.12074) | Journal article | Corrected venue from an unrelated conference to IET Information Security 17(1), 46–65; used 2023 issue year with a note about online publication in June 2022. |
| 32 | `18ee5ff60ad91141e356640d2fe160df` | [Estimating the Cost of Generic Quantum Pre-image Attacks on SHA-2 and SHA-3](https://doi.org/10.1007/978-3-319-69453-5_18) | Conference paper | Corrected ACM Symposium on Applied Computing to Selected Areas in Cryptography – SAC 2016; proceedings publication year is 2017, pages 317–337. |
| 33 | `18ee5ff5fd356f1561b2a34bf55784fb` | [Time–space complexity of quantum search algorithms in symmetric cryptanalysis: applying to AES and SHA-2](https://doi.org/10.1007/s11128-018-2107-3) | Journal article | Expanded Kyung Chul Jeong and completed journal volume/issue/article number. |
| 34 | `hasan2024migration` | [A Framework for Migrating to Post-Quantum Cryptography: Security Dependency Analysis and Case Studies](https://doi.org/10.1109/ACCESS.2024.3360412) | Journal article | Registered title, author list and publication metadata match. |
| 35 | `thabet2026pki` | [Post-Quantum PKI: A Survey of Applications and Benchmarking Practices](https://doi.org/10.3390/cryptography10010011) | Journal article | Registered title, author list and publication metadata match. |
| 36 | `cai2023mitigation` | [Quantum error mitigation](https://doi.org/10.1103/RevModPhys.95.045005) | Journal article | Registered title, author list and publication metadata match. |
| 37 | `takagi2022limits` | [Fundamental limits of quantum error mitigation](https://doi.org/10.1038/s41534-022-00618-z) | Journal article | Registered title, author list and publication metadata match. |
| 38 | `takagi2023sampling` | [Universal Sampling Lower Bounds for Quantum Error Mitigation](https://doi.org/10.1103/PhysRevLett.131.210602) | Journal article | Registered title, author list and publication metadata match. |
| 39 | `quek2024bounds` | [Exponentially tighter bounds on limitations of quantum error mitigation](https://doi.org/10.1038/s41567-024-02536-7) | Journal article | Registered title, author list and publication metadata match. |
| 40 | `vandenberg2023pec` | [Probabilistic error cancellation with sparse Pauli--Lindblad models on noisy quantum processors](https://doi.org/10.1038/s41567-023-02042-2) | Journal article | Registered title, author list and publication metadata match; typographic hyphens are normalized in BibTeX. |
| 41 | `viola1999decoupling` | [Dynamical Decoupling of Open Quantum Systems](https://doi.org/10.1103/PhysRevLett.82.2417) | Journal article | Registered title, author list and publication metadata match. |
| 42 | `kordzanganeh2023benchmarking` | [Benchmarking Simulated and Physical Quantum Processing Units Using Quantum and Hybrid Algorithms](https://doi.org/10.1002/qute.202300043) | Journal article | Registered title, author list and publication metadata match. |
| 43 | `alvarado2024providers` | [Technological diversity of quantum computing providers: a comparative study and a proposal for API Gateway integration](https://doi.org/10.1007/s11219-023-09633-5) | Journal article | Retained 2024 issue year and the note about online publication in May 2023. |
| 44 | `ravi2021cloud` | [Quantum Computing in the Cloud: Analyzing job and machine characteristics](https://doi.org/10.1109/IISWC53511.2021.00015) | Conference paper | Verified IEEE IISWC 2021 conference paper. |
| 45 | `dubetskyy2026tls` | [A Systems-Level Performance Study of Post-Quantum TLS with ML-KEM and ML-DSA in Modern OpenSSL](https://doi.org/10.3390/info17111098) | Journal article | Registered title, author list and publication metadata match. |
| 46 | `demir2026tls` | [Micro and Transport Layer Security Benchmarking of Post-Quantum Versus Classical Cryptography](https://doi.org/10.1109/ACCESS.2026.3682760) | Journal article | Registered title, author list and publication metadata match. |
| 47 | `paquin2020tls` | [Benchmarking Post-quantum Cryptography in TLS](https://doi.org/10.1007/978-3-030-44223-1_5) | Conference paper | Verified PQCrypto 2020 proceedings chapter; LNCS volume 12100 is retained. |
| 48 | `sikeridis2020tls` | [Post-Quantum Authentication in TLS 1.3: A Performance Study](https://doi.org/10.14722/ndss.2020.24203) | Conference paper | Verified NDSS 2020 conference paper. |
| 49 | `bravyi2024memory` | [High-threshold and low-overhead fault-tolerant quantum memory](https://doi.org/10.1038/s41586-024-07107-7) | Journal article | Registered title, author list and publication metadata match. |
| 50 | `google2025belowthreshold` | [Quantum error correction below the surface code threshold](https://doi.org/10.1038/s41586-024-08449-y) | Journal article | Retained the publisher collective author Google Quantum AI and Collaborators and the 2025 issue year; online publication was December 2024. |
| 51 | `malcolm2026qldpc` | [Computing efficiently in QLDPC codes](https://doi.org/10.1038/s41467-026-73061-9) | Journal article | Registered title, author list and publication metadata match, including the deposited name Armanda O. Quintavalle. |
| 52 | `field2024multichip` | [Modular superconducting-qubit architecture with a multichip tunable coupler](https://doi.org/10.1103/PhysRevApplied.21.054063) | Journal article | Registered title, author list and publication metadata match. |
| 53 | `mollenhauer2025network` | [A high-efficiency elementary network of interchangeable superconducting qubit devices](https://doi.org/10.1038/s41928-025-01404-3) | Journal article | Registered title, author list and publication metadata match. |
| 54 | `main2025distributed` | [Distributed quantum computing across an optical network link](https://doi.org/10.1038/s41586-024-08404-x) | Journal article | Registered title, author list and publication metadata match. |
| 55 | `marcus2025hybridpki` | [D6.2 Hybrid PKI Migration Challenges and Solutions](https://hapkido.tno.nl/publish/pages/7993/tno_2025_r12487_d6-2_hybrid_pki_migration_challenges_and_solutions.pdf) | Report / standard | Official TNO PDF title page confirms the two authors, report TNO 2025 R12487 and date 1 August 2025. |
| 56 | `nist2024fips203` | [Module-Lattice-Based Key-Encapsulation Mechanism Standard](https://doi.org/10.6028/NIST.FIPS.203) | Report / standard | Verified NIST FIPS 203 standard, not a journal article. |
| 57 | `nist2024fips204` | [Module-Lattice-Based Digital Signature Standard](https://doi.org/10.6028/NIST.FIPS.204) | Report / standard | Verified NIST FIPS 204 standard, not a journal article. |
| 58 | `rfc10024` | [Post-Quantum Traditional (PQ/T) Hybrid Key Agreement Mechanisms for TLS 1.3](https://www.rfc-editor.org/rfc/rfc10024.html) | Report / standard | RFC Editor confirms RFC 10024, Standards Track, August 2026, and its four authors. |
| 59 | `aws2026braketpricing` | [Amazon Braket Pricing](https://aws.amazon.com/braket/pricing/) | Official web source | Official AWS pricing page. Existing note explicitly makes 2026 the access-snapshot year, not an original publication date. |
| 60 | `ibm2026quantumplans` | [IBM Quantum products & services](https://www.ibm.com/quantum/products) | Official web source | Official IBM products and services page. Existing note explicitly makes 2026 the access-snapshot year. |
| 61 | `aws2026costtracking` | [Cost tracking and saving](https://docs.aws.amazon.com/braket/latest/developerguide/braket-pricing.html) | Official web source | Official AWS developer documentation. Existing note explicitly makes 2026 the consultation year. |
| 62 | `aws2026awslcpqc` | [Make post-quantum cryptography updates routine with AWS-LC](https://aws.amazon.com/blogs/security/make-post-quantum-cryptography-updates-routine-with-aws-lc/) | Official web source | Added the actual byline: Josh Williams, Jake Massimo and Rohit Panjala; publication date 25 November 2026. |
| 63 | `adrian2024mlkem` | [A new path for Kyber on the web](https://security.googleblog.com/2024/09/a-new-path-for-kyber-on-web.html) | Official web source | Official Google blog confirms the four-author byline and publication date 13 September 2024. |

## Method and limitations

Crossref and DataCite responses were retrieved directly from their public APIs. For DOI-less sources and metadata gaps, checks used arXiv, publisher pages/PDFs, NIST, CISA, OSTI, TNO, the RFC Editor, OWASP, AWS, IBM and Google. Search engines helped locate primary records; a search snippet or a Semantic Scholar listing alone was not treated as sufficient verification. The PNNL DOI initially returned 404 from DataCite because its registration is in Crossref; the successful Crossref and OSTI checks resolve that lookup failure. CISA's official PDF was retrievable directly even though the browser search tool could not open it.

Years refer to the cited published version, with online/issue-year differences noted. The three existing live pricing/documentation entries retain explicitly labeled 2026 access snapshots; no original publication dates are inferred from those snapshots. NCCoE and CycloneDX remain explicitly undated. The titles of recent papers were checked as records available by the audit date, not rejected merely because they describe future quantum capabilities.

The audit does not independently establish whether every journal's review process is rigorous or whether a paper supports every sentence in the draft. In particular, an existing DOI or a journal's own peer-review statement is not an independent quality endorsement. The full texts of all 63 sources were not read end to end.

## Reproducibility files

- [Original bibliography before this audit](bibliography-audit/Bib.before-audit.bib).
- [Original parsed records](bibliography-audit/input-records.json).
- [DOI registry evidence](bibliography-audit/doi-registry-evidence.json): requested DOI, endpoint, HTTP outcome, checked timestamp, and selected deposited bibliographic fields.
- [Primary-source checklist](bibliography-audit/primary-source-evidence.json): source URLs, verification notes, and access date for DOI-less entries and supplemental checks.
- [Direct primary-source retrieval evidence](bibliography-audit/primary-fetch-evidence.json): institutional API metadata, repository citation metadata, and PDF title-page extracts, including failed and successful retrieval attempts.
- [Field-by-field corrections](bibliography-audit/corrections.json).

## Validation

Biber 2.21 parsed all 63 records successfully with zero errors. It reports two expected missing-year warnings for the explicitly undated NCCoE and CycloneDX pages; both include access dates. All original keys and their order are preserved, every entry has an evidence record and a report row, and no duplicate keys or DOIs were found. Detailed results and the bibliography SHA-256 are recorded in [validation.json](bibliography-audit/validation.json).
