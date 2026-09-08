<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore, type CropTarget, type InspectorTab } from '../../stores/uiStore.svelte';
  import { exportPresetApi, importPresetApi, exportSeriesBibleApi, importSeriesBibleApi } from '../../stores/api';

  const defaultFonts = [
    'EB Garamond',
    'Cormorant Garamond',
    'Cinzel',
    'Inter',
    'Lora',
    'Merriweather',
    'Outfit',
    'Playfair Display',
    'Plus Jakarta Sans',
    'Space Grotesk',
    'JetBrains Mono'
  ];

  let allFonts = $derived(
    Array.from(new Set([...defaultFonts, ...astStore.fonts]))
  );

  let meta = $derived(astStore.ast.metadata);
  let styling = $derived(astStore.ast.styling);

  let coverFileInput = $state<HTMLInputElement>();
  let backCoverFileInput = $state<HTMLInputElement>();
  let logoFileInput = $state<HTMLInputElement>();

  function applyMarginPreset(preset: string) {
    if (preset === 'compact') {
      astStore.updateStyling('margin_top', 0.5);
      astStore.updateStyling('margin_bottom', 0.5);
      astStore.updateStyling('margin_left', 0.625);
      astStore.updateStyling('margin_right', 0.5);
    } else if (preset === 'spacious') {
      astStore.updateStyling('margin_top', 1.0);
      astStore.updateStyling('margin_bottom', 1.0);
      astStore.updateStyling('margin_left', 1.125);
      astStore.updateStyling('margin_right', 0.875);
    } else {
      astStore.updateStyling('margin_top', 0.75);
      astStore.updateStyling('margin_bottom', 0.75);
      astStore.updateStyling('margin_left', 0.75);
      astStore.updateStyling('margin_right', 0.75);
    }
  }

  function handleKeywordsInput(e: Event) {
    const val = (e.target as HTMLInputElement).value;
    const kw = val.split(',').map(s => s.trim()).filter(Boolean);
    astStore.updateMetadata('keywords', kw);
  }

  function triggerImageUpload(inputEl?: HTMLInputElement) {
    inputEl?.click();
  }

  function handleFileSelect(event: Event, targetKey: CropTarget, title: string, isFreeform: boolean) {
    const file = (event.target as HTMLInputElement).files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (e) => {
      const src = e.target?.result as string;
      if (src) {
        uiStore.openCropper(src, targetKey, title, isFreeform);
      }
    };
    reader.readAsDataURL(file);
    (event.target as HTMLInputElement).value = '';
  }

  function openExistingCropper(targetKey: CropTarget, title: string, isFreeform: boolean) {
    const src = meta[targetKey];
    if (!src) return;
    uiStore.openCropper(src, targetKey, title, isFreeform);
  }

  function removeArtwork(targetKey: CropTarget) {
    astStore.updateMetadata(targetKey, '');
    uiStore.showToast(`${targetKey.replace('_', ' ')} removed`, 'info');
  }

  let presetFileInput = $state<HTMLInputElement>();
  let seriesBibleFileInput = $state<HTMLInputElement>();

  async function handleExportPreset() {
    try {
      const presetName = styling.preset || 'custom';
      const presetData = {
        name: presetName,
        style: styling
      };
      const blob = new Blob([JSON.stringify(presetData, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${presetName}.lrpreset`;
      a.click();
      URL.revokeObjectURL(url);
      uiStore.showToast(`Preset "${presetName}" exported as .lrpreset`, 'success');
    } catch (err: any) {
      uiStore.showToast('Failed to export preset', 'error');
    }
  }

  async function handleImportPreset(e: Event) {
    const file = (e.target as HTMLInputElement).files?.[0];
    if (!file) return;
    try {
      const text = await file.text();
      const parsed = JSON.parse(text);
      const presetName = parsed.name || file.name.replace(/\.lrpreset$/i, '').replace(/\.json$/i, '');
      const styleConfig = parsed.style || parsed;
      await importPresetApi(presetName, styleConfig);
      Object.entries(styleConfig).forEach(([k, v]) => {
        astStore.updateStyling(k as any, v);
      });
      uiStore.showToast(`Preset "${presetName}" imported and applied!`, 'success');
    } catch (err: any) {
      uiStore.showToast(err.message || 'Invalid preset file', 'error');
    } finally {
      (e.target as HTMLInputElement).value = '';
    }
  }

  async function handleExportSeriesBible() {
    try {
      const res = await exportSeriesBibleApi(astStore.ast);
      const seriesTitle = meta.series_name || meta.title || 'series';
      const blob = new Blob([JSON.stringify(res, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${seriesTitle.toLowerCase().replace(/\s+/g, '_')}_bible.json`;
      a.click();
      URL.revokeObjectURL(url);
      uiStore.showToast('Series Bible exported successfully', 'success');
    } catch (err: any) {
      uiStore.showToast('Failed to export Series Bible', 'error');
    }
  }

  async function handleImportSeriesBible(e: Event) {
    const file = (e.target as HTMLInputElement).files?.[0];
    if (!file) return;
    try {
      const text = await file.text();
      const parsed = JSON.parse(text);
      const storyBibleData = parsed.story_bible || parsed;
      const res = await importSeriesBibleApi(astStore.ast, storyBibleData);
      astStore.loadAST(res.ast);
      uiStore.showToast('Series Bible imported and synchronized!', 'success');
    } catch (err: any) {
      uiStore.showToast(err.message || 'Invalid Series Bible file', 'error');
    } finally {
      (e.target as HTMLInputElement).value = '';
    }
  }
</script>

<aside class="inspector-panel" aria-label="Format Inspector">
  <!-- Apple-Style Inspector Header with Segmented Tabs -->
  <div class="inspector-header">
    <div class="inspector-segmented-control" role="tablist">
      <button
        class="inspector-tab-btn {uiStore.activeInspectorTab === 'style' ? 'active' : ''}"
        role="tab"
        aria-selected={uiStore.activeInspectorTab === 'style'}
        onclick={() => uiStore.setInspectorTab('style')}
        title="Style & Typography"
      >
        <i class="ti ti-palette"></i>
        <span>Style</span>
      </button>
      <button
        class="inspector-tab-btn {uiStore.activeInspectorTab === 'page' ? 'active' : ''}"
        role="tab"
        aria-selected={uiStore.activeInspectorTab === 'page'}
        onclick={() => uiStore.setInspectorTab('page')}
        title="Page & Margins"
      >
        <i class="ti ti-page-break"></i>
        <span>Page</span>
      </button>
      <button
        class="inspector-tab-btn {uiStore.activeInspectorTab === 'meta' ? 'active' : ''}"
        role="tab"
        aria-selected={uiStore.activeInspectorTab === 'meta'}
        onclick={() => uiStore.setInspectorTab('meta')}
        title="Book Metadata & Artwork"
      >
        <i class="ti ti-book"></i>
        <span>Book</span>
      </button>
    </div>

    <button
      class="btn-icon inspector-close-btn"
      onclick={() => uiStore.setInspectorOpen(false)}
      title="Close Inspector (Ctrl+I)"
      aria-label="Close Inspector"
    >
      <i class="ti ti-x"></i>
    </button>
  </div>

  <div class="inspector-body">
    <!-- ==================== TAB 1: STYLE & TYPOGRAPHY ==================== -->
    {#if uiStore.activeInspectorTab === 'style'}
      <!-- Section: Presets -->
      <section class="inspector-section">
        <div class="section-title">
          <span>Interior Preset</span>
          <button
            class="action-link-btn"
            onclick={() => uiStore.openModal('designer')}
            title="Open Interactive Theme Builder"
          >
            <i class="ti ti-adjustments"></i> Builder
          </button>
        </div>

        <div class="field">
          <label for="inspector-preset-select">Active Theme</label>
          <select
            id="inspector-preset-select"
            class="select-apple"
            value={styling.preset || 'classic'}
            onchange={(e) => astStore.applyPreset((e.target as HTMLSelectElement).value)}
          >
            {#each Object.keys(astStore.presets) as p}
              <option value={p}>{astStore.presets[p]?.name || p}</option>
            {/each}
          </select>
        </div>

        <div class="inline-btn-row">
          <button class="btn-apple-secondary" onclick={handleExportPreset} title="Export Active Preset as .lrpreset">
            <i class="ti ti-download"></i> Export .lrpreset
          </button>
          <button class="btn-apple-secondary" onclick={() => presetFileInput?.click()} title="Import .lrpreset File">
            <i class="ti ti-upload"></i> Import
          </button>
          <input
            type="file"
            bind:this={presetFileInput}
            accept=".lrpreset,.json"
            style="display:none"
            onchange={handleImportPreset}
          />
        </div>
      </section>

      <!-- Section: Fonts -->
      <section class="inspector-section">
        <div class="section-title">Fonts</div>

        <div class="field">
          <label for="inspector-font-body">Body Font</label>
          <select
            id="inspector-font-body"
            class="select-apple"
            value={styling.font_body || 'EB Garamond'}
            onchange={(e) => astStore.updateStyling('font_body', (e.target as HTMLSelectElement).value)}
          >
            {#each allFonts as f}
              <option value={f}>{f}</option>
            {/each}
          </select>
        </div>

        <div class="field">
          <label for="inspector-font-headings">Headings Font</label>
          <select
            id="inspector-font-headings"
            class="select-apple"
            value={styling.font_headings || 'Cinzel'}
            onchange={(e) => astStore.updateStyling('font_headings', (e.target as HTMLSelectElement).value)}
          >
            {#each allFonts as f}
              <option value={f}>{f}</option>
            {/each}
          </select>
        </div>

        <div class="field">
          <label for="inspector-font-dropcap">Drop Cap Font</label>
          <select
            id="inspector-font-dropcap"
            class="select-apple"
            value={styling.font_dropcap || styling.font_body || 'EB Garamond'}
            onchange={(e) => astStore.updateStyling('font_dropcap', (e.target as HTMLSelectElement).value)}
          >
            {#each allFonts as f}
              <option value={f}>{f}</option>
            {/each}
          </select>
        </div>

        <div class="grid-2">
          <div class="field">
            <label for="insp-size-body">Body (pt)</label>
            <input
              id="insp-size-body"
              type="number"
              class="input-apple"
              step="0.5"
              value={styling.font_size_body || 11.0}
              oninput={(e) => astStore.updateStyling('font_size_body', parseFloat((e.target as HTMLInputElement).value))}
            />
          </div>
          <div class="field">
            <label for="insp-size-h1">H1 Headings (pt)</label>
            <input
              id="insp-size-h1"
              type="number"
              class="input-apple"
              step="0.5"
              value={styling.font_size_headings || 20.0}
              oninput={(e) => astStore.updateStyling('font_size_headings', parseFloat((e.target as HTMLInputElement).value))}
            />
          </div>
        </div>

        <div class="grid-2">
          <div class="field">
            <label for="insp-size-hdr">Running Header</label>
            <input
              id="insp-size-hdr"
              type="number"
              class="input-apple"
              step="0.5"
              value={styling.font_size_header || 9.0}
              oninput={(e) => astStore.updateStyling('font_size_header', parseFloat((e.target as HTMLInputElement).value))}
            />
          </div>
          <div class="field">
            <label for="insp-size-ftr">Running Footer</label>
            <input
              id="insp-size-ftr"
              type="number"
              class="input-apple"
              step="0.5"
              value={styling.font_size_footer || 10.0}
              oninput={(e) => astStore.updateStyling('font_size_footer', parseFloat((e.target as HTMLInputElement).value))}
            />
          </div>
        </div>
      </section>

      <!-- Section: Colors -->
      <section class="inspector-section">
        <div class="section-title">Color Accents</div>

        <div class="grid-2">
          <div class="field">
            <label for="insp-color-primary">Primary Ink</label>
            <div class="color-picker-pill">
              <input
                id="insp-color-primary"
                type="color"
                class="color-input-apple"
                value={styling.primary_color || '#111111'}
                onchange={(e) => astStore.updateStyling('primary_color', (e.target as HTMLInputElement).value)}
              />
              <span class="color-hex">{styling.primary_color || '#111111'}</span>
            </div>
          </div>
          <div class="field">
            <label for="insp-color-secondary">Accent Foil</label>
            <div class="color-picker-pill">
              <input
                id="insp-color-secondary"
                type="color"
                class="color-input-apple"
                value={styling.secondary_color || '#C5A059'}
                onchange={(e) => astStore.updateStyling('secondary_color', (e.target as HTMLInputElement).value)}
              />
              <span class="color-hex">{styling.secondary_color || '#C5A059'}</span>
            </div>
          </div>
        </div>
      </section>

      <!-- Section: Paragraphs & Typesetting -->
      <section class="inspector-section">
        <div class="section-title">Paragraphs & Flow</div>

        <div class="grid-2">
          <div class="field">
            <label for="insp-para-indent">Indent (em)</label>
            <input
              id="insp-para-indent"
              type="number"
              class="input-apple"
              step="0.1"
              value={styling.paragraph_indent || 1.5}
              oninput={(e) => astStore.updateStyling('paragraph_indent', parseFloat((e.target as HTMLInputElement).value))}
            />
          </div>
          <div class="field">
            <label for="insp-para-leading">Leading (em)</label>
            <input
              id="insp-para-leading"
              type="number"
              class="input-apple"
              step="0.05"
              value={styling.line_height || 0.65}
              oninput={(e) => astStore.updateStyling('line_height', parseFloat((e.target as HTMLInputElement).value))}
            />
          </div>
        </div>

        <div class="field">
          <label for="insp-para-align">Alignment</label>
          <select
            id="insp-para-align"
            class="select-apple"
            value={styling.text_alignment || 'justify'}
            onchange={(e) => astStore.updateStyling('text_alignment', (e.target as HTMLSelectElement).value)}
          >
            <option value="justify">Justified (Book Standard)</option>
            <option value="left">Left Aligned (Ragged Right)</option>
          </select>
        </div>

        <div class="field">
          <label for="insp-scene-break">Scene Break Flourish</label>
          <select
            id="insp-scene-break"
            class="select-apple"
            value={styling.scene_break_ornament || '⁂'}
            onchange={(e) => astStore.updateStyling('scene_break_ornament', (e.target as HTMLSelectElement).value)}
          >
            <option value="⁂">⁂ Asterism (⁂)</option>
            <option value="***">*** Three Asterisks</option>
            <option value="• • •">• • • Bullets</option>
            <option value="⚜">⚜ Fleur-de-lis</option>
            <option value="❦">❦ Hedera Leaf</option>
            <option value="❖">❖ Diamond</option>
            <option value="───">─── Rule Line</option>
          </select>
        </div>

        <div class="apple-toggle-row">
          <label class="apple-toggle-label" for="insp-dropcaps">
            <span>Global Dropcaps</span>
            <input
              id="insp-dropcaps"
              type="checkbox"
              checked={styling.use_dropcap_globally || false}
              onchange={(e) => astStore.updateStyling('use_dropcap_globally', (e.target as HTMLInputElement).checked)}
            />
          </label>
        </div>

        <div class="apple-toggle-row">
          <label class="apple-toggle-label" for="insp-widow">
            <span>Widow Prevention</span>
            <input
              id="insp-widow"
              type="checkbox"
              checked={styling.widow_prevention !== false}
              onchange={(e) => astStore.updateStyling('widow_prevention', (e.target as HTMLInputElement).checked)}
            />
          </label>
        </div>

        <div class="apple-toggle-row">
          <label class="apple-toggle-label" for="insp-orphan">
            <span>Orphan Prevention</span>
            <input
              id="insp-orphan"
              type="checkbox"
              checked={styling.orphan_prevention !== false}
              onchange={(e) => astStore.updateStyling('orphan_prevention', (e.target as HTMLInputElement).checked)}
            />
          </label>
        </div>

        <div class="apple-toggle-row">
          <label class="apple-toggle-label" for="insp-hyphen">
            <span>Hyphenation</span>
            <input
              id="insp-hyphen"
              type="checkbox"
              checked={styling.hyphenate !== false}
              onchange={(e) => astStore.updateStyling('hyphenate', (e.target as HTMLInputElement).checked)}
            />
          </label>
        </div>

        <button
          class="btn-apple-secondary"
          style="width:100%; margin-top:10px;"
          onclick={() => astStore.polishTypography()}
          title="Standardizes straight quotes to curly quotes, dashes, ellipses"
        >
          <i class="ti ti-sparkles" style="color:var(--accent);"></i>
          <span>Polish Smart Quotes & Dashes</span>
        </button>
      </section>

    <!-- ==================== TAB 2: PAGE & MARGINS ==================== -->
    {:else if uiStore.activeInspectorTab === 'page'}
      <!-- Section: Trim Size -->
      <section class="inspector-section">
        <div class="section-title">Trim & Dimensions</div>

        <div class="field">
          <label for="insp-trim-size">Paper Size</label>
          <select
            id="insp-trim-size"
            class="select-apple"
            value={styling.paper_size || '6x9'}
            onchange={(e) => astStore.updateStyling('paper_size', (e.target as HTMLSelectElement).value)}
          >
            <option value="6x9">6" × 9" (Standard US Trade)</option>
            <option value="5.5x8.5">5.5" × 8.5" (Digest)</option>
            <option value="a5">A5 (148 × 210 mm)</option>
            <option value="a4">A4 (210 × 297 mm)</option>
            <option value="letter">US Letter (8.5" × 11")</option>
          </select>
        </div>

        <div class="field">
          <label for="insp-margin-preset">Margins Preset</label>
          <select
            id="insp-margin-preset"
            class="select-apple"
            onchange={(e) => applyMarginPreset((e.target as HTMLSelectElement).value)}
          >
            <option value="standard">Standard (0.75 in)</option>
            <option value="compact">Compact (0.5 in)</option>
            <option value="spacious">Spacious (1.0 in)</option>
          </select>
        </div>

        <div class="grid-2">
          <div class="field">
            <label for="insp-margin-top">Top (in)</label>
            <input
              id="insp-margin-top"
              type="number"
              class="input-apple"
              step="0.05"
              value={styling.margin_top || 0.75}
              oninput={(e) => astStore.updateStyling('margin_top', parseFloat((e.target as HTMLInputElement).value))}
            />
          </div>
          <div class="field">
            <label for="insp-margin-bottom">Bottom (in)</label>
            <input
              id="insp-margin-bottom"
              type="number"
              class="input-apple"
              step="0.05"
              value={styling.margin_bottom || 0.75}
              oninput={(e) => astStore.updateStyling('margin_bottom', parseFloat((e.target as HTMLInputElement).value))}
            />
          </div>
        </div>

        <div class="grid-2">
          <div class="field">
            <label for="insp-margin-left">Left / Inside (in)</label>
            <input
              id="insp-margin-left"
              type="number"
              class="input-apple"
              step="0.05"
              value={styling.margin_left || 0.75}
              oninput={(e) => astStore.updateStyling('margin_left', parseFloat((e.target as HTMLInputElement).value))}
            />
          </div>
          <div class="field">
            <label for="insp-margin-right">Right / Outside (in)</label>
            <input
              id="insp-margin-right"
              type="number"
              class="input-apple"
              step="0.05"
              value={styling.margin_right || 0.75}
              oninput={(e) => astStore.updateStyling('margin_right', parseFloat((e.target as HTMLInputElement).value))}
            />
          </div>
        </div>

        <div class="field">
          <label for="insp-gutter">Gutter Margin (in)</label>
          <input
            id="insp-gutter"
            type="number"
            class="input-apple"
            step="0.025"
            value={styling.gutter || 0.125}
            oninput={(e) => astStore.updateStyling('gutter', parseFloat((e.target as HTMLInputElement).value))}
          />
        </div>
      </section>

      <!-- Section: Page Numbering -->
      <section class="inspector-section">
        <div class="section-title">Pagination</div>

        <div class="field">
          <label for="insp-num-style">Numbering Scheme</label>
          <select
            id="insp-num-style"
            class="select-apple"
            value={styling.page_numbering_style || 'split'}
            onchange={(e) => astStore.updateStyling('page_numbering_style', (e.target as HTMLSelectElement).value)}
          >
            <option value="split">Split (Roman Front Matter → Arabic Body)</option>
            <option value="all_arabic">All Arabic (1, 2, 3...)</option>
            <option value="all_roman">All Roman (i, ii, iii...)</option>
          </select>
        </div>

        <div class="grid-2">
          <div class="field">
            <label for="insp-start-num">Body Start No.</label>
            <input
              id="insp-start-num"
              type="number"
              class="input-apple"
              step="1"
              value={styling.page_numbering_start || 1}
              oninput={(e) => astStore.updateStyling('page_numbering_start', parseInt((e.target as HTMLInputElement).value))}
            />
          </div>
          <div class="field">
            <label for="insp-num-pos">Position</label>
            <select
              id="insp-num-pos"
              class="select-apple"
              value={styling.page_number_position || 'bottom_center'}
              onchange={(e) => astStore.updateStyling('page_number_position', (e.target as HTMLSelectElement).value)}
            >
              <option value="bottom_center">Bottom Center</option>
              <option value="bottom_outside">Bottom Outside</option>
              <option value="top_center">Top Center</option>
              <option value="top_outside">Top Outside</option>
            </select>
          </div>
        </div>
      </section>

      <!-- Section: Prefix & Numbering -->
      <section class="inspector-section">
        <div class="section-title">Chapter Prefixing</div>

        <div class="field">
          <label for="insp-prefix-ch">Chapters Prefix</label>
          <select
            id="insp-prefix-ch"
            class="select-apple"
            value={styling.heading_numbering_top || 'words'}
            onchange={(e) => astStore.updateStyling('heading_numbering_top', (e.target as HTMLSelectElement).value)}
          >
            <option value="words">Words (Chapter One)</option>
            <option value="arabic">Arabic (Chapter 1)</option>
            <option value="roman">Roman (Chapter I)</option>
            <option value="none">None (Plain Titles)</option>
          </select>
        </div>

        <div class="field">
          <label for="insp-prefix-sub">Subheadings</label>
          <select
            id="insp-prefix-sub"
            class="select-apple"
            value={styling.heading_numbering_sub || 'none'}
            onchange={(e) => astStore.updateStyling('heading_numbering_sub', (e.target as HTMLSelectElement).value)}
          >
            <option value="none">None (Standard)</option>
            <option value="arabic">Arabic (1.1, 1.1.1)</option>
          </select>
        </div>
      </section>

    <!-- ==================== TAB 3: BOOK & ARTWORK ==================== -->
    {:else if uiStore.activeInspectorTab === 'meta'}
      <!-- Section: Metadata -->
      <section class="inspector-section">
        <div class="section-title">Book Metadata</div>

        <div class="field">
          <label for="insp-meta-title">Title</label>
          <input
            id="insp-meta-title"
            type="text"
            class="input-apple"
            value={meta.title}
            oninput={(e) => astStore.updateMetadata('title', (e.target as HTMLInputElement).value)}
            placeholder="Book Title"
          />
        </div>

        <div class="field">
          <label for="insp-meta-subtitle">Subtitle</label>
          <input
            id="insp-meta-subtitle"
            type="text"
            class="input-apple"
            value={meta.subtitle || ''}
            oninput={(e) => astStore.updateMetadata('subtitle', (e.target as HTMLInputElement).value)}
            placeholder="Subtitle"
          />
        </div>

        <div class="field">
          <label for="insp-meta-author">Author</label>
          <input
            id="insp-meta-author"
            type="text"
            class="input-apple"
            value={meta.author}
            oninput={(e) => astStore.updateMetadata('author', (e.target as HTMLInputElement).value)}
            placeholder="Author Name"
          />
        </div>

        <div class="field">
          <label for="insp-meta-publisher">Publisher</label>
          <input
            id="insp-meta-publisher"
            type="text"
            class="input-apple"
            value={meta.publisher || ''}
            oninput={(e) => astStore.updateMetadata('publisher', (e.target as HTMLInputElement).value)}
            placeholder="Publisher Name"
          />
        </div>

        <div class="grid-2">
          <div class="field">
            <label for="insp-meta-isbn-p">Print ISBN</label>
            <input
              id="insp-meta-isbn-p"
              type="text"
              class="input-apple"
              value={meta.isbn_print || ''}
              oninput={(e) => astStore.updateMetadata('isbn_print', (e.target as HTMLInputElement).value)}
              placeholder="978-..."
            />
          </div>
          <div class="field">
            <label for="insp-meta-isbn-e">E-Book ISBN</label>
            <input
              id="insp-meta-isbn-e"
              type="text"
              class="input-apple"
              value={meta.isbn_ecopy || ''}
              oninput={(e) => astStore.updateMetadata('isbn_ecopy', (e.target as HTMLInputElement).value)}
              placeholder="978-..."
            />
          </div>
        </div>

        <div class="grid-2">
          <div class="field">
            <label for="insp-meta-year">Year</label>
            <input
              id="insp-meta-year"
              type="text"
              class="input-apple"
              value={meta.copyright_year || ''}
              oninput={(e) => astStore.updateMetadata('copyright_year', (e.target as HTMLInputElement).value)}
              placeholder="2026"
            />
          </div>
          <div class="field">
            <label for="insp-meta-lang">Language</label>
            <input
              id="insp-meta-lang"
              type="text"
              class="input-apple"
              value={meta.language || 'en'}
              oninput={(e) => astStore.updateMetadata('language', (e.target as HTMLInputElement).value)}
              placeholder="en"
            />
          </div>
        </div>

        <div class="field">
          <label for="insp-meta-keywords">Keywords (Comma-separated)</label>
          <input
            id="insp-meta-keywords"
            type="text"
            class="input-apple"
            value={(meta.keywords || []).join(', ')}
            oninput={handleKeywordsInput}
            placeholder="fiction, novel, thriller"
          />
        </div>
      </section>

      <!-- Section: Artwork -->
      <section class="inspector-section">
        <div class="section-title">Cover & Artwork</div>

        <!-- Front Cover -->
        <div class="artwork-card-apple">
          <div class="artwork-card-header">
            <span>Front Cover</span>
            <span class="badge-dimmed">{styling.paper_size || '6x9'}</span>
          </div>
          {#if meta.cover_image}
            <div class="artwork-row">
              <img src={meta.cover_image} alt="Front Cover" class="artwork-thumb-apple" />
              <div class="artwork-actions">
                <button class="btn-apple-secondary btn-apple-xs" onclick={() => openExistingCropper('cover_image', 'Crop Front Cover', false)}>
                  <i class="ti ti-crop"></i> Re-Crop
                </button>
                <button class="btn-apple-secondary btn-apple-xs" onclick={() => triggerImageUpload(coverFileInput)}>
                  <i class="ti ti-upload"></i> Change
                </button>
                <button class="btn-apple-secondary btn-apple-xs danger-text" onclick={() => removeArtwork('cover_image')}>
                  <i class="ti ti-trash"></i> Remove
                </button>
              </div>
            </div>
          {:else}
            <button class="artwork-empty-btn" onclick={() => triggerImageUpload(coverFileInput)}>
              <i class="ti ti-photo"></i>
              <span>Upload Front Cover</span>
            </button>
          {/if}
          <input
            type="file"
            bind:this={coverFileInput}
            accept="image/*"
            style="display:none"
            onchange={(e) => handleFileSelect(e, 'cover_image', 'Crop Front Cover', false)}
          />
        </div>

        <!-- Back Cover -->
        <div class="artwork-card-apple">
          <div class="artwork-card-header">
            <span>Back Cover</span>
            <span class="badge-dimmed">{styling.paper_size || '6x9'}</span>
          </div>
          {#if meta.back_cover_image}
            <div class="artwork-row">
              <img src={meta.back_cover_image} alt="Back Cover" class="artwork-thumb-apple" />
              <div class="artwork-actions">
                <button class="btn-apple-secondary btn-apple-xs" onclick={() => openExistingCropper('back_cover_image', 'Crop Back Cover', false)}>
                  <i class="ti ti-crop"></i> Re-Crop
                </button>
                <button class="btn-apple-secondary btn-apple-xs" onclick={() => triggerImageUpload(backCoverFileInput)}>
                  <i class="ti ti-upload"></i> Change
                </button>
                <button class="btn-apple-secondary btn-apple-xs danger-text" onclick={() => removeArtwork('back_cover_image')}>
                  <i class="ti ti-trash"></i> Remove
                </button>
              </div>
            </div>
          {:else}
            <button class="artwork-empty-btn" onclick={() => triggerImageUpload(backCoverFileInput)}>
              <i class="ti ti-photo"></i>
              <span>Upload Back Cover</span>
            </button>
          {/if}
          <input
            type="file"
            bind:this={backCoverFileInput}
            accept="image/*"
            style="display:none"
            onchange={(e) => handleFileSelect(e, 'back_cover_image', 'Crop Back Cover', false)}
          />
        </div>

        <!-- Publisher Logo -->
        <div class="artwork-card-apple">
          <div class="artwork-card-header">
            <span>Publisher Logo</span>
            <span class="badge-dimmed">Colophon</span>
          </div>
          {#if meta.publisher_logo}
            <div class="artwork-row">
              <img src={meta.publisher_logo} alt="Publisher Logo" class="artwork-thumb-logo-apple" />
              <div class="artwork-actions">
                <button class="btn-apple-secondary btn-apple-xs" onclick={() => openExistingCropper('publisher_logo', 'Crop Publisher Logo', true)}>
                  <i class="ti ti-crop"></i> Re-Crop
                </button>
                <button class="btn-apple-secondary btn-apple-xs" onclick={() => triggerImageUpload(logoFileInput)}>
                  <i class="ti ti-upload"></i> Change
                </button>
                <button class="btn-apple-secondary btn-apple-xs danger-text" onclick={() => removeArtwork('publisher_logo')}>
                  <i class="ti ti-trash"></i> Remove
                </button>
              </div>
            </div>
          {:else}
            <button class="artwork-empty-btn" onclick={() => triggerImageUpload(logoFileInput)}>
              <i class="ti ti-upload"></i>
              <span>Upload Logo</span>
            </button>
          {/if}
          <input
            type="file"
            bind:this={logoFileInput}
            accept="image/*"
            style="display:none"
            onchange={(e) => handleFileSelect(e, 'publisher_logo', 'Crop Publisher Logo', true)}
          />
        </div>
      </section>

      <!-- Section: Series Bible Sync -->
      <section class="inspector-section">
        <div class="section-title">Series Bible Sync</div>
        <p style="font-size:0.72rem; color:var(--text-muted); margin-bottom:8px; line-height:1.35;">
          Synchronize character sheets, terminology, and lore across books in this series.
        </p>
        <div class="inline-btn-row">
          <button class="btn-apple-secondary" onclick={handleExportSeriesBible} title="Export Series Bible">
            <i class="ti ti-download"></i> Export Bible
          </button>
          <button class="btn-apple-secondary" onclick={() => seriesBibleFileInput?.click()} title="Import Series Bible">
            <i class="ti ti-upload"></i> Import Bible
          </button>
          <input
            type="file"
            bind:this={seriesBibleFileInput}
            accept=".json"
            style="display:none"
            onchange={handleImportSeriesBible}
          />
        </div>
      </section>
    {/if}
  </div>
</aside>

<style>
  .inspector-panel {
    width: 320px;
    background: var(--panel-bg);
    border-left: 1px solid var(--border-color);
    backdrop-filter: blur(20px);
    display: flex;
    flex-direction: column;
    height: 100%;
    flex-shrink: 0;
    z-index: 15;
    animation: slideInRight 0.2s cubic-bezier(0.16, 1, 0.3, 1);
  }

  @keyframes slideInRight {
    from {
      transform: translateX(20px);
      opacity: 0;
    }
    to {
      transform: translateX(0);
      opacity: 1;
    }
  }

  .inspector-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px 12px;
    border-bottom: 1px solid var(--border-color);
    gap: 8px;
    background: rgba(0, 0, 0, 0.05);
  }

  .inspector-segmented-control {
    display: flex;
    flex: 1;
    background: rgba(0, 0, 0, 0.18);
    border: 1px solid var(--border-color);
    border-radius: 8px;
    padding: 2px;
    gap: 2px;
  }

  .inspector-tab-btn {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 5px;
    padding: 4px 8px;
    border-radius: 6px;
    border: none;
    background: transparent;
    color: var(--text-muted);
    font-size: 0.74rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.14s ease;
  }

  .inspector-tab-btn:hover {
    color: var(--text-main);
  }

  .inspector-tab-btn.active {
    background: var(--card-bg);
    color: var(--text-main);
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.2);
    font-weight: 600;
  }

  .inspector-close-btn {
    width: 28px;
    height: 28px;
    color: var(--text-muted);
  }

  .inspector-close-btn:hover {
    color: var(--text-main);
  }

  .inspector-body {
    flex: 1;
    overflow-y: auto;
    padding: 12px 14px;
    display: flex;
    flex-direction: column;
    gap: 14px;
  }

  .inspector-section {
    background: var(--card-bg);
    border: 1px solid var(--border-color);
    border-radius: 10px;
    padding: 12px 14px;
    display: flex;
    flex-direction: column;
    gap: 10px;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
  }

  .section-title {
    font-size: 0.76rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--accent);
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .action-link-btn {
    background: none;
    border: none;
    font-size: 0.72rem;
    color: var(--text-muted);
    cursor: pointer;
    display: flex;
    align-items: center;
    gap: 3px;
  }

  .action-link-btn:hover {
    color: var(--accent);
  }

  .field {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .field label {
    font-size: 0.72rem;
    font-weight: 500;
    color: var(--text-muted);
  }

  .grid-2 {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }

  .select-apple,
  .input-apple {
    width: 100%;
    padding: 6px 10px;
    border-radius: 6px;
    border: 1px solid var(--border-color);
    background: rgba(0, 0, 0, 0.15);
    color: var(--text-main);
    font-size: 0.78rem;
    font-family: inherit;
    outline: none;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
  }

  .select-apple:focus,
  .input-apple:focus {
    border-color: var(--accent);
    box-shadow: 0 0 0 2px rgba(197, 160, 89, 0.2);
  }

  .color-picker-pill {
    display: flex;
    align-items: center;
    gap: 8px;
    background: rgba(0, 0, 0, 0.15);
    border: 1px solid var(--border-color);
    border-radius: 6px;
    padding: 3px 8px;
  }

  .color-input-apple {
    width: 24px;
    height: 24px;
    border: none;
    border-radius: 4px;
    cursor: pointer;
    background: transparent;
  }

  .color-hex {
    font-family: monospace;
    font-size: 0.75rem;
    color: var(--text-main);
  }

  .apple-toggle-row {
    padding: 4px 0;
  }

  .apple-toggle-label {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 0.78rem;
    color: var(--text-main);
    cursor: pointer;
  }

  .apple-toggle-label input[type="checkbox"] {
    accent-color: var(--accent);
    cursor: pointer;
  }

  .btn-apple-secondary {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    padding: 5px 10px;
    border-radius: 6px;
    border: 1px solid var(--border-color);
    background: rgba(255, 255, 255, 0.04);
    color: var(--text-main);
    font-size: 0.74rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.14s ease;
  }

  .btn-apple-secondary:hover {
    background: rgba(255, 255, 255, 0.08);
    border-color: rgba(214, 199, 177, 0.25);
  }

  .btn-apple-xs {
    padding: 3px 6px;
    font-size: 0.7rem;
  }

  .inline-btn-row {
    display: flex;
    gap: 6px;
  }

  .inline-btn-row .btn-apple-secondary {
    flex: 1;
  }

  .artwork-card-apple {
    background: rgba(0, 0, 0, 0.15);
    border: 1px solid var(--border-color);
    border-radius: 8px;
    padding: 8px 10px;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .artwork-card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 0.72rem;
    font-weight: 600;
    color: var(--text-main);
  }

  .badge-dimmed {
    font-size: 0.65rem;
    color: var(--text-muted);
    background: rgba(255, 255, 255, 0.05);
    padding: 2px 6px;
    border-radius: 4px;
  }

  .artwork-row {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .artwork-thumb-apple {
    width: 44px;
    height: 64px;
    object-fit: cover;
    border-radius: 4px;
    border: 1px solid var(--border-color);
  }

  .artwork-thumb-logo-apple {
    width: 48px;
    height: 48px;
    object-fit: contain;
    background: rgba(255, 255, 255, 0.04);
    border-radius: 4px;
    border: 1px solid var(--border-color);
    padding: 3px;
  }

  .artwork-actions {
    display: flex;
    flex-direction: column;
    gap: 3px;
    flex: 1;
  }

  .artwork-empty-btn {
    width: 100%;
    padding: 8px;
    border-radius: 6px;
    border: 1px dashed var(--border-color);
    background: transparent;
    color: var(--text-muted);
    font-size: 0.74rem;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    cursor: pointer;
    transition: all 0.14s ease;
  }

  .artwork-empty-btn:hover {
    color: var(--text-main);
    border-color: var(--accent);
    background: rgba(197, 160, 89, 0.05);
  }

  .danger-text {
    color: var(--danger);
  }

  .danger-text:hover {
    color: #ff6b6b;
  }
</style>
