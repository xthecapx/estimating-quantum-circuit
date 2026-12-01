<script lang="ts">
  let {
    label,
    meaning,
    keyName = "",
    meta = "",
  }: {
    label: string;
    meaning: string;
    keyName?: string;
    meta?: string;
  } = $props();
</script>

<span class="tip">
  <button type="button" class="tip-btn" aria-label={`Info: ${label}`}>i</button>
  <span class="tip-box" role="tooltip">
    <span class="tip-meaning">{meaning}</span>
    {#if keyName}
      <span class="tip-key">Key: <code>{keyName}</code></span>
    {/if}
    {#if meta}
      <span class="tip-meta">{meta}</span>
    {/if}
  </span>
</span>

<style>
  .tip {
    position: relative;
    display: inline-flex;
    align-items: center;
    flex: none;
  }
  .tip-btn {
    display: grid;
    place-items: center;
    width: 18px;
    height: 18px;
    padding: 0;
    border-radius: 50%;
    border: 1px solid var(--line);
    background: #f4f6f1;
    color: var(--muted);
    font: 700 0.68rem/1 Georgia, serif;
    font-style: italic;
    cursor: help;
  }
  .tip-btn:hover,
  .tip-btn:focus-visible {
    background: #e3ece7;
    color: var(--teal);
    border-color: var(--teal);
    outline: none;
  }
  .tip-box {
    position: absolute;
    left: 0;
    bottom: calc(100% + 7px);
    z-index: 30;
    width: min(270px, calc(100vw - 48px));
    padding: 10px 12px;
    border-radius: 8px;
    border: 1px solid var(--line);
    background: #1c2826;
    color: #f4f7f6;
    font-size: 0.76rem;
    font-weight: 400;
    line-height: 1.45;
    box-shadow: 0 10px 26px rgba(18, 30, 28, 0.24);
    display: none;
    gap: 6px;
    text-align: left;
  }
  .tip:hover .tip-box,
  .tip:focus-within .tip-box {
    display: grid;
  }
  .tip-meaning {
    color: #f4f7f6;
  }
  .tip-key {
    font-size: 0.7rem;
    color: #b7cbc6;
    overflow-wrap: anywhere;
  }
  .tip-key code {
    color: #d8efe9;
    background: rgba(255, 255, 255, 0.1);
    padding: 1px 4px;
    border-radius: 3px;
    font-size: 0.69rem;
  }
  .tip-meta {
    font-size: 0.7rem;
    color: #9cb4ae;
    border-top: 1px solid rgba(255, 255, 255, 0.12);
    padding-top: 5px;
  }
</style>
