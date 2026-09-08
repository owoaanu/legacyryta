<script lang="ts">
  import { onMount } from 'svelte';
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore } from '../../stores/uiStore.svelte';
  import BlockItem from './BlockItem.svelte';
  import FloatingFormatToolbar from './FloatingFormatToolbar.svelte';
  import SlashCommandMenu from './SlashCommandMenu.svelte';
  import WriterMetricsBar from './WriterMetricsBar.svelte';
  import StoryBibleDrawer from './StoryBibleDrawer.svelte';
  import type { SectionType } from '../../types';

  let chapter = $derived(astStore.activeChapter);
  let cIdx = $derived(astStore.activeChapterIndex);
  let styling = $derived(astStore.ast.styling);

  let editorContainer: HTMLDivElement;
  let blockRefs: Record<number, any> = $state({});

  // Cockpit & Mode States
  let typewriterMode = $state(false);
  let focusSpotlight = $state(false);
  let storyBibleOpen = $state(false);

  // Chapter Header Image State
  let headerImageFileInput: HTMLInputElement;

  function handleHeadingImageUpload(e: Event) {
    const file = (e.target as HTMLInputElement).files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (ev) => {
      const src = ev.target?.result as string;
      if (src) {
        astStore.updateChapterHeadingImage(cIdx, src);
        uiStore.showToast('Chapter header art attached', 'success');
      }
    };
    reader.readAsDataURL(file);
    (e.target as HTMLInputElement).value = '';
  }

  // Drag and Drop States
  let draggedBlockIndex = $state<number | null>(null);
  let dropTargetIndex = $state<number | null>(null);
  let dropPosition = $state<'top' | 'bottom' | null>(null);

  // Slash Command Palette State
  let slashMenuVisible = $state(false);
  let slashQuery = $state('');
  let slashTargetBlock = $state(0);
  let slashTop = $state(0);
  let slashLeft = $state(0);
  let slashMenuComponent: any;

  function handleDragStart(bIdx: number, e: DragEvent) {
    draggedBlockIndex = bIdx;
    if (e.dataTransfer) {
      e.dataTransfer.effectAllowed = 'move';
      e.dataTransfer.setData('text/plain', bIdx.toString());
    }
  }

  function handleDragOver(bIdx: number, e: DragEvent) {
    e.preventDefault();
    if (draggedBlockIndex === null || draggedBlockIndex === bIdx) {
      dropTargetIndex = null;
      dropPosition = null;
      return;
    }

    const targetEl = e.currentTarget as HTMLElement;
    const rect = targetEl.getBoundingClientRect();
    const midY = rect.top + rect.height / 2;

    dropTargetIndex = bIdx;
    dropPosition = e.clientY < midY ? 'top' : 'bottom';
  }

  function handleDrop(targetIdx: number, e: DragEvent) {
    e.preventDefault();
    if (draggedBlockIndex === null || draggedBlockIndex === targetIdx) {
      draggedBlockIndex = null;
      dropTargetIndex = null;
      dropPosition = null;
      return;
    }

    const fromIdx = draggedBlockIndex;
    let toIdx = targetIdx;
    if (dropPosition === 'bottom' && fromIdx > targetIdx) {
      toIdx = targetIdx + 1;
    } else if (dropPosition === 'top' && fromIdx < targetIdx) {
      toIdx = targetIdx - 1;
    }

    if (fromIdx !== toIdx && toIdx >= 0 && toIdx < (chapter?.blocks.length || 0)) {
      astStore.saveSnapshot();
      const [movedBlock] = chapter!.blocks.splice(fromIdx, 1);
      chapter!.blocks.splice(toIdx, 0, movedBlock);
      astStore.activeBlockIndex = toIdx;
      uiStore.showToast('Block reordered', 'info');
    }

    draggedBlockIndex = null;
    dropTargetIndex = null;
    dropPosition = null;
  }

  function handleSlashTrigger(bIdx: number, el: HTMLElement, query: string) {
    const rect = el.getBoundingClientRect();
    slashTargetBlock = bIdx;
    slashQuery = query;
    slashTop = rect.bottom + 4;
    slashLeft = Math.min(window.innerWidth - 300, Math.max(20, rect.left));
    slashMenuVisible = true;
  }

  function handleSlashSelect(blockType: string, extra: any = {}) {
    slashMenuVisible = false;
    const targetBlock = chapter?.blocks[slashTargetBlock];
    if (targetBlock) {
      // Clear the slash command text
      if ((targetBlock as any).text && (targetBlock as any).text.startsWith('/')) {
        astStore.updateBlock(cIdx, slashTargetBlock, { text: '', type: blockType, ...extra });
      } else {
        astStore.addBlock(cIdx, blockType, slashTargetBlock);
        setTimeout(() => focusBlock(slashTargetBlock + 1), 10);
      }
    }
  }

  function focusBlock(bIdx: number) {
    if (blockRefs[bIdx]) {
      blockRefs[bIdx].focusBlock();
    }
  }

  function handleGlobalKeyDown(e: KeyboardEvent) {
    if (slashMenuVisible && slashMenuComponent) {
      const handled = slashMenuComponent.handleKey(e);
      if (handled) return;
    }
  }

  $effect(() => {
    if (typewriterMode && astStore.activeBlockIndex !== null && editorContainer) {
      const activeEl = editorContainer.querySelector('.block-node-wrap.selected');
      if (activeEl) {
        activeEl.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
    }
  });
</script>

<svelte:window onkeydown={handleGlobalKeyDown} />

<div class="editor-shell">
  <div class="editor-main-column">
    <!-- Fluid Writing Canvas Container -->
    <div
      class="editor-scroll-pane {typewriterMode ? 'typewriter-mode' : ''} {focusSpotlight ? 'spotlight-mode' : ''}"
      bind:this={editorContainer}
    >
      {#if chapter}
        <div
          class="fluid-canvas"
          style:font-family="'{styling.font_body || 'EB Garamond'}', serif"
          dir={styling.direction || 'ltr'}
        >
          <!-- Chapter Metadata Card -->
          <input
            type="file"
            accept="image/*"
            bind:this={headerImageFileInput}
            style="display:none;"
            onchange={handleHeadingImageUpload}
          />

          {#if chapter.heading_image}
            <div class="heading-art-container">
              <img src={chapter.heading_image} alt="Chapter Header Art" class="heading-art-img" />
              <div class="heading-art-overlay">
                <button
                  class="btn btn-secondary btn-xs"
                  onclick={() => headerImageFileInput.click()}
                  title="Change Header Art"
                >
                  <i class="ti ti-photo-edit"></i> Change
                </button>
                <button
                  class="btn btn-secondary btn-xs btn-danger-hover"
                  onclick={() => astStore.updateChapterHeadingImage(cIdx, null)}
                  title="Remove Header Art"
                >
                  <i class="ti ti-trash"></i>
                </button>
              </div>
            </div>
          {/if}

          <div class="section-meta-strip">
            <div style="display:flex; align-items:center; gap:8px; width:100%;">
              <select
                class="section-type-badge"
                value={chapter.section_type}
                onchange={(e) => astStore.updateChapterSectionType(cIdx, (e.target as HTMLSelectElement).value as SectionType)}
              >
                <optgroup label="Front Matter">
                  <option value="title_page">Title Page</option>
                  <option value="copyright">Copyright Page</option>
                  <option value="dedication">Dedication</option>
                  <option value="epigraph">Epigraph</option>
                  <option value="foreword">Foreword</option>
                  <option value="preface">Preface</option>
                  <option value="acknowledgements">Acknowledgements</option>
                  <option value="toc">Table of Contents</option>
                  <option value="introduction">Introduction</option>
                </optgroup>
                <optgroup label="Body">
                  <option value="chapter">Standard Chapter</option>
                  <option value="part">Part Divider</option>
                </optgroup>
                <optgroup label="Back Matter">
                  <option value="appendix">Appendix</option>
                  <option value="bibliography">Bibliography</option>
                  <option value="references">References</option>
                  <option value="glossary">Glossary</option>
                  <option value="index">Index</option>
                  <option value="about_author">About the Author</option>
                  <option value="other_books">Also By Author</option>
                  <option value="colophon">Colophon</option>
                </optgroup>
              </select>

              <input
                type="text"
                class="chapter-title-input"
                style:font-family="'{styling.font_headings || 'Cinzel'}', serif"
                value={chapter.title}
                oninput={(e) => astStore.updateChapterTitle(cIdx, (e.target as HTMLInputElement).value)}
                placeholder="Section Title..."
              />
            </div>

            <div style="display:flex; align-items:center; justify-content:space-between; gap:8px;">
              <input
                type="text"
                class="chapter-subtitle-input"
                style="flex:1;"
                value={chapter.subtitle || ''}
                oninput={(e) => astStore.updateChapterSubtitle(cIdx, (e.target as HTMLInputElement).value)}
                placeholder="Subtitle / Chapter Part (optional)..."
              />
              {#if !chapter.heading_image}
                <button
                  class="heading-art-trigger-btn"
                  onclick={() => headerImageFileInput.click()}
                  title="Add decorative heading art / ornament image for this chapter (renders in PDF & EPUB)"
                >
                  <i class="ti ti-photo-plus"></i>
                  <span>Header Art</span>
                </button>
              {/if}
            </div>
          </div>

          <!-- Blocks List -->
          <div class="blocks-container">
            {#each chapter.blocks as block, bIdx (bIdx)}
              <BlockItem
                bind:this={blockRefs[bIdx]}
                {block}
                {bIdx}
                chapterIndex={cIdx}
                isSelected={astStore.activeBlockIndex === bIdx}
                isDropTarget={dropTargetIndex === bIdx}
                {dropPosition}
                onDragStart={handleDragStart}
                onDragOver={handleDragOver}
                onDrop={handleDrop}
                onSlashTrigger={handleSlashTrigger}
                onFocusNext={(idx) => focusBlock(idx + 1)}
                onFocusPrev={(idx) => focusBlock(idx - 1)}
              />
            {/each}
          </div>

          <!-- Bottom Inserter Button -->
          <div class="bottom-inserter-row">
            <button
              class="btn btn-secondary btn-inserter"
              onclick={() => {
                astStore.addBlock(cIdx, 'paragraph');
                setTimeout(() => focusBlock(chapter!.blocks.length - 1), 10);
              }}
            >
              <i class="ti ti-plus"></i>
              <span>Add Paragraph (or type '/' on new line)</span>
            </button>
          </div>
        </div>
      {:else}
        <!-- Welcome / Empty Dropzone -->
        <div class="empty-welcome-hero">
          <div style="font-size:3rem; margin-bottom:12px;">📖</div>
          <h2 style="font-size:1.4rem; font-weight:800; color:var(--accent); margin-bottom:6px;">
            Let's create your masterpiece.
          </h2>
          <p style="font-size:0.88rem; color:var(--text-muted); max-width:440px; margin-bottom:20px;">
            Start writing directly, select a chapter from the sidebar, or import an existing manuscript file.
          </p>
          <button class="btn btn-primary" onclick={() => astStore.openWelcomeModal()}>
            <i class="ti ti-sparkles"></i>
            <span>Open New Book Wizard</span>
          </button>
        </div>
      {/if}
    </div>

    <!-- Live Writer Metrics & Cockpit Bar -->
    <WriterMetricsBar
      {typewriterMode}
      {focusSpotlight}
      {storyBibleOpen}
      onToggleTypewriter={() => typewriterMode = !typewriterMode}
      onToggleSpotlight={() => focusSpotlight = !focusSpotlight}
      onToggleStoryBible={() => storyBibleOpen = !storyBibleOpen}
    />
  </div>

  <!-- Story Bible Sidecar Drawer -->
  {#if storyBibleOpen}
    <StoryBibleDrawer />
  {/if}
</div>

<!-- Floating Selection Bubble Toolbar -->
<FloatingFormatToolbar />

<!-- Floating Slash Command Menu -->
<SlashCommandMenu
  bind:this={slashMenuComponent}
  visible={slashMenuVisible}
  query={slashQuery}
  targetBlockIndex={slashTargetBlock}
  top={slashTop}
  left={slashLeft}
  onSelect={handleSlashSelect}
  onClose={() => slashMenuVisible = false}
/>

<style>
  .editor-shell {
    display: flex;
    height: 100%;
    width: 100%;
    overflow: hidden;
    background: var(--bg-main);
  }

  .editor-main-column {
    flex: 1;
    display: flex;
    flex-direction: column;
    height: 100%;
    min-width: 0;
  }

  .editor-scroll-pane {
    flex: 1;
    overflow-y: auto;
    overflow-x: hidden;
    padding: 36px 20px 140px 20px;
    display: flex;
    justify-content: center;
    align-items: flex-start;
    scroll-behavior: smooth;
  }

  .fluid-canvas {
    width: 100%;
    max-width: 720px;
    background: var(--card-bg);
    border: 1px solid var(--border-color);
    border-radius: 8px;
    box-shadow: 0 4px 24px rgba(0, 0, 0, 0.25);
    padding: 40px 48px 60px 48px;
    display: flex;
    flex-direction: column;
    gap: 8px;
    min-height: 80vh;
    height: fit-content;
    box-sizing: border-box;
  }

  .heading-art-container {
    position: relative;
    display: flex;
    justify-content: center;
    align-items: center;
    margin-bottom: 12px;
    padding: 10px;
    border-radius: 6px;
    background: rgba(255, 255, 255, 0.02);
    border: 1px dashed var(--border-color);
  }

  .heading-art-img {
    max-height: 120px;
    max-width: 45%;
    object-fit: contain;
    border-radius: 4px;
  }

  .heading-art-overlay {
    position: absolute;
    top: 8px;
    right: 8px;
    display: flex;
    gap: 4px;
    opacity: 0.8;
    transition: opacity 0.15s;
  }

  .heading-art-container:hover .heading-art-overlay {
    opacity: 1;
  }

  .heading-art-trigger-btn {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    background: transparent;
    border: 1px dashed var(--border-color);
    border-radius: 4px;
    color: var(--text-muted);
    font-size: 0.75rem;
    padding: 3px 8px;
    cursor: pointer;
    transition: all 0.15s ease;
  }

  .heading-art-trigger-btn:hover {
    color: var(--accent);
    border-color: var(--accent);
    background: rgba(197, 160, 89, 0.08);
  }

  .section-meta-strip {
    display: flex;
    flex-direction: column;
    gap: 6px;
    padding-bottom: 20px;
    border-bottom: 1px solid var(--border-color);
    margin-bottom: 16px;
  }

  .section-type-badge {
    padding: 3px 8px;
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    color: var(--accent);
    background: rgba(197, 160, 89, 0.12);
    border: 1px solid rgba(197, 160, 89, 0.25);
    border-radius: 4px;
    outline: none;
    cursor: pointer;
  }

  .chapter-title-input {
    flex: 1;
    background: transparent;
    border: none;
    font-size: 1.5rem;
    font-weight: 800;
    color: var(--text-main);
    outline: none;
  }

  .chapter-subtitle-input {
    background: transparent;
    border: none;
    font-size: 0.9rem;
    font-style: italic;
    color: var(--text-muted);
    outline: none;
    padding-left: 2px;
  }

  .blocks-container {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .bottom-inserter-row {
    display: flex;
    justify-content: center;
    margin-top: 24px;
    padding-top: 16px;
    border-top: 1px dashed rgba(255, 255, 255, 0.06);
  }

  .btn-inserter {
    font-size: 0.78rem;
    border-style: dashed;
    padding: 6px 14px;
  }

  .empty-welcome-hero {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    margin-top: 80px;
  }

  /* Focus Spotlight Mode Styling */
  .spotlight-mode .block-node-wrap:not(.selected) {
    opacity: 0.25;
    filter: blur(0.5px);
    transition: all 0.25s ease;
  }

  .spotlight-mode .block-node-wrap.selected {
    opacity: 1;
    filter: none;
  }

  /* Typewriter mode */
  .typewriter-mode {
    scroll-padding-top: 40vh;
  }
</style>
