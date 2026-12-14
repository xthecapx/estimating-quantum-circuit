export const en = {
  nav: {
    brandTag: "INTERACTIVE PAPER EDITION",
    spineAria: "Book chapter navigation",
    youAreHere: "Reading",
    chapters: [
      { id: "ch0", num: "00", short: "Start", title: "Real State vs. Hype", paperRef: "Abstract & Intro" },
      { id: "ch1", num: "01", short: "App", title: "Where Your App Is Vulnerable", paperRef: "Results §1 · Fig. 1, T1" },
      { id: "ch2", num: "02", short: "Noise", title: "Why Real Quantum Chips Lose Signal", paperRef: "Results §2 · Fig. 2, T2" },
      { id: "ch3", num: "03", short: "N=15", title: "Finding the order for 15", paperRef: "Results §3 · Fig. 3, T3" },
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
    headlineHook: "What can today’s quantum chips actually do?",
    subtitle:
      "Follow a request through a cloud app. Explore 2,919 recorded runs on IBM, Rigetti and IonQ. Then test a migration plan under different assumptions.",
    sourceNote:
      "Hardware results come from the study. The app and migration scenarios are illustrative.",
    mapHeading: "How This Interactive Guide Connects to the Paper",
    mapLead:
      "Choose a question to explore, or follow the chapters in order.",
    mapCards: [
      {
        id: "ch1",
        num: "01",
        title: "Where does an app use cryptography?",
        whatYouDo:
          "Trace a request from the browser to a backup.",
        paperRef: "Paper § Results 1 · System map (Fig. 1 & Table 1)",
      },
      {
        id: "ch2",
        num: "02",
        title: "Why do circuits lose signal?",
        whatYouDo:
          "Compare three circuits and account for guessing.",
        paperRef: "Paper § Results 2 · Hardware tests (Fig. 2 & Table 2)",
      },
      {
        id: "ch3",
        num: "03",
        title: "Can Shor beat random guessing?",
        whatYouDo:
          "Change the circuit and compare measured results.",
        paperRef: "Paper § Results 3 · Factoring 15 (Fig. 3 & Table 3)",
      },
      {
        id: "ch4",
        num: "04",
        title: "What do larger experiments tell us?",
        whatYouDo:
          "Inspect cloud timing and nine published studies or preprints.",
        paperRef: "Paper § Results 4 & Discussion · Runtime & scale (Tables 4–6)",
      },
      {
        id: "ch5",
        num: "05",
        title: "When should a team migrate?",
        whatYouDo:
          "Test a timeline and export a brief.",
        paperRef: "Paper § Intro & Discussion · Risk timeline & standards",
      },
      {
        id: "ch6",
        num: "06",
        title: "How can I check the evidence?",
        whatYouDo:
          "Check calculations, methods and source files.",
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
    trapsSliderHint: "Drag or choose a position",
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
    title: "Follow a request from sign-in to backup",
    lead:
      "Press Play to follow the data, or step through at your own pace. Select a component to inspect it.",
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
        title: "Open an encrypted connection",
        desc: "Your device checks the server’s certificate and opens an encrypted tunnel.",
      },
      {
        title: "Check the session",
        desc: "The app checks your password at sign-in and verifies your session token on each request.",
      },
      {
        title: "Store the record",
        desc: "The database stores the encrypted record. The vault protects the key used to encrypt it.",
      },
      {
        title: "Keep a backup",
        desc: "The archive keeps the encrypted record and its protected key for 15 years. Signed updates maintain the software.",
      },
    ],
    threatModes: {
      none: {
        label: "Everyday traffic",
        desc: "Select a component to explore its role.",
      },
      hndl: {
        label: "Record now, decrypt later",
        desc: "An observer could keep encrypted traffic (M1) or copies of protected archive keys (M2 and M5) for later analysis.",
      },
      shor: {
        label: "Shor and public keys",
        desc: "A future fault-tolerant machine could expose keys in M1, M2 and M5 and enable forged certificates or signatures in M3 and M4.",
      },
      grover: {
        label: "Grover and symmetric keys",
        desc: "Grover speeds up search. The database, passwords and sessions (M6–M8) also depend on how their keys are protected.",
      },
    },
    pqcToggleLabel: "Enable PQC Shields (Hybrid ML-KEM + PQC Wrapping + ML-DSA/SLH-DSA)",
    pqcActiveNote:
      "Compare new connections, backups and signatures after migration. Previously captured copies remain outside this protection.",
    envelopeZoomTitle: "Inside a wrapped backup",
    envelopeZoomLead:
      "Even when bulk data uses quantum-resistant AES-256, wrapping the AES key with RSA/ECC lets Shor crack the outer envelope.",
    envelopeOuterRsa: "Outer Lock: RSA / ECC Key Wrapper (Shor vulnerable)",
    envelopeOuterPqc: "Outer Lock: ML-KEM / Symmetric PQC Wrapper (Sealed)",
    envelopeInnerAes: "Inner Safe: AES-256 Bulk Payload (Grover quadratic wall)",
    envelopeVerdictBroken: "If the outer protection fails, the data key is exposed even if AES holds.",
    envelopeVerdictSafe: "The new wrapper protects future backups. Older copies keep their original protection.",
    legend: {
      capture: "Capture exposure (M1, M2)",
      trust: "Trust infrastructure (M3, M4, M5)",
      review: "Algorithm & upstream review (M6, M7, M8)",
      runtimePath: "Solid arrows: runtime request & data path",
      trustPath: "Dashed arrows: trust & key lifecycle dependencies",
    },
    dossier: {
      heading: "Component",
      everydayLabel: "What it does",
      primitivesLabel: "Typical Primitives",
      threatLabel: "What could change",
      retroLabel: "What about recorded data?",
      priorityLabel: "Migration Priority",
      standardLabel: "NIST / IETF Target",
      bottleneckLabel: "Engineering Reality",
      tapPrompt: "Click any component in the simulation above to inspect its full cryptographic dossier.",
    },
  },
  ch2: {
    eyebrow: "Chapter 2 · Empirical Scaling (2,919 Cloud Jobs)",
    title: "Why a smaller circuit can lose more signal",
    lead:
      "Compare circuits on IBM Fez, then see how much success a random guess would explain.",
    raceTitle: "Which circuit had the highest success rate?",
    racePrompt: "Pick a circuit or reveal the measurements directly.",
    raceReveal: "Show results",
    raceCorrect: "You picked the highest score.",
    raceSurprise: "GHZ led at 81.8%. Grover used fewer qubits but about 27 times as many two-qubit gates.",
    raceLaneMeta: {
      qubits: "qubits",
      gates: "2Q gates",
      depth: "depth",
      success: "measured success",
    },
    floorTitle: "How much success comes from chance?",
    floorLead:
      "In this three-qubit phase estimation test, 3 of 4 outcomes count as hits. Guessing alone averages 75%. The dots show rounded proportions.",
    floorToggleRaw: "Showing Raw Success (96.0%)",
    floorToggleAdj: "83.9% chance-corrected in the paper",
    floorBtnPeel: "Remove the guessing baseline",
    floorBtnRestore: "Restore all dots",
    floorLegendChance: "75 expected hits by chance",
    floorLegendGain: "21 hits above chance",
    floorLegendMiss: "4 misses",
    explorerTitle: "Explore the recorded runs",
    tabs: {
      stack: "IBM Order-Finding Stack (Fig. 2a)",
      providers: "Across Providers · QFT SR (Fig. 2b)",
      cohorts: "All 34 Backend–Workload Cohorts (Table 2)",
    },
    metricRaw: "Raw success (p̂)",
    metricAdj: "Chance-corrected (p̂_adj)",
    showBands: "Show observed job min–max envelopes",
    ionqCaveat:
      "IonQ Forte-1 ran 1 exploratory QFT job per width with 100 shots. The providers have different coverage, so these curves cannot establish a ranking.",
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
    title: "Can Shor’s circuit beat random guessing?",
    lead:
      "In 209 IBM jobs, the short circuit for base 4 beat guessing. Bases 2 and 7 stayed near chance. A hit means finding the length of a repeating pattern in one measurement.",
    rangeTitle: "Why change the base?",
    baseLabel: "Choose a base",
    registerLabel: "Counting qubits (M)",
    backendLabel: "Show results for",
    blindfoldCard: "Random guessing",
    hardwareCard: "Measured success",
    signalCard: "Normalized signal",
    t1MagnetTitle: "Why can signal dip below 0%?",
    t1MagnetDesc:
      "One possible reason is that qubits relax toward zero. A result of all zeros fails the order test.",
    smolinNote:
      "Base 4 uses a short circuit. Its result alone cannot tell us how the longer order-4 circuits will perform.",
    controlTitle: "How much do execution settings matter?",
    switchTwirling: "Gate twirling",
    switchDd: "Dynamical decoupling (DD)",
    on: "On",
    off: "Off",
    settings: { twdd: "Both on", tw: "Twirl only", dd: "DD only", none: "Both off" },
    observations: {
      twdd: "The original settings put the mean close to guessing. Try switching off gate twirling.",
      tw: "With twirling alone, the mean rose above guessing but stayed below DD alone.",
      dd: "DD alone came close to the highest mean. Its range overlapped the range with both settings off.",
      none: "This was the highest mean in this batch. DD alone came close.",
    },
    samplerNote: "Turning on twirling also changed how IBM sampled the circuit, so this test cannot isolate the effect of twirling alone.",
    methodsTitle: "What the settings do and how to read the ranges",
    twirlingInfo: "Randomizes how gates are applied while preserving the intended computation, to reduce systematic errors.",
    ddInfo: "Adds pulses while qubits are idle to protect their state.",
    controlScope: "One batch on IBM Kingston with the same circuit and qubit layout. Each job used 1,024 shots. Test the settings again for a different circuit or chip.",
  },
  ch4: {
    eyebrow: "Chapter 4 · Context Beyond Our Runs",
    title: "What does it take to scale up?",
    lead:
      "Separate time in a queue from time on a chip. Then compare our measurements with larger experiments and estimates.",
    partATitle: "1 · Where did nine minutes go?",
    partALead:
      "The median IBM queue wait was 526.4 seconds. Zoom in to see the fraction spent executing the circuit.",
    zoomOutBtn: "Full turnaround",
    zoomInBtn: "Inspect the 4.92 s active window",
    ibmTotalSummary:
      "4,582.0 s total IBM reported QPU usage across 2,289 RU-logged jobs (median 1.972 s/job; 0.270 s circuit exec + ~1.70 s provider overhead) + 816 whole s across 404 older ibm_fez jobs.",
    braketSeparateNote:
      "Reported separately (not comparable to isolated IBM QPU usage): Amazon Braket timestamps combine queueing, compilation, and execution.",
    partBTitle: "2 · What made larger experiments possible?",
    partBLead:
      "Choose a study to see what the researchers measured and what limits the comparison.",
    filterAll: "All",
    xrayOpen: "Show study details",
    xrayClose: "Hide details",
    preprintBadge: "Preprint",
    xrayHiddenLabel: "How it worked",
    xrayGapLabel: "What remains open",
    partCTitle: "3 · From measurements to estimates",
    partCLead:
      "Blue bars show the circuits we ran. Orange bars show conditional resource estimates for error-corrected machines.",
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
    title: "When would your team need to migrate?",
    lead:
      "Choose an example and adjust the years. The horizon is a scenario you set. The hardware tests cannot predict when it will arrive.",
    presetLabel: "1 · Choose a scenario",
    sliderX: "Keep data private (X)",
    sliderY: "Complete migration (Y)",
    sliderZ: "Hypothetical horizon (Z)",
    yearsUnit: "yr",
    defensesHeading: "2 · Try measures · illustrative assumptions",
    defenses: [
      {
        key: "hybridTlsM1",
        badge: "M1 · RFC 10024",
        label: "Hybrid TLS for new traffic",
        effect: "Assume a one-year rollout for transport.",
      },
      {
        key: "rewrapArchivesM2M5",
        badge: "M2 / M5 · FIPS 203",
        label: "Rewrap archive keys",
        effect: "Model archives at 40% of X plus rollout time.",
      },
      {
        key: "stagePkiSigningM3M4",
        badge: "M3 / M4 · FIPS 204/205",
        label: "Stage certificate and signing upgrades",
        effect: "Assume rollout takes 65% of Y.",
      },
      {
        key: "auditSymmetricM6M8",
        badge: "M6–M8",
        label: "Audit encryption and dependencies",
        effect: "Updates module status only.",
      },
    ],
    verdictAtRisk: "of overlap",
    verdictSafe: "No overlap in this scenario",
    overlapDesc: "years of overlap where X + Y exceeds tested Z",
    boardTitle: "Module status",
    boardStates: {
      exposed: "Capture Exposed",
      bottleneck: "Rollout Bottleneck",
      mitigated: "Defense Active",
      review: "Verify & Monitor",
    },
    sweepTitle: "3 · Compare other horizons",
    sweepBaseline: "Baseline",
    sweepWithDefenses: "Your plan",
    sweepSafe: "No overlap",
    sweepRisk: "Overlap",
    copyBrief: "Copy brief",
    copiedBrief: "Copied to clipboard!",
    disclaimer:
      "These examples test assumptions about timing. The 2,919 hardware runs measure circuit performance only.",
  },
  ch6: {
    eyebrow: "Chapter 6 · Scientific Honesty & Reproducibility",
    title: "What did the experiments establish?",
    lead:
      "Review the limits of the study, check a calculation or trace a result to its source.",
    supportedTitle: "What we measured",
    notClaimedTitle: "What the data cannot tell us",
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
    formulaTitle: "Check a calculation",
    formulaLead: "Choose an example to compare its measured success with the guessing baseline.",
    provenanceTitle: "Hardware Cohort, Software Stack & SHA-256 Provenance",
    provenanceToggleShow: "Expand Tables 7–8 & SHA-256 Checksums",
    provenanceToggleHide: "Collapse Provenance Details",
    cohortHeading: "Table 7 · Frozen Hardware Corpus (Oct 29 – Dec 6, 2026)",
    softwareHeading: "Table 8 · Recorded Execution Software",
    shaHeading: "Frozen Input Dataset SHA-256 Checksums",
    footerNote:
      "Explore the paper, its data or the related QAQS thesis dashboard.",
  },
};

export type Dictionary = typeof en;
