<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import type { BlockNode } from '../../types';

  interface Props {
    block: BlockNode;
    bIdx: number;
    chapterIndex: number;
    isSelected: boolean;
  }

  let { block, bIdx, chapterIndex, isSelected }: Props = $props();

  let showMenu = $state(false);

  function execFormat(cmd: string, val: string = '') {
    document.execCommand(cmd, false, val);
  }

  function handleInput(e: Event) {
    const target = e.target as HTMLElement;
    const text = target.innerHTML;
    astStore.updateBlock(chapterIndex, bIdx, { text });
  }

  function handleKeydown(e: KeyboardEvent) {
    if (e.key === '/') {
      const target = e.target as HTMLElement;
      if (!target.innerText || target.innerText.trim() === '') {
        showMenu = true;
      }
    }
  }
</script>

<div
  class="block-card {isSelected ? 'selected' : ''} {block.type === 'comment' ? 'comment-card' : ''}"
  onclick={() => astStore.activeBlockIndex = bIdx}
>
  <!-- Block Header / Toolbar -->
  <div class="block-toolbar">
    <span class="tb-tag">{block.type}</span>
    <div class="tb-sep"></div>

    <button class="tb-btn" onclick={() => execFormat('bold')} title="Bold (Ctrl+B)"><b>B</b></button>
    <button class="tb-btn" onclick={() => execFormat('italic')} title="Italic (Ctrl+I)"><i>I</i></button>
    <button class="tb-btn" onclick={() => execFormat('underline')} title="Underline (Ctrl+U)"><u>U</u></button>
    <button class="tb-btn" onclick={() => execFormat('strikeThrough')} title="Strikethrough"><s>S</s></button>
    <div class="tb-sep"></div>

    <button
      class="tb-btn {(block as any).align === 'left' ? 'active' : ''}"
      onclick={() => astStore.updateBlock(chapterIndex, bIdx, { align: 'left' })}
      title="Align Left"
    >
      <i class="ti ti-align-left"></i>
    </button>
    <button
      class="tb-btn {(block as any).align === 'center' ? 'active' : ''}"
      onclick={() => astStore.updateBlock(chapterIndex, bIdx, { align: 'center' })}
      title="Align Center"
    >
      <i class="ti ti-align-center"></i>
    </button>
    <button
      class="tb-btn {(block as any).align === 'right' ? 'active' : ''}"
      onclick={() => astStore.updateBlock(chapterIndex, bIdx, { align: 'right' })}
      title="Align Right"
    >
      <i class="ti ti-align-right"></i>
    </button>
    <button
      class="tb-btn {(block as any).align === 'justify' ? 'active' : ''}"
      onclick={() => astStore.updateBlock(chapterIndex, bIdx, { align: 'justify' })}
      title="Align Justify"
    >
      <i class="ti ti-align-justified"></i>
    </button>

    <div style="flex:1;"></div>

    <div style="display:flex; align-items:center; gap:6px;">
      {#if block.type === 'paragraph'}
        <label style="display:flex; align-items:center; gap:4px; font-size:0.7rem; color:var(--text-muted); cursor:pointer;">
          <input
            type="checkbox"
            checked={(block as any).use_dropcap || false}
            onchange={(e) => astStore.updateBlock(chapterIndex, bIdx, { use_dropcap: (e.target as HTMLInputElement).checked })}
          />
          <span>Drop Cap</span>
        </label>

        <label style="display:flex; align-items:center; gap:4px; font-size:0.7rem; color:var(--text-muted); cursor:pointer;">
          <input
            type="checkbox"
            checked={(block as any).small_caps_first_line || false}
            onchange={(e) => astStore.updateBlock(chapterIndex, bIdx, { small_caps_first_line: (e.target as HTMLInputElement).checked })}
          />
          <span>Small Caps</span>
        </label>
      {/if}

      <div class="tb-sep"></div>

      <button class="tb-btn" onclick={() => astStore.moveBlock(chapterIndex, bIdx, 'up')} title="Move Up">
        <i class="ti ti-arrow-narrow-up"></i>
      </button>
      <button class="tb-btn" onclick={() => astStore.moveBlock(chapterIndex, bIdx, 'down')} title="Move Down">
        <i class="ti ti-arrow-narrow-down"></i>
      </button>
      <button class="tb-btn" style="color:var(--danger);" onclick={() => astStore.deleteBlock(chapterIndex, bIdx)} title="Delete Block">
        <i class="ti ti-trash"></i>
      </button>
    </div>
  </div>

  <!-- Block Body based on Type -->
  <div class="block-body">
    {#if block.type === 'paragraph'}
      <div
        class="block-editable"
        contenteditable="true"
        data-placeholder="Type manuscript paragraph... (press '/' for options)"
        style:text-align={(block as any).align || 'inherit'}
        oninput={handleInput}
        onkeydown={handleKeydown}
      >
        {@html block.text || ''}
      </div>

    {:else if block.type === 'heading'}
      <div style="display:flex; gap:10px; align-items:center; margin-bottom:8px;">
        <select
          class="select"
          style="width:90px; padding:2px 6px; font-size:0.75rem;"
          value={block.level}
          onchange={(e) => astStore.updateBlock(chapterIndex, bIdx, { level: parseInt((e.target as HTMLSelectElement).value) || 2 })}
        >
          <option value={1}>H1 Heading</option>
          <option value={2}>H2 Subhead</option>
          <option value={3}>H3 Section</option>
        </select>
        <input
          type="text"
          class="input-sm"
          value={block.text}
          oninput={(e) => astStore.updateBlock(chapterIndex, bIdx, { text: (e.target as HTMLInputElement).value })}
          placeholder="Heading text..."
          style="font-weight:700; font-size:1.1rem; text-align:{(block as any).align || 'inherit'};"
        />
      </div>

    {:else if block.type === 'quote'}
      <div style="border-left:3px solid var(--accent); padding-left:12px;">
        <div
          class="block-editable"
          contenteditable="true"
          data-placeholder="Quotation text..."
          oninput={handleInput}
          style="font-style:italic; text-align:{(block as any).align || 'inherit'};"
        >
          {@html block.text || ''}
        </div>
        <div style="display:flex; gap:8px; margin-top:8px;">
          <input
            type="text"
            class="input-sm"
            style="font-size:0.75rem;"
            value={block.author || ''}
            oninput={(e) => astStore.updateBlock(chapterIndex, bIdx, { author: (e.target as HTMLInputElement).value })}
            placeholder="— Attribution / Author"
          />
        </div>
      </div>

    {:else if block.type === 'callout'}
      <div class="callout-box">
        <div style="display:flex; gap:8px; align-items:center;">
          <select
            class="select"
            style="width:110px; font-size:0.75rem; padding:2px 6px;"
            value={block.callout_type}
            onchange={(e) => astStore.updateBlock(chapterIndex, bIdx, { callout_type: (e.target as HTMLSelectElement).value })}
          >
            <option value="inherit">Inherit (Theme)</option>
            <option value="note">Note</option>
            <option value="tip">Tip</option>
            <option value="warning">Warning</option>
            <option value="quote">Quote</option>
            <option value="important">Important</option>
          </select>
          <input
            type="text"
            class="input-sm"
            value={block.title || ''}
            oninput={(e) => astStore.updateBlock(chapterIndex, bIdx, { title: (e.target as HTMLInputElement).value })}
            placeholder="Callout Title"
            style="font-weight:600;"
          />
        </div>
        <textarea
          class="input-sm"
          rows="3"
          value={block.body || ''}
          oninput={(e) => astStore.updateBlock(chapterIndex, bIdx, { body: (e.target as HTMLTextAreaElement).value })}
          placeholder="Callout body text..."
          style="resize:vertical;"
        ></textarea>
      </div>

    {:else if block.type === 'scene_break'}
      <div style="display:flex; justify-content:center; align-items:center; gap:12px; padding:8px;">
        <span style="color:var(--accent); font-size:1.2rem;">{block.ornament || '⁂'}</span>
        <select
          class="select"
          style="width:120px; font-size:0.75rem; padding:2px 6px;"
          value={block.ornament || '⁂'}
          onchange={(e) => astStore.updateBlock(chapterIndex, bIdx, { ornament: (e.target as HTMLSelectElement).value })}
        >
          <option value="⁂">⁂ Asterism</option>
          <option value="***">*** Asterisks</option>
          <option value="• • •">• • • Bullets</option>
          <option value="⚜">⚜ Fleur-de-lis</option>
          <option value="❦">❦ Hedera</option>
          <option value="❖">❖ Diamond</option>
          <option value="───">─── Line</option>
        </select>
      </div>

    {:else if block.type === 'image'}
      <div style="display:flex; flex-direction:column; gap:8px;">
        <input
          type="text"
          class="input-sm"
          value={block.src || ''}
          oninput={(e) => astStore.updateBlock(chapterIndex, bIdx, { src: (e.target as HTMLInputElement).value })}
          placeholder="assets/figure1.png"
        />
        <input
          type="text"
          class="input-sm"
          value={block.caption || ''}
          oninput={(e) => astStore.updateBlock(chapterIndex, bIdx, { caption: (e.target as HTMLInputElement).value })}
          placeholder="Figure caption (optional)"
        />
      </div>

    {:else if block.type === 'comment'}
      <div style="display:flex; gap:8px; align-items:flex-start;">
        <i class="ti ti-message-circle" style="color:var(--warning); margin-top:4px;"></i>
        <textarea
          class="input-sm"
          rows="2"
          value={block.text || ''}
          oninput={(e) => astStore.updateBlock(chapterIndex, bIdx, { text: (e.target as HTMLTextAreaElement).value })}
          placeholder="Editorial comment / note..."
          style="flex:1;"
        ></textarea>
      </div>

    {:else if block.type === 'page_break'}
      <div class="page-break-indicator">
        <i class="ti ti-scissors"></i>
        <span>Page Break ({block.break_type || 'standard'})</span>
      </div>
    {/if}
  </div>
</div>

<style>
  .block-card {
    background: var(--card-bg);
    border: 1px solid var(--border-color);
    border-radius: 8px;
    margin-bottom: 12px;
    transition: all 0.15s ease;
  }

  .block-card:hover {
    border-color: rgba(197, 160, 89, 0.35);
  }

  .block-card.selected {
    border-color: var(--accent);
    box-shadow: 0 0 0 1px var(--accent);
  }

  .comment-card {
    border-left: 3px solid var(--warning);
    background: rgba(245, 158, 11, 0.04);
  }

  .block-toolbar {
    display: flex;
    align-items: center;
    gap: 4px;
    padding: 6px 10px;
    background: rgba(0, 0, 0, 0.15);
    border-bottom: 1px solid var(--border-color);
    border-radius: 8px 8px 0 0;
  }

  .tb-tag {
    font-size: 0.65rem;
    font-weight: 700;
    text-transform: uppercase;
    color: var(--accent);
    padding: 1px 5px;
    background: rgba(197, 160, 89, 0.12);
    border-radius: 3px;
  }

  .tb-sep {
    width: 1px;
    height: 14px;
    background: var(--border-color);
    margin: 0 4px;
  }

  .tb-btn {
    padding: 2px 6px;
    border-radius: 3px;
    border: 1px solid transparent;
    background: transparent;
    color: var(--text-muted);
    font-size: 0.75rem;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.1s ease;
  }

  .tb-btn:hover {
    color: var(--text-main);
    background: var(--card-bg-hover);
  }

  .tb-btn.active {
    background: rgba(197, 160, 89, 0.2);
    color: var(--accent);
    border-color: rgba(197, 160, 89, 0.4);
  }

  .block-body {
    padding: 12px;
  }

  .block-editable {
    min-height: 48px;
    outline: none;
    font-size: 0.95rem;
    line-height: 1.6;
    color: var(--text-main);
    white-space: pre-wrap;
    word-break: break-word;
  }

  .block-editable[contenteditable]:empty:before {
    content: attr(data-placeholder);
    color: var(--text-muted);
    opacity: 0.6;
    pointer-events: none;
  }

  .callout-box {
    display: flex;
    flex-direction: column;
    gap: 8px;
    border-left: 3px solid var(--accent);
    padding: 10px;
    background: rgba(0, 0, 0, 0.08);
    border-radius: 0 6px 6px 0;
  }

  .page-break-indicator {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    padding: 10px;
    color: var(--text-muted);
    font-size: 0.8rem;
    border-top: 1px dashed var(--border-color);
    border-bottom: 1px dashed var(--border-color);
  }
</style>
