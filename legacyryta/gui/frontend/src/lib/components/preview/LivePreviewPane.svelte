<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore } from '../../stores/uiStore.svelte';
  import { fetchTypstPreview } from '../../stores/api';
  import type { BlockNode, SectionType } from '../../types';

  let chapter = $derived(astStore.activeChapter);
  let cIdx = $derived(astStore.activeChapterIndex);
  let styling = $derived(astStore.ast.styling);
  let meta = $derived(astStore.ast.metadata);

  let typstPages = $state<string[]>([]);
  let isCompiling = $state(false);
  let previewMode = $state<'typst' | 'draft'>('typst');
  let activePageIndex = $state(0);
  let pageLayout = $state<'all' | 'single'>('all');

  let debounceTimer: any = null;

  async function updateTypstPreview() {
    if (!astStore.ast || !astStore.ast.chapters || astStore.ast.chapters.length === 0) return;
    isCompiling = true;
    try {
      const target = uiStore.compileTarget === 'epub' ? 'ecopy' : uiStore.compileTarget;
      const pages = await fetchTypstPreview(astStore.ast, target);
      if (pages && pages.length > 0) {
        typstPages = pages;
      }
    } catch (e) {
      console.error('Failed to update Typst preview', e);
    } finally {
      isCompiling = false;
    }
  }

  // Trigger preview update when AST or target changes
  $effect(() => {
    const _astRef = JSON.stringify(astStore.ast);
    const _targetRef = uiStore.compileTarget;

    if (debounceTimer) clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => {
      updateTypstPreview();
    }, 450);
  });

  function getPageDimensions(paperSize: string) {
    switch (paperSize) {
      case '5.5x8.5': return { width: 440, minHeight: 680, name: '5.5" × 8.5" (Digest)' };
      case 'a5': return { width: 460, minHeight: 650, name: 'A5 (148 × 210 mm)' };
      case 'a4': return { width: 620, minHeight: 877, name: 'A4 (210 × 297 mm)' };
      case '6x9':
      default: return { width: 480, minHeight: 720, name: '6" × 9" (Standard US Trade)' };
    }
  }

  let dims = $derived(getPageDimensions(styling.paper_size || '6x9'));

  function getCalloutStyle(type?: string) {
    const t = (type || 'inherit').toLowerCase();
    if (t === 'warning' || t === 'caution' || t === 'danger') return { border: '#e67e22', bg: '#fdf2e9' };
    if (t === 'tip' || t === 'success') return { border: '#1abc9c', bg: '#e8f8f5' };
    if (t === 'info' || t === 'note') return { border: '#2980b9', bg: '#ebf5fb' };
    return { border: styling.primary_color || '#C5A059', bg: 'rgba(197, 160, 89, 0.08)' };
  }

  function handlePreviewInput(bIdx: number, field: string, e: Event) {
    const target = e.target as HTMLElement;
    const text = target.innerText;
    astStore.updateBlock(cIdx, bIdx, { [field]: text });
  }

  function handleChapterTitleInput(e: Event) {
    const target = e.target as HTMLElement;
    astStore.updateChapterTitle(cIdx, target.innerText);
  }

  function handleChapterSubtitleInput(e: Event) {
    const target = e.target as HTMLElement;
    astStore.updateChapterSubtitle(cIdx, target.innerText);
  }

  // Split chapter blocks by explicit page breaks into page groups
  let draftPageGroups = $derived.by(() => {
    if (!chapter) return [];
    const pages: { blocks: { block: BlockNode; bIdx: number }[] }[] = [];
    let currentBlocks: { block: BlockNode; bIdx: number }[] = [];

    chapter.blocks.forEach((block, bIdx) => {
      if (block.type === 'page_break') {
        pages.push({ blocks: currentBlocks });
        currentBlocks = [];
      } else {
        currentBlocks.push({ block, bIdx });
      }
    });
    pages.push({ blocks: currentBlocks });
    return pages;
  });

  function getChapterPrefix(sectionType: SectionType, index: number, prefixStyle?: string): string {
    if (sectionType === 'part') return `PART ${index + 1}`;
    if (sectionType !== 'chapter') return '';
    const style = prefixStyle || 'word';
    if (style === 'none') return '';
    if (style === 'roman') {
      const romans = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX'];
      return `CHAPTER ${romans[index] || index + 1}`;
    }
    if (style === 'number') return `CHAPTER ${index + 1}`;
    const words = ['ONE', 'TWO', 'THREE', 'FOUR', 'FIVE', 'SIX', 'SEVEN', 'EIGHT', 'NINE', 'TEN', 'ELEVEN', 'TWELVE', 'THIRTEEN', 'FOURTEEN', 'FIFTEEN'];
    return `CHAPTER ${words[index] || index + 1}`;
  }
</script>

<div class="preview-pane">
  <!-- Preview Header Toolbar -->
  <div class="preview-toolbar">
    <div style="display:flex; align-items:center; gap:10px;">
      <!-- Engine / Draft View Switcher -->
      <div class="engine-toggle">
        <button
          class="engine-btn {previewMode === 'typst' ? 'active' : ''}"
          onclick={() => previewMode = 'typst'}
          title="Pixel-Perfect Typst Vector Output"
        >
          <i class="ti ti-flame"></i>
          <span>Typst Engine</span>
        </button>
        <button
          class="engine-btn {previewMode === 'draft' ? 'active' : ''}"
          onclick={() => previewMode = 'draft'}
          title="Typst-Styled Interactive Draft"
        >
          <i class="ti ti-edit"></i>
          <span>Draft View</span>
        </button>
      </div>

      {#if isCompiling}
        <span style="font-size:0.72rem; color:var(--accent); display:flex; align-items:center; gap:4px;">
          <i class="ti ti-loader-2" style="animation:spin 1s linear infinite;"></i>
          <span>Rendering Typst...</span>
        </span>
      {:else if previewMode === 'typst'}
        <span style="font-size:0.72rem; color:var(--text-muted);">
          {typstPages.length} {typstPages.length === 1 ? 'Page' : 'Pages'} Generated
        </span>
      {:else}
        <span style="font-size:0.72rem; color:var(--text-muted);">
          {dims.name} | {styling.font_body} ({styling.font_size_body}pt)
        </span>
      {/if}
    </div>

    <!-- Zoom & Page Controls -->
    <div style="display:flex; align-items:center; gap:6px;">
      {#if previewMode === 'typst'}
        <button
          class="btn-icon"
          style="width:24px; height:24px; font-size:0.75rem;"
          onclick={() => pageLayout = pageLayout === 'all' ? 'single' : 'all'}
          title="{pageLayout === 'all' ? 'Switch to Single Page' : 'Switch to Continuous Scroll'}"
        >
          <i class="ti ti-{pageLayout === 'all' ? 'layout-rows' : 'layout-grid'}"></i>
        </button>
      {/if}

      <div class="tb-sep"></div>

      <button
        class="btn-icon"
        style="width:24px; height:24px;"
        onclick={() => uiStore.previewZoom = Math.max(0.4, Number((uiStore.previewZoom - 0.1).toFixed(1)))}
        title="Zoom Out"
      >
        <i class="ti ti-minus"></i>
      </button>
      <span style="font-size:0.72rem; font-family:monospace; min-width:34px; text-align:center;">
        {Math.round(uiStore.previewZoom * 100)}%
      </span>
      <button
        class="btn-icon"
        style="width:24px; height:24px;"
        onclick={() => uiStore.previewZoom = Math.min(1.6, Number((uiStore.previewZoom + 0.1).toFixed(1)))}
        title="Zoom In"
      >
        <i class="ti ti-plus"></i>
      </button>
      <button
        class="btn-icon"
        style="width:24px; height:24px;"
        onclick={() => uiStore.previewZoom = 0.8}
        title="Reset Zoom"
      >
        <i class="ti ti-rotate-clockwise"></i>
      </button>
    </div>
  </div>

  <!-- Main Canvas Viewport -->
  <div class="preview-canvas">
    {#if previewMode === 'typst'}
      <!-- Real Pixel-Perfect Typst Vector SVG Pages -->
      {#if typstPages.length > 0}
        <div class="typst-pages-container" style:transform="scale({uiStore.previewZoom})">
          {#if pageLayout === 'single'}
            <!-- Single Page View -->
            <div class="typst-single-nav">
              <button
                class="btn-icon"
                disabled={activePageIndex === 0}
                onclick={() => activePageIndex = Math.max(0, activePageIndex - 1)}
              >
                <i class="ti ti-chevron-left"></i>
              </button>
              <span>Page {activePageIndex + 1} of {typstPages.length}</span>
              <button
                class="btn-icon"
                disabled={activePageIndex >= typstPages.length - 1}
                onclick={() => activePageIndex = Math.min(typstPages.length - 1, activePageIndex + 1)}
              >
                <i class="ti ti-chevron-right"></i>
              </button>
            </div>
            <div class="typst-svg-sheet">
              {@html typstPages[activePageIndex]}
            </div>
          {:else}
            <!-- Continuous Multi-Page Scroll -->
            {#each typstPages as pageSvg, pIdx}
              <div class="typst-page-wrapper">
                <div class="typst-page-badge">Page {pIdx + 1}</div>
                <div class="typst-svg-sheet">
                  {@html pageSvg}
                </div>
              </div>
            {/each}
          {/if}
        </div>
      {:else}
        <div style="color:var(--text-muted); text-align:center; padding:50px;">
          <i class="ti ti-loader-2" style="font-size:2rem; animation:spin 1s linear infinite; margin-bottom:12px; display:inline-block;"></i>
          <div>Compiling Typst preview...</div>
        </div>
      {/if}

    {:else}
      <!-- Draft Interactive Typst-Styled View -->
      {#if chapter}
        <div class="draft-pages-container" style:transform="scale({uiStore.previewZoom})">
          {#each draftPageGroups as pageGroup, pIdx}
            <div
              class="preview-page-canvas"
              style:width="{dims.width}px"
              style:min-height="{dims.minHeight}px"
              style:font-family="'{styling.font_body}', var(--font-serif), serif"
              style:font-size="{styling.font_size_body || 11.0}pt"
              style:line-height="{styling.line_height ? 1 + styling.line_height : 1.65}"
              style:padding-top="{styling.margin_top * 50}px"
              style:padding-bottom="{styling.margin_bottom * 50}px"
              style:padding-left="{(styling.margin_left + (styling.gutter || 0)) * 50}px"
              style:padding-right="{styling.margin_right * 50}px"
            >
              <!-- Running Header (Alternating Verso / Recto) -->
              <div class="running-header">
                {#if (cIdx + pIdx) % 2 === 0}
                  <span class="rh-left">{meta.title || 'Untitled Manuscript'}</span>
                  <span class="rh-right"></span>
                {:else}
                  <span class="rh-left"></span>
                  <span class="rh-right">{chapter.title || 'Chapter'}</span>
                {/if}
              </div>

              <!-- Only Page 1 of Chapter displays the Chapter Opening Header -->
              {#if pIdx === 0}
                {#if chapter.section_type === 'title_page'}
                  <!-- Special Title Page Layout -->
                  <div class="title-page-layout">
                    <h1 class="tp-title" style:color={styling.primary_color} style:font-family="'{styling.font_headings}', serif">
                      {meta.title || chapter.title || 'Book Title'}
                    </h1>
                    {#if meta.subtitle}
                      <div class="tp-subtitle">{meta.subtitle}</div>
                    {/if}
                    <div class="tp-rule" style:background={styling.secondary_color}></div>
                    <div class="tp-author">By {meta.author || 'Anonymous'}</div>
                    {#if meta.publisher}
                      <div class="tp-publisher">{meta.publisher}</div>
                    {/if}
                  </div>

                {:else if chapter.section_type === 'copyright'}
                  <!-- Copyright Page Layout -->
                  <div class="copyright-page-layout">
                    <h3 style:color={styling.primary_color} style:font-family="'{styling.font_headings}', serif">
                      {chapter.title}
                    </h3>
                    <div class="cp-meta">
                      <p><strong>{meta.title || 'Book'}</strong></p>
                      <p>© {meta.copyright_year || new Date().getFullYear()} {meta.author || 'Author'}. All rights reserved.</p>
                      {#if meta.isbn_print}<p>Print ISBN: {meta.isbn_print}</p>{/if}
                      {#if meta.isbn_ebook}<p>eBook ISBN: {meta.isbn_ebook}</p>{/if}
                      {#if meta.publisher}<p>Published by {meta.publisher}</p>{/if}
                    </div>
                  </div>

                {:else}
                  <!-- Standard Chapter Opening Header -->
                  <div class="chapter-opening">
                    {#if chapter.heading_image}
                      <img src={chapter.heading_image} alt="" style="max-height:45px; margin-bottom:12px;" />
                    {/if}

                    {#if getChapterPrefix(chapter.section_type, cIdx, styling.chapters_prefix)}
                      <div class="chapter-prefix" style:color={styling.secondary_color}>
                        {getChapterPrefix(chapter.section_type, cIdx, styling.chapters_prefix)}
                      </div>
                    {/if}

                    <h2
                      class="preview-editable preview-title"
                      contenteditable="true"
                      style:font-family="'{styling.font_headings}', serif"
                      style:font-size="{styling.font_size_chapter_title || 18.0}pt"
                      style:color={styling.primary_color}
                      oninput={handleChapterTitleInput}
                      onfocus={() => astStore.activeBlockIndex = null}
                    >
                      {chapter.title}
                    </h2>

                    {#if chapter.subtitle !== undefined}
                      <div
                        class="preview-editable preview-subtitle"
                        contenteditable="true"
                        style:font-size="{styling.font_size_chapter_subtitle || 11.0}pt"
                        oninput={handleChapterSubtitleInput}
                      >
                        {chapter.subtitle || ''}
                      </div>
                    {/if}

                    <div class="chapter-rule" style:background={styling.secondary_color}></div>
                  </div>
                {/if}
              {/if}

              <!-- Chapter Blocks Flow for this Page -->
              <div class="chapter-content-flow">
                {#each pageGroup.blocks as { block, bIdx }, pageBlockIdx}
                  {@const isFirstPara = pIdx === 0 && pageBlockIdx === 0}
                  {@const cs = getCalloutStyle(block.callout_type)}
                  <div
                    class="preview-block-wrap {astStore.activeBlockIndex === bIdx ? 'active-block' : ''}"
                    onclick={() => astStore.activeBlockIndex = bIdx}
                  >
                    {#if block.type === 'paragraph'}
                      <p
                        class="preview-editable {chapter.small_caps_first_line && isFirstPara ? 'small-caps-first' : ''}"
                        contenteditable="true"
                        style:text-align={block.align || styling.text_alignment || 'justify'}
                        style:text-indent="{isFirstPara && chapter.no_indent_first_paragraph ? '0' : `${styling.paragraph_indent || 1.5}em`}"
                        style:margin-bottom="0.8em"
                        oninput={(e) => handlePreviewInput(bIdx, 'text', e)}
                      >
                        {#if (block.use_dropcap || (chapter.use_dropcap && isFirstPara)) && block.text}
                          <span
                            class="preview-dropcap"
                            style:font-family="'{styling.font_dropcap || styling.font_body}', serif"
                            style:color={styling.primary_color}
                          >
                            {block.text.charAt(0)}
                          </span>
                          {block.text.slice(1)}
                        {:else}
                          {block.text || ''}
                        {/if}
                      </p>

                    {:else if block.type === 'heading'}
                      <h3
                        class="preview-editable"
                        contenteditable="true"
                        style:font-family="'{styling.font_headings}', serif"
                        style:font-size="{styling.font_size_headings * (block.level === 1 ? 1 : 0.85)}pt"
                        style:color={styling.primary_color}
                        style:margin="1.4em 0 0.5em 0"
                        style:line-height="1.3"
                        oninput={(e) => handlePreviewInput(bIdx, 'text', e)}
                      >
                        {block.text}
                      </h3>

                    {:else if block.type === 'quote'}
                      <blockquote
                        class="preview-quote"
                        style:border-left="3px solid {styling.secondary_color}"
                      >
                        <div
                          class="preview-editable"
                          contenteditable="true"
                          oninput={(e) => handlePreviewInput(bIdx, 'text', e)}
                        >
                          {block.text}
                        </div>
                        {#if block.author}
                          <div style="font-size:0.85em; text-align:right; margin-top:6px; color:#666; font-style:normal;">
                            — {block.author}
                          </div>
                        {/if}
                      </blockquote>

                    {:else if block.type === 'callout'}
                      <div
                        class="preview-callout"
                        style:border-left="4px solid {cs.border}"
                        style:background-color={cs.bg}
                      >
                        {#if block.title}
                          <strong
                            class="preview-editable"
                            contenteditable="true"
                            style:font-family="'{styling.font_headings}', sans-serif"
                            style:color={styling.primary_color}
                            oninput={(e) => handlePreviewInput(bIdx, 'title', e)}
                          >
                            {block.title}
                          </strong>
                        {/if}
                        <div
                          class="preview-editable"
                          contenteditable="true"
                          oninput={(e) => handlePreviewInput(bIdx, 'body', e)}
                        >
                          {block.body || ''}
                        </div>
                      </div>

                    {:else if block.type === 'scene_break'}
                      <div
                        class="preview-scene-break"
                        style:color={styling.secondary_color}
                      >
                        {block.ornament || styling.scene_break_ornament || '⁂'}
                      </div>

                    {:else if block.type === 'image'}
                      <div class="preview-image-wrap">
                        <img src={block.src} alt="" style="max-width:100%; border-radius:2px;" />
                        {#if block.caption}
                          <div
                            class="preview-editable preview-caption"
                            contenteditable="true"
                            oninput={(e) => handlePreviewInput(bIdx, 'caption', e)}
                          >
                            {block.caption}
                          </div>
                        {/if}
                      </div>

                    {:else if block.type === 'table'}
                      <div style="margin:1.5em 0; overflow-x:auto;">
                        <table class="preview-table">
                          {#if block.headers && block.headers.length > 0}
                            <thead>
                              <tr>
                                {#each block.headers as h}
                                  <th>{h}</th>
                                {/each}
                              </tr>
                            </thead>
                          {/if}
                          <tbody>
                            {#each block.rows || [] as row}
                              <tr>
                                {#each row as cell}
                                  <td>{cell}</td>
                                {/each}
                              </tr>
                            {/each}
                          </tbody>
                        </table>
                      </div>

                    {:else if block.type === 'code_block'}
                      <pre class="preview-code"><code>{block.code}</code></pre>
                    {/if}
                  </div>
                {/each}
              </div>

              <!-- Running Footer Page Number -->
              <div class="running-footer">
                {#if styling.page_number_position === 'bottom_outside'}
                  <span style="display:flex; justify-content:{(cIdx + pIdx) % 2 === 0 ? 'flex-start' : 'flex-end'};">
                    {cIdx + pIdx + 1}
                  </span>
                {:else}
                  <span>{cIdx + pIdx + 1}</span>
                {/if}
              </div>
            </div>
          {/each}
        </div>
      {/if}
    {/if}
  </div>
</div>

<style>
  .engine-toggle {
    display: flex;
    background: rgba(0, 0, 0, 0.2);
    border: 1px solid var(--border-color);
    border-radius: 6px;
    padding: 2px;
    gap: 2px;
  }

  .engine-btn {
    display: flex;
    align-items: center;
    gap: 4px;
    padding: 3px 8px;
    border-radius: 4px;
    border: none;
    background: transparent;
    color: var(--text-muted);
    font-size: 0.72rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.12s;
  }

  .engine-btn:hover {
    color: var(--text-main);
  }

  .engine-btn.active {
    background: rgba(197, 160, 89, 0.2);
    color: var(--accent);
    font-weight: 600;
  }

  /* Typst Vector SVG Sheets */
  .typst-pages-container,
  .draft-pages-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 36px;
    transition: transform 0.15s ease;
    transform-origin: top center;
  }

  .typst-page-wrapper {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
  }

  .typst-page-badge {
    font-size: 0.7rem;
    color: var(--text-deep-muted);
    font-family: monospace;
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }

  .typst-svg-sheet {
    background: #FFFFFF;
    box-shadow: 0 16px 50px rgba(0, 0, 0, 0.55);
    border-radius: 2px;
    overflow: hidden;
    line-height: 0;
  }

  .typst-svg-sheet :global(svg) {
    display: block;
    max-width: 100%;
    height: auto;
  }

  .typst-single-nav {
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 0.8rem;
    color: var(--text-muted);
    margin-bottom: 8px;
  }

  /* Draft View Styles */
  .preview-page-canvas {
    background: #FFFFFF;
    color: #1A1A1A;
    box-shadow: 0 16px 50px rgba(0, 0, 0, 0.55);
    border-radius: 2px;
    position: relative;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
  }

  .running-header {
    display: flex;
    justify-content: space-between;
    font-size: 7.5pt;
    color: #777;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    border-bottom: 0.5px solid #E0E0E0;
    padding-bottom: 6px;
    margin-bottom: 28px;
    min-height: 18px;
  }

  .chapter-opening {
    text-align: center;
    margin-bottom: 32px;
  }

  .chapter-prefix {
    font-size: 8.5pt;
    font-weight: 700;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    margin-bottom: 6px;
  }

  .preview-title {
    font-weight: 700;
    line-height: 1.25;
    outline: none;
    margin-bottom: 6px;
  }

  .preview-subtitle {
    color: #666;
    font-style: italic;
    outline: none;
  }

  .chapter-rule {
    width: 42px;
    height: 1.5px;
    margin: 16px auto 0 auto;
  }

  /* Title Page Specifics */
  .title-page-layout {
    text-align: center;
    padding: 80px 20px 40px 20px;
    display: flex;
    flex-direction: column;
    align-items: center;
  }

  .tp-title {
    font-size: 24pt;
    font-weight: 700;
    letter-spacing: 0.04em;
    line-height: 1.2;
    margin-bottom: 12px;
  }

  .tp-subtitle {
    font-size: 13pt;
    font-style: italic;
    color: #555;
    margin-bottom: 24px;
  }

  .tp-rule {
    width: 60px;
    height: 2px;
    margin-bottom: 32px;
  }

  .tp-author {
    font-size: 12pt;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #333;
    margin-bottom: 60px;
  }

  .tp-publisher {
    font-size: 9.5pt;
    color: #777;
    text-transform: uppercase;
    letter-spacing: 0.08em;
  }

  /* Copyright Page Specifics */
  .copyright-page-layout {
    font-size: 8.5pt;
    color: #555;
    line-height: 1.5;
    padding-top: 140px;
  }

  .cp-meta p {
    margin: 4px 0;
  }

  .preview-editable {
    outline: none;
    transition: background 0.1s ease;
  }

  .preview-editable:focus {
    background: rgba(197, 160, 89, 0.06);
    border-radius: 2px;
  }

  .preview-block-wrap {
    cursor: text;
    border-radius: 2px;
    padding: 1px 0;
  }

  .preview-block-wrap.active-block {
    outline: 1px dashed rgba(197, 160, 89, 0.4);
    border-radius: 2px;
  }

  .preview-dropcap {
    float: left;
    font-size: 3.2em;
    line-height: 0.82;
    padding-right: 0.12em;
    padding-top: 0.05em;
    font-weight: bold;
  }

  .small-caps-first::first-line {
    font-variant: small-caps;
    letter-spacing: 0.04em;
  }

  .preview-quote {
    margin: 1.4em 1.5em;
    padding-left: 1.1em;
    font-style: italic;
    color: #333;
  }

  .preview-callout {
    padding: 12px 16px;
    margin: 1.3em 0;
    border-radius: 0 4px 4px 0;
    font-size: 0.9em;
    line-height: 1.45;
  }

  .preview-scene-break {
    text-align: center;
    font-size: 1.2em;
    margin: 2em 0;
    letter-spacing: 0.25em;
  }

  .preview-image-wrap {
    text-align: center;
    margin: 1.5em 0;
  }

  .preview-caption {
    font-size: 8.5pt;
    color: #666;
    font-style: italic;
    margin-top: 5px;
  }

  .preview-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.85em;
  }

  .preview-table th,
  .preview-table td {
    border: 1px solid #ddd;
    padding: 6px 10px;
    text-align: left;
  }

  .preview-table th {
    background: rgba(0, 0, 0, 0.04);
    font-weight: bold;
  }

  .preview-code {
    background: #F8F8F8;
    border: 1px solid #EAEAEA;
    padding: 10px 14px;
    border-radius: 4px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.8em;
    overflow-x: auto;
    margin: 1.2em 0;
  }

  .running-footer {
    margin-top: auto;
    text-align: center;
    font-size: 8pt;
    color: #777;
    padding-top: 14px;
    border-top: 0.5px solid #E0E0E0;
  }

  @keyframes spin {
    to { transform: rotate(360deg); }
  }
</style>
