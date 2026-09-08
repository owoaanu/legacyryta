<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore } from '../../stores/uiStore.svelte';

  interface Props {
    typewriterMode: boolean;
    focusSpotlight: boolean;
    storyBibleOpen: boolean;
    onToggleTypewriter: () => void;
    onToggleSpotlight: () => void;
    onToggleStoryBible: () => void;
  }

  let {
    typewriterMode,
    focusSpotlight,
    storyBibleOpen,
    onToggleTypewriter,
    onToggleSpotlight,
    onToggleStoryBible
  }: Props = $props();

  let targetWordGoal = $state(1500);
  let showGoalPopover = $state(false);

  let chapterWords = $derived.by(() => {
    const ch = astStore.activeChapter;
    if (!ch) return 0;
    let count = 0;
    for (const b of ch.blocks) {
      if ((b as any).text) {
        const words = (b as any).text.replace(/<[^>]+>/g, '').trim().split(/\s+/).filter(Boolean);
        count += words.length;
      }
      if ((b as any).body) {
        const words = (b as any).body.trim().split(/\s+/).filter(Boolean);
        count += words.length;
      }
    }
    return count;
  });

  let totalBookWords = $derived.by(() => {
    let total = 0;
    for (const ch of astStore.ast.chapters) {
      for (const b of ch.blocks) {
        if ((b as any).text) {
          const words = (b as any).text.replace(/<[^>]+>/g, '').trim().split(/\s+/).filter(Boolean);
          total += words.length;
        }
        if ((b as any).body) {
          const words = (b as any).body.trim().split(/\s+/).filter(Boolean);
          total += words.length;
        }
      }
    }
    return total;
  });

  let readingTimeMin = $derived(Math.max(1, Math.round(chapterWords / 200)));
  let goalPercent = $derived(Math.min(100, Math.round((chapterWords / (targetWordGoal || 1)) * 100)));
</script>

<footer class="writer-metrics-bar">
  <!-- Left: Live Word & Reading Metrics -->
  <div class="metrics-group">
    <div class="metric-item" title="Active Chapter Words">
      <span class="metric-val">{chapterWords.toLocaleString()}</span>
      <span class="metric-lbl">words in section</span>
    </div>

    <div class="metric-sep"></div>

    <div class="metric-item" title="Total Manuscript Words">
      <span class="metric-val">{totalBookWords.toLocaleString()}</span>
      <span class="metric-lbl">total book words</span>
    </div>

    <div class="metric-sep"></div>

    <div class="metric-item" title="Estimated Reading Time">
      <i class="ti ti-clock" style="color:var(--text-muted); font-size:0.85rem;"></i>
      <span class="metric-val">{readingTimeMin} min</span>
      <span class="metric-lbl">read</span>
    </div>
  </div>

  <!-- Center: Target Word Goal Progress Ring -->
  <div class="goal-group" onclick={() => showGoalPopover = !showGoalPopover}>
    <div class="goal-ring-wrap" title="Session Word Target">
      <svg class="goal-svg" viewBox="0 0 36 36">
        <path
          class="goal-bg"
          d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
        />
        <path
          class="goal-prog"
          stroke-dasharray="{goalPercent}, 100"
          d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
        />
      </svg>
      <span class="goal-pct">{goalPercent}%</span>
    </div>
    <span class="goal-text">{chapterWords} / {targetWordGoal} words</span>

    {#if showGoalPopover}
      <div class="goal-popover" onclick={(e) => e.stopPropagation()}>
        <div style="font-size:0.75rem; font-weight:700; color:var(--text-main); margin-bottom:6px;">Target Goal</div>
        <input
          type="number"
          step="250"
          class="input-sm"
          bind:value={targetWordGoal}
          style="width:110px;"
        />
      </div>
    {/if}
  </div>

  <!-- Right: Cockpit Modes & Story Bible Toggle -->
  <div class="cockpit-group">
    <button
      class="cockpit-btn {typewriterMode ? 'active' : ''}"
      onclick={onToggleTypewriter}
      title="Typewriter Mode (Keep active line vertically centered)"
    >
      <i class="ti ti-cursor-text"></i>
      <span>Typewriter</span>
    </button>

    <button
      class="cockpit-btn {focusSpotlight ? 'active' : ''}"
      onclick={onToggleSpotlight}
      title="Focus Spotlight Mode (Dim non-active paragraphs)"
    >
      <i class="ti ti-bulb"></i>
      <span>Spotlight</span>
    </button>

    <button
      class="cockpit-btn"
      onclick={() => astStore.polishTypography()}
      title="Polish smart quotes, em-dashes (—), and ellipses (…)"
    >
      <i class="ti ti-typography"></i>
      <span>Smart Quotes</span>
    </button>

    <button
      class="cockpit-btn {storyBibleOpen ? 'active' : ''}"
      onclick={onToggleStoryBible}
      title="Story Bible & Scratchpad Companion"
    >
      <i class="ti ti-notebook"></i>
      <span>Story Bible</span>
    </button>
  </div>
</footer>

<style>
  .writer-metrics-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 6px 16px;
    background: #101612;
    border-top: 1px solid var(--border-color);
    font-size: 0.78rem;
    color: var(--text-muted);
    user-select: none;
    z-index: 15;
  }

  .metrics-group {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .metric-item {
    display: flex;
    align-items: center;
    gap: 4px;
  }

  .metric-val {
    font-weight: 700;
    color: var(--text-main);
    font-family: 'JetBrains Mono', monospace;
  }

  .metric-lbl {
    font-size: 0.7rem;
    color: var(--text-muted);
  }

  .metric-sep {
    width: 1px;
    height: 12px;
    background: var(--border-color);
  }

  .goal-group {
    position: relative;
    display: flex;
    align-items: center;
    gap: 8px;
    cursor: pointer;
    padding: 2px 8px;
    border-radius: 4px;
    transition: background 0.15s ease;
  }

  .goal-group:hover {
    background: rgba(255, 255, 255, 0.04);
  }

  .goal-ring-wrap {
    position: relative;
    width: 22px;
    height: 22px;
  }

  .goal-svg {
    width: 100%;
    height: 100%;
    transform: rotate(-90deg);
  }

  .goal-bg {
    fill: none;
    stroke: rgba(255, 255, 255, 0.1);
    stroke-width: 3.8;
  }

  .goal-prog {
    fill: none;
    stroke: var(--accent);
    stroke-width: 3.8;
    stroke-linecap: round;
    transition: stroke-dasharray 0.2s ease;
  }

  .goal-pct {
    position: absolute;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.52rem;
    font-weight: 700;
    color: var(--text-main);
  }

  .goal-text {
    font-size: 0.72rem;
    font-family: 'JetBrains Mono', monospace;
  }

  .goal-popover {
    position: absolute;
    bottom: calc(100% + 8px);
    left: 50%;
    transform: translateX(-50%);
    background: #18221b;
    border: 1px solid var(--border-color);
    padding: 8px;
    border-radius: 6px;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.5);
    z-index: 100;
  }

  .cockpit-group {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .cockpit-btn {
    display: flex;
    align-items: center;
    gap: 5px;
    padding: 3px 8px;
    border-radius: 4px;
    border: 1px solid transparent;
    background: transparent;
    color: var(--text-muted);
    font-size: 0.72rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.12s ease;
  }

  .cockpit-btn:hover {
    color: var(--text-main);
    background: var(--card-bg);
  }

  .cockpit-btn.active {
    background: rgba(197, 160, 89, 0.15);
    color: var(--accent);
    border-color: rgba(197, 160, 89, 0.35);
  }
</style>
