<script lang="ts">
  import { onMount } from 'svelte';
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
  let showOrnamentPicker = $state(false);

  const ornaments = ['⁂', '***', '• • •', '⚜', '❦', '❖', '───'];

  // Initialize and sync content without interrupting active typing
  $effect(() => {
    const textVal = block.text || '';
    if (editableEl && document.activeElement !== editableEl) {
      if (editableEl.innerHTML !== textVal) {
        editableEl.innerHTML = textVal;
      }
    }
  });

  onMount(() => {
    if (editableEl) {
      editableEl.innerHTML = block.text || '';
    }
  });

  function handleInput(e: Event) {
    const target = e.target as HTMLElement;
    const text = target.innerHTML;
    // Continuous typing update (debounced snapshotting)
    astStore.updateBlock(chapterIndex, bIdx, { text }, true);

    // Check for slash command trigger
    const plainText = target.innerText;
    if (plainText.startsWith('/')) {
      const query = plainText.slice(1);
      onSlashTrigger(bIdx, target, query);
    }
  }

  function handleKeydown(e: KeyboardEvent) {
    const target = e.target as HTMLElement;
    const isMac = typeof navigator !== 'undefined' && navigator.platform.toUpperCase().indexOf('MAC') >= 0;
    const isCmdOrCtrl = isMac ? e.metaKey : e.ctrlKey;

    // Formatting shortcuts: sync immediately on format
    if (isCmdOrCtrl && (e.key.toLowerCase() === 'b' || e.key.toLowerCase() === 'i' || e.key.toLowerCase() === 'u')) {
      setTimeout(() => {
        if (target) {
          astStore.updateBlock(chapterIndex, bIdx, { text: target.innerHTML }, true);
        }
      }, 20);
      return;
    }

    if (e.key === 'Enter' && !e.shiftKey) {
      if (block.type === 'paragraph' || block.type === 'heading') {
        e.preventDefault();
        astStore.addBlock(chapterIndex, 'paragraph', bIdx);
        setTimeout(() => onFocusNext(bIdx), 10);
      }
    } else if (e.key === 'Backspace') {
      const text = target.innerText || '';
      if (text === '' || text === '\n') {
        if (astStore.ast.chapters[chapterIndex]?.blocks.length > 1) {
          e.preventDefault();
          deleteThisBlock();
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

  function handleKeyup(e: KeyboardEvent) {
    const target = e.target as HTMLElement;
    const isMac = typeof navigator !== 'undefined' && navigator.platform.toUpperCase().indexOf('MAC') >= 0;
    const isCmdOrCtrl = isMac ? e.metaKey : e.ctrlKey;

    if (isCmdOrCtrl && (e.key.toLowerCase() === 'b' || e.key.toLowerCase() === 'i' || e.key.toLowerCase() === 'u')) {
      if (target) {
        astStore.updateBlock(chapterIndex, bIdx, { text: target.innerHTML }, true);
      }
    }
  }

  export function focusBlock() {
    if (editableEl) {
      editableEl.focus();
      const range = document.createRange();
      const sel = window.getSelection();
      range.selectNodeContents(editableEl);
      range.collapse(false);
      sel?.removeAllRanges();
      sel?.addRange(range);
    }
  }

  function changeHeadingLevel(newLevel: number) {
    astStore.updateBlock(chapterIndex, bIdx, { level: newLevel }, false);
  }

  function selectOrnament(ornament: string) {
    astStore.updateBlock(chapterIndex, bIdx, { ornament }, false);
    showOrnamentPicker = false;
  }

  function deleteThisBlock() {
    if (astStore.ast.chapters[chapterIndex]?.blocks.length > 1) {
      astStore.deleteBlock(chapterIndex, bIdx);
    } else {
      // Clear content if it's the only remaining block
      astStore.updateBlock(chapterIndex, bIdx, { text: '', type: 'paragraph' }, false);
      if (editableEl) editableEl.innerHTML = '';
    }
  }

  function duplicateThisBlock() {
    const serialized = JSON.stringify(block);
    const copy = JSON.parse(serialized);
    astStore.saveSnapshot();
    const ch = astStore.ast.chapters[chapterIndex];
    if (ch) {
      ch.blocks.splice(bIdx + 1, 0, copy);
      uiStore.showToast('Block duplicated', 'info');
    }
  }
</script>

<div
  class="block-node-wrap {isSelected ? 'selected' : ''} {isDropTarget ? `drop-${dropPosition}` : ''} type-{block.type}"
  ondragover={(e) => onDragOver(bIdx, e)}
  ondrop={(e) => onDrop(bIdx, e)}
>
  <!-- Gutter Controls: Drag Handle & Type Tag -->
  <div class="block-gutter">
    <div
      class="gutter-handle"
      draggable="true"
      ondragstart={(e) => onDragStart(bIdx, e)}
      title="Drag to reorder • Click to select"
      onclick={() => astStore.activeBlockIndex = bIdx}
    >
      <i class="ti ti-grip-vertical"></i>
    </div>

    {#if block.type === 'heading'}
      <div class="gutter-tag heading-tag" title="Heading Level (click to cycle)" onclick={() => changeHeadingLevel(((block.level || 1) % 3) + 1)}>
        H{block.level || 1}
      </div>
    {:else if block.type === 'quote'}
      <div class="gutter-tag quote-tag">“</div>
    {:else if block.type === 'callout'}
      <div class="gutter-tag callout-tag">💡</div>
    {/if}
  </div>

  <!-- Unified Fluid Content Body -->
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
        onkeyup={handleKeyup}
        onfocus={() => astStore.activeBlockIndex = bIdx}
      ></div>

    {:else if block.type === 'heading'}
      <div
        bind:this={editableEl}
        class="block-editable heading-node level-{block.level || 1}"
        contenteditable="true"
        data-placeholder="Heading title..."
        style:text-align={(block as any).align || 'inherit'}
        oninput={handleInput}
        onkeydown={handleKeydown}
        onkeyup={handleKeyup}
        onfocus={() => astStore.activeBlockIndex = bIdx}
      ></div>

    {:else if block.type === 'quote'}
      <div class="quote-fluid-box" style:text-align={(block as any).align || 'inherit'}>
        <div
          bind:this={editableEl}
          class="block-editable quote-node"
          contenteditable="true"
          data-placeholder="Inspirational quotation or epigraph..."
          oninput={handleInput}
          onkeydown={handleKeydown}
          onkeyup={handleKeyup}
          onfocus={() => astStore.activeBlockIndex = bIdx}
        ></div>
        <div class="quote-inline-author">
          <input
            type="text"
            class="quote-author-input"
            value={block.author || ''}
            oninput={(e) => astStore.updateBlock(chapterIndex, bIdx, { author: (e.target as HTMLInputElement).value }, true)}
            placeholder="— Attribution / Author"
          />
        </div>
      </div>

    {:else if block.type === 'callout'}
      <div class="callout-fluid-box callout-{block.callout_type || 'note'}">
        <div class="callout-top-bar">
          <select
            class="callout-type-pill"
            value={block.callout_type || 'note'}
            onchange={(e) => astStore.updateBlock(chapterIndex, bIdx, { callout_type: (e.target as HTMLSelectElement).value }, false)}
          >
            <option value="note">📌 Note</option>
            <option value="tip">💡 Tip</option>
            <option value="warning">⚠️ Warning</option>
            <option value="important">⭐ Important</option>
            <option value="quote">💬 Quote</option>
          </select>
          <input
            type="text"
            class="callout-title-inline"
            value={block.title || ''}
            oninput={(e) => astStore.updateBlock(chapterIndex, bIdx, { title: (e.target as HTMLInputElement).value }, true)}
            placeholder="Callout Title (optional)..."
          />
        </div>
        <textarea
          class="callout-body-inline"
          rows="2"
          value={block.body || ''}
          oninput={(e) => astStore.updateBlock(chapterIndex, bIdx, { body: (e.target as HTMLTextAreaElement).value }, true)}
          placeholder="Write highlighted callout text..."
        ></textarea>
      </div>

    {:else if block.type === 'scene_break'}
      <div class="scene-break-fluid-wrap">
        <div
          class="scene-break-ornament-btn"
          onclick={() => showOrnamentPicker = !showOrnamentPicker}
          title="Click to change flourish ornament"
        >
          {block.ornament || '⁂'}
        </div>

        {#if showOrnamentPicker}
          <div class="ornament-popover" onclick={(e) => e.stopPropagation()}>
            {#each ornaments as orn}
              <button
                class="ornament-opt {orn === (block.ornament || '⁂') ? 'active' : ''}"
                onclick={() => selectOrnament(orn)}
              >
                {orn}
              </button>
            {/each}
          </div>
        {/if}
      </div>

    {:else if block.type === 'image'}
      <div class="image-fluid-wrap">
        {#if block.src}
          <img src={block.src} alt={block.caption || 'Figure'} class="fluid-image-preview" />
        {:else}
          <div class="image-placeholder-drop" onclick={() => uiStore.openCropper('cover_image', 'freeform', (url) => astStore.updateBlock(chapterIndex, bIdx, { src: url }, false))}>
            <i class="ti ti-photo" style="font-size:1.8rem; color:var(--accent);"></i>
            <span style="font-size:0.8rem; color:var(--text-muted);">Click to upload figure or paste URL below</span>
          </div>
        {/if}
        <div class="image-caption-row">
          <input
            type="text"
            class="image-caption-inline"
            value={block.caption || ''}
            oninput={(e) => astStore.updateBlock(chapterIndex, bIdx, { caption: (e.target as HTMLInputElement).value }, true)}
            placeholder="Figure caption (e.g. Figure 1: Architectural Map)..."
          />
        </div>
      </div>

    {:else if block.type === 'page_break'}
      <div class="page-break-fluid-rule">
        <div class="page-break-line"></div>
        <span class="page-break-pill">
          <i class="ti ti-scissors"></i>
          <span>Page Break</span>
        </span>
        <div class="page-break-line"></div>
      </div>

    {:else if block.type === 'comment'}
      <div class="comment-fluid-wrap">
        <i class="ti ti-message-circle" style="color:var(--warning); margin-top:2px;"></i>
        <textarea
          class="comment-inline-textarea"
          rows="1"
          value={block.text || ''}
          oninput={(e) => astStore.updateBlock(chapterIndex, bIdx, { text: (e.target as HTMLTextAreaElement).value }, true)}
          placeholder="Editorial note / review comment..."
        ></textarea>
      </div>
    {/if}
  </div>

  <!-- Subtle Block Actions (Hover Triggered) -->
  <div class="block-actions-gutter">
    <button
      class="subtle-action-btn"
      onclick={duplicateThisBlock}
      title="Duplicate block"
    >
      <i class="ti ti-copy"></i>
    </button>
    <button
      class="subtle-action-btn delete-btn"
      onclick={deleteThisBlock}
      title="Delete block (Backspace/Del)"
    >
      <i class="ti ti-trash"></i>
    </button>
  </div>
</div>

<style>
  .block-node-wrap {
    position: relative;
    display: flex;
    align-items: flex-start;
    gap: 8px;
    padding: 4px 0;
    border-radius: 4px;
    transition: all 0.12s ease;
  }

  .block-node-wrap:hover .gutter-handle,
  .block-node-wrap:hover .block-actions-gutter {
    opacity: 0.75;
  }

  .block-node-wrap.selected {
    background: rgba(197, 160, 89, 0.02);
  }

  .block-node-wrap.drop-top {
    border-top: 2px solid var(--accent);
  }

  .block-node-wrap.drop-bottom {
    border-bottom: 2px solid var(--accent);
  }

  .block-gutter {
    width: 24px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 2px;
    margin-top: 4px;
    user-select: none;
    flex-shrink: 0;
  }

  .gutter-handle {
    width: 20px;
    height: 22px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--text-muted);
    opacity: 0;
    cursor: grab;
    border-radius: 3px;
    transition: all 0.12s ease;
  }

  .gutter-handle:hover {
    color: var(--accent);
    background: rgba(197, 160, 89, 0.15);
    opacity: 1 !important;
  }

  .gutter-tag {
    font-size: 0.6rem;
    font-weight: 700;
    color: var(--accent);
    opacity: 0.5;
    cursor: pointer;
  }

  .gutter-tag:hover {
    opacity: 1;
  }

  .block-content-area {
    flex: 1;
    min-width: 0;
  }

  .block-editable {
    outline: none;
    line-height: 1.7;
    font-size: 1.05rem;
    color: var(--text-main);
    word-break: break-word;
    white-space: pre-wrap;
    min-height: 26px;
  }

  .block-editable[contenteditable]:empty:before {
    content: attr(data-placeholder);
    color: var(--text-muted);
    opacity: 0.4;
    pointer-events: none;
  }

  .paragraph-node {
    margin-bottom: 0.4em;
  }

  /* Unified Heading Styles */
  .heading-node {
    font-weight: 700;
    color: var(--text-main);
    letter-spacing: -0.01em;
    margin-top: 0.6em;
    margin-bottom: 0.2em;
    line-height: 1.3;
  }

  .heading-node.level-1 { font-size: 1.75rem; }
  .heading-node.level-2 { font-size: 1.4rem; }
  .heading-node.level-3 { font-size: 1.15rem; }

  /* Fluid Blockquote */
  .quote-fluid-box {
    border-left: 2.5px solid var(--accent);
    padding: 6px 0 6px 16px;
    margin: 10px 0;
    background: rgba(197, 160, 89, 0.03);
    border-radius: 0 4px 4px 0;
  }

  .quote-node {
    font-style: italic;
    font-size: 1.05rem;
    color: var(--text-main);
  }

  .quote-inline-author {
    margin-top: 6px;
    display: flex;
    justify-content: flex-end;
  }

  .quote-author-input {
    background: transparent;
    border: none;
    color: var(--text-muted);
    font-size: 0.82rem;
    font-style: italic;
    text-align: right;
    outline: none;
    width: 200px;
  }

  /* Fluid Callout */
  .callout-fluid-box {
    border-left: 3.5px solid var(--accent);
    background: rgba(197, 160, 89, 0.05);
    border-radius: 0 6px 6px 0;
    padding: 10px 14px;
    margin: 10px 0;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .callout-top-bar {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .callout-type-pill {
    padding: 1px 6px;
    font-size: 0.7rem;
    font-weight: 600;
    border-radius: 4px;
    border: 1px solid rgba(197, 160, 89, 0.25);
    background: rgba(0, 0, 0, 0.2);
    color: var(--accent);
    outline: none;
    cursor: pointer;
  }

  .callout-title-inline {
    flex: 1;
    background: transparent;
    border: none;
    font-weight: 700;
    font-size: 0.88rem;
    color: var(--text-main);
    outline: none;
  }

  .callout-body-inline {
    background: transparent;
    border: none;
    color: var(--text-main);
    font-size: 0.92rem;
    line-height: 1.55;
    outline: none;
    resize: none;
  }

  /* Fluid Scene Break */
  .scene-break-fluid-wrap {
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 14px 0;
    margin: 6px 0;
  }

  .scene-break-ornament-btn {
    font-size: 1.5rem;
    color: var(--accent);
    cursor: pointer;
    padding: 4px 16px;
    border-radius: 4px;
    transition: all 0.15s ease;
  }

  .scene-break-ornament-btn:hover {
    background: rgba(197, 160, 89, 0.12);
    transform: scale(1.1);
  }

  .ornament-popover {
    position: absolute;
    top: 100%;
    z-index: 50;
    background: #18221b;
    border: 1px solid var(--border-color);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5);
    border-radius: 6px;
    padding: 6px;
    display: flex;
    gap: 6px;
  }

  .ornament-opt {
    padding: 4px 8px;
    background: transparent;
    border: 1px solid transparent;
    border-radius: 4px;
    color: var(--text-main);
    font-size: 1.1rem;
    cursor: pointer;
  }

  .ornament-opt:hover,
  .ornament-opt.active {
    background: rgba(197, 160, 89, 0.2);
    border-color: rgba(197, 160, 89, 0.4);
    color: var(--accent);
  }

  /* Fluid Image Figure */
  .image-fluid-wrap {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
    padding: 12px 0;
    margin: 8px 0;
  }

  .fluid-image-preview {
    max-height: 280px;
    max-width: 100%;
    object-fit: contain;
    border-radius: 4px;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.3);
  }

  .image-placeholder-drop {
    width: 100%;
    height: 120px;
    border: 2px dashed rgba(197, 160, 89, 0.3);
    border-radius: 6px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 6px;
    cursor: pointer;
    background: rgba(0, 0, 0, 0.1);
    transition: all 0.15s ease;
  }

  .image-placeholder-drop:hover {
    border-color: var(--accent);
    background: rgba(197, 160, 89, 0.05);
  }

  .image-caption-row {
    width: 100%;
    text-align: center;
  }

  .image-caption-inline {
    width: 80%;
    background: transparent;
    border: none;
    font-size: 0.82rem;
    font-style: italic;
    color: var(--text-muted);
    text-align: center;
    outline: none;
  }

  /* Fluid Page Break */
  .page-break-fluid-rule {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 16px 0;
    margin: 8px 0;
    user-select: none;
  }

  .page-break-line {
    flex: 1;
    height: 1px;
    background: rgba(197, 160, 89, 0.2);
  }

  .page-break-pill {
    display: flex;
    align-items: center;
    gap: 5px;
    padding: 2px 8px;
    font-size: 0.68rem;
    color: var(--text-muted);
    background: rgba(0, 0, 0, 0.2);
    border: 1px solid rgba(197, 160, 89, 0.15);
    border-radius: 12px;
  }

  /* Fluid Editorial Comment */
  .comment-fluid-wrap {
    display: flex;
    align-items: flex-start;
    gap: 8px;
    padding: 6px 10px;
    background: rgba(245, 158, 11, 0.05);
    border-left: 2.5px solid var(--warning);
    border-radius: 0 4px 4px 0;
    margin: 4px 0;
  }

  .comment-inline-textarea {
    flex: 1;
    background: transparent;
    border: none;
    color: var(--text-muted);
    font-size: 0.82rem;
    outline: none;
    resize: none;
    font-style: italic;
  }

  /* Subtle Gutter Actions */
  .block-actions-gutter {
    display: flex;
    align-items: center;
    gap: 2px;
    opacity: 0;
    transition: opacity 0.15s ease;
    margin-top: 4px;
  }

  .subtle-action-btn {
    width: 22px;
    height: 22px;
    border: none;
    border-radius: 4px;
    background: transparent;
    color: var(--text-muted);
    font-size: 0.78rem;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: all 0.12s ease;
  }

  .subtle-action-btn:hover {
    color: var(--text-main);
    background: rgba(255, 255, 255, 0.08);
  }

  .subtle-action-btn.delete-btn:hover {
    color: var(--danger);
    background: rgba(239, 68, 68, 0.15);
  }
</style>
