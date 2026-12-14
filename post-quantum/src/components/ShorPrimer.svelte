<script lang="ts">
  import type { Lang } from "../lib/data/types";
  import { shorCycle, type ShorBase } from "../lib/domain/shor";

  let { lang, base, width }: { lang: Lang; base: ShorBase; width: number } = $props();
  const es = $derived(lang === "es");
  const cycle = $derived(shorCycle(base));
  const r = $derived(cycle.order);
  const outcomes = $derived(2 ** width);
  const half = $derived(cycle.residues[r / 2]);
  const gcd = $derived(es ? "mcd" : "gcd");
  let step = $derived(cycle.order);
  let guide: HTMLDialogElement;
</script>

<div class="intro">
  <div>
    <h3 class="panel-heading">{es ? "¿Cuándo volvemos a 1?" : "When do we get back to 1?"}</h3>
    <div class="equation"><i>a</i><sup>r</sup> mod <i>N</i> = 1</div>
    <p>{es
      ? "Para factorizar N = 15, Shor busca un ciclo. Empieza en 1, multiplica por la base a y guarda el resto al dividir por 15 (mod). Repite hasta volver a 1. El número de pasos es el orden r."
      : "To factor N = 15, Shor looks for a cycle. Start at 1, multiply by the base a and keep the remainder after dividing by 15 (mod). Repeat until you first return to 1. The number of steps is the order r."}</p>
    <button type="button" class="open" aria-haspopup="dialog" onclick={() => guide.showModal()}>
      <span aria-hidden="true">i</span>{es ? "Cómo funciona Shor en 4 pasos" : "How Shor works in 4 steps"}
    </button>
  </div>
  <div class="example">
    <div class="example-head">
      <strong>Base {base}</strong>
      <span class="mono">{es ? "Orden" : "Order"} r = {r}</span>
    </div>
    <div class="cycle">
      {#each cycle.residues as value, index}
        {#if index}<span aria-hidden="true">→</span>{/if}
        <button type="button" class:current={step === index} aria-pressed={step === index}
          aria-label={`${es ? "Paso" : "Step"} ${index} · ${value}`} onclick={() => step = index}>
          {value}
        </button>
      {/each}
    </div>
    <div class="worked" aria-live="polite">
      {#if step === 0}
        {es ? "Inicio" : "Start"} · {base}<sup>0</sup> = 1
      {:else}
        {cycle.residues[step - 1]} × {base} mod 15 = <strong>{cycle.residues[step]}</strong>
        {#if step === r} · {base}<sup>{r}</sup> mod 15 = 1{/if}
      {/if}
    </div>
    <small>{es ? "Elige un resto para ver cómo se obtiene." : "Select a remainder to see how it was calculated."}</small>
  </div>
</div>

<dialog bind:this={guide} aria-labelledby="shor-guide-title">
  <header>
    <div>
      <span class="mono">N = 15 · a = {base} · M = {width}</span>
      <h3 id="shor-guide-title">{es ? "De un patrón a dos factores" : "From a pattern to two factors"}</h3>
    </div>
    <button type="button" aria-label={es ? "Cerrar" : "Close"} onclick={() => guide.close()}>×</button>
  </header>
  <ol>
    <li>
      <span>{es ? "Clásico" : "Classical"}</span>
      <strong>{es ? "Elegir una base" : "Choose a base"}</strong>
      <p>{es
        ? "Elige al azar un entero a entre 2 y N − 1. Si comparte un factor con N, el máximo común divisor ya lo revela. Aquí solo comparten el 1."
        : "Pick a random integer a from 2 to N − 1. If it shares a factor with N, the greatest common divisor already gives it away. Here they share only 1."}</p>
      <code>{gcd}({base}, 15) = 1</code>
    </li>
    <li class="quantum">
      <span>{es ? "Cuántico" : "Quantum"}</span>
      <strong>{es ? "Medir una pista del orden" : "Measure a clue to the order"}</strong>
      <p>{es
        ? "El circuito calcula potencias modulares en superposición. La transformada cuántica inversa de Fourier concentra la probabilidad en resultados que revelan el período. Una medición da un número, no los factores."
        : "The circuit computes modular powers in superposition. The inverse quantum Fourier transform concentrates probability at outcomes that encode the period. One measurement gives a number, not the factors."}</p>
      <code>{es ? "Ejemplo de medición" : "Example measurement"} · {outcomes / r} ({es ? "valores" : "range"} 0–{outcomes - 1})</code>
    </li>
    <li>
      <span>{es ? "Clásico" : "Classical"}</span>
      <strong>{es ? "Recuperar y comprobar el orden" : "Recover and check the order"}</strong>
      <p>{es
        ? "Divide la medición por 2ᴹ. Las fracciones continuas dan una fracción simple cuyo denominador puede ser r. Comprueba que sea el primer regreso a 1. Si falla, repite la medición."
        : "Divide the measurement by 2ᴹ. Continued fractions give a simple fraction whose denominator may be r. Check for the first return to 1. If it fails, sample again."}</p>
      <code>{outcomes / r}/{outcomes} = 1/{r} → r = {r} · {base}<sup>{r}</sup> mod 15 = 1</code>
    </li>
    <li>
      <span>{es ? "Clásico" : "Classical"}</span>
      <strong>{es ? "Obtener los factores" : "Extract the factors"}</strong>
      <p>{es
        ? "Si r es impar, cambia de base. Si es par, calcula el valor a mitad del ciclo. Si da N − 1, prueba otra base. Aquí sus vecinos revelan los factores primos p y q."
        : "If r is odd, try another base. Otherwise, find the halfway value. If it equals N − 1, try another base. Here its neighbors reveal the prime factors p and q."}</p>
      <code>x = a<sup>r/2</sup> mod N = {base}<sup>{r / 2}</sup> mod 15 = {half}<br/>
        p = {gcd}({half} − 1, 15) = 3 · q = {gcd}({half} + 1, 15) = 5</code>
    </li>
  </ol>
  <footer>
    <strong>N = p × q = 3 × 5 = 15</strong>
    <p>{es ? "Las gráficas miden cuántas veces una medición permite recuperar r en el paso 3." : "The plots score how often a single measurement recovers r in step 3."}</p>
  </footer>
</dialog>

<style>
  .intro { display:grid; grid-template-columns:1fr 1fr; gap:24px; align-items:center; }
  .equation { font: 1.85rem Georgia,serif; color:var(--teal); margin:4px 0 8px; }
  .equation sup { font-style:italic; }
  p, small { font-size:.9rem; line-height:1.52; color:var(--muted); margin:0; }
  button { cursor:pointer; color:inherit; border:0; background:none; }
  .open { color:var(--teal); display:inline-flex; align-items:center; gap:7px; padding:10px 0 3px; font-size:.9rem; font-weight:650; }
  .open span { width:18px; height:18px; border:1.5px solid; border-radius:50%; font:bold 14px Georgia,serif; }
  .open:hover { text-decoration:underline; }
  .example { background:var(--surface-tint); padding:18px; border-radius:var(--radius); text-align:center; }
  .example-head { display:flex; justify-content:space-between; align-items:center; font-size:.92rem; }
  .example-head span { color:var(--teal); font-size:.85rem; font-weight:700; }
  .cycle { display:flex; align-items:center; justify-content:center; gap:clamp(2px, .7vw, 10px); margin:18px 0 10px; }
  .cycle button { width:clamp(32px, 4vw, 44px); aspect-ratio:1; border-radius:50%; background:white; border:1px solid var(--line-strong); font-weight:700; padding:0; }
  .cycle button:hover { border-color:var(--teal); }
  .cycle button.current { background:var(--teal); color:white; border-color:var(--teal); }
  .cycle span { color:var(--muted); }
  .worked { font:1.08rem/1.6 Georgia,serif; min-height:34px; }
  small { font-size:.78rem; }
  dialog { width:min(580px, 94vw); max-height:88dvh; overflow:auto; overscroll-behavior:contain; border:0; border-radius:16px; padding:0; color:var(--ink); box-shadow:var(--shadow-lg); }
  dialog::backdrop { background:rgba(15,23,42,.54); }
  header { display:flex; justify-content:space-between; align-items:center; gap:12px; background:white; position:sticky; top:0; z-index:1; padding:16px 22px; border-bottom:1px solid var(--line); }
  header span { font-size:.78rem; color:var(--teal); }
  h3 { font-size:1.4rem; margin-top:4px; }
  header button { font-size:1.55rem; width:38px; height:38px; flex:none; background:var(--surface-tint); border-radius:50%; }
  ol { padding:0 20px; list-style:none; counter-reset:stage; margin:6px 0; }
  li { padding:12px 0 12px 36px; position:relative; counter-increment:stage; }
  li + li { border-top:1px solid var(--line); }
  li::before { content:counter(stage); position:absolute; left:0; background:var(--surface-tint); color:var(--muted); width:26px; line-height:26px; border-radius:50%; text-align:center; font-weight:650; }
  li span { display:inline-block; background:var(--surface-tint); color:var(--muted); text-transform:uppercase; font-size:.67rem; font-weight:750; letter-spacing:.05em; border-radius:4px; padding:3px 6px; margin-right:6px; }
  .quantum span,.quantum::before { background:var(--teal); color:white; }
  li strong { font-size:.93rem; }
  dialog p { font-size:.86rem; margin:5px 0; }
  code { font-size:.82rem; color:var(--teal); }
  footer { background:var(--review-soft); padding:14px 22px; }
  @media(max-width:800px) {
    .intro { grid-template-columns:1fr; gap:14px; }
    .example { padding:12px 8px; }
    .cycle { gap:3px; }
    .cycle span { font-size:.82rem; }
    .cycle button { width:min(10vw,42px); }
    li strong { display:block; margin-top:4px; }
  }
</style>
