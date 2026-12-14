<script lang="ts">
  import type { Lang, PaperData } from "../lib/data/types";
  import { dict } from "../lib/i18n";
  import { palette } from "../lib/charts/echarts";

  type Arms = PaperData["summary"]["shor_control_comparison"]["arms"];
  let { lang, arms }: { lang: Lang; arms: Arms } = $props();
  const t = $derived(dict(lang).ch3);
  const es = $derived(lang === "es");
  const settings = [
    { key: "twdd", twirl: true, dd: true, color: palette.vermilion },
    { key: "tw", twirl: true, dd: false, color: palette.amber },
    { key: "dd", twirl: false, dd: true, color: palette.green },
    { key: "none", twirl: false, dd: false, color: palette.blue },
  ] as const;

  let twirl = $state(true);
  let dd = $state(true);
  const selected = $derived(twirl ? (dd ? "twdd" : "tw") : (dd ? "dd" : "none"));
  const active = $derived(arms[selected]);
  const formatter = $derived(new Intl.NumberFormat(es ? "es" : "en", {
    style: "percent", minimumFractionDigits: 1, maximumFractionDigits: 1,
  }));
  const pct = (value: number) => formatter.format(value);

  // Leave room below the guessing line for the negative mean and its observed range.
  const floor = -0.1;
  const ceiling = 1;
  const position = (signal: number) => (signal - floor) / (ceiling - floor) * 100;
</script>

<section class="panel settings" aria-labelledby="settings-title">
  <div class="context mono">Fig. 3b · IBM Kingston · <span>a = 2 · M = 3</span></div>
  <h3 class="panel-heading" id="settings-title">{t.controlTitle}</h3>
  <p class="panel-sub">
    {#if es}
      En esta prueba independiente, la señal normalizada media del mismo circuito pasó de <strong>{pct(arms.twdd.mean_signal)} con ambos ajustes activos</strong>
      a <strong>{pct(arms.none.mean_signal)} con ambos desactivados</strong>. Con solo DD alcanzó el {pct(arms.dd.mean_signal)}.
    {:else}
      In a separate test of one circuit, mean normalized signal went from <strong>{pct(arms.twdd.mean_signal)} with both settings on</strong>
      to <strong>{pct(arms.none.mean_signal)} with both off</strong>. DD alone reached {pct(arms.dd.mean_signal)}.
    {/if}
  </p>

  <div class="deck">
    <div class="switches">
      {#each [t.switchTwirling, t.switchDd] as label, index}
        {@const enabled = index === 0 ? twirl : dd}
        <button type="button" class="toggle-switch" aria-label={label} aria-pressed={enabled}
          onclick={() => { if (index === 0) twirl = !twirl; else dd = !dd; }}>
          <span>{label}</span>
          <span class="switch-state">{enabled ? t.on : t.off}<i aria-hidden="true"></i></span>
        </button>
      {/each}
      <div class="readout" role="status" aria-atomic="true">
        <div class="value-row">
          <span>{t.settings[selected]}</span>
          <b class="readout-val mono">{active.mean_signal > 0 ? "+" : ""}{pct(active.mean_signal)}</b>
        </div>
        <p>{t.observations[selected]}</p>
      </div>
    </div>

    <div class="comparison">
      <div class="chart-heading">{t.signalCard}</div>
      <div class="chart" role="group" aria-label={t.signalCard}>
        {#each [0, .25, .5, .75, 1] as tick}
          <span aria-hidden="true" class="gridline" class:zero={tick === 0} style:bottom={position(tick) + "%"}>
            <span>{tick * 100}%</span>
          </span>
        {/each}
        {#each settings as setting}
          {@const arm = arms[setting.key]}
          <button class="column" type="button" aria-pressed={selected === setting.key}
            aria-label={t.settings[setting.key] + " · " + pct(arm.mean_signal)}
            onclick={() => { twirl = setting.twirl; dd = setting.dd; }}>
            <span class="bar" style:background={setting.color}
              style:bottom={position(Math.min(arm.mean_signal, 0)) + "%"}
              style:height={position(Math.abs(arm.mean_signal)) - position(0) + "%"}></span>
            <span class="whisker" style:bottom={position(arm.min_signal) + "%"}
              style:height={position(arm.max_signal) - position(arm.min_signal) + "%"}></span>
            <span class="mean" style:bottom={position(arm.max_signal) + "%"}>{pct(arm.mean_signal)}</span>
            <span class="label">{t.settings[setting.key]}</span>
          </button>
        {/each}
      </div>
      <div class="hint">{es ? "Elige una barra. Las líneas negras indican el mínimo y el máximo." : "Select a bar. Black lines show the lowest and highest job results."}</div>
    </div>
  </div>

  <p class="sampler">{t.samplerNote}</p>
  <details class="lab-details">
    <summary>{t.methodsTitle}</summary>
    <p><strong>{t.switchTwirling}{es ? " (twirling)" : ""}.</strong> {t.twirlingInfo}</p>
    <p><strong>{t.switchDd}.</strong> {t.ddInfo}</p>
    <p>{t.controlScope}</p>
    <table>
      <thead>
        <tr>
          <th scope="col">{es ? "Ajustes" : "Settings"}</th>
          <th scope="col" aria-label={es ? "Ejecuciones" : "Jobs"}>{es ? "N.º" : "Jobs"}</th>
          <th scope="col">{es ? "Media" : "Mean"}</th>
          <th scope="col">{es ? "Mín. – máx." : "Min – max"}</th>
        </tr>
      </thead>
      <tbody>
        {#each settings as { key }}
          {@const arm = arms[key]}
          <tr class:current={selected === key}>
            <th scope="row">{t.settings[key]}</th>
            <td>{arm.jobs}</td>
            <td>{pct(arm.mean_signal)}</td>
            <td><span>{pct(arm.min_signal)}</span> – <span>{pct(arm.max_signal)}</span></td>
          </tr>
        {/each}
      </tbody>
    </table>
  </details>
</section>

<style>
  .gridline span, .context span, .switch-state, td span, td:nth-child(3) { white-space:nowrap; }
  .context { color:var(--teal); font-size:.77rem; font-weight:650; margin-bottom:7px; }
  .panel-sub { max-width:90ch; }
  strong { color:var(--ink); }
  .deck { display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1.25fr); gap:28px; align-items:center; }
  .switches { display:grid; gap:10px; }
  button { cursor:pointer; color:var(--ink); }
  .toggle-switch, .value-row, .switch-state { display:flex; justify-content:space-between; align-items:center; gap:10px; }
  .toggle-switch { background:var(--paper); border:1px solid var(--line); border-radius:var(--radius-sm); padding:12px; font-size:.9rem; text-align:left; font-weight:650; }
  .toggle-switch:hover { border-color:var(--teal); }
  .switch-state { flex:none; color:var(--muted); font-size:.82rem; }
  .switch-state i { width:38px; border-radius:20px; padding:3px; background:var(--muted); }
  .switch-state i::before { content:""; display:block; border-radius:50%; width:16px; height:16px; background:white; }
  [aria-pressed=true] .switch-state i { background:var(--teal); }
  [aria-pressed=true] .switch-state i::before { margin-left:auto; }
  .readout { background:var(--topbar-bg); color:white; border-radius:var(--radius-sm); padding:13px 16px; }
  .value-row { font-size:.92rem; font-weight:650; }
  .readout-val { font-size:1.75rem; line-height:1.2; color:var(--cyan); }
  .readout p { font-size:.86rem; color:#e2e8f0; margin:6px 0 0; line-height:1.5; min-height:3em; }
  .comparison { min-width:0; }
  .chart-heading { color:var(--muted); font-size:.82rem; font-weight:650; margin-bottom:15px; }
  .chart { margin:0 0 46px 42px; height:182px; display:grid; grid-template-columns:repeat(4,1fr); position:relative; }
  .gridline { position:absolute; width:100%; border-top:1px solid var(--line); color:var(--muted); font-size:.72rem; }
  .gridline span { position:absolute; right:calc(100% + 6px); transform:translateY(-50%); }
  .zero { border-top:1px dashed var(--muted); }
  .column { position:relative; background:none; border:0; padding:0; font-size:.78rem; }
  .column:hover, .column:focus-visible { background:#2546d80a; }
  .bar, .mean, .whisker, .label { position:absolute; left:50%; transform:translateX(-50%); }
  .bar { width:min(54%,46px); opacity:.55; border-radius:4px 4px 0 0; }
  .column[aria-pressed=true] .bar { opacity:1; }
  .whisker { width:2px; background:var(--ink-strong); }
  .whisker::before, .whisker::after { content:""; background:inherit; height:2px; width:14px; left:-6px; position:absolute; }
  .whisker::after { bottom:0; }
  .mean { font-weight:700; white-space:nowrap; margin-bottom:5px; }
  .label { width:96%; top:calc(100% + 2px); line-height:1.2; padding:5px 0; border-radius:5px; }
  .column[aria-pressed=true] .label { background:var(--teal-soft); color:var(--teal); font-weight:700; }
  .hint, .sampler { color:var(--muted); font-size:.8rem; line-height:1.5; }
  .hint { text-align:center; }
  .sampler { margin:18px 0 0; font-size:.86rem; }
  table { border-collapse:collapse; width:100%; font-size:.83rem; font-variant-numeric:tabular-nums; }
  th, td { text-align:right; border-bottom:1px solid var(--line); padding:7px; }
  th:first-child { text-align:left; }
  .current { background:var(--teal-soft); }
  @media(max-width:820px) {
    .deck { grid-template-columns:1fr; gap:16px; }
    .chart { margin-left:34px; }
    .column,.gridline { font-size:.71rem; }
    .context { font-size:.68rem; }
    .label, table { overflow-wrap:normal; }
    .chart-heading { text-align:center; }
    th, td { font-size:.72rem; padding:6px 2px; }
    .readout-val { font-size:1.45rem; }
  }
</style>
