<script lang="ts">
  import { onMount, onDestroy } from 'svelte';
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore } from '../../stores/uiStore.svelte';
  import { runAIAssist } from '../../stores/api';

  let visible = $state(false);
  let top = $state(0);
  let left = $state(0);
  let activeAlign = $state<string>('left');

  // In-Line AI Lens States
  let aiMenuOpen = $state(false);
  let aiLoading = $state(false);
  let aiCardOpen = $state(false);
  let aiSuggestion = $state<any>(null);
  let activeAction = $state('polish');
  let selectedText = $state('');
  let savedRange = $state<Range | null>(null);

  const aiActions = [
    { id: 'polish', label: 'Polish Prose', icon: 'ti-sparkles', category: 'Style' },
    { id: 'condense', label: 'Condense & Tighten', icon: 'ti-cut', category: 'Style' },
    { id: 'expand', label: 'Expand Sensory Details', icon: 'ti-zoom-in', category: 'Style' },
    { id: 'rewrite', label: 'Creative Rewrite', icon: 'ti-refresh', category: 'Style' },
    { id: 'tone', label: 'Shift Tone (Dramatic)', icon: 'ti-masks-theater', category: 'Voice' },
    { id: 'dialogue_check', label: 'Dialogue Voice Check', icon: 'ti-message-circle', category: 'Voice' },
    { id: 'continue', label: 'Continue Writing', icon: 'ti-pencil', category: 'Voice' },
    { id: 'chapter_hook', label: 'Hook & Cliffhanger', icon: 'ti-fish-hook', category: 'Voice' },
    { id: 'pacing', label: 'Pacing & Tension Audit', icon: 'ti-activity', category: 'Analysis' },
    { id: 'summarize', label: 'Summarize Selection', icon: 'ti-file-description', category: 'Analysis' },
  ];

  function updateSelectionPosition() {
    // If AI card is currently open, do not auto-close on selection shifts
    if (aiCardOpen) return;

    const selection = window.getSelection();
    if (!selection || selection.isCollapsed || selection.rangeCount === 0) {
      if (!aiMenuOpen) {
        visible = false;
      }
      return;
    }

    const range = selection.getRangeAt(0);
    const text = selection.toString();
    if (!text || text.trim().length === 0) {
      if (!aiMenuOpen) visible = false;
      return;
    }

    const rect = range.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0) {
      if (!aiMenuOpen) visible = false;
      return;
    }

    // Check if selection is within the editor
    const container = document.querySelector('.fluid-canvas');
    if (!container || !container.contains(range.commonAncestorContainer)) {
      if (!aiMenuOpen) visible = false;
      return;
    }

    selectedText = text;
    savedRange = range.cloneRange();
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

  async function triggerAIAction(actionId: string, option: string = '') {
    if (!selectedText.trim()) return;

    activeAction = actionId;
    aiMenuOpen = false;
    aiLoading = true;
    aiCardOpen = true;

    try {
      const res = await runAIAssist(
        actionId,
        selectedText,
        option,
        astStore.ast.story_bible
      );
      aiSuggestion = res;
    } catch (err: any) {
      uiStore.showToast(err.message || 'AI action failed', 'error');
      aiCardOpen = false;
    } finally {
      aiLoading = false;
    }
  }

  function acceptAISuggestion() {
    if (!aiSuggestion || !aiSuggestion.result) return;
    
    const bIdx = astStore.activeBlockIndex;
    const cIdx = astStore.activeChapterIndex;
    
    if (bIdx !== null && cIdx !== null && astStore.ast.chapters[cIdx]?.blocks[bIdx]) {
      astStore.saveSnapshot();
      const currentBlock = astStore.ast.chapters[cIdx].blocks[bIdx];
      const blockText = (currentBlock as any).text || '';
      
      // Clean up suggestion text if needed
      let replacement = aiSuggestion.result;
      if (replacement.startsWith('[Polished]: ')) {
        replacement = replacement.replace('[Polished]: ', '');
      }

      // Replace occurrence in block text
      if (blockText.includes(selectedText)) {
        const updated = blockText.replace(selectedText, replacement);
        astStore.updateBlock(cIdx, bIdx, { text: updated }, false);
      } else {
        // Direct DOM selection replace if range is active
        try {
          if (savedRange) {
            savedRange.deleteContents();
            savedRange.insertNode(document.createTextNode(replacement));
          }
        } catch {
          // Fallback
        }
      }

      uiStore.showToast('AI suggestion applied to block', 'success');
    }

    closeAICard();
  }

  function closeAICard() {
    aiCardOpen = false;
    aiSuggestion = null;
    aiMenuOpen = false;
    visible = false;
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

{#if visible || aiCardOpen}
  <div
    class="floating-format-bar-wrapper"
    style:top="{top}px"
    style:left="{left}px"
    onmousedown={(e) => e.stopPropagation()}
  >
    <!-- Main Floating Formatting Toolbar -->
    {#if visible && !aiCardOpen}
      <div class="floating-format-bar">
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

        <div class="fmt-sep"></div>

        <!-- In-Line AI Lens Trigger Button -->
        <button
          class="fmt-btn ai-lens-trigger {aiMenuOpen ? 'active' : ''}"
          onclick={() => aiMenuOpen = !aiMenuOpen}
          title="AI Lens: 10 Contextual Co-Writer Actions"
        >
          <i class="ti ti-sparkles"></i>
          <span>AI</span>
        </button>
      </div>
    {/if}

    <!-- AI Action Dropdown Menu -->
    {#if aiMenuOpen && !aiCardOpen}
      <div class="ai-dropdown-menu">
        <div class="ai-menu-header">
          <i class="ti ti-sparkles" style="color:var(--accent);"></i>
          <span>In-Line AI Assistant</span>
        </div>
        <div class="ai-actions-list">
          {#each aiActions as act}
            <button
              class="ai-action-item"
              onclick={() => triggerAIAction(act.id)}
            >
              <i class="ti {act.icon}"></i>
              <span class="act-label">{act.label}</span>
              <span class="act-cat">{act.category}</span>
            </button>
          {/each}
        </div>
      </div>
    {/if}

    <!-- In-Line Diff / Suggestion Card -->
    {#if aiCardOpen}
      <div class="ai-diff-card">
        <div class="diff-card-header">
          <div style="display:flex; align-items:center; gap:6px;">
            <i class="ti ti-sparkles" style="color:var(--accent);"></i>
            <span style="font-weight:700; font-size:0.82rem; text-transform:capitalize;">
              AI Suggestion ({activeAction.replace('_', ' ')})
            </span>
          </div>
          <button class="btn-icon" onclick={closeAICard} style="font-size:0.75rem;">✕</button>
        </div>

        {#if aiLoading}
          <div class="diff-loading">
            <i class="ti ti-loader-2 ti-spin" style="font-size:1.4rem; color:var(--accent);"></i>
            <div>Consulting Gemini AI Co-Writer...</div>
          </div>
        {:else if aiSuggestion}
          <div class="diff-body">
            <!-- Original Text Snippet -->
            <div class="diff-original">
              <span class="diff-label">Original:</span>
              <span class="diff-orig-text">{selectedText}</span>
            </div>

            <!-- AI Suggested Replacement -->
            <div class="diff-suggested">
              <span class="diff-label">Suggested:</span>
              <div class="diff-result-text">{aiSuggestion.result}</div>
            </div>
          </div>

          <div class="diff-actions">
            <button class="btn btn-secondary btn-xs" onclick={() => triggerAIAction(activeAction)}>
              <i class="ti ti-refresh"></i> Regenerate
            </button>
            <button class="btn btn-secondary btn-xs" onclick={closeAICard}>
              Dismiss
            </button>
            <button class="btn btn-primary btn-xs" onclick={acceptAISuggestion}>
              <i class="ti ti-check"></i> Accept & Replace
            </button>
          </div>
        {/if}
      </div>
    {/if}
  </div>
{/if}

<style>
  .floating-format-bar-wrapper {
    position: fixed;
    transform: translateX(-50%);
    z-index: 250;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
  }

  .floating-format-bar {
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
    from { opacity: 0; transform: translateY(6px); }
    to { opacity: 1; transform: translateY(0); }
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

  .ai-lens-trigger {
    width: auto;
    padding: 0 8px;
    gap: 4px;
    background: rgba(197, 160, 89, 0.15);
    border-color: rgba(197, 160, 89, 0.35);
    color: var(--accent);
    font-weight: 700;
  }

  .fmt-sep {
    width: 1px;
    height: 16px;
    background: var(--border-color);
    margin: 0 3px;
  }

  .ai-dropdown-menu {
    width: 240px;
    background: #141c16;
    border: 1px solid rgba(197, 160, 89, 0.35);
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.6);
    border-radius: 6px;
    padding: 6px 4px;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .ai-menu-header {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    color: var(--accent);
    padding: 4px 8px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    margin-bottom: 2px;
  }

  .ai-actions-list {
    max-height: 240px;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 1px;
  }

  .ai-action-item {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 6px 8px;
    background: transparent;
    border: none;
    border-radius: 4px;
    color: var(--text-main);
    font-size: 0.78rem;
    text-align: left;
    cursor: pointer;
    transition: background 0.12s;
  }

  .ai-action-item:hover {
    background: rgba(197, 160, 89, 0.15);
    color: var(--accent);
  }

  .act-label {
    flex: 1;
  }

  .act-cat {
    font-size: 0.65rem;
    color: var(--text-muted);
    opacity: 0.7;
  }

  .ai-diff-card {
    width: 420px;
    max-width: 90vw;
    background: #162018;
    border: 1px solid rgba(197, 160, 89, 0.4);
    box-shadow: 0 12px 36px rgba(0, 0, 0, 0.6);
    border-radius: 8px;
    padding: 12px 14px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .diff-card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    padding-bottom: 6px;
  }

  .diff-loading {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 24px;
    gap: 8px;
    color: var(--text-muted);
    font-size: 0.82rem;
  }

  .diff-body {
    display: flex;
    flex-direction: column;
    gap: 8px;
    max-height: 280px;
    overflow-y: auto;
  }

  .diff-label {
    display: block;
    font-size: 0.68rem;
    font-weight: 700;
    text-transform: uppercase;
    color: var(--text-muted);
    margin-bottom: 2px;
  }

  .diff-orig-text {
    font-size: 0.8rem;
    color: var(--text-muted);
    background: rgba(239, 68, 68, 0.08);
    border-left: 2px solid var(--danger);
    padding: 4px 8px;
    display: block;
    border-radius: 3px;
  }

  .diff-result-text {
    font-size: 0.85rem;
    line-height: 1.5;
    color: var(--text-main);
    background: rgba(111, 191, 115, 0.08);
    border-left: 2px solid var(--success);
    padding: 6px 10px;
    border-radius: 3px;
    white-space: pre-wrap;
  }

  .diff-actions {
    display: flex;
    justify-content: flex-end;
    gap: 6px;
    border-top: 1px solid rgba(255, 255, 255, 0.08);
    padding-top: 8px;
  }
</style>
