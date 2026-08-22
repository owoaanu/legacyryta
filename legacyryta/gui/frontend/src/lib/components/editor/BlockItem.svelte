<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore } from '../../stores/uiStore.svelte';
  import type { BlockNode } from '../../types';

  interface Props {
    block: BlockNode;
    bIdx: number;
    chapterIndex: number;
    isSelected: boolean;
    isDropTarget: boolean;
    dropPosition: 'top' | 'bottom' | null;
    onDragStart: (bIdx: number, e: DragEvent) => void;
    onDragOver: (bIdx: number, e: DragEvent) => void;
    onDrop: (bIdx: number, e: DragEvent) => void;
    onSlashTrigger: (bIdx: number, el: HTMLElement, query: string) => void;
    onFocusNext: (bIdx: number) => void;
    onFocusPrev: (bIdx: number) => void;
  }

  let {
    block,
    bIdx,
    chapterIndex,
    isSelected,
    isDropTarget,
    dropPosition,
    onDragStart,
    onDragOver,
    onDrop,
    onSlashTrigger,
    onFocusNext,
    onFocusPrev
  }: Props = $props();

  let editableEl = $state<HTMLElement>();

  function handleInput(e: Event) {
    const target = e.target as HTMLElement;
    const text = target.innerHTML;
    astStore.updateBlock(chapterIndex, bIdx, { text });

    // Check for slash command trigger
    const plainText = target.innerText;
    if (plainText.startsWith('/')) {
      const query = plainText.slice(1);
      onSlashTrigger(bIdx, target, query);
    }
  }

  function handleKeydown(e: KeyboardEvent) {
    const target = e.target as HTMLElement;

    if (e.key === 'Enter' && !e.shiftKey) {
      if (block.type === 'paragraph' || block.type === 'heading') {
        e.preventDefault();
        // Insert new paragraph after current block
        astStore.addBlock(chapterIndex, 'paragraph', bIdx);
        setTimeout(() => onFocusNext(bIdx), 10);
      }
    } else if (e.key === 'Backspace') {
      const text = target.innerText || '';
      if (text === '' || text === '\n') {
        if (astStore.ast.chapters[chapterIndex]?.blocks.length > 1) {
          e.preventDefault();
          astStore.deleteBlock(chapterIndex, bIdx);
          setTimeout(() => onFocusPrev(bIdx), 10);
        }
      }
    } else if (e.key === 'ArrowUp') {
      const sel = window.getSelection();
      if (sel && sel.anchorOffset === 0) {
        onFocusPrev(bIdx);
      }
    } else if (e.key === 'ArrowDown') {
      const sel = window.getSelection();
      if (sel && target.innerText && sel.anchorOffset >= target.innerText.length) {
        onFocusNext(bIdx);
      }
    }
  }

  export function focusBlock() {
    if (editableEl) {
      editableEl.focus();
      // Place cursor at end
      const range = document.createRange();
      const sel = window.getSelection();
      range.selectNodeContents(editableEl);
      range.collapse(false);
      sel?.removeAllRanges();
      sel?.addRange(range);
    }
  }
</script>

<div
  class="block-node-wrap {isSelected ? 'selected' : ''} {isDropTarget ? `drop-${dropPosition}` : ''}"
  ondragover={(e) => onDragOver(bIdx, e)}
  ondrop={(e) => onDrop(bIdx, e)}
>
  <!-- Gutter Drag Handle -->
  <div
    class="block-gutter-handle"
    draggable="true"
    ondragstart={(e) => onDragStart(bIdx, e)}
    title="Drag to reorder block • Click to select"
    onclick={() => astStore.activeBlockIndex = bIdx}
  >
    <i class="ti ti-grip-vertical"></i>
  </div>

  <!-- Block Body Content -->
  <div class="block-content-area">
    {#if block.type === 'paragraph'}
      <div
        bind:this={editableEl}
        class="block-editable paragraph-node"
        contenteditable="true"
        data-placeholder="Write paragraph... (press '/' for commands)"
        style:text-align={(block as any).align || 'inherit'}
        oninput={handleInput}
        onkeydown={handleKeydown}
        onfocus={() => astStore.activeBlockIndex = bIdx}
      >
        {@html block.text || ''}
      </div>

    {:else if block.type === 'heading'}
      <div class="heading-node-wrap">
        <span class="heading-badge">H{block.level || 1}</span>
        <div
          bind:this={editableEl}
          class="block-editable heading-node level-{block.level || 1}"
          contenteditable="true"
          data-placeholder="Heading text..."
          style:text-align={(block as any).align || 'inherit'}
          oninput={handleInput}
          onkeydown={handleKeydown}
          onfocus={() => astStore.activeBlockIndex = bIdx}
        >
          {@html block.text || ''}
        </div>
      </div>

    {:else if block.type === 'quote'}
      <div class="quote-node-wrap">
        <div
          bind:this={editableEl}
          class="block-editable quote-node"
          contenteditable="true"
          data-placeholder="Inspirational quotation..."
          style:text-align={(block as any).align || 'inherit'}
          oninput={handleInput}
          onkeydown={handleKeydown}
          onfocus={() => astStore.activeBlockIndex = bIdx}
        >
          {@html block.text || ''}
        </div>
        <div class="quote-author-row">
          <input
            type="text"
            class="quote-author-input"
            value={block.author || ''}
            oninput={(e) => astStore.updateBlock(chapterIndex, bIdx, { author: (e.target as HTMLInputElement).value })}
            placeholder="— Attribution / Author"
          />
        </div>
      </div>

    {:else if block.type === 'callout'}
      <div class="callout-node-wrap callout-{block.callout_type || 'note'}">
        <div class="callout-header-row">
          <select
            class="callout-type-select"
            value={block.callout_type || 'note'}
            onchange={(e) => astStore.updateBlock(chapterIndex, bIdx, { callout_type: (e.target as HTMLSelectElement).value })}
          >
            <option value="note">Note</option>
            <option value="tip">Tip</option>
            <option value="warning">Warning</option>
            <option value="important">Important</option>
            <option value="quote">Quote</option>
          </select>
          <input
            type="text"
            class="callout-title-input"
            value={block.title || ''}
            oninput={(e) => astStore.updateBlock(chapterIndex, bIdx, { title: (e.target as HTMLInputElement).value })}
            placeholder="Callout Title (optional)"
          />
        </div>
        <textarea
          class="callout-body-textarea"
          rows="2"
          value={block.body || ''}
          oninput={(e) => astStore.updateBlock(chapterIndex, bIdx, { body: (e.target as HTMLTextAreaElement).value })}
          placeholder="Callout content..."
        ></textarea>
      </div>

    {:else if block.type === 'scene_break'}
      <div class="scene-break-node-wrap">
        <span class="scene-break-ornament">{block.ornament || '⁂'}</span>
        <select
          class="scene-break-select"
          value={block.ornament || '⁂'}
          onchange={(e) => astStore.updateBlock(chapterIndex, bIdx, { ornament: (e.target as HTMLSelectElement).value })}
        >
          <option value="⁂">⁂ Asterism</option>
          <option value="***">*** Asterisks</option>
          <option value="• • •">• • • Bullets</option>
          <option value="⚜">⚜ Fleur-de-lis</option>
          <option value="❦">❦ Hedera Leaf</option>
          <option value="❖">❖ Diamond</option>
          <option value="───">─── Rule Line</option>
        </select>
      </div>

    {:else if block.type === 'image'}
      <div class="image-node-wrap">
        {#if block.src}
          <img src={block.src} alt={block.caption || 'Figure'} class="image-preview" />
        {/if}
        <div style="display:flex; gap:8px; width:100%;">
          <input
            type="text"
            class="input-sm"
            style="flex:2;"
            value={block.src || ''}
            oninput={(e) => astStore.updateBlock(chapterIndex, bIdx, { src: (e.target as HTMLInputElement).value })}
            placeholder="Image path or data URL..."
          />
          <input
            type="text"
            class="input-sm"
            style="flex:3;"
            value={block.caption || ''}
            oninput={(e) => astStore.updateBlock(chapterIndex, bIdx, { caption: (e.target as HTMLInputElement).value })}
            placeholder="Figure caption (optional)"
          />
        </div>
      </div>

    {:else if block.type === 'page_break'}
      <div class="page-break-node-wrap">
        <i class="ti ti-scissors"></i>
        <span>Page Break ({block.break_type || 'standard'})</span>
      </div>

    {:else if block.type === 'comment'}
      <div class="comment-node-wrap">
        <i class="ti ti-message-circle" style="color:var(--warning); margin-top:2px;"></i>
        <textarea
          class="comment-textarea"
          rows="2"
          value={block.text || ''}
          oninput={(e) => astStore.updateBlock(chapterIndex, bIdx, { text: (e.target as HTMLTextAreaElement).value })}
          placeholder="Editorial note / critique..."
        ></textarea>
      </div>
    {/if}
  </div>
</div>

<style>
  .block-node-wrap {
    position: relative;
    display: flex;
    align-items: flex-start;
    gap: 8px;
    padding: 3px 0;
    border-radius: 4px;
    transition: all 0.12s ease;
  }

  .block-node-wrap:hover .block-gutter-handle {
    opacity: 0.8;
  }

  .block-node-wrap.selected {
    background: rgba(197, 160, 89, 0.03);
  }

  .block-node-wrap.drop-top {
    border-top: 2px solid var(--accent);
  }

  .block-node-wrap.drop-bottom {
    border-bottom: 2px solid var(--accent);
  }

  .block-gutter-handle {
    width: 20px;
    height: 24px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--text-muted);
    opacity: 0;
    cursor: grab;
    user-select: none;
    border-radius: 3px;
    transition: opacity 0.15s ease;
    margin-top: 4px;
  }

  .block-gutter-handle:hover {
    color: var(--accent);
    background: rgba(197, 160, 89, 0.15);
    opacity: 1 !important;
  }

  .block-gutter-handle:active {
    cursor: grabbing;
  }

  .block-content-area {
    flex: 1;
    min-width: 0;
  }

  .block-editable {
    outline: none;
    line-height: 1.65;
    font-size: 1rem;
    color: var(--text-main);
    word-break: break-word;
    white-space: pre-wrap;
    min-height: 28px;
  }

  .block-editable[contenteditable]:empty:before {
    content: attr(data-placeholder);
    color: var(--text-muted);
    opacity: 0.5;
    pointer-events: none;
  }

  .paragraph-node {
    font-family: inherit;
  }

  .heading-node-wrap {
    display: flex;
    align-items: center;
    gap: 8px;
    margin: 8px 0 4px 0;
  }

  .heading-badge {
    font-size: 0.65rem;
    font-weight: 700;
    padding: 1px 4px;
    border-radius: 3px;
    background: rgba(197, 160, 89, 0.15);
    color: var(--accent);
  }

  .heading-node {
    font-weight: 700;
    color: var(--text-main);
  }

  .heading-node.level-1 { font-size: 1.45rem; }
  .heading-node.level-2 { font-size: 1.25rem; }
  .heading-node.level-3 { font-size: 1.1rem; }

  .quote-node-wrap {
    border-left: 3px solid var(--accent);
    padding: 6px 0 6px 14px;
    margin: 8px 0;
    background: rgba(197, 160, 89, 0.04);
    border-radius: 0 6px 6px 0;
  }

  .quote-node {
    font-style: italic;
    font-size: 1.02rem;
  }

  .quote-author-row {
    margin-top: 4px;
  }

  .quote-author-input {
    background: transparent;
    border: none;
    border-bottom: 1px dashed rgba(255, 255, 255, 0.1);
    color: var(--text-muted);
    font-size: 0.78rem;
    padding: 2px 4px;
    outline: none;
    width: 220px;
  }

  .callout-node-wrap {
    border-left: 4px solid var(--accent);
    background: var(--card-bg);
    border-radius: 0 6px 6px 0;
    padding: 10px 12px;
    margin: 8px 0;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .callout-header-row {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .callout-type-select {
    padding: 2px 6px;
    font-size: 0.72rem;
    border-radius: 4px;
    border: 1px solid var(--border-color);
    background: var(--panel-bg);
    color: var(--text-main);
  }

  .callout-title-input {
    flex: 1;
    background: transparent;
    border: none;
    border-bottom: 1px dashed rgba(255, 255, 255, 0.1);
    color: var(--text-main);
    font-weight: 600;
    font-size: 0.85rem;
    outline: none;
  }

  .callout-body-textarea {
    background: transparent;
    border: none;
    color: var(--text-main);
    font-size: 0.9rem;
    line-height: 1.5;
    outline: none;
    resize: vertical;
  }

  .scene-break-node-wrap {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 14px;
    padding: 12px 0;
  }

  .scene-break-ornament {
    font-size: 1.4rem;
    color: var(--accent);
  }

  .scene-break-select {
    padding: 2px 6px;
    font-size: 0.75rem;
    border-radius: 4px;
    border: 1px solid var(--border-color);
    background: var(--card-bg);
    color: var(--text-main);
  }

  .image-node-wrap {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
    padding: 10px;
    background: var(--card-bg);
    border: 1px solid var(--border-color);
    border-radius: 6px;
    margin: 8px 0;
  }

  .image-preview {
    max-height: 200px;
    max-width: 100%;
    object-fit: contain;
    border-radius: 4px;
  }

  .page-break-node-wrap {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    padding: 10px 0;
    color: var(--text-muted);
    font-size: 0.78rem;
    border-top: 1px dashed rgba(197, 160, 89, 0.3);
    border-bottom: 1px dashed rgba(197, 160, 89, 0.3);
    margin: 12px 0;
  }

  .comment-node-wrap {
    display: flex;
    align-items: flex-start;
    gap: 8px;
    padding: 8px 10px;
    background: rgba(245, 158, 11, 0.06);
    border-left: 3px solid var(--warning);
    border-radius: 0 6px 6px 0;
    margin: 6px 0;
  }

  .comment-textarea {
    flex: 1;
    background: transparent;
    border: none;
    color: var(--text-main);
    font-size: 0.85rem;
    outline: none;
    resize: vertical;
  }
</style>
