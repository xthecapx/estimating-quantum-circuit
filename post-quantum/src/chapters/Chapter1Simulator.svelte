<script lang="ts">
  import { onDestroy, onMount } from "svelte";
  import { motion } from "../lib/ui/motion.svelte";
  import { SECURITY_MODULES } from "../lib/data/curated";
  import { PUBLICATION } from "../lib/data/publication";
  import type { Lang, ModuleId, SecurityModule } from "../lib/data/types";
  import { dict, pick } from "../lib/i18n";

  interface Props {
    lang: Lang;
    selectedModule: ModuleId;
    onSelectModule: (id: ModuleId) => void;
  }

  let { lang, selectedModule, onSelectModule }: Props = $props();
  const t = $derived(dict(lang));

  /**
   * Unified 9-step simulation timeline (indices 0..8):
   *   Phase 1 (Everyday Traffic): 0 -> 1 -> 2 -> 3  (auto-play pauses cleanly at end of step 3!)
   *   Phase 2 (Reveal M1-M8):     4                 (pauses for inspection)
   *   Phase 3 (Quantum Threats):  5 -> 6 -> 7       (auto-play pauses cleanly at end of step 7!)
   *   Phase 4 (PQC Shields):      8                 (Finished -> Replay)
   */
  const TOTAL_STEPS = 9;
  const STEP_MS = 3200; // Full beat duration during auto-play (transit + calm arrival hold)
  const TRANSIT_MS = 1600; // Single-step packet glide duration when stepping manually

  let step = $state(0);
  let autoPlay = $state(false);
  let progress = $state(0); // 0..1 continuous timeline within active step
  let playStopStep = $state(3); // Phase boundary where auto-play pauses so reader can digest

  const phase = $derived<1 | 2 | 3 | 4>(
    step <= 3 ? 1 : step === 4 ? 2 : step <= 7 ? 3 : 4,
  );
  const modulesRevealed = $derived(step >= 4);
  const threatMode = $derived<"none" | "hndl" | "shor" | "grover">(
    step === 5 ? "hndl" : step === 6 ? "shor" : step === 7 ? "grover" : step === 8 ? "hndl" : "none",
  );
  const pqcShields = $derived(step === 8);
  const isFinished = $derived(step === TOTAL_STEPS - 1 && !autoPlay);

  const activeModule: SecurityModule = $derived(
    SECURITY_MODULES.find((m) => m.id === selectedModule) ?? SECURITY_MODULES[0],
  );

  // Smooth cubic ease-in-out with calm arrival settle (0..0.76 glide, 0.76..1.0 rest gently)
  function easedTransit(raw: number): number {
    const u = Math.max(0, Math.min(1, raw / 0.76));
    return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
  }

  // Soft fade-in at launch & soft fade-out right before handoff so packets never snap
  function packetOpacity(raw: number): number {
    if (raw < 0.08) return raw / 0.08;
    if (autoPlay && raw > 0.88 && step < playStopStep) return Math.max(0.15, (1 - raw) / 0.12);
    return 1;
  }

  let rafId: number | null = null;
  let lastTs = 0;
  let singleStepAnimating = false;

  function syncDossierForStep(s: number) {
    inspecting = false;
    const map: ModuleId[] = ["M1", "M8", "M6", "M2", "M1", "M1", "M3", "M6", "M1"];
    onSelectModule(map[s] ?? "M1");
  }

  function computeStopBoundary(fromStep: number): number {
    if (fromStep < 3) return 3; // Pause cleanly after 1 -> 2 -> 3 -> 4!
    if (fromStep === 3) return 7; // If user presses Play from Beat 4, run Reveal -> Threats and pause at Grover
    if (fromStep <= 6) return 7; // Pause cleanly after Threats (HNDL -> Shor -> Grover)
    return TOTAL_STEPS - 1; // Finish at PQC Shields
  }

  function tick(ts: number) {
    if (!lastTs) lastTs = ts;
    const dt = Math.min(100, Math.max(0, ts - lastTs));
    lastTs = ts;

    if (autoPlay) {
      const next = progress + dt / STEP_MS;
      if (next >= 1) {
        if (step < playStopStep) {
          step = step + 1;
          progress = 0;
          syncDossierForStep(step);
        } else {
          // Arrived cleanly at phase boundary (e.g. Beat 4) — pause automatically so reader stays oriented!
          progress = 0.82;
          autoPlay = false;
          rafId = null;
          lastTs = 0;
          return;
        }
      } else {
        progress = next;
      }
      rafId = requestAnimationFrame(tick);
      return;
    }

    if (singleStepAnimating) {
      const next = progress + dt / TRANSIT_MS;
      if (next >= 1) {
        progress = 0.82;
        singleStepAnimating = false;
        rafId = null;
        lastTs = 0;
        return;
      }
      progress = next;
      rafId = requestAnimationFrame(tick);
      return;
    }

    rafId = null;
    lastTs = 0;
  }

  function ensureClockRunning() {
    if (rafId === null && typeof requestAnimationFrame !== "undefined") {
      lastTs = 0;
      rafId = requestAnimationFrame(tick);
    }
  }

  function triggerSingleTransit() {
    if (motion.reduced) {
      singleStepAnimating = false;
      progress = 0.82;
      return;
    }
    progress = 0;
    singleStepAnimating = true;
    ensureClockRunning();
  }

  onMount(() => {
    triggerSingleTransit();
    return () => {
      if (rafId !== null) cancelAnimationFrame(rafId);
    };
  });

  onDestroy(() => {
    if (rafId !== null) cancelAnimationFrame(rafId);
  });

  function goToStep(target: number, startSingleAnim = true) {
    const clamped = Math.max(0, Math.min(TOTAL_STEPS - 1, target));
    autoPlay = false;
    step = clamped;
    syncDossierForStep(clamped);
    if (startSingleAnim) {
      triggerSingleTransit();
    } else {
      progress = 0.82;
    }
  }

  function nextStep() {
    if (step < TOTAL_STEPS - 1) {
      goToStep(step + 1, true);
    } else {
      replaySimulation();
    }
  }

  function prevStep() {
    if (step > 0) {
      goToStep(step - 1, true);
    }
  }

  function toggleAutoPlay() {
    if (autoPlay) {
      autoPlay = false;
      singleStepAnimating = false;
      return;
    }
    if (inspecting) syncDossierForStep(step);
    if (step >= TOTAL_STEPS - 1) {
      step = 0;
      syncDossierForStep(0);
    } else if (step === 3 || step === 7) {
      // Pressing Play right after a phase pause smoothly steps into the next phase
      step = step + 1;
      syncDossierForStep(step);
    }
    playStopStep = computeStopBoundary(step);
    progress = 0;
    singleStepAnimating = false;
    autoPlay = true;
    ensureClockRunning();
  }

  function replaySimulation() {
    step = 0;
    playStopStep = 3; // Replay Phase 1 (1 -> 2 -> 3 -> 4) then pause cleanly
    progress = 0;
    singleStepAnimating = false;
    autoPlay = true;
    syncDossierForStep(0);
    ensureClockRunning();
  }

  // Contextual label on the primary forward FAB so user always knows what clicking it does
  const nextFabLabel = $derived.by(() => {
    if (step === 3) return `${t.ch1.fab.revealMap} →`;
    if (step === 4) return `${t.ch1.fab.simulateThreats} →`;
    if (step === 7) return `${t.ch1.fab.enableShields} →`;
    return `${t.ch1.fab.next} →`;
  });

  function modById(id: ModuleId): SecurityModule {
    return SECURITY_MODULES.find((m) => m.id === id) as SecurityModule;
  }

  function splitTwoLines(text: string, maxChars = 17): [string, string] {
    if (text.length <= maxChars) return [text, ""];
    const words = text.split(" ");
    let line1 = "";
    let line2 = "";
    for (const w of words) {
      if (!line1) {
        line1 = w;
      } else if ((line1 + " " + w).length <= maxChars && !line2) {
        line1 += " " + w;
      } else {
        line2 = line2 ? line2 + " " + w : w;
      }
    }
    return [line1, line2];
  }

  function lerp(a: number, b: number, u: number): number {
    return a + (b - a) * u;
  }

  function quadPoint(x0: number, y0: number, cx: number, cy: number, x1: number, y1: number, u: number) {
    const inv = 1 - u;
    return {
      x: inv * inv * x0 + 2 * inv * u * cx + u * u * x1,
      y: inv * inv * y0 + 2 * inv * u * cy + u * u * y1,
    };
  }

  function nodeTone(id: ModuleId): "neutral" | "capture" | "trust" | "review" | "shielded" | "danger" | "grover" {
    const m = modById(id);
    if (pqcShields) return "shielded";
    if (threatMode === "hndl") {
      if (id === "M1" || id === "M2" || id === "M5") return "danger";
      if (id === "M6") return "capture";
      return "neutral";
    }
    if (threatMode === "shor") {
      if (id === "M1" || id === "M2" || id === "M5") return "danger";
      if (id === "M3" || id === "M4") return "trust";
      if (id === "M6" || id === "M8") return "capture";
      return "neutral";
    }
    if (threatMode === "grover") {
      if (id === "M6" || id === "M7" || id === "M8") return "grover";
      return "neutral";
    }
    if (!modulesRevealed) return "neutral";
    return m.category;
  }

  function isStepActiveNode(ids: ModuleId[]): boolean {
    if (step >= 4) return true;
    const beatMap: ModuleId[][] = [
      ["M1", "M3"],
      ["M1", "M7", "M8"],
      ["M8", "M6", "M5"],
      ["M6", "M5", "M2", "M4"],
    ];
    return beatMap[step].some((b) => ids.includes(b));
  }

  const currentNarrative = $derived.by(() => {
    if (step <= 3) {
      return {
        tag: `${lang === "es" ? "Paso" : "Step"} ${step + 1} / ${TOTAL_STEPS}`,
        title: t.ch1.beats[step].title,
        desc: t.ch1.beats[step].desc,
      };
    }
    if (step === 4) {
      return {
        tag: `${lang === "es" ? "Paso" : "Step"} 5 / ${TOTAL_STEPS}`,
        title: lang === "es" ? "Ocho componentes, un sistema" : "Eight components, one system",
        desc:
          lang === "es"
            ? "Selecciona un módulo de M1 a M8 para ver cómo protege la solicitud."
            : "Select M1–M8 to see how each component protects the request.",
      };
    }
    if (step === 5) {
      return {
        tag: `${lang === "es" ? "Paso" : "Step"} 6 / ${TOTAL_STEPS}`,
        title: `👁️ ${t.ch1.threatModes.hndl.label}`,
        desc: t.ch1.threatModes.hndl.desc,
      };
    }
    if (step === 6) {
      return {
        tag: `${lang === "es" ? "Paso" : "Step"} 7 / ${TOTAL_STEPS}`,
        title: `⚡ ${t.ch1.threatModes.shor.label}`,
        desc: t.ch1.threatModes.shor.desc,
      };
    }
    if (step === 7) {
      return {
        tag: `${lang === "es" ? "Paso" : "Step"} 8 / ${TOTAL_STEPS}`,
        title: `🔦 ${t.ch1.threatModes.grover.label}`,
        desc: t.ch1.threatModes.grover.desc,
      };
    }
    return {
      tag: `${lang === "es" ? "Paso" : "Step"} 9 / ${TOTAL_STEPS}`,
      title: lang === "es" ? "🛡️ Escudos post-cuánticos activos" : "🛡️ Post-Quantum Shields Active",
      desc: t.ch1.pqcActiveNote,
    };
  });

  const stations: Array<{
    id: ModuleId;
    x: number;
    y: number;
    w: number;
    h: number;
    icon: string;
  }> = [
    { id: "M1", x: 168, y: 148, w: 194, h: 86, icon: "🔒" },
    { id: "M8", x: 398, y: 148, w: 194, h: 86, icon: "🎟️" },
    { id: "M6", x: 628, y: 148, w: 194, h: 86, icon: "🗄️" },
    { id: "M2", x: 858, y: 148, w: 198, h: 86, icon: "📦" },
    { id: "M3", x: 168, y: 338, w: 194, h: 86, icon: "🪪" },
    { id: "M7", x: 398, y: 338, w: 194, h: 86, icon: "#️⃣" },
    { id: "M5", x: 628, y: 338, w: 194, h: 86, icon: "🗝️" },
    { id: "M4", x: 858, y: 338, w: 198, h: 86, icon: "🔏" },
  ];

  let viewport: HTMLDivElement;
  let mapWidth = $state(0);
  let inspecting = $state(false);

  function inspect(id: ModuleId) {
    autoPlay = false;
    singleStepAnimating = false;
    inspecting = true;
    onSelectModule(id);
  }

  // Pan only the diagram. Readers can still drag freely between steps.
  $effect(() => {
    const station = stations.find(s => s.id === selectedModule);
    if (!viewport || !station || !mapWidth) return;
    const svg = viewport.querySelector("svg");
    if (!svg) return;
    const center = (station.x + station.w / 2) * svg.clientWidth / 1080;
    viewport.scrollTo({
      left: step === 0 && !inspecting ? 0 : center - mapWidth / 2 + 8,
      behavior: motion.reduced ? "instant" : "smooth",
    });
  });

  const eased = $derived(easedTransit(progress));
  const pktAlpha = $derived(packetOpacity(progress));

  const beatPackets = $derived.by(() => {
    const u = eased;
    if (step > 4) return [];
    if (step === 0) {
      return [
        { x: 265, y: lerp(332, 240, u), label: "Cert", color: "#b57410" },
        { x: lerp(128, 170, u), y: 191, label: "TLS", color: "#0072b2" },
      ];
    }
    if (step === 1) {
      return [
        { x: 495, y: lerp(332, 240, u), label: "Hash", color: "#087363" },
        { x: lerp(364, 400, u), y: 191, label: "Token", color: "#0072b2" },
      ];
    }
    if (step === 2) {
      return [
        { x: 725, y: lerp(332, 240, u), label: lang === "es" ? "Clave" : "Wrap", color: "#b57410" },
        { x: lerp(594, 630, u), y: 191, label: "AES", color: "#087363" },
      ];
    }
    if (step === 3) {
      const wrapPt = quadPoint(775, 336, 845, 286, 918, 240, u);
      return [
        { x: lerp(824, 860, u), y: 191, label: lang === "es" ? "15a" : "15yr", color: "#c44d16" },
        { x: wrapPt.x, y: wrapPt.y, label: "RSA", color: "#b57410" },
        { x: 957, y: lerp(332, 240, u), label: lang === "es" ? "Firma" : "Sign", color: "#b57410" },
      ];
    }
    return [{ x: lerp(136, 854, u), y: 191, label: "M1→M2", color: "#087363" }];
  });

  const hndlPkt1 = $derived(quadPoint(265, 146, 330, 64, 480, 56, eased));
  const hndlPkt2 = $derived(quadPoint(955, 146, 855, 64, 620, 56, eased));
  const groverScanY = $derived(lerp(144, 424, eased));
</script>

<section id="ch1" class="chapter">
  <div class="chapter-sticky-bar">
    <div class="sticky-inner">
      <div class="sticky-left">
        <span class="sticky-num mono">{t.nav.chapters[1].num}</span>
        <span class="sticky-title">{t.nav.chapters[1].title}</span>
      </div>
      <a class="paper-ref-pill mono" href={PUBLICATION.pdfPath} target="_blank" rel="noreferrer">
        📄 {t.nav.paperBadgePrefix} {t.nav.chapters[1].paperRef} ↗
      </a>
    </div>
  </div>
  <div class="chapter-body">
  <span class="eyebrow">{t.ch1.eyebrow}</span>
  <h2 class="chapter-title">{t.ch1.title}</h2>
  <p class="chapter-lead">{t.ch1.lead}</p>

  <div class="panel sim-panel">
    <!-- Single Unified Phase Jump Bar (fixed height) -->
    <div class="phase-bar" role="tablist" aria-label={lang === "es" ? "Fases de la simulación" : "Simulation phases"}>
      <button type="button" role="tab" aria-selected={phase === 1} class="phase-btn" class:active={phase === 1} onclick={() => goToStep(0)}>
        {t.ch1.stageButtons.stage1}
      </button>
      <button type="button" role="tab" aria-selected={phase === 2} class="phase-btn" class:active={phase === 2} onclick={() => goToStep(4)}>
        {t.ch1.stageButtons.stage2}
      </button>
      <button type="button" role="tab" aria-selected={phase === 3} class="phase-btn threat" class:active={phase === 3} onclick={() => goToStep(5)}>
        {t.ch1.stageButtons.stage3}
      </button>
      <button type="button" role="tab" aria-selected={phase === 4} class="phase-btn shield" class:active={phase === 4} onclick={() => goToStep(8)}>
        {t.ch1.stageButtons.stage4}
      </button>
    </div>

    <!-- Fixed-Height Narrative Bar (ZERO layout jump across all 9 steps!) -->
    <div class="narrative-bar">
      <div class="narrative-top">
        <span class="badge" class:capture={phase === 3} class:review={phase !== 3}>{currentNarrative.tag}</span>
        <div class="step-dots" role="group" aria-label={lang === "es" ? "Pasos" : "Steps"}>
          {#each Array.from({ length: TOTAL_STEPS }) as _, idx}
            <button
              type="button"
              class="step-dot"
              class:done={idx < step}
              class:current={idx === step}
              aria-label={ (lang === "es" ? "Paso " : "Step ") + (idx + 1) }
              aria-current={idx === step ? "step" : undefined}
              onclick={() => goToStep(idx)}
            ></button>
          {/each}
        </div>
      </div>

      <div class="narrative-body" aria-live="polite">
        <strong>{currentNarrative.title}</strong>
        <p>{currentNarrative.desc}</p>
      </div>

      <div class="sim-progress-track" aria-hidden="true">
        <div
          class="sim-progress-fill"
          style="width: {((step + (autoPlay ? progress : 1)) / TOTAL_STEPS) * 100}%"
        ></div>
      </div>
    </div>

    <!-- Live Canvas Container with Bottom-Right Floating Action Bar (FAB) -->
    <div class="canvas-stage">
      <div class="svg-wrap" bind:this={viewport} bind:clientWidth={mapWidth}>
        <svg
          viewBox="0 0 1080 490"
          class="comm-svg"
          role="group"
          aria-label={lang === "es"
            ? "Simulación interactiva de comunicación en software en producción y amenazas cuánticas M1 a M8"
            : "Interactive production software communication and quantum threat simulation M1 through M8"}
        >
          <defs>
            <marker id="arr-solid" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
              <path d="M 0 1 L 10 5 L 0 9 z" fill="#3a5952" />
            </marker>
            <marker id="arr-dash" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
              <path d="M 0 1 L 10 5 L 0 9 z" fill="#738b84" />
            </marker>
            <marker id="arr-red" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
              <path d="M 0 1 L 10 5 L 0 9 z" fill="#c44d16" />
            </marker>
            <marker id="arr-teal" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
              <path d="M 0 1 L 10 5 L 0 9 z" fill="#087363" />
            </marker>
          </defs>

          <!-- Lane Labels -->
          <text x="20" y="124" class="lane-label">
            {lang === "es" ? "FLUJO DE DATOS EN EJECUCIÓN (FLECHAS SÓLIDAS)" : "RUNTIME DATA & REQUEST PATH (SOLID ARROWS)"}
          </text>
          <text x="20" y="316" class="lane-label">
            {lang === "es" ? "CONFIANZA Y CICLO DE CLAVES (FLECHAS PUNTEADAS)" : "TRUST & KEY LIFECYCLE INFRASTRUCTURE (DASHED ARROWS)"}
          </text>

          <!-- User / Client Device -->
          <g transform="translate(18, 156)">
            <rect width="108" height="70" rx="12" fill="#0f172a" stroke="#1e293b" stroke-width="1.5" />
            <text x="54" y="31" text-anchor="middle" fill="#ffffff" font-size="20">💻</text>
            <text x="54" y="54" text-anchor="middle" fill="#f8fafc" font-size="12" font-weight="700">
              {lang === "es" ? "Usuario / API" : "User / API"}
            </text>
          </g>

          <!-- Runtime horizontal pipes -->
          <line x1="126" y1="191" x2="165" y2="191" class="pipe-solid" class:pipe-active={step === 0 || step === 4} marker-end="url(#arr-solid)" />
          <line x1="362" y1="191" x2="395" y2="191" class="pipe-solid" class:pipe-active={step === 1 || step === 4} marker-end="url(#arr-solid)" />
          <line x1="592" y1="191" x2="625" y2="191" class="pipe-solid" class:pipe-active={step === 2 || step === 4} marker-end="url(#arr-solid)" />
          <line x1="822" y1="191" x2="855" y2="191" class="pipe-solid" class:pipe-active={step === 3 || step === 4} marker-end="url(#arr-solid)" />

          <!-- Supporting trust & key lifecycle dashed arrows -->
          <path d="M 265 336 L 265 238" class="pipe-dash" class:pipe-active-dash={isStepActiveNode(["M3", "M1"])} marker-end="url(#arr-dash)" />
          <path d="M 326 336 Q 395 288 455 238" class="pipe-dash" class:pipe-active-dash={threatMode === "shor" || threatMode === "grover"} marker-end="url(#arr-dash)" />
          <path d="M 495 336 L 495 238" class="pipe-dash" class:pipe-active-dash={isStepActiveNode(["M7", "M8"])} marker-end="url(#arr-dash)" />
          <path
            d="M 725 336 L 725 238"
            class="pipe-dash"
            class:pipe-inherited={!pqcShields && (threatMode === "hndl" || threatMode === "shor" || threatMode === "grover")}
            class:pipe-active-dash={isStepActiveNode(["M5", "M6"])}
            marker-end={!pqcShields && (threatMode === "hndl" || threatMode === "shor") ? "url(#arr-red)" : "url(#arr-dash)"}
          />
          <path
            d="M 775 336 Q 845 286 918 238"
            class="pipe-dash"
            class:pipe-inherited={!pqcShields && (threatMode === "hndl" || threatMode === "shor")}
            class:pipe-active-dash={isStepActiveNode(["M5", "M2"])}
            marker-end={!pqcShields && (threatMode === "hndl" || threatMode === "shor") ? "url(#arr-red)" : "url(#arr-dash)"}
          />
          <path d="M 957 336 L 957 238" class="pipe-dash" class:pipe-active-dash={isStepActiveNode(["M4"])} marker-end="url(#arr-dash)" />

          <!-- Smooth opacity-transitioned Threat Overlays (no jarring jumps!) -->
          <g class="fade-layer" class:visible={threatMode === "hndl"}>
            <path
              d="M 265 146 Q 330 64 480 56"
              fill="none"
              stroke={pqcShields ? "#087363" : "#c44d16"}
              stroke-width="2.6"
              stroke-dasharray="7 5"
              marker-end={pqcShields ? "url(#arr-teal)" : "url(#arr-red)"}
            />
            <path
              d="M 955 146 Q 855 64 620 56"
              fill="none"
              stroke={pqcShields ? "#087363" : "#c44d16"}
              stroke-width="2.6"
              stroke-dasharray="7 5"
              marker-end={pqcShields ? "url(#arr-teal)" : "url(#arr-red)"}
            />

            <g transform="translate({hndlPkt1.x}, {hndlPkt1.y})" opacity={pktAlpha}>
              <circle r="11" fill={pqcShields ? "#087363" : "#c44d16"} />
              <text y="4" text-anchor="middle" font-size="10" fill="#ffffff">{pqcShields ? "🛡️" : "🔑"}</text>
            </g>
            <g transform="translate({hndlPkt2.x}, {hndlPkt2.y})" opacity={pktAlpha}>
              <circle r="11" fill={pqcShields ? "#087363" : "#c44d16"} />
              <text y="4" text-anchor="middle" font-size="10" fill="#ffffff">{pqcShields ? "🛡️" : "🗝️"}</text>
            </g>

            <rect
              x="270"
              y="14"
              width="540"
              height="68"
              rx="12"
              fill={pqcShields ? "#e3f2ee" : "#fdefe8"}
              stroke={pqcShields ? "#087363" : "#c44d16"}
              stroke-width="2"
            />
            <text x="540" y="39" text-anchor="middle" font-size="13.5" font-weight="800" fill={pqcShields ? "#087363" : "#9c3309"}>
              {pqcShields
                ? lang === "es"
                  ? "🛡️ Captura pasiva neutralizada (ML-KEM + Envoltorio PQC)"
                  : "🛡️ Passive Wiretap Neutralized (ML-KEM + PQC Wrapping)"
                : lang === "es"
                  ? "👁️ Bóveda del atacante (Esperando un QPU tolerante a fallos)"
                  : "👁️ Attacker's Recorded Vault (Waiting for a Future QPU)"}
            </text>
            <text x="540" y="61" text-anchor="middle" font-size="11.5" fill="#4b655f">
              {pqcShields
                ? lang === "es"
                  ? "El tráfico grabado y las nuevas claves envueltas quedan ilegibles"
                  : "Recorded handshakes and newly wrapped archive keys stay sealed"
                : lang === "es"
                  ? "Copia handshakes TLS (M1) y claves envueltas RSA/ECC (M2, M5)"
                  : "Copies M1 TLS handshakes and exfiltrated M2/M5 RSA key wrappers"}
            </text>

            <rect x="185" y="438" width="160" height="28" rx="14" fill="#e3f2ee" stroke="#087363" stroke-width="1.4" />
            <text x="265" y="456" text-anchor="middle" font-size="11" font-weight="700" fill="#087363">
              {lang === "es" ? "✓ No es retroactivo" : "✓ Not retroactively forged"}
            </text>
            <rect x="875" y="438" width="164" height="28" rx="14" fill="#e3f2ee" stroke="#087363" stroke-width="1.4" />
            <text x="957" y="456" text-anchor="middle" font-size="11" font-weight="700" fill="#087363">
              {lang === "es" ? "✓ Rara captura pasiva" : "✓ Rarely captured passively"}
            </text>
          </g>

          <g class="fade-layer" class:visible={threatMode === "shor"}>
            <rect x="240" y="14" width="600" height="68" rx="12" fill="#feeceb" stroke="#b42318" stroke-width="2" />
            <text x="540" y="39" text-anchor="middle" font-size="13.5" font-weight="800" fill="#b42318">
              {lang === "es"
                ? "⚡ Onda de Shor: rompe cerraduras RSA / ECC en M1–M5"
                : "⚡ Shor Period-Finding Wave: Breaks RSA / ECC Across M1–M5"}
            </text>
            <text x="540" y="61" text-anchor="middle" font-size="11.5" fill="#4b655f">
              {lang === "es"
                ? "Descifra claves en M1/M2/M5 · Falsifica certificados M3 y firmware M4"
                : "Breaks keys in M1/M2/M5 · Enables active forgery of M3 certs & M4 firmware"}
            </text>
            <path d="M 380 82 Q 300 108 265 144" fill="none" stroke="#b42318" stroke-width="2.4" stroke-dasharray="6 4" marker-end="url(#arr-red)" />
            <path d="M 700 82 Q 860 105 955 144" fill="none" stroke="#b42318" stroke-width="2.4" stroke-dasharray="6 4" marker-end="url(#arr-red)" />
            <path d="M 540 82 Q 660 220 725 334" fill="none" stroke="#b42318" stroke-width="2.1" stroke-dasharray="6 4" opacity="0.7" marker-end="url(#arr-red)" />
            <text x="738" y="294" font-size="10.5" font-weight="800" fill="#c44d16">
              {lang === "es" ? "↑ Riesgo heredado" : "↑ Inherited risk"}
            </text>
          </g>

          <g class="fade-layer" class:visible={threatMode === "grover"}>
            <rect x="240" y="14" width="600" height="68" rx="12" fill="#f7ebf2" stroke="#9e4770" stroke-width="2" />
            <text x="540" y="39" text-anchor="middle" font-size="13.5" font-weight="800" fill="#7c2851">
              {lang === "es"
                ? "🔦 Haz de Grover: búsqueda cuadrática frente al muro de 256 bits"
                : "🔦 Grover Search Beam: Quadratic Speedup vs. 256-Bit Wall"}
            </text>
            <text x="540" y="61" text-anchor="middle" font-size="11.5" fill="#4b655f">
              {lang === "es"
                ? "M6/M7/M8 conservan amplio margen, pero vigila envoltorios M5 y transporte M1"
                : "M6/M7/M8 hold wide symmetric margins — still check upstream M5/M1/M3 links"}
            </text>
            <rect x="386" y={groverScanY} width="448" height="10" rx="5" fill="#cc79a7" opacity="0.3" />
            <rect x="388" y="138" width="444" height="300" rx="16" fill="none" stroke="#9e4770" stroke-width="2.2" stroke-dasharray="8 6" opacity="0.65" />
            <rect x="480" y="446" width="260" height="26" rx="13" fill="#f7ebf2" stroke="#9e4770" stroke-width="1.4" />
            <text x="610" y="463" text-anchor="middle" font-size="11" font-weight="800" fill="#7c2851">
              {lang === "es" ? "🧱 Muro simétrico AES-256 / SHA-256" : "🧱 AES-256 / SHA-256 Symmetric Wall"}
            </text>
          </g>

          <!-- 8 Interactive Stations -->
          {#each stations as st}
            {@const mod = modById(st.id)}
            {@const tone = nodeTone(st.id)}
            {@const isSelected = selectedModule === st.id}
            {@const beatLit = isStepActiveNode([st.id])}
            {@const displayLabel = modulesRevealed ? pick(mod.formalName, lang) : pick(mod.everydayName, lang)}
            {@const [line1, line2] = splitTwoLines(displayLabel, 17)}
            {@const subText =
              threatMode === "hndl" && !pqcShields && (st.id === "M1" || st.id === "M2" || st.id === "M5")
                ? lang === "es"
                  ? "⚠ Claves capturables hoy"
                  : "⚠ Keys capturable today"
                : threatMode === "hndl" && !pqcShields && st.id === "M6"
                  ? lang === "es"
                    ? "↳ Hereda envoltorio M5"
                    : "↳ Inherits M5 wrapper"
                  : threatMode === "shor" && !pqcShields && (st.id === "M1" || st.id === "M2" || st.id === "M5")
                    ? lang === "es"
                      ? "🔓 Cerradura RSA/ECC rota"
                      : "🔓 RSA/ECC lock broken"
                    : threatMode === "shor" && !pqcShields && (st.id === "M3" || st.id === "M4")
                      ? lang === "es"
                        ? "⚠ Falsificación activa"
                        : "⚠ Active forgery risk"
                      : threatMode === "grover" && (st.id === "M6" || st.id === "M7" || st.id === "M8")
                        ? lang === "es"
                          ? "🧱 Búsqueda cuadrática"
                          : "🧱 Quadratic wall holds"
                        : pqcShields
                          ? lang === "es"
                            ? "🛡️ Protegido con PQC"
                            : "🛡️ PQC shield active"
                          : modulesRevealed
                            ? pick(mod.shortEverydayName, lang)
                            : lang === "es"
                              ? "Clic para inspeccionar"
                              : "Click to inspect"}

            <g
              class="station-node tone-{tone}"
              class:selected={isSelected}
              class:dimmed={step <= 3 && !beatLit && !isSelected}
              aria-pressed={isSelected}
              transform="translate({st.x}, {st.y})"
              role="button"
              tabindex="0"
              aria-label="{modulesRevealed ? `${mod.id}: ${pick(mod.formalName, lang)}` : pick(mod.everydayName, lang)}"
              onclick={() => inspect(st.id)}
              onkeydown={(e) => {
                if (e.key === "Enter" || e.key === " ") {
                  e.preventDefault();
                  inspect(st.id);
                }
              }}
            >
              {#if (tone === "danger" || (threatMode === "shor" && tone === "trust")) && !pqcShields}
                <rect x="-5" y="-5" width={st.w + 10} height={st.h + 10} rx="15" class="threat-halo anim-pulse" />
              {/if}

              <rect width={st.w} height={st.h} rx="12" class="station-box" />

              <g transform="translate(10, -11)" class="fade-layer" class:visible={modulesRevealed}>
                <rect width="36" height="21" rx="10" class="mod-pill" />
                <text x="18" y="14" text-anchor="middle" font-size="11" font-weight="800" fill="#ffffff">
                  {mod.id}
                </text>
              </g>

              {#if pqcShields}
                <text x={st.w - 18} y="20" text-anchor="middle" font-size="15">🛡️</text>
              {/if}

              <text x="14" y="34" font-size="18">{st.icon}</text>
              <text x="42" y={line2 ? 29 : 36} class="station-title">
                <tspan x="42" dy="0">{line1}</tspan>
                {#if line2}
                  <tspan x="42" dy="14.5">{line2}</tspan>
                {/if}
              </text>
              <text x="14" y="70" class="station-sub">{subText}</text>
            </g>
          {/each}

          <!-- Smooth Eased Live Packets -->
          {#each beatPackets as pkt}
            <g transform="translate({pkt.x}, {pkt.y})" opacity={pktAlpha} class="live-packet">
              <rect x="-24" y="-12" width="48" height="24" rx="12" fill={pkt.color} stroke="#ffffff" stroke-width="2" />
              <text y="4" text-anchor="middle" font-size="10.5" font-weight="800" fill="#ffffff">{pkt.label}</text>
            </g>
          {/each}
        </svg>
      </div>

      <div class="station-caption" aria-live="polite">
        <strong>{modulesRevealed ? selectedModule + " · " : ""}{pick(activeModule.everydayName, lang)}</strong>
        <span>{inspecting ? pick(activeModule.everydayRole, lang) : currentNarrative.title}</span>
      </div>
      <div class="sim-fab" role="group" aria-label={lang === "es" ? "Controles de la simulación" : "Simulation controls"}>
        {#if step > 0}
          <button
            type="button"
            class="fab-icon"
            aria-label={t.ch1.fab.prevAria}
            title={t.ch1.fab.prevAria}
            onclick={prevStep}
          >
            ←
          </button>
        {/if}

        <button
          type="button"
          class="fab-secondary"
          class:playing={autoPlay}
          onclick={toggleAutoPlay}
        >
          {autoPlay ? `⏸ ${t.ch1.fab.pause}` : `▶ ${t.ch1.fab.play}`}
        </button>

        {#if isFinished}
          <button type="button" class="fab-primary replay" onclick={replaySimulation}>
            ↺ {t.ch1.fab.replay}
          </button>
        {:else}
          <button type="button" class="fab-primary" onclick={nextStep}>
            {nextFabLabel}
          </button>
        {/if}
      </div>
    </div>

    <!-- Stable-Height Legend Strip (fades badges smoothly without layout jump) -->
    <div class="legend-row">
      <div class="legend-badges" class:visible={modulesRevealed} aria-hidden={!modulesRevealed}>
        <span class="badge capture">{t.ch1.legend.capture}</span>
        <span class="badge trust">{t.ch1.legend.trust}</span>
        <span class="badge review">{t.ch1.legend.review}</span>
      </div>
      <span class="legend-note">{t.ch1.legend.runtimePath} · {t.ch1.legend.trustPath}</span>
    </div>

    <!-- Envelope Zoom Micro-Visual (below canvas so canvas Y never jumps!) -->
    {#if step === 5 || step === 6 || step === 8}
      <div class="envelope-zoom" class:sealed={pqcShields}>
        <div>
          <h3 class="envelope-title">{t.ch1.envelopeZoomTitle}</h3>
          <p class="envelope-lead">{t.ch1.envelopeZoomLead}</p>
        </div>
        <div class="envelope-visual">
          <div class="env-outer" class:cracked={!pqcShields} class:protected={pqcShields}>
            <span class="env-label">
              {pqcShields ? `🛡️ ${t.ch1.envelopeOuterPqc}` : `🔓 ${t.ch1.envelopeOuterRsa}`}
            </span>
            <div class="env-inner">
              <span>🔐 {t.ch1.envelopeInnerAes}</span>
            </div>
          </div>
          <p class="env-verdict">
            {pqcShields ? `✓ ${t.ch1.envelopeVerdictSafe}` : `⚠ ${t.ch1.envelopeVerdictBroken}`}
          </p>
        </div>
      </div>
    {/if}
  </div>

  <!-- Interactive Module Dossier (Table 1 synchronized) -->
  <div class="panel dossier-panel">
    <div class="dossier-head">
      <div class="dossier-title-group">
        <span class="badge {activeModule.category}">
          {modulesRevealed ? activeModule.id : t.ch1.dossier.heading}
        </span>
        <h3>
          {modulesRevealed
            ? pick(activeModule.formalName, lang)
            : pick(activeModule.everydayName, lang)}
        </h3>
      </div>
      <div class="btn-row">
        {#each SECURITY_MODULES as m}
          <button
            type="button"
            class="btn btn-chip {m.category}"
            class:active={selectedModule === m.id} aria-pressed={selectedModule === m.id}
            onclick={() => inspect(m.id)}
          >
            {pick(m.shortEverydayName, lang)}{modulesRevealed ? " · " + m.id : ""}
          </button>
        {/each}
      </div>
    </div>

    <div class="dossier-grid">
      <div class="dossier-cell">
        <span class="cell-lbl">{t.ch1.dossier.everydayLabel}</span>
        <p>{pick(activeModule.everydayRole, lang)}</p>
      </div>
      <div class="dossier-cell">
        <span class="cell-lbl">{t.ch1.dossier.threatLabel}</span>
        <p>{pick(activeModule.quantumThreat, lang)}</p>
      </div>
      <div class="dossier-cell">
        <span class="cell-lbl">{t.ch1.dossier.retroLabel}</span>
        <p>{pick(activeModule.retroactiveCapture, lang)}</p>
      </div>
    </div>
    <details class="lab-details">
      <summary>{lang === "es" ? "Algoritmos, estándares y migración" : "Algorithms, standards and migration"}</summary>
      <div class="dossier-grid">
        <div class="dossier-cell">
          <span class="cell-lbl">{t.ch1.dossier.primitivesLabel}</span>
          <p class="mono">{activeModule.primitives}</p>
        </div>
        <div class="dossier-cell">
          <span class="cell-lbl">{t.ch1.dossier.priorityLabel} &amp; {t.ch1.dossier.standardLabel}</span>
          <p><strong>{pick(activeModule.migrationPriority, lang)}</strong> — {pick(activeModule.pqcTarget, lang)}</p>
        </div>
        <div class="dossier-cell">
          <span class="cell-lbl">{t.ch1.dossier.bottleneckLabel}</span>
          <p>{pick(activeModule.bottleneckNote, lang)}</p>
        </div>
      </div>
    </details>
  </div>
  </div>
</section>

<style>
  .phase-bar {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 8px;
    margin-bottom: 12px;
  }

  @media (max-width: 760px) {
    .phase-bar {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
  }

  .phase-btn {
    border: 1.5px solid var(--line-strong);
    background: var(--paper);
    color: var(--ink);
    border-radius: var(--radius-sm);
    padding: 9px 10px;
    font-weight: 700;
    font-size: 0.85rem;
    cursor: pointer;
    transition: background 180ms ease, border-color 180ms ease, color 180ms ease;
  }

  .phase-btn.active {
    background: var(--ink);
    border-color: var(--ink);
    color: #fff;
  }

  .phase-btn.threat.active {
    background: var(--capture);
    border-color: var(--capture);
    color: #fff;
  }

  .phase-btn.shield.active {
    background: var(--teal);
    border-color: var(--teal);
    color: #fff;
  }

  /* Locked consistent height so the simulation canvas underneath NEVER jumps */
  .narrative-bar {
    background: var(--surface-tint);
    border: 1px solid var(--line);
    border-radius: var(--radius-sm);
    padding: 13px 15px 11px;
    margin-bottom: 14px;
    min-height: 146px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 8px;
  }

  .narrative-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
  }

  .step-dots {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .step-dot {
    width: 10px;
    height: 10px;
    padding: 0;
    border-radius: 999px;
    border: 1.5px solid var(--line-strong);
    background: var(--surface);
    cursor: pointer;
    transition: width 200ms ease, background 200ms ease, border-color 200ms ease;
  }

  .step-dot.done {
    background: #87bdb0;
    border-color: var(--teal);
  }

  .step-dot.current {
    width: 24px;
    background: var(--teal);
    border-color: var(--teal);
  }

  .narrative-body {
    flex: 1;
  }

  .narrative-body strong {
    display: block;
    font-size: 0.98rem;
    color: var(--ink-strong);
    margin-bottom: 2px;
  }

  .narrative-body p {
    margin: 0;
    font-size: 0.89rem;
    color: var(--muted);
    max-width: 82ch;
    line-height: 1.45;
  }

  .sim-progress-track {
    height: 4px;
    background: #d5dfd7;
    border-radius: 999px;
    overflow: hidden;
  }

  .sim-progress-fill {
    height: 100%;
    background: var(--teal);
    border-radius: 999px;
    transition: width 160ms ease-out;
  }

  .canvas-stage {
    position: relative;
    border: 1px solid var(--line);
    border-radius: var(--radius-sm);
    background: #fbfcf9;
  }

  .svg-wrap {
    overflow-x: auto;
    padding: 8px;
  }

  .comm-svg {
    display: block;
    width: 100%;
    min-width: 780px;
    height: auto;
  }

  .fade-layer {
    opacity: 0;
    pointer-events: none;
    transition: opacity 320ms ease;
  }

  .fade-layer.visible {
    opacity: 1;
  }

  .station-caption {
    padding:12px 15px;
    padding-right:300px;
    border-top:1px solid var(--line);
    background:var(--surface);
    border-radius:0 0 8px 8px;
    min-height:78px;
    display:grid;
    align-content:center;
    font-size:.85rem;
    color:var(--muted);
  }
  .station-caption strong { color:var(--teal); }
  .sim-fab {
    position: absolute;
    right: 14px;
    bottom: 14px;
    z-index: 10;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px;
    border-radius: 999px;
    background: rgba(15, 23, 42, 0.95);
    backdrop-filter: blur(8px);
    box-shadow: 0 10px 26px rgba(15, 23, 42, 0.28);
    border: 1px solid rgba(148, 163, 184, 0.28);
  }

  .fab-icon,
  .fab-secondary,
  .fab-primary {
    border: 0;
    border-radius: 999px;
    font-size: 0.84rem;
    font-weight: 700;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 5px;
    white-space: nowrap;
    transition: transform 110ms ease, background 140ms ease;
  }

  .fab-icon:active,
  .fab-secondary:active,
  .fab-primary:active {
    transform: scale(0.96);
  }

  .fab-icon {
    width: 34px;
    height: 34px;
    background: rgba(255, 255, 255, 0.12);
    color: #f4f8f2;
  }

  .fab-icon:hover {
    background: rgba(255, 255, 255, 0.22);
  }

  .fab-secondary {
    padding: 8px 14px;
    background: rgba(255, 255, 255, 0.14);
    color: #f4f8f2;
  }

  .fab-secondary:hover {
    background: rgba(255, 255, 255, 0.24);
  }

  .fab-secondary.playing {
    background: #38bdf8;
    color: #0b1220;
  }

  .fab-primary {
    padding: 8px 16px;
    background: #2546d8;
    color: #ffffff;
  }

  .fab-primary:hover {
    background: #1d39b8;
  }

  .fab-primary.replay {
    background: #e69f00;
    color: #1f1400;
  }

  .fab-primary.replay:hover {
    background: #cf8f00;
  }

  .lane-label {
    font-size: 10.5px;
    font-weight: 800;
    letter-spacing: 0.08em;
    fill: #5f7770;
  }

  .pipe-solid {
    stroke: #46665e;
    stroke-width: 2.3;
    fill: none;
    transition: stroke 260ms ease, stroke-width 260ms ease;
  }

  .pipe-active {
    stroke: #0072b2;
    stroke-width: 3.4;
  }

  .pipe-dash {
    stroke: #869c95;
    stroke-width: 1.9;
    stroke-dasharray: 6 5;
    fill: none;
    transition: stroke 260ms ease, stroke-width 260ms ease;
  }

  .pipe-active-dash {
    stroke: #087363;
    stroke-width: 2.6;
  }

  .pipe-inherited {
    stroke: #c44d16;
    stroke-width: 2.8;
  }

  .station-node {
    cursor: pointer;
    transition: opacity 320ms ease;
  }

  .station-node:focus-visible .station-box { stroke:var(--teal); stroke-width:4; }
  .station-node.dimmed {
    opacity: 0.56;
  }

  .station-box {
    fill: #ffffff;
    stroke: #b5c6bc;
    stroke-width: 1.8;
    transition: fill 260ms ease, stroke 260ms ease, stroke-width 200ms ease;
  }

  .station-node:hover .station-box,
  .station-node.selected .station-box {
    stroke-width: 3;
  }

  .station-node.tone-capture .station-box {
    fill: #fdefe8;
    stroke: #c44d16;
  }

  .station-node.tone-trust .station-box {
    fill: #fdf5e4;
    stroke: #b57410;
  }

  .station-node.tone-review .station-box {
    fill: #e7f4f0;
    stroke: #087363;
  }

  .station-node.tone-danger .station-box {
    fill: #feeceb;
    stroke: #b42318;
    stroke-width: 2.6;
  }

  .station-node.tone-grover .station-box {
    fill: #f7ebf2;
    stroke: #9e4770;
    stroke-width: 2.6;
  }

  .station-node.tone-shielded .station-box {
    fill: #e3f2ee;
    stroke: #087363;
    stroke-width: 2.6;
  }

  .threat-halo {
    fill: none;
    stroke: #c44d16;
    stroke-width: 2.5;
  }

  .mod-pill {
    fill: #173631;
    transition: fill 260ms ease;
  }

  .station-node.tone-capture .mod-pill,
  .station-node.tone-danger .mod-pill {
    fill: #c44d16;
  }

  .station-node.tone-trust .mod-pill {
    fill: #b57410;
  }

  .station-node.tone-review .mod-pill,
  .station-node.tone-shielded .mod-pill {
    fill: #087363;
  }

  .station-node.tone-grover .mod-pill {
    fill: #9e4770;
  }

  .station-title {
    font-size: 12.2px;
    font-weight: 700;
    fill: #122925;
  }

  .station-sub {
    font-size: 10.5px;
    fill: #4f6861;
  }

  .live-packet {
    pointer-events: none;
  }

  .legend-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    min-height: 30px;
    margin-top: 12px;
  }

  .legend-badges {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    opacity: 0;
    transition: opacity 280ms ease;
  }

  .legend-badges.visible {
    opacity: 1;
  }

  .legend-note {
    font-size: 0.78rem;
    color: var(--muted);
    margin-left: auto;
  }

  .envelope-zoom {
    margin-top: 16px;
    background: var(--capture-soft);
    border: 1.5px solid #f0beaa;
    border-radius: var(--radius-sm);
    padding: 16px;
    display: grid;
    grid-template-columns: 1fr 1.25fr;
    gap: 16px;
    align-items: center;
    transition: background 280ms ease, border-color 280ms ease;
  }

  .envelope-zoom.sealed {
    background: var(--teal-soft);
    border-color: #a9d6ca;
  }

  @media (max-width: 760px) {
    .envelope-zoom {
      grid-template-columns: 1fr;
    }
  }

  .envelope-title {
    font-size: 1.05rem;
    margin-bottom: 6px;
  }

  .envelope-lead {
    margin: 0;
    font-size: 0.87rem;
    color: var(--muted);
  }

  .env-outer {
    border-radius: 11px;
    padding: 12px;
    border: 2px dashed var(--capture);
    background: #fff8f5;
    transition: border-color 260ms ease, background 260ms ease;
  }

  .env-outer.protected {
    border-style: solid;
    border-color: var(--teal);
    background: #f2faf7;
  }

  .env-label {
    display: block;
    font-size: 0.82rem;
    font-weight: 700;
    margin-bottom: 8px;
  }

  .env-inner {
    background: var(--ink);
    color: #f4f8f2;
    border-radius: 8px;
    padding: 10px 12px;
    font-size: 0.83rem;
    font-weight: 600;
  }

  .env-verdict {
    margin: 8px 0 0;
    font-size: 0.85rem;
    font-weight: 700;
    color: var(--ink-strong);
  }

  .dossier-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    flex-wrap: wrap;
    margin-bottom: 14px;
  }

  .dossier-title-group {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .dossier-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 12px;
  }

  @media (max-width: 860px) {
    .dossier-grid {
      grid-template-columns: 1fr;
    }
  }

  .dossier-cell {
    background: var(--paper);
    border: 1px solid var(--line);
    border-radius: var(--radius-sm);
    padding: 12px;
  }

  .dossier-cell p {
    margin: 4px 0 0;
    font-size: 0.86rem;
    color: var(--ink);
  }

  .cell-lbl {
    font-size: 0.72rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--muted);
  }
  .station-node.selected .station-box { stroke:var(--teal); stroke-width:3; }
  @media(max-width:820px) {
    .station-caption { padding:10px 12px; min-height:0; }
    .sim-fab { position:static; display:flex; margin:5px 6px 9px; justify-content:center; gap:4px; border-radius:16px; box-shadow:none; }
    .sim-fab button { min-height:40px; padding:6px 9px; white-space:normal; font-size:.8rem; }
    .fab-icon { flex-shrink:0; }
    .legend-badges:not(.visible) { display:none; }
    .phase-btn { padding:7px 4px; font-size:.81rem; }
    .narrative-bar { padding:10px; }
    .step-dots { gap:4px; }
    .step-dot { width:9px; height:9px; }
    .step-dot.current { width:15px; }
  }
  @media(max-width:460px) {
    .sim-fab button { padding:5px 6px; font-size:.76rem; }
    .sim-fab { flex-wrap:wrap; }
    .fab-primary { flex:1; }
  }
  @media(prefers-reduced-motion:reduce){
    .anim-pulse { animation:none; }
    .sim-progress-fill, .fade-layer, .step-dot { transition:none; }
  }
</style>
