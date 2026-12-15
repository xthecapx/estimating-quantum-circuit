<script lang="ts">
  import type { Lang } from "../lib/data/types";
  import { MOSCA_PRESETS, type MoscaControls, type MoscaPreset } from "../lib/domain/mosca";
  import { dict } from "../lib/i18n";
  import { PUBLICATION } from "../lib/data/publication";

  let { lang, preset, controls, onApplyPreset, onUpdateControls }: {
    lang: Lang;
    preset: MoscaPreset["id"] | "custom";
    controls: MoscaControls;
    onApplyPreset: (id: MoscaPreset["id"]) => void;
    onUpdateControls: (patch: Partial<MoscaControls>) => void;
  } = $props();
  const es = $derived(lang === "es");
  const t = $derived(dict(lang).ch5);
  const sliders = [
    { key: "secrecyYears", letter: "X", min: 1, max: 30 },
    { key: "migrationYears", letter: "Y", min: 1, max: 12 },
    { key: "horizonYears", letter: "Z", min: 5, max: 30 },
  ] as const;
  const x = $derived(controls.secrecyYears);
  const y = $derived(controls.migrationYears);
  const z = $derived(controls.horizonYears);
  const total = $derived(x + y);
  const trial = $derived(Math.min(30, Math.max(5, total === z ? z - 1 : total)));
  const delta = $derived(total - z);
  const scale = $derived(Math.max(total, z));
  const width = (value: number) => 100 * value / scale + "%";
  const years = (n: number) => n + " " + (es ? n === 1 ? "año" : "años" : n === 1 ? "year" : "years");
</script>

<section class="panel" aria-labelledby="scenario">
  <h3 class="panel-heading" id="scenario" tabindex="-1">{t.presetLabel}</h3>
  <p class="panel-sub">{t.presetHelp}</p>
  <div class="preset-grid" role="group" aria-label={t.presetLabel}>
    {#each MOSCA_PRESETS as p}
      <button type="button" class="preset-card" aria-pressed={preset === p.id} onclick={() => onApplyPreset(p.id)}>
        <strong><span aria-hidden="true">{p.icon}</span> {p.label[lang]}</strong>
        <span>{p.tagline[lang]}</span>
        <b class="mono">X {p.secrecyYears} · Y {p.migrationYears} · Z {p.horizonYears}</b>
      </button>
    {/each}
  </div>

  <div class="experiment">
    <div class="sliders">
      {#each sliders as slider, i}
        {@const title = [t.sliderX, t.sliderY, t.sliderZ][i]}
        {@const value = controls[slider.key]}
        <label class="slider-row" class:z-slider={i === 2}>
          <span class="slider-title">
            <b class="mono">{slider.letter}</b>
            <strong>{title}</strong>
            <b>{years(value)}</b>
          </span>
          <span id={"hint-" + slider.letter}>{t.hints[i]}</span>
          <input type="range" min={slider.min} max={slider.max} {value}
            aria-label={slider.letter + " · " + title} aria-describedby={"hint-" + slider.letter}
            aria-valuetext={years(value)}
            oninput={(e) => onUpdateControls({ [slider.key]: Number(e.currentTarget.value) })} />
        </label>
      {/each}
    </div>
    <div class="example">
      <div class="caption">
        <strong>{es ? "Sin medidas adicionales" : "Before extra measures"}</strong>
        <a href="{PUBLICATION.pdfPath}#page=2" target="_blank" rel="noreferrer">{es ? "Regla de Mosca" : "Mosca’s rule"} ↗</a>
      </div>
      <div class="equation mono" aria-live="polite" aria-atomic="true">
        <span><b>X</b>{x}</span> + <span class="y"><b>Y</b>{y}</span> = <strong>{total}</strong>
        {delta > 0 ? ">" : delta < 0 ? "<" : "="} <span class="z"><b>Z</b>{z}</span>
      </div>
      <p>{es
        ? `Un registro creado justo antes de terminar la migración en el año ${y} necesita ${years(x)} de protección, hasta el año ${total}.`
        : `A record created just before migration ends in year ${y} needs ${years(x)} of protection, until year ${total}.`}</p>
      <div class="legend">
        <span class="y">Y · {t.sliderY}</span>
        <span>X · {t.sliderX}</span>
      </div>
      <div class="ruler" aria-hidden="true">
        <div class="track"><i class="migration" style:width={width(y)}></i><i style:width={width(x)}></i></div>
        <div class="track"><i class="horizon" style:width={width(z)}></i></div>
        <div class="gap" class:over={delta > 0} style:width={width(Math.abs(delta))}></div>
      </div>
      <div class="ends">
        <span>{es ? "Hoy" : "Today"}</span>
        <strong class="z">Z · {es ? "Ataque posible en" : "Attack possible in"} {years(z)}</strong>
      </div>
      <div class="finding" class:risk={delta > 0} role="status">
        {#if delta > 0}
          <strong>{es ? `Solapamiento de ${years(delta)}` : `Protection falls short by ${years(delta)}`}</strong>
          <span>{es ? "El cifrado podría romperse mientras el registro aún es confidencial." : "The encryption could be broken while the record is still private."}</span>
        {:else if delta === 0}
          <strong>{es ? "Justo en el límite" : "Exactly at the boundary"}</strong>
          <span>{es ? "No hay solapamiento ni margen para retrasos." : "There is no overlap and no room for delay."}</span>
        {:else}
          <strong>{es ? `Margen de ${years(-delta)}` : `${years(-delta)} to spare`}</strong>
          <span>{es ? "La confidencialidad termina antes de la fecha supuesta." : "The record’s privacy requirement ends before the assumed attack."}</span>
        {/if}
      </div>
      <p class="tip">{es
        ? "Si X + Y > Z, hay solapamiento. Mueve Z para probar un ataque más temprano o más tardío. El artículo no predice esa fecha."
        : "When X + Y > Z, the two periods overlap. Move Z to test an earlier or later attack. The paper does not predict this date."}</p>
      {#if trial !== z}
        <button type="button" class="btn btn-chip trial" onclick={() => onUpdateControls({ horizonYears: trial })}>
          {trial === total ? es ? "Prueba el límite" : "Try the boundary" : es ? "Prueba otro plazo" : "Try another time"} · Z = {years(trial)}
        </button>
      {/if}
    </div>
  </div>
</section>

<style>
  .panel-sub { max-width:88ch; margin-bottom:16px; }
  .trial { justify-self:start; }
  .preset-grid { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:10px; }
  .preset-card { display:flex; flex-direction:column; align-items:start; text-align:left; gap:6px; padding:12px; border:1px solid var(--line-strong); border-radius:9px; background:white; color:var(--muted); font-size:.83rem; line-height:1.4; cursor:pointer; }
  .preset-card:hover { border-color:var(--teal); }
  .preset-card strong { color:var(--ink); font-size:.96rem; }
  .preset-card strong span { font-size:1.2rem; }
  .preset-card b { color:var(--teal); margin-top:auto; font-size:.78rem; }
  .preset-card[aria-pressed=true] { background:var(--topbar-bg); color:#dbeafe; border-color:var(--topbar-bg); }
  .preset-card[aria-pressed=true] strong { color:white; }
  .preset-card[aria-pressed=true] b { color:var(--cyan); }
  .experiment { margin-top:20px; display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1.15fr); align-items:start; gap:24px; }
  .sliders, .example { display:grid; gap:10px; color:var(--muted); font-size:.86rem; line-height:1.45; }
  .slider-row { display:grid; gap:6px; padding:12px 14px 8px; border:1px solid var(--line); background:var(--paper); border-radius:9px; }
  .slider-title, .caption, .legend, .ends { display:flex; align-items:center; gap:6px 10px; color:var(--ink); }
  .slider-title { font-size:.92rem; }
  .slider-title b:first-child { background:var(--teal); color:white; border-radius:5px; padding:2px 7px; }
  .slider-title b:last-child { margin-left:auto; white-space:nowrap; font-variant-numeric:tabular-nums; }
  input { accent-color:var(--teal); width:100%; min-width:0; margin:0; height:27px; cursor:pointer; }
  .slider-row:nth-child(2) input { accent-color:var(--review); }
  .slider-row:nth-child(2) .mono, .migration { background:var(--review); }
  .z-slider { background:var(--capture-soft); border-color:#f4b7b2; }
  .z-slider .slider-title b:first-child, .horizon { background:var(--capture); }
  .z-slider input { accent-color:var(--capture); }
  .caption,.legend,.ends { flex-wrap:wrap; justify-content:space-between; font-size:.81rem; }
  .caption strong { font-size:.94rem; }
  .equation { display:flex; align-items:end; justify-content:center; gap:clamp(8px,1.5vw,18px); font-size:1.28rem; font-weight:700; padding:10px; color:var(--ink); border-radius:8px; background:var(--surface-tint); }
  .equation span, .legend span { color:var(--teal); }
  .equation b { display:block; text-align:center; font-size:.8rem; }
  .legend { justify-content:flex-start; font-weight:650; gap:4px 18px; }
  .legend .y, .equation .y { color:var(--review); }
  .ends .z, .equation .z { color:var(--capture); }
  .ruler { position:relative; display:grid; gap:8px; }
  .track { background:var(--surface-tint); display:flex; height:14px; overflow:hidden; border-radius:3px; }
  i { background:var(--teal); }
  .gap { position:absolute; inset:0 0 0 auto; background:repeating-linear-gradient(135deg,#0f766e44 0 2px,transparent 2px 5px); }
  .gap.over { background:repeating-linear-gradient(135deg,#c2410c55 0 2px,transparent 2px 5px); }
  p { margin:0; }
  .finding { display:grid; gap:4px; background:var(--review-soft); border-left:4px solid var(--review); padding:12px 14px; border-radius:6px; }
  .finding.risk { background:var(--capture-soft); border-color:var(--capture); }
  .finding strong { font:700 1.12rem/1.25 Georgia,serif; color:var(--ink); }
  .tip { font-size:.82rem; }
  @media(max-width:880px) {
    .preset-grid { grid-template-columns:repeat(2,minmax(0,1fr)); }
    .experiment { grid-template-columns:1fr; gap:18px; }
  }
  @media(max-width:540px) {
    .preset-grid { gap:7px; }
    .preset-card { padding:9px; font-size:.78rem; }
    .preset-card strong { font-size:.86rem; }
    .preset-card strong span { display:block; }
    .preset-card b { font-size:.7rem; }
    .slider-title { flex-wrap:wrap; }
    .slider-title strong { max-width:calc(100% - 35px); overflow-wrap:normal; }
    .slider-title { gap:6px; font-size:.85rem; }
    .equation { gap:8px; font-size:1.12rem; }
    .slider-row { padding-inline:10px; }
  }
</style>
