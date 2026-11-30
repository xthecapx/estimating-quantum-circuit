<script lang="ts" generics="T extends string | number">
  import type { HTMLSelectAttributes } from "svelte/elements";

  import Icon, { type IconName } from "./Icon.svelte";

  interface Props extends Omit<HTMLSelectAttributes, "value" | "onchange"> {
    label: string;
    icon?: IconName;
    value: T;
    options: readonly T[];
    format?: (value: T) => string;
    onchange: (value: T) => void;
  }

  let { label, icon, value, options, format = String, onchange, ...rest }: Props = $props();
  const fieldName = $derived(label.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, ""));

  function change(event: Event) {
    const index = (event.currentTarget as HTMLSelectElement).selectedIndex;
    if (index >= 0) onchange(options[index]);
  }
</script>

<label>
  {#if icon}
    <span class="field-name"><Icon name={icon} size={15} />{label}</span>
  {:else}
    {label}
  {/if}
  <select name={fieldName} aria-label={label} {...rest} onchange={change}>
    {#each options as option, index (option)}
      <option value={index} selected={option === value}>{format(option)}</option>
    {/each}
  </select>
</label>

<style>
  .field-name { display: inline-flex; align-items: center; gap: 6px; }
</style>
