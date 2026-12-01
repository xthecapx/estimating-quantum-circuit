<script lang="ts">
  import { onMount, type Snippet } from "svelte";
  import EmblaCarousel, { type EmblaCarouselType } from "embla-carousel";
  import { motion } from "./motion.svelte";

  interface Props {
    label: string;
    itemLabels?: string[];
    children: Snippet;
  }

  let { label, itemLabels = [], children }: Props = $props();

  let viewport: HTMLDivElement;
  let api = $state<EmblaCarouselType>();
  let selected = $state(0);
  let snapCount = $state(0);

  function sync(embla: EmblaCarouselType) {
    selected = embla.selectedScrollSnap();
    snapCount = embla.scrollSnapList().length;
  }

  onMount(() => {
    const embla = EmblaCarousel(viewport, {
      loop: true,
      align: "start",
      slidesToScroll: 1,
      duration: motion.reduced ? 0 : 42,
    });
    api = embla;
    sync(embla);
    const onSelect = () => sync(embla);
    embla.on("select", onSelect);
    embla.on("reInit", onSelect);
    return () => {
      embla.off("select", onSelect);
      embla.off("reInit", onSelect);
      embla.destroy();
    };
  });

  $effect(() => {
    const count = itemLabels.length;
    if (api && count >= 0) {
      api.reInit({
        loop: true,
        align: "start",
        slidesToScroll: 1,
        duration: motion.reduced ? 0 : 42,
      });
    }
  });

  const dotCount = $derived(snapCount || itemLabels.length);
</script>

<div class="carousel" aria-roledescription="carousel" aria-label={label}>
  <div class="carousel-viewport" bind:this={viewport}>
    <div class="carousel-track" role="list" aria-label={label}>
      {@render children()}
    </div>
  </div>

  {#if dotCount > 1}
    <div class="carousel-controls">
      <button
        type="button"
        class="nav-btn"
        aria-label="Previous card"
        onclick={() => api?.scrollPrev()}
      >
        <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
          <path d="M10 3.5 5.5 8 10 12.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" />
        </svg>
      </button>

      <div class="carousel-dots" role="group" aria-label="Slide pagination">
        {#each Array(dotCount) as _, i (i)}
          <button
            type="button"
            class="dot-btn"
            class:active={selected === i}
            aria-label={`Show ${itemLabels[i] ?? `card ${i + 1}`}`}
            aria-current={selected === i ? "true" : undefined}
            onclick={() => api?.scrollTo(i)}
          >
            <span class="dot" aria-hidden="true"></span>
          </button>
        {/each}
      </div>

      <button
        type="button"
        class="nav-btn"
        aria-label="Next card"
        onclick={() => api?.scrollNext()}
      >
        <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
          <path d="M6 3.5 10.5 8 6 12.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" />
        </svg>
      </button>
    </div>
  {/if}
</div>

<style>
  .carousel {
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 10px;
    min-width: 0;
  }
  .carousel-viewport {
    overflow: hidden;
    width: 100%;
    cursor: grab;
  }
  .carousel-viewport:active {
    cursor: grabbing;
  }
  .carousel-track {
    display: flex;
    align-items: stretch;
    margin-left: -12px;
    user-select: none;
  }
  .carousel-track :global(.carousel-slide) {
    flex: 0 0 calc(100% / 3);
    min-width: 0;
    padding-left: 12px;
    display: flex;
  }
  .carousel-track :global(.carousel-slide > *) {
    width: 100%;
  }
  @media (max-width: 900px) {
    .carousel-track :global(.carousel-slide) {
      flex: 0 0 50%;
    }
  }
  @media (max-width: 600px) {
    .carousel-track :global(.carousel-slide) {
      flex: 0 0 100%;
    }
  }
  .carousel-controls {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
  }
  .nav-btn {
    display: grid;
    place-items: center;
    width: 30px;
    height: 30px;
    padding: 0;
    border-radius: 50%;
    border: 1px solid var(--line);
    background: #fff;
    color: var(--ink);
    cursor: pointer;
    transition: background 140ms ease, border-color 140ms ease;
  }
  .nav-btn:hover {
    background: #edf4ef;
    border-color: var(--teal);
    color: var(--teal);
  }
  .carousel-dots {
    display: inline-flex;
    align-items: center;
    gap: 2px;
  }
  .dot-btn {
    display: grid;
    place-items: center;
    min-width: 24px;
    height: 24px;
    padding: 0 4px;
    border: 0;
    background: transparent;
    cursor: pointer;
    border-radius: 999px;
  }
  .dot {
    display: block;
    width: 8px;
    height: 8px;
    border-radius: 999px;
    background: #c3d2c9;
    transition: width 320ms cubic-bezier(0.22, 1, 0.36, 1), background 260ms ease;
  }
  .dot-btn:hover .dot {
    background: #8aa79c;
  }
  .dot-btn.active .dot {
    width: 22px;
    background: var(--teal);
  }
  @media (prefers-reduced-motion: reduce) {
    .dot,
    .nav-btn {
      transition: none;
    }
  }
</style>
