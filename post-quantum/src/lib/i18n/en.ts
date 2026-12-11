export const en = {
  nav: {
    brandTag: "INTERACTIVE PAPER EDITION",
    spineAria: "Book chapter navigation",
    youAreHere: "Reading",
    chapters: [
      { id: "ch0", num: "00", short: "Start", title: "Real State vs. Hype", paperRef: "Abstract & Intro" },
      { id: "ch1", num: "01", short: "App", title: "Where Your App Is Vulnerable", paperRef: "Results §1 · Fig. 1, T1" },
      { id: "ch2", num: "02", short: "Noise", title: "Why Real Quantum Chips Lose Signal", paperRef: "Results §2 · Fig. 2, T2" },
      { id: "ch3", num: "03", short: "N=15", title: "Factoring 15: Hype vs. Reality", paperRef: "Results §3 · Fig. 3, T3" },
      { id: "ch4", num: "04", short: "Scale", title: "Cloud Waits & Code-Breaking Scale", paperRef: "Results §4 & Disc. · T4–T6" },
      { id: "ch5", num: "05", short: "Plan", title: "When Should Teams Upgrade?", paperRef: "Intro & Disc. · Risk Timeline" },
      { id: "ch6", num: "06", short: "Proof", title: "Limits, Math & Open Data", paperRef: "Disc. & Methods · T7–T8" },
    ],
    paperBadgePrefix: "In the paper:",
    openPdf: "Open PDF",
    downloadPdf: "Download PDF",
    citeUs: "Cite Us",
    zenodo: "Zenodo Dataset",
    readJournal: "Read in",
    targetJournal: "Target:",
    thesisDashboard: "Thesis QAQS Dashboard",
    langSwitchAria: "Switch language to Spanish",
    mobileIndex: "Chapters",
  },
  hero: {
    kicker: "Interactive Monograph · 2,919 Real Cloud QPU Executions · Late 2026",
    headlineHook: "Skip viral quantum hype on X and lab press releases—inspect what real cloud quantum hardware actually executes today.",
    subtitle:
      "This is the interactive companion to our scientific study. Play directly with 2,919 completed runs across IBM, Rigetti, and IonQ, watch how quantum threats hit a live production software stack, and stress-test cryptographic migration risk over time—with zero Q-Day countdowns.",
    sourceNote:
      "Light interactive edition · Every number comes from papers/quantum-security-ground-truth/artifacts (zero live QPU calls, zero QAQS/ML models, zero commercial pricing).",
    mapHeading: "How This Interactive Guide Connects to the Paper",
    mapLead:
      "New to quantum computing? Start here. Each section below turns one part of the research paper into a hands-on visual demo—in plain language—and points to the exact pages, figures, and tables in the PDF.",
    mapCards: [
      {
        id: "ch1",
        num: "01",
        title: "Inside a Cloud App Under Quantum Attack",
        whatYouDo:
          "Watch a normal web request travel from a user to a backup vault, see which hidden digital locks protect each step, and watch how future quantum attacks—and new defenses—hit them.",
        paperRef: "Paper § Results 1 · System map (Fig. 1 & Table 1)",
      },
      {
        id: "ch2",
        num: "02",
        title: "Real Hardware vs. Noise (2,919 Live Tests)",
        whatYouDo:
          "Compare simple wide circuits against deeper security calculations, strip out lucky random guesses, and explore 2,919 real cloud runs across IBM, Rigetti, and IonQ.",
        paperRef: "Paper § Results 2 · Hardware tests (Fig. 2 & Table 2)",
      },
      {
        id: "ch3",
        num: "03",
        title: "Can Today's Chips Even Factor 15?",
        whatYouDo:
          "See why factoring 15 looks easy with a math shortcut, why harder cases collapse into noise, and how error-suppression switches on IBM Kingston recover part of the signal.",
        paperRef: "Paper § Results 3 · Factoring 15 (Fig. 3 & Table 3)",
      },
      {
        id: "ch4",
        num: "04",
        title: "From 9-Minute Cloud Waits to Breaking Encryption",
        whatYouDo:
          "Zoom into how little time jobs actually spend on a quantum chip, X-Ray 9 headline papers for hidden shortcuts, and see the million-qubit gap to real code-breaking.",
        paperRef: "Paper § Results 4 & Discussion · Runtime & scale (Tables 4–6)",
      },
      {
        id: "ch5",
        num: "05",
        title: "Plan Your Upgrade Without Guessing a Date",
        whatYouDo:
          "Combine how long your data must stay secret with how many years an upgrade takes, test different future timelines, switch on modern defenses, and export a team brief.",
        paperRef: "Paper § Intro & Discussion · Risk timeline & standards",
      },
      {
        id: "ch6",
        num: "06",
        title: "Check Our Limits, Formulas & Open Data",
        whatYouDo:
          "See clearly what this study proves—and what it refuses to claim—test our exact scoring math on real results, and verify the open-data integrity fingerprints.",
        paperRef: "Paper § Limitations & Methods · Appendix (Tables 7–8)",
      },
    ],
    stats: [
      { value: "2,919", label: "Completed cloud QPU jobs" },
      { value: "5 / 3", label: "Processors / cloud providers" },
      { value: "4,582 s", label: "Logged IBM QPU usage (RU)" },
      { value: "0", label: "Q-Day date predictions" },
    ],
    trapsHeading: "Two Opposite Ways Teams Get Quantum Risk Wrong",
    trapsLead:
      "Drag the slider left or right to compare both extremes against what real hardware measurements actually show.",
    trapsSliderHint: "← Drag slider or click a position →",
    traps: [
      {
        id: "panic",
        label: "Trap 1: Panic",
        claim: "“156-qubit chips exist—internet encryption breaks tomorrow!”",
        visualBadge: "Measured on a 156-qubit IBM chip",
        metric: "9.0%",
        metricLabel: "Success rate on a 10-qubit core test—far below the ~20,000 to 1 million qubits needed to break modern encryption",
        takeaway:
          "Headline qubit counts hide hardware noise. On today's real cloud chips, small factoring tests drop close to random guessing long before reaching real-world key sizes.",
      },
      {
        id: "balanced",
        label: "Evidence-Based Balance",
        claim: "“Measure today's chips honestly—and upgrade based on how long your data must stay secret.”",
        visualBadge: "This Study's Approach",
        metric: "Secrecy + Rollout",
        metricLabel: "Priority comes from how long data must stay private plus how many years an upgrade takes—not countdown guesses",
        takeaway:
          "Today's noisy chips cannot break deployed encryption yet—but waiting until large error-corrected machines arrive is already too late for 15-year secrets and slow enterprise upgrades.",
      },
      {
        id: "complacency",
        label: "Trap 2: Complacency",
        claim: "“Today's chips fail at 10 qubits—we can ignore this for 20 years.”",
        visualBadge: "Silent Delayed Exposure",
        metric: "Record Now",
        metricLabel: "Encrypted web traffic and long-term backups copied today can be stored and unlocked years later",
        takeaway:
          "Upgrading encryption after sensitive data is intercepted cannot protect past traffic—and replacing encryption across large systems and hardware devices takes years.",
      },
    ],
    mythsHeading: "Test Your Intuition: 4 Common Quantum Security Claims",
    mythsLead: "Pick a verdict on each claim to flip the card and see the real measurement or cryptographic mechanism.",
    verdictButtons: {
      true: "Accurate",
      misleading: "Misleading",
      missing: "Missing Context",
    },
    testedCounter: "claims tested",
    myths: [
      {
        id: "myth-qubits",
        headline: "“A 156-qubit cloud chip can run 156-qubit cryptanalytic circuits.”",
        expected: "misleading",
        verdictLabel: "Misleading — physical ≠ error-corrected logical qubits",
        evidence:
          "In our 2,919-job corpus on 156q IBM Heron r2 chips, round-trip QFT dropped from 95.5% (2q) to 9.0% (10q), and 5-qubit Grover fell to 6.9%–19.3% raw success across 517 median 2Q gates.",
        miniBar: [
          { label: "2q QFT", value: 95.5, display: "95.5%" },
          { label: "6q QFT", value: 52.8, display: "52.8%" },
          { label: "10q QFT", value: 9.0, display: "9.0%" },
        ],
      },
      {
        id: "myth-shor15",
        headline: "“IBM hardware already factored 15—general Shor factoring is working.”",
        expected: "missing",
        verdictLabel: "Missing Context — depends heavily on base shortcuts & settings",
        evidence:
          "Base a=4 (order 2, 59–115 2Q gates) retained 7.1%–39.5% normalized signal, while order-4 bases a=2 and a=7 stayed near 0% uniform guessing (−3.6% to +4.4%) under the original protocol.",
        miniBar: [
          { label: "a=4 (order 2)", value: 37.4, display: "+37.4%" },
          { label: "a=2 (order 4)", value: 4.4, display: "+4.4%" },
          { label: "a=7 (order 4)", value: 0.3, display: "+0.3%" },
        ],
      },
      {
        id: "myth-grover",
        headline: "“Grover breaks AES-256 the same way Shor breaks RSA.”",
        expected: "misleading",
        verdictLabel: "Misleading — quadratic search ≠ polynomial factoring",
        evidence:
          "Shor breaks public-key RSA/ECC exponentially faster, whereas Grover gives at most a quadratic query speedup and requires deep serial reversible AES/SHA circuits—yet AES-256 archives still inherit Shor risk if keys are wrapped with RSA/ECC.",
        miniBar: [
          { label: "20q GHZ (shallow)", value: 81.8, display: "81.8%" },
          { label: "5q Grover (Fez)", value: 9.6, display: "9.6%" },
        ],
      },
      {
        id: "myth-wait",
        headline: "“Since noisy circuits fail at 10 qubits, we can safely postpone PQC planning.”",
        expected: "misleading",
        verdictLabel: "Misleading — Mosca exposure begins before Q-Day arrives",
        evidence:
          "Recorded TLS sessions (M1) and RSA-wrapped archives (M2, M5) with long secrecy lifetimes (X) plus multi-year PKI/firmware rollouts (Y) create immediate engineering priorities under X + Y > Z.",
        miniBar: [
          { label: "Secrecy X", value: 80, display: "20 yr" },
          { label: "Migration Y", value: 20, display: "5 yr" },
        ],
      },
    ],
  },
  ch1: {
    eyebrow: "Chapter 1 · Production Software Anatomy",
    title: "Watch Your System Talk — Then Watch Quantum Threats Hit It",
    lead:
      "Before memorizing cryptographic module codes, watch a normal cloud request flow from user to archive. Then reveal the paper's M1–M8 map and turn on live visual threat simulations to see exactly which wires break—and which ones don't.",
    stageButtons: {
      stage1: "1. Everyday Traffic",
      stage2: "2. M1–M8 Map",
      stage3: "3. Quantum Threats",
      stage4: "4. PQC Shields",
    },
    fab: {
      play: "Play",
      pause: "Pause",
      next: "Next",
      revealMap: "Reveal M1–M8",
      simulateThreats: "See Threats",
      enableShields: "Enable PQC",
      replay: "Replay",
      prevAria: "Previous step",
      finishedBadge: "Simulation complete",
    },
    beats: [
      {
        title: "Beat 1 · Connect & Verify Identity",
        desc: "Your device checks the server's ID badge (certificate) and opens an encrypted tunnel using a public-key handshake.",
      },
      {
        title: "Beat 2 · Authenticate & Check Session",
        desc: "Login checks your salted password hash; the app gatekeeper verifies your session token on each API call.",
      },
      {
        title: "Beat 3 · Encrypt & Wrap Keys",
        desc: "Your sensitive record is encrypted with fast symmetric encryption (AES-256) in the database, while the Master Key Vault wraps the data key.",
      },
      {
        title: "Beat 4 · Archive for 15 Years & Ship Updates",
        desc: "Regulated backups move into long-term archive storage with wrapped keys, while signed software & firmware updates keep systems patched.",
      },
    ],
    threatModes: {
      none: {
        label: "No Threat Overlay",
        desc: "Normal everyday communication. Click any component to inspect its cryptographic role.",
      },
      hndl: {
        label: "Harvest Now, Decrypt Later (Today)",
        desc: "A passive wiretap copies encrypted tunnel handshakes (M1) and stolen wrapped archive keys (M2/M5) into an attacker's vault today—waiting for a future fault-tolerant QPU. Notice M3/M4 past logins bounce off: ephemeral auth cannot be retroactively forged.",
      },
      shor: {
        label: "Shor Wave (Future FTQC — Public Key)",
        desc: "Shor's period-finding wave breaks asymmetric math across M1–M5: decrypting stored M1/M2/M5 keys AND allowing active forgery of un-migrated M3 certificates and M4 hardware/firmware roots.",
      },
      grover: {
        label: "Grover Beam (Future FTQC — Symmetric)",
        desc: "Grover's quadratic search beam pushes against the thick 256-bit symmetric wall in M6 (AES-256), M7 (SHA/Argon2id), and M8 (MACs)—vastly harder than Shor, though M6/M8 still inherit exposure from upstream M1/M3/M5 public-key links.",
      },
    },
    pqcToggleLabel: "Enable PQC Shields (Hybrid ML-KEM + PQC Wrapping + ML-DSA/SLH-DSA)",
    pqcActiveNote:
      "Shields active: Hybrid ML-KEM (RFC 10024) seals M1 handshakes so recorded traffic stays unreadable, PQC wrapping protects new M2/M5 keys, and ML-DSA/SLH-DSA harden M3/M4 signatures.",
    envelopeZoomTitle: "Inside a Wrapped Backup (Why AES-256 Alone Isn't Enough)",
    envelopeZoomLead:
      "Even when bulk data uses quantum-resistant AES-256, wrapping the AES key with RSA/ECC lets Shor crack the outer envelope.",
    envelopeOuterRsa: "Outer Lock: RSA / ECC Key Wrapper (Shor vulnerable)",
    envelopeOuterPqc: "Outer Lock: ML-KEM / Symmetric PQC Wrapper (Sealed)",
    envelopeInnerAes: "Inner Safe: AES-256 Bulk Payload (Grover quadratic wall)",
    envelopeVerdictBroken: "Outer RSA lock cracked → attacker extracts the AES-256 key without breaking AES!",
    envelopeVerdictSafe: "Outer PQC wrapper holds → attacker's recorded archive stays locked.",
    legend: {
      capture: "Capture exposure (M1, M2)",
      trust: "Trust infrastructure (M3, M4, M5)",
      review: "Algorithm & upstream review (M6, M7, M8)",
      runtimePath: "Solid arrows: runtime request & data path",
      trustPath: "Dashed arrows: trust & key lifecycle dependencies",
    },
    dossier: {
      heading: "Module Dossier",
      everydayLabel: "In Everyday Software",
      primitivesLabel: "Typical Primitives",
      threatLabel: "Quantum Threat (Per Primitive)",
      retroLabel: "Retroactive Capture Risk",
      priorityLabel: "Migration Priority",
      standardLabel: "NIST / IETF Target",
      bottleneckLabel: "Engineering Reality",
      tapPrompt: "Click any component in the simulation above to inspect its full cryptographic dossier.",
    },
  },
  ch2: {
    eyebrow: "Chapter 2 · Empirical Scaling (2,919 Cloud Jobs)",
    title: "The Decay Wall: Why 156 Qubits ≠ 156 Usable Qubits",
    lead:
      "Headline physical qubit counts hide what actually kills quantum circuits today: two-qubit entangling gate depth and hardware noise. Watch a shallow 20-qubit circuit race a deep 5-qubit circuit—then explore the full multi-provider dataset.",
    raceTitle: "Interactive Test: Wide & Shallow vs. Narrow & Deep",
    racePrompt: "Which real IBM Fez circuit keeps higher execution success?",
    raceChoices: [
      { id: "ghz", label: "20-qubit GHZ state (19 two-qubit gates)" },
      { id: "bv", label: "15-qubit Bernstein–Vazirani (≤32 two-qubit gates)" },
      { id: "grover", label: "5-qubit Grover search (517 median two-qubit gates)" },
    ],
    raceReveal: "Run Signal Pulse",
    raceCorrect: "Spot on! Width alone isn't the bottleneck—entangling gate depth is.",
    raceSurprise: "Plot twist! A narrow 5-qubit Grover circuit carries ~27× more two-qubit gates than 20-qubit GHZ, shredding its signal.",
    raceLaneMeta: {
      qubits: "qubits",
      gates: "2Q gates",
      depth: "depth",
      success: "measured success",
    },
    floorTitle: "Visual Intuition: Why Raw Success Can Flatter Small Circuits",
    floorLead:
      "At 3-qubit Phase Estimation, 3 of 4 possible outcomes count as a hit—so pure random guessing already scores 75% (p_U = 0.75). Peel away the 75 free dots to see real signal above chance.",
    floorToggleRaw: "Showing Raw Success (96.0%)",
    floorToggleAdj: "Random Luck Subtracted → 83.9% Chance-Corrected",
    floorBtnPeel: "Peel Away Random Luck",
    floorBtnRestore: "Show Raw 100-Dot Grid",
    floorLegendChance: "75 dots won by pure random guessing (p_U = 75%)",
    floorLegendGain: "21 dots gained by real quantum signal above chance",
    floorLegendMiss: "4 missed shots",
    explorerTitle: "Interactive Benchmark Explorer (Real Frozen Corpus)",
    tabs: {
      stack: "IBM Order-Finding Stack (Fig. 2a)",
      providers: "Across Providers · QFT SR (Fig. 2b)",
      cohorts: "All 34 Backend–Workload Cohorts (Table 2)",
    },
    metricRaw: "Raw success (p̂)",
    metricAdj: "Chance-corrected (p̂_adj)",
    showBands: "Show observed job min–max envelopes",
    ionqCaveat:
      "Descriptive caveat: IonQ Forte-1 ran 1 exploratory 100-shot job per width (3–6q, 10 jobs total). High small-circuit fidelity reflects full trapped-ion connectivity, not a scaling law or general provider ranking.",
    cohortFilterAll: "All providers",
    cohortTableCols: {
      backend: "Backend",
      workload: "Workload",
      width: "Width (q)",
      twoQ: "2Q gates",
      jobs: "Jobs (configs)",
      score: "Mean (95% CI)",
    },
  },
  ch3: {
    eyebrow: "Chapter 3 · Order Finding for N = 15",
    title: "The Shor N = 15 Lab: Can Real Hardware Beat a Blindfold?",
    lead:
      "Factoring 15 is quantum computing's most famous demo—and its easiest optical illusion. Spin the base and counting register dials to compare 209 historical IBM runs against a blindfolded coin-flipper, then flip the Kingston error-suppression switches.",
    rangeTitle: "The Blindfold Test (209 Historical IBM Heron r2 Jobs)",
    baseLabel: "Choose Base a (for N = 15)",
    baseOptions: [
      { a: 4, title: "a = 4 (Shortcut · order r = 2)", note: "59–115 2Q gates · shallow permutation" },
      { a: 2, title: "a = 2 (General · order r = 4)", note: "153–225 2Q gates · deeper modular arithmetic" },
      { a: 7, title: "a = 7 (General · order r = 4)", note: "1,096–1,167 2Q gates · depth ~4,000" },
    ],
    registerLabel: "Counting Register Width (M qubits)",
    backendLabel: "IBM Processor",
    blindfoldCard: "Blindfolded Guessing Baseline (p_U)",
    hardwareCard: "Real IBM Hardware (Raw p̂)",
    signalCard: "Normalized Signal (100 · ŝ)",
    signalHelp: "0% = indistinguishable from random guessing · 100% = ideal noiseless QPU (p_I = 0.5)",
    t1MagnetTitle: "Why can signal dip below 0%?",
    t1MagnetDesc:
      "Superconducting qubits experience T₁ energy relaxation toward the all-zero bitstring (000…0), which fails continued-fraction order recovery and drags measured success slightly below uniform guessing.",
    smolinNote:
      "Smolin et al. critique in action: publishing only the shallow a = 4 shortcut (up to 39.5%) while omitting order-4 collapse (a = 2, 7 near 0%) overstates general order-finding capability.",
    controlTitle: "Hardware Control Deck: Flip the Execution Settings (Fig. 3b)",
    controlLead:
      "Same chip (ibm_kingston), same circuit (SHOR-N15-A2-M3, 1,024 shots/job), single batch—only the runtime suppression settings change.",
    switchTwirling: "Gate Twirling",
    switchDd: "Dynamical Decoupling (DD)",
    on: "ON",
    off: "OFF",
    samplerLampOn: "Sampler Path Changed: Enabling twirling also switched IBM's remote runtime sampler implementation—so this arm tests the full execution configuration, not twirling pulses alone.",
    samplerLampOff: "Standard Sampler Path Active (twirling disabled).",
    controlCaveat:
      "Descriptive control only (n = 2 per suppression arm, n = 4 with both disabled) at M = 3 on one chip. Proves that benchmarks must disclose and validate execution settings—not that DD is universally bad.",
  },
  ch4: {
    eyebrow: "Chapter 4 · Context Beyond Our Runs",
    title: "Cloud Waiting Rooms, Clever Tricks, and the Fault-Tolerant Cliff",
    lead:
      "Three essential reality checks before drawing conclusions: where wall-clock time actually goes in cloud quantum, how newer headline papers achieve larger qubit numbers, and how far today's noisy runs sit from conditional fault-tolerant estimates.",
    partATitle: "1. Where Did 9 Minutes Go? (Cloud Execution Reality · Table 4)",
    partALead:
      "Across 2,693 IBM jobs, waiting in the provider queue dwarfed actual quantum execution. Zero commercial pricing is modeled—only physical durations and shot budgets.",
    zoomOutBtn: "Full Turnaround View (526.4 s queue)",
    zoomInBtn: "Magnify the 0.27 s Quantum Sliver",
    ibmTotalSummary:
      "4,582.0 s total IBM reported QPU usage across 2,289 RU-logged jobs (median 1.972 s/job; 0.270 s circuit exec + ~1.70 s provider overhead) + 816 whole s across 404 older ibm_fez jobs.",
    braketSeparateNote:
      "Reported separately (not comparable to isolated IBM QPU usage): Amazon Braket timestamps combine queueing, compilation, and execution.",
    partBTitle: "2. Headline X-Ray: Reading Quantum Papers Critically (Table 5)",
    partBLead:
      "Our runs are not a universal hardware ceiling. Newer experiments push wider circuits using specialized tricks—click X-Ray on any study to inspect the condition underneath the headline.",
    filterAll: "All",
    xrayOpen: "X-Ray Condition",
    xrayClose: "Hide X-Ray",
    preprintBadge: "Preprint",
    xrayHiddenLabel: "What made it scale:",
    xrayGapLabel: "Why it isn't general cryptanalysis yet:",
    partCTitle: "3. Zoom Out to Fault-Tolerant Scale (Table 6)",
    partCLead:
      "Every run in our 2,919-job corpus used unencoded physical qubits. Conditional cryptanalytic attacks require fault-tolerant error-corrected logical qubits—step the zoom level to see the magnitude gap.",
    zoomLevels: [
      { id: "empirical", label: "×1 · Our Runs (4–11q)", maxQ: 20 },
      { id: "ecc", label: "×1,000 · ECC-256 (~20k)", maxQ: 30000 },
      { id: "rsa", label: "×100,000 · RSA-2048 (<1M)", maxQ: 1200000 },
    ],
    physVsLogTitle: "Physical vs. Logical Qubit Packaging",
    physVsLogDesc:
      "In conditional fault-tolerant architectures, dozens to hundreds of noisy physical qubits are bundled with continuous classical decoding to protect a single reliable logical qubit.",
    milestonesTitle: "4 Scientific Milestones to Watch (Instead of a Countdown Clock)",
    aesFootnote:
      "Note on symmetric primitives (AES-128 / SHA-2): Grover's attack requires reversible cipher circuits, large workspace registers, and deep serial oracle iterations—a fundamentally different profile from public-key factoring.",
  },
  ch5: {
    eyebrow: "Chapter 5 · Risk Over Time (Mosca X + Y > Z)",
    title: "Defend Your Own System Across Uncertain Futures",
    lead:
      "Because nobody knows when fault-tolerant cryptanalysis arrives (Z), good security engineering tests sensitivity instead of guessing a date. Pick a system archetype, drag the timeline sliders, and toggle real NIST/IETF defenses.",
    presetLabel: "Choose System Archetype",
    sliderX: "Data Secrecy Lifetime (X)",
    sliderY: "Migration Lead Time (Y)",
    sliderZ: "Hypothetical Sensitivity Horizon (Z — NOT a forecast)",
    yearsUnit: "yr",
    defensesHeading: "Activate Engineering Defenses",
    defenses: [
      {
        key: "hybridTlsM1",
        badge: "M1 · RFC 10024",
        label: "Deploy Hybrid ML-KEM in TLS 1.3",
        effect: "Stops new transport capture exposure immediately.",
      },
      {
        key: "rewrapArchivesM2M5",
        badge: "M2 / M5 · FIPS 203",
        label: "Inventory & Rewrap Archive / Vault Keys Early",
        effect: "Eliminates ongoing RSA/ECC key-wrapper exposure.",
      },
      {
        key: "stagePkiSigningM3M4",
        badge: "M3 / M4 · FIPS 204/205",
        label: "Start CBOM + Stage PKI & Firmware Signing",
        effect: "Trims multi-year rollout lead time (Y).",
      },
      {
        key: "auditSymmetricM6M8",
        badge: "M6–M8",
        label: "Audit AES-256, Argon2id & Upstream Links",
        effect: "Verifies symmetric margins and inherited dependencies.",
      },
    ],
    verdictAtRisk: "Retroactive exposure window detected",
    verdictSafe: "Covered under this tested horizon Z",
    overlapDesc: "years of overlap where X + Y exceeds tested Z",
    boardTitle: "Live M1–M8 Defense Status",
    boardStates: {
      exposed: "Capture Exposed",
      bottleneck: "Rollout Bottleneck",
      mitigated: "Defense Active",
      review: "Verify & Monitor",
    },
    sweepTitle: "Uncertainty Sweep: Does Your Plan Hold Across Multiple Z Horizons?",
    sweepBaseline: "Without defenses",
    sweepWithDefenses: "With your defenses",
    sweepSafe: "Covered",
    sweepRisk: "Overlap",
    copyBrief: "Copy Markdown Migration Brief",
    copiedBrief: "Copied to clipboard!",
    disclaimer:
      "Reminder: Z is an interactive stress-test parameter, never a prediction. Our 2,919 noisy QPU runs do not estimate Z, X, or Y—migration priorities derive from Mosca's exposure model, NIST standards, and systems literature.",
  },
  ch6: {
    eyebrow: "Chapter 6 · Scientific Honesty & Reproducibility",
    title: "What This Study Supports — And What It Explicitly Does Not Claim",
    lead:
      "Rigorous divulgation draws a bright line between measured evidence and speculation. Inspect our boundaries, plug real corpus rows into the exact paper equations, and verify the SHA-256 data provenance.",
    supportedTitle: "Supported by Our 2,919 Cloud Jobs",
    notClaimedTitle: "Explicitly NOT Claimed by This Study",
    supportedItems: [
      "Unencoded QFT, phase estimation, Shor (N=15), and Grover circuits degraded sharply within 4–11 qubits on the tested late-2026 cloud processors.",
      "Shor (N=15) outcomes depended strongly on both base compilation (order-2 a=4 vs. order-4 a=2,7) and execution settings on ibm_kingston.",
      "Across 2,289 RU-logged IBM jobs, reported QPU usage totaled 4,582.0 s (median 1.972 s/job; 0.270 s circuit exec), while queue wait (median 526.4 s) dominated turnaround.",
      "Separating noisy hardware measurements from M1–M8 architecture, Mosca's criterion, and NIST/IETF standards clarifies immediate migration priorities.",
    ],
    notClaimedItems: [
      "Does NOT predict a Q-Day arrival year (Z) or establish a safe waiting period for cryptographic migration.",
      "Does NOT rank cloud hardware providers in general (uneven backend coverage; IonQ has 10 exploratory 100-shot jobs).",
      "Does NOT extrapolate fault-tolerant attack resources or attack duration from noisy unencoded runs.",
      "Contains ZERO QAQS/ML prediction models, ZERO legacy dataset pooling, and ZERO commercial pricing or vendor rate cards.",
    ],
    formulaTitle: "Interactive Formula Inspector (Exact Paper Definitions)",
    formulaLead: "Pick a real measurement from the corpus to watch each equation compute live.",
    provenanceTitle: "Hardware Cohort, Software Stack & SHA-256 Provenance",
    provenanceToggleShow: "Expand Tables 7–8 & SHA-256 Checksums",
    provenanceToggleHide: "Collapse Provenance Details",
    cohortHeading: "Table 7 · Frozen Hardware Corpus (Oct 29 – Dec 6, 2026)",
    softwareHeading: "Table 8 · Recorded Execution Software",
    shaHeading: "Frozen Input Dataset SHA-256 Checksums",
    footerNote:
      "Light interactive companion built from papers/quantum-security-ground-truth/artifacts/. Looking for the PhD thesis QAQS prediction models?",
  },
};

export type Dictionary = typeof en;
