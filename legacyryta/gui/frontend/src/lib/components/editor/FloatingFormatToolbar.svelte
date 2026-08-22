<script lang="ts">
  import { onMount, onDestroy } from 'svelte';
  import { astStore } from '../../stores/astStore.svelte';

  let visible = $state(false);
  let top = $state(0);
  let left = $state(0);
  let activeAlign = $state<string>('left');

  function updateSelectionPosition() {
    const selection = window.getSelection();
    if (!selection || selection.isCollapsed || selection.rangeCount === 0) {
      visible = false;
      return;
    }

    const range = selection.getRangeAt(0);
    const rect = range.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0) {
      visible = false;
      return;
    }

    // Check if selection is within the editor
    const container = document.querySelector('.fluid-canvas');
    if (!container || !container.contains(range.commonAncestorContainer)) {
      visible = false;
      return;
    }

    top = Math.max(10, rect.top - 48);
    left = Math.max(10, rect.left + rect.width / 2);
    visible = true;

    // Check current block alignment
    const bIdx = astStore.activeBlockIndex;
    const cIdx = astStore.activeChapterIndex;
    if (bIdx !== null && astStore.ast.chapters[cIdx]?.blocks[bIdx]) {
      activeAlign = (astStore.ast.chapters[cIdx].blocks[bIdx] as any).align || 'left';
    }
  }

  function execFormat(cmd: string, val: string = '') {
    document.execCommand(cmd, false, val);
    const selection = window.getSelection();
    if (selection && selection.rangeCount > 0) {
      let node: Node | null = selection.anchorNode;
      while (node && !(node as HTMLElement).isContentEditable && node.parentElement) {
        node = node.parentElement;
      }
      if (node && (node as HTMLElement).isContentEditable) {
        const text = (node as HTMLElement).innerHTML;
        const bIdx = astStore.activeBlockIndex;
        const cIdx = astStore.activeChapterIndex;
        if (bIdx !== null) {
          astStore.updateBlock(cIdx, bIdx, { text }, false);
        }
      }
    }
    setTimeout(updateSelectionPosition, 50);
  }

  function setAlignment(align: 'left' | 'center' | 'right' | 'justify') {
    const bIdx = astStore.activeBlockIndex;
    const cIdx = astStore.activeChapterIndex;
    if (bIdx !== null) {
      astStore.updateBlock(cIdx, bIdx, { align });
      activeAlign = align;
    }
  }

  function handleSelectionChange() {
    updateSelectionPosition();
  }

  onMount(() => {
    document.addEventListener('selectionchange', handleSelectionChange);
  });

  onDestroy(() => {
    document.removeEventListener('selectionchange', handleSelectionChange);
  });
</script>

{#if visible}
  <div
    class="floating-format-bar"
    style:top="{top}px"
    style:left="{left}px"
    onmousedown={(e) => e.preventDefault()}
  >
    <button class="fmt-btn" onclick={() => execFormat('bold')} title="Bold (Ctrl+B)">
      <b>B</b>
    </button>
    <button class="fmt-btn" onclick={() => execFormat('italic')} title="Italic (Ctrl+I)">
      <i>I</i>
    </button>
    <button class="fmt-btn" onclick={() => execFormat('underline')} title="Underline (Ctrl+U)">
      <u>U</u>
    </button>
    <button class="fmt-btn" onclick={() => execFormat('strikeThrough')} title="Strikethrough">
      <s>S</s>
    </button>

    <div class="fmt-sep"></div>

    <button
      class="fmt-btn {activeAlign === 'left' ? 'active' : ''}"
      onclick={() => setAlignment('left')}
      title="Align Left"
    >
      <i class="ti ti-align-left"></i>
    </button>
    <button
      class="fmt-btn {activeAlign === 'center' ? 'active' : ''}"
      onclick={() => setAlignment('center')}
      title="Align Center"
    >
      <i class="ti ti-align-center"></i>
    </button>
    <button
      class="fmt-btn {activeAlign === 'right' ? 'active' : ''}"
      onclick={() => setAlignment('right')}
      title="Align Right"
    >
      <i class="ti ti-align-right"></i>
    </button>
    <button
      class="fmt-btn {activeAlign === 'justify' ? 'active' : ''}"
      onclick={() => setAlignment('justify')}
      title="Align Justify"
    >
      <i class="ti ti-align-justified"></i>
    </button>
  </div>
{/if}

<style>
  .floating-format-bar {
    position: fixed;
    transform: translateX(-50%);
    z-index: 100;
    display: flex;
    align-items: center;
    gap: 3px;
    background: #18221b;
    border: 1px solid rgba(197, 160, 89, 0.4);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5);
    border-radius: 6px;
    padding: 4px 6px;
    backdrop-filter: blur(8px);
    animation: fadeIn 0.12s ease-out;
  }

  @keyframes fadeIn {
    from { opacity: 0; transform: translate(-50%, 6px); }
    to { opacity: 1; transform: translate(-50%, 0); }
  }

  .fmt-btn {
    width: 28px;
    height: 28px;
    border-radius: 4px;
    border: 1px solid transparent;
    background: transparent;
    color: var(--text-main);
    font-size: 0.82rem;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: all 0.1s ease;
  }

  .fmt-btn:hover {
    background: rgba(197, 160, 89, 0.2);
    color: var(--accent);
  }

  .fmt-btn.active {
    background: rgba(197, 160, 89, 0.25);
    color: var(--accent);
    border-color: rgba(197, 160, 89, 0.5);
  }

  .fmt-sep {
    width: 1px;
    height: 16px;
    background: var(--border-color);
    margin: 0 3px;
  }
</style>
