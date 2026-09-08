<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore } from '../../stores/uiStore.svelte';
  import type { Chapter } from '../../types';

  let {
    chapter,
    index,
    isSelected = false,
    onSelect,
    onDragStart,
    onDragOver,
    onDrop
  } = $props<{
    chapter: Chapter;
    index: number;
    isSelected?: boolean;
    onSelect?: () => void;
    onDragStart?: (e: DragEvent, idx: number) => void;
    onDragOver?: (e: DragEvent, idx: number) => void;
    onDrop?: (e: DragEvent, idx: number) => void;
  }>();

  let isEditingTitle = $state(false);

  const colorLabels: Record<string, string> = {
    amber: '#f59e0b',
    emerald: '#10b981',
    blue: '#3b82f6',
    rose: '#f43f5e',
    violet: '#8b5cf6',
    cyan: '#06b6d4'
  };

  const statusOptions = [
    { id: 'idea', label: 'Idea', icon: 'ti-bulb', color: '#eab308' },
    { id: 'draft', label: 'Drafting', icon: 'ti-pencil', color: '#3b82f6' },
    { id: 'revised', label: 'Revised', icon: 'ti-sparkles', color: '#8b5cf6' },
    { id: 'final', label: 'Done', icon: 'ti-circle-check', color: '#10b981' }
  ];

  let wordCount = $derived(
    chapter.blocks.reduce((acc, b) => {
      const text = (b as any).text || (b as any).body || '';
      return acc + (text.trim() ? text.trim().split(/\s+/).length : 0);
    }, 0)
  );

  function handleTitleChange(e: Event) {
    const val = (e.target as HTMLInputElement).value;
    astStore.updateChapterTitle(index, val);
  }

  function handleSubtitleChange(e: Event) {
    const val = (e.target as HTMLInputElement).value;
    astStore.updateChapterSubtitle(index, val);
  }

  function handleSynopsisChange(e: Event) {
    const val = (e.target as HTMLTextAreaElement).value;
    astStore.saveDebouncedTextSnapshot();
    chapter.synopsis = val;
  }

  function handlePovChange(e: Event) {
    const val = (e.target as HTMLInputElement).value;
    astStore.saveDebouncedTextSnapshot();
    chapter.pov_character = val;
  }

  function handleStatusChange(statusId: string) {
    astStore.saveSnapshot();
    chapter.status = statusId;
  }

  function handleColorChange(colorKey: string) {
    astStore.saveSnapshot();
    chapter.color_label = colorKey;
  }

  function openInEditor() {
    astStore.selectChapter(index);
    uiStore.setViewMode('editor');
  }
</script>

<div
  class="cork-index-card {isSelected ? 'selected' : ''}"
  style:--card-accent={colorLabels[chapter.color_label || 'amber'] || '#f59e0b'}
  draggable="true"
  ondragstart={(e) => onDragStart?.(e, index)}
  ondragover={(e) => onDragOver?.(e, index)}
  ondrop={(e) => onDrop?.(e, index)}
  onclick={() => onSelect?.()}
>
  <!-- Card Header Strip -->
  <div class="card-pin-strip">
    <div class="pin-thumbtack"></div>
    <div class="card-color-picker">
      {#each Object.keys(colorLabels) as cKey}
        <button
          class="color-dot {chapter.color_label === cKey ? 'active' : ''}"
          style:background={colorLabels[cKey]}
          onclick={(e) => { e.stopPropagation(); handleColorChange(cKey); }}
          title="Color Tag: {cKey}"
        ></button>
      {/each}
    </div>
  </div>

  <!-- Title & Number -->
  <div class="card-title-row">
    <span class="card-number">#{index + 1}</span>
    <input
      type="text"
      class="card-title-input"
      value={chapter.title}
      oninput={handleTitleChange}
      placeholder="Chapter Title..."
    />
  </div>

  <!-- Subtitle / Beat -->
  <input
    type="text"
    class="card-subtitle-input"
    value={chapter.subtitle || ''}
    oninput={handleSubtitleChange}
    placeholder="Story Beat / Chapter Subtitle..."
  />

  <!-- Synopsis Area -->
  <textarea
    class="card-synopsis-textarea"
    value={chapter.synopsis || ''}
    oninput={handleSynopsisChange}
    placeholder="Draft chapter synopsis, dramatic question, or scene beats here..."
  ></textarea>

  <!-- Bottom Metadata & Actions Bar -->
  <div class="card-footer">
    <div class="footer-left">
      <!-- Status Badge -->
      <select
        class="status-select"
        value={chapter.status || 'draft'}
        onchange={(e) => handleStatusChange((e.target as HTMLSelectElement).value)}
      >
        {#each statusOptions as opt}
          <option value={opt.id}>{opt.label}</option>
        {/each}
      </select>

      <!-- POV Input -->
      <div class="pov-pill">
        <i class="ti ti-user" style="font-size:0.7rem;"></i>
        <input
          type="text"
          class="pov-input"
          value={chapter.pov_character || ''}
          oninput={handlePovChange}
          placeholder="POV..."
        />
      </div>
    </div>

    <div class="footer-right">
      <span class="word-count-badge" title="Chapter Words">{wordCount}w</span>
      <button class="btn-jump-editor" onclick={(e) => { e.stopPropagation(); openInEditor(); }} title="Open in Manuscript Editor">
        <i class="ti ti-arrow-right"></i>
      </button>
    </div>
  </div>
</div>

<style>
  .cork-index-card {
    width: 290px;
    min-height: 250px;
    background: #1c2720;
    border: 1px solid var(--border-color);
    border-top: 4px solid var(--card-accent);
    border-radius: 6px;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4);
    display: flex;
    flex-direction: column;
    padding: 10px 14px;
    box-sizing: border-box;
    cursor: grab;
    transition: transform 0.12s ease, box-shadow 0.12s ease;
  }

  .cork-index-card:active {
    cursor: grabbing;
  }

  .cork-index-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5);
    border-color: rgba(197, 160, 89, 0.4);
  }

  .cork-index-card.selected {
    border-color: var(--accent);
    box-shadow: 0 0 0 2px var(--accent);
  }

  .card-pin-strip {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
  }

  .pin-thumbtack {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: var(--card-accent);
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.6);
  }

  .card-color-picker {
    display: flex;
    gap: 4px;
  }

  .color-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    border: 1px solid rgba(255, 255, 255, 0.2);
    cursor: pointer;
    padding: 0;
    transition: transform 0.1s;
  }

  .color-dot:hover, .color-dot.active {
    transform: scale(1.3);
    border-color: #fff;
  }

  .card-title-row {
    display: flex;
    align-items: center;
    gap: 6px;
    margin-bottom: 4px;
  }

  .card-number {
    font-size: 0.72rem;
    font-weight: 800;
    color: var(--card-accent);
    background: rgba(255, 255, 255, 0.05);
    padding: 2px 5px;
    border-radius: 3px;
  }

  .card-title-input {
    flex: 1;
    background: transparent;
    border: none;
    border-bottom: 1px solid transparent;
    color: var(--text-main);
    font-size: 0.95rem;
    font-weight: 700;
    outline: none;
  }

  .card-title-input:focus {
    border-bottom-color: var(--card-accent);
  }

  .card-subtitle-input {
    background: transparent;
    border: none;
    border-bottom: 1px solid transparent;
    color: var(--text-muted);
    font-size: 0.75rem;
    font-style: italic;
    outline: none;
    margin-bottom: 8px;
  }

  .card-subtitle-input:focus {
    border-bottom-color: var(--border-color);
  }

  .card-synopsis-textarea {
    flex: 1;
    min-height: 100px;
    background: rgba(0, 0, 0, 0.18);
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 4px;
    color: var(--text-main);
    font-size: 0.78rem;
    line-height: 1.45;
    padding: 6px 8px;
    resize: none;
    outline: none;
    margin-bottom: 8px;
  }

  .card-synopsis-textarea:focus {
    border-color: rgba(197, 160, 89, 0.3);
    background: rgba(0, 0, 0, 0.25);
  }

  .card-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-top: 1px solid rgba(255, 255, 255, 0.06);
    padding-top: 6px;
  }

  .footer-left {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .status-select {
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid var(--border-color);
    border-radius: 3px;
    color: var(--text-muted);
    font-size: 0.68rem;
    padding: 2px 4px;
    outline: none;
    cursor: pointer;
  }

  .pov-pill {
    display: flex;
    align-items: center;
    gap: 3px;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid var(--border-color);
    border-radius: 3px;
    padding: 1px 4px;
    color: var(--text-muted);
  }

  .pov-input {
    width: 60px;
    background: transparent;
    border: none;
    color: var(--text-main);
    font-size: 0.68rem;
    outline: none;
  }

  .footer-right {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .word-count-badge {
    font-size: 0.68rem;
    color: var(--text-muted);
  }

  .btn-jump-editor {
    width: 22px;
    height: 22px;
    border-radius: 4px;
    background: rgba(197, 160, 89, 0.15);
    border: 1px solid rgba(197, 160, 89, 0.3);
    color: var(--accent);
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    font-size: 0.75rem;
    transition: all 0.1s;
  }

  .btn-jump-editor:hover {
    background: var(--accent);
    color: #000;
  }
</style>
