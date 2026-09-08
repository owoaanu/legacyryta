<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore } from '../../stores/uiStore.svelte';
  import IndexCard from './IndexCard.svelte';
  import type { Chapter } from '../../types';

  let filterStatus = $state<string>('all');
  let filterColor = $state<string>('all');
  let draggedIndex = $state<number | null>(null);

  let chapters = $derived(astStore.ast.chapters);

  let filteredChapters = $derived(
    chapters
      .map((ch, idx) => ({ ch, idx }))
      .filter(({ ch }) => {
        if (filterStatus !== 'all' && (ch.status || 'draft') !== filterStatus) return false;
        if (filterColor !== 'all' && (ch.color_label || 'amber') !== filterColor) return false;
        return true;
      })
  );

  let totalWords = $derived(
    chapters.reduce((total, ch) => {
      return total + ch.blocks.reduce((acc, b) => {
        const text = (b as any).text || (b as any).body || '';
        return acc + (text.trim() ? text.trim().split(/\s+/).length : 0);
      }, 0);
    }, 0)
  );

  function handleDragStart(e: DragEvent, index: number) {
    draggedIndex = index;
    if (e.dataTransfer) {
      e.dataTransfer.effectAllowed = 'move';
      e.dataTransfer.setData('text/plain', index.toString());
    }
  }

  function handleDragOver(e: DragEvent, index: number) {
    e.preventDefault();
  }

  function handleDrop(e: DragEvent, targetIndex: number) {
    e.preventDefault();
    if (draggedIndex === null || draggedIndex === targetIndex) {
      draggedIndex = null;
      return;
    }

    astStore.swapChapters(draggedIndex, targetIndex);
    uiStore.showToast(`Chapter reordered to #${targetIndex + 1}`, 'info');
    draggedIndex = null;
  }

  function addNewCard() {
    astStore.addChapter(`Chapter ${chapters.length + 1}`, 'chapter');
  }
</script>

<div class="corkboard-container">
  <!-- Corkboard Top Cockpit -->
  <div class="corkboard-toolbar">
    <div class="toolbar-left">
      <div style="display:flex; align-items:center; gap:8px;">
        <i class="ti ti-layout-board" style="color:var(--accent); font-size:1.2rem;"></i>
        <span style="font-weight:700; font-size:1rem; color:var(--text-main);">Manuscript Corkboard</span>
      </div>
      <span class="toolbar-metric">
        {chapters.length} cards · {totalWords.toLocaleString()} total words
      </span>
    </div>

    <div class="toolbar-right">
      <!-- Status Filter -->
      <select class="filter-select" bind:value={filterStatus}>
        <option value="all">All Statuses</option>
        <option value="idea">Idea</option>
        <option value="draft">Drafting</option>
        <option value="revised">Revised</option>
        <option value="final">Done</option>
      </select>

      <!-- Color Filter -->
      <select class="filter-select" bind:value={filterColor}>
        <option value="all">All Color Tags</option>
        <option value="amber">Amber</option>
        <option value="emerald">Emerald</option>
        <option value="blue">Blue</option>
        <option value="rose">Rose</option>
        <option value="violet">Violet</option>
        <option value="cyan">Cyan</option>
      </select>

      <button class="btn btn-secondary btn-sm" onclick={() => uiStore.openModal('ai')}>
        <i class="ti ti-sparkles"></i> AI Outliner
      </button>

      <button class="btn btn-primary btn-sm" onclick={addNewCard}>
        <i class="ti ti-plus"></i> New Card
      </button>
    </div>
  </div>

  <!-- Cork Surface Deck -->
  <div class="cork-surface">
    {#if filteredChapters.length > 0}
      <div class="cards-grid">
        {#each filteredChapters as { ch, idx } (idx)}
          <IndexCard
            chapter={ch}
            index={idx}
            isSelected={astStore.activeChapterIndex === idx}
            onSelect={() => astStore.selectChapter(idx)}
            onDragStart={handleDragStart}
            onDragOver={handleDragOver}
            onDrop={handleDrop}
          />
        {/each}
      </div>
    {:else}
      <div class="cork-empty-state">
        <i class="ti ti-notes" style="font-size:3rem; color:var(--accent); opacity:0.5; margin-bottom:10px;"></i>
        <h3 style="font-size:1.1rem; color:var(--text-main); margin-bottom:4px;">No matching index cards</h3>
        <p style="font-size:0.82rem; color:var(--text-muted); margin-bottom:16px;">
          Adjust your filters or add a new chapter card to start planning.
        </p>
        <button class="btn btn-primary btn-sm" onclick={addNewCard}>
          <i class="ti ti-plus"></i> Add Index Card
        </button>
      </div>
    {/if}
  </div>
</div>

<style>
  .corkboard-container {
    display: flex;
    flex-direction: column;
    height: 100%;
    width: 100%;
    overflow: hidden;
    background: #0f1612;
  }

  .corkboard-toolbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px 20px;
    background: #141d17;
    border-bottom: 1px solid var(--border-color);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
  }

  .toolbar-left {
    display: flex;
    align-items: center;
    gap: 16px;
  }

  .toolbar-metric {
    font-size: 0.78rem;
    color: var(--text-muted);
    background: rgba(255, 255, 255, 0.04);
    padding: 3px 8px;
    border-radius: 4px;
    border: 1px solid var(--border-color);
  }

  .toolbar-right {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .filter-select {
    background: rgba(0, 0, 0, 0.25);
    border: 1px solid var(--border-color);
    color: var(--text-main);
    font-size: 0.78rem;
    padding: 4px 8px;
    border-radius: 4px;
    outline: none;
  }

  .cork-surface {
    flex: 1;
    overflow-y: auto;
    padding: 24px;
    /* Subtle cork surface texture effect */
    background:
      radial-gradient(rgba(197, 160, 89, 0.03) 15%, transparent 16%) 0 0,
      radial-gradient(rgba(197, 160, 89, 0.03) 15%, transparent 16%) 8px 8px,
      radial-gradient(rgba(255, 255, 255, 0.02) 15%, transparent 20%) 0 1px,
      radial-gradient(rgba(255, 255, 255, 0.02) 15%, transparent 20%) 8px 9px;
    background-color: #121914;
    background-size: 16px 16px;
  }

  .cards-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(290px, 1fr));
    gap: 20px;
    align-items: start;
  }

  .cork-empty-state {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 60vh;
    text-align: center;
  }
</style>
