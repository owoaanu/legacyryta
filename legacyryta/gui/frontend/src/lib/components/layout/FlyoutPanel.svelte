<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore, type CropTarget } from '../../stores/uiStore.svelte';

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

  function triggerImageUpload(inputEl: HTMLInputElement) {
    inputEl.click();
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
</script>

{#if uiStore.activeRailPanel}
  <!-- Outside-click transparent backdrop to auto-retract drawer -->
  <div class="flyout-backdrop" onclick={() => uiStore.closeFlyout()}></div>

  <aside class="flyout-panel">
    <!-- PANEL: BOOK PROPERTIES -->
    {#if uiStore.activeRailPanel === 'meta'}
      <div class="flyout-title">
        <span>Book Properties</span>
        <button class="btn-icon" onclick={() => uiStore.closeFlyout()} title="Close">✕</button>
      </div>

      <div class="field">
        <label for="meta-title">Book Title</label>
        <input
          id="meta-title"
          type="text"
          class="input-sm"
          value={meta.title}
          oninput={(e) => astStore.updateMetadata('title', (e.target as HTMLInputElement).value)}
          placeholder="Title"
        />
      </div>

      <div class="field">
        <label for="meta-subtitle">Subtitle</label>
        <input
          id="meta-subtitle"
          type="text"
          class="input-sm"
          value={meta.subtitle || ''}
          oninput={(e) => astStore.updateMetadata('subtitle', (e.target as HTMLInputElement).value)}
          placeholder="Subtitle"
        />
      </div>

      <div class="field">
        <label for="meta-author">Author</label>
        <input
          id="meta-author"
          type="text"
          class="input-sm"
          value={meta.author}
          oninput={(e) => astStore.updateMetadata('author', (e.target as HTMLInputElement).value)}
          placeholder="Author Name"
        />
      </div>

      <div class="field">
        <label for="meta-publisher">Publisher</label>
        <input
          id="meta-publisher"
          type="text"
          class="input-sm"
          value={meta.publisher || ''}
          oninput={(e) => astStore.updateMetadata('publisher', (e.target as HTMLInputElement).value)}
          placeholder="Publisher Name"
        />
      </div>

      <!-- PUBLISHER LOGO CARD -->
      <div class="artwork-card">
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <label style="font-weight:600; font-size:0.75rem; color:var(--text-main); margin:0;">Publisher Logo</label>
          <span style="font-size:0.68rem; color:var(--accent);">Freeform Crop</span>
        </div>
        {#if meta.publisher_logo}
          <div class="artwork-preview-row">
            <img src={meta.publisher_logo} alt="Publisher Logo" class="artwork-thumb-logo" />
            <div class="artwork-btn-col">
              <button class="btn btn-secondary btn-xs" onclick={() => openExistingCropper('publisher_logo', 'Crop Publisher Logo', true)}>
                <i class="ti ti-crop"></i>
                <span>Re-Crop</span>
              </button>
              <button class="btn btn-secondary btn-xs" onclick={() => triggerImageUpload(logoFileInput)}>
                <i class="ti ti-upload"></i>
                <span>Change</span>
              </button>
              <button class="btn btn-secondary btn-xs" style="color:var(--danger);" onclick={() => removeArtwork('publisher_logo')}>
                <i class="ti ti-trash"></i>
              </button>
            </div>
          </div>
        {:else}
          <button class="btn btn-secondary artwork-upload-btn" onclick={() => triggerImageUpload(logoFileInput)}>
            <i class="ti ti-upload"></i>
            <span>Upload & Crop Logo</span>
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

      <!-- FRONT COVER IMAGE CARD -->
      <div class="artwork-card">
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <label style="font-weight:600; font-size:0.75rem; color:var(--text-main); margin:0;">Front Cover Image</label>
          <span style="font-size:0.68rem; color:var(--accent);">Trim ({styling.paper_size || '6x9'})</span>
        </div>
        {#if meta.cover_image}
          <div class="artwork-preview-row">
            <img src={meta.cover_image} alt="Cover Preview" class="artwork-thumb-cover" />
            <div class="artwork-btn-col">
              <button class="btn btn-secondary btn-xs" onclick={() => openExistingCropper('cover_image', 'Crop Front Cover', false)}>
                <i class="ti ti-crop"></i>
                <span>Re-Crop</span>
              </button>
              <button class="btn btn-secondary btn-xs" onclick={() => triggerImageUpload(coverFileInput)}>
                <i class="ti ti-upload"></i>
                <span>Change</span>
              </button>
              <button class="btn btn-secondary btn-xs" style="color:var(--danger);" onclick={() => removeArtwork('cover_image')}>
                <i class="ti ti-trash"></i>
              </button>
            </div>
          </div>
        {:else}
          <button class="btn btn-secondary artwork-upload-btn" onclick={() => triggerImageUpload(coverFileInput)}>
            <i class="ti ti-photo"></i>
            <span>Upload & Crop Cover</span>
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

      <!-- BACK COVER IMAGE CARD -->
      <div class="artwork-card">
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <label style="font-weight:600; font-size:0.75rem; color:var(--text-main); margin:0;">Back Cover Image</label>
          <span style="font-size:0.68rem; color:var(--accent);">Trim ({styling.paper_size || '6x9'})</span>
        </div>
        {#if meta.back_cover_image}
          <div class="artwork-preview-row">
            <img src={meta.back_cover_image} alt="Back Cover Preview" class="artwork-thumb-cover" />
            <div class="artwork-btn-col">
              <button class="btn btn-secondary btn-xs" onclick={() => openExistingCropper('back_cover_image', 'Crop Back Cover', false)}>
                <i class="ti ti-crop"></i>
                <span>Re-Crop</span>
              </button>
              <button class="btn btn-secondary btn-xs" onclick={() => triggerImageUpload(backCoverFileInput)}>
                <i class="ti ti-upload"></i>
                <span>Change</span>
              </button>
              <button class="btn btn-secondary btn-xs" style="color:var(--danger);" onclick={() => removeArtwork('back_cover_image')}>
                <i class="ti ti-trash"></i>
              </button>
            </div>
          </div>
        {:else}
          <button class="btn btn-secondary artwork-upload-btn" onclick={() => triggerImageUpload(backCoverFileInput)}>
            <i class="ti ti-photo"></i>
            <span>Upload & Crop Back Cover</span>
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

      <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
        <div class="field">
          <label for="meta-isbn-print">Print ISBN</label>
          <input
            id="meta-isbn-print"
            type="text"
            class="input-sm"
            value={meta.isbn_print || ''}
            oninput={(e) => astStore.updateMetadata('isbn_print', (e.target as HTMLInputElement).value)}
            placeholder="978-..."
          />
        </div>
        <div class="field">
          <label for="meta-isbn-ebook">E-Book ISBN</label>
          <input
            id="meta-isbn-ebook"
            type="text"
            class="input-sm"
            value={meta.isbn_ecopy || ''}
            oninput={(e) => astStore.updateMetadata('isbn_ecopy', (e.target as HTMLInputElement).value)}
            placeholder="978-..."
          />
        </div>
      </div>

      <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
        <div class="field">
          <label for="meta-edition">Edition</label>
          <input
            id="meta-edition"
            type="text"
            class="input-sm"
            value={meta.edition || ''}
            oninput={(e) => astStore.updateMetadata('edition', (e.target as HTMLInputElement).value)}
            placeholder="1st Edition"
          />
        </div>
        <div class="field">
          <label for="meta-lang">Language</label>
          <input
            id="meta-lang"
            type="text"
            class="input-sm"
            value={meta.language || 'en'}
            oninput={(e) => astStore.updateMetadata('language', (e.target as HTMLInputElement).value)}
            placeholder="en"
          />
        </div>
      </div>

      <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
        <div class="field">
          <label for="meta-copy-year">Copyright Year</label>
          <input
            id="meta-copy-year"
            type="text"
            class="input-sm"
            value={meta.copyright_year || ''}
            oninput={(e) => astStore.updateMetadata('copyright_year', (e.target as HTMLInputElement).value)}
            placeholder="2026"
          />
        </div>
        <div class="field">
          <label for="meta-copy-holder">Copyright Holder</label>
          <input
            id="meta-copy-holder"
            type="text"
            class="input-sm"
            value={meta.copyright_holder || ''}
            oninput={(e) => astStore.updateMetadata('copyright_holder', (e.target as HTMLInputElement).value)}
            placeholder="Author / Estate"
          />
        </div>
      </div>

      <div style="display:grid; grid-template-columns:2fr 1fr; gap:8px;">
        <div class="field">
          <label for="meta-series">Series Title</label>
          <input
            id="meta-series"
            type="text"
            class="input-sm"
            value={meta.series_name || ''}
            oninput={(e) => astStore.updateMetadata('series_name', (e.target as HTMLInputElement).value)}
            placeholder="Series Name"
          />
        </div>
        <div class="field">
          <label for="meta-series-num">Vol / No.</label>
          <input
            id="meta-series-num"
            type="text"
            class="input-sm"
            value={meta.series_number || ''}
            oninput={(e) => astStore.updateMetadata('series_number', (e.target as HTMLInputElement).value)}
            placeholder="1"
          />
        </div>
      </div>

      <div class="field">
        <label for="meta-keywords">Keywords (Comma-separated)</label>
        <input
          id="meta-keywords"
          type="text"
          class="input-sm"
          value={(meta.keywords || []).join(', ')}
          oninput={handleKeywordsInput}
          placeholder="fiction, mystery, historical"
        />
      </div>

    <!-- PANEL: DESIGN PRESETS -->
    {:else if uiStore.activeRailPanel === 'presets'}
      <div class="flyout-title">
        <span>Design Presets</span>
        <button class="btn-icon" onclick={() => uiStore.closeFlyout()} title="Close">✕</button>
      </div>

      <div class="field">
        <label for="preset-select">Interior Style Preset</label>
        <select
          id="preset-select"
          class="select"
          value={styling.preset || 'classic'}
          onchange={(e) => astStore.applyPreset((e.target as HTMLSelectElement).value)}
        >
          {#each Object.keys(astStore.presets) as p}
            <option value={p}>{astStore.presets[p]?.name || p}</option>
          {/each}
        </select>
      </div>

      <p style="font-size:0.75rem; color:var(--text-muted); margin-bottom:14px; font-style:italic;">
        Applying a preset instantly reconfigures fonts, margins, ornaments, and header styles.
      </p>

      <div style="display:flex; gap:6px;">
        <button
          class="btn btn-secondary"
          style="flex:1; font-size:0.75rem;"
          onclick={() => uiStore.openModal('designer')}
        >
          <i class="ti ti-palette"></i>
          <span>Theme Builder</span>
        </button>
      </div>

    <!-- PANEL: PAGE SETUP -->
    {:else if uiStore.activeRailPanel === 'page'}
      <div class="flyout-title">
        <span>Page Setup</span>
        <button class="btn-icon" onclick={() => uiStore.closeFlyout()} title="Close">✕</button>
      </div>

      <div class="field">
        <label for="page-trim-size">Trim Size</label>
        <select
          id="page-trim-size"
          class="select"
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
        <label for="page-margin-preset">Margins Preset</label>
        <select
          id="page-margin-preset"
          class="select"
          onchange={(e) => applyMarginPreset((e.target as HTMLSelectElement).value)}
        >
          <option value="standard">Standard (0.75 in)</option>
          <option value="compact">Compact (0.5 in)</option>
          <option value="spacious">Spacious (1.0 in)</option>
        </select>
      </div>

      <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
        <div class="field">
          <label for="margin-top">Top (in)</label>
          <input
            id="margin-top"
            type="number"
            class="input-sm"
            step="0.05"
            value={styling.margin_top || 0.75}
            oninput={(e) => astStore.updateStyling('margin_top', parseFloat((e.target as HTMLInputElement).value))}
          />
        </div>
        <div class="field">
          <label for="margin-bottom">Bottom (in)</label>
          <input
            id="margin-bottom"
            type="number"
            class="input-sm"
            step="0.05"
            value={styling.margin_bottom || 0.75}
            oninput={(e) => astStore.updateStyling('margin_bottom', parseFloat((e.target as HTMLInputElement).value))}
          />
        </div>
      </div>

      <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
        <div class="field">
          <label for="margin-left">Left / Inside (in)</label>
          <input
            id="margin-left"
            type="number"
            class="input-sm"
            step="0.05"
            value={styling.margin_left || 0.75}
            oninput={(e) => astStore.updateStyling('margin_left', parseFloat((e.target as HTMLInputElement).value))}
          />
        </div>
        <div class="field">
          <label for="margin-right">Right / Outside (in)</label>
          <input
            id="margin-right"
            type="number"
            class="input-sm"
            step="0.05"
            value={styling.margin_right || 0.75}
            oninput={(e) => astStore.updateStyling('margin_right', parseFloat((e.target as HTMLInputElement).value))}
          />
        </div>
      </div>

      <div class="field">
        <label for="gutter">Gutter Margin (in)</label>
        <input
          id="gutter"
          type="number"
          class="input-sm"
          step="0.025"
          value={styling.gutter || 0.125}
          oninput={(e) => astStore.updateStyling('gutter', parseFloat((e.target as HTMLInputElement).value))}
        />
      </div>

      <div class="field">
        <label for="page-num-style">Numbering Style</label>
        <select
          id="page-num-style"
          class="select"
          value={styling.page_numbering_style || 'split'}
          onchange={(e) => astStore.updateStyling('page_numbering_style', (e.target as HTMLSelectElement).value)}
        >
          <option value="split">Split (Roman Front Matter → Arabic Body)</option>
          <option value="all_arabic">All Arabic (1, 2, 3...)</option>
          <option value="all_roman">All Roman (i, ii, iii...)</option>
        </select>
      </div>

      <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
        <div class="field">
          <label for="page-start-num">Body Start No.</label>
          <input
            id="page-start-num"
            type="number"
            class="input-sm"
            step="1"
            value={styling.page_numbering_start || 1}
            oninput={(e) => astStore.updateStyling('page_numbering_start', parseInt((e.target as HTMLInputElement).value))}
          />
        </div>
        <div class="field">
          <label for="page-num-pos">Position</label>
          <select
            id="page-num-pos"
            class="select"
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

    <!-- PANEL: TYPOGRAPHY & COLORS -->
    {:else if uiStore.activeRailPanel === 'typography'}
      <div class="flyout-title">
        <span>Typography & Colors</span>
        <button class="btn-icon" onclick={() => uiStore.closeFlyout()} title="Close">✕</button>
      </div>

      <div class="field">
        <label for="font-body">Body Font</label>
        <select
          id="font-body"
          class="select"
          value={styling.font_body || 'EB Garamond'}
          onchange={(e) => astStore.updateStyling('font_body', (e.target as HTMLSelectElement).value)}
        >
          {#each allFonts as f}
            <option value={f}>{f}</option>
          {/each}
        </select>
      </div>

      <div class="field">
        <label for="font-headings">Headings Font</label>
        <select
          id="font-headings"
          class="select"
          value={styling.font_headings || 'Cinzel'}
          onchange={(e) => astStore.updateStyling('font_headings', (e.target as HTMLSelectElement).value)}
        >
          {#each allFonts as f}
            <option value={f}>{f}</option>
          {/each}
        </select>
      </div>

      <div class="field">
        <label for="font-dropcap">Drop Cap Font</label>
        <select
          id="font-dropcap"
          class="select"
          value={styling.font_dropcap || styling.font_body || 'EB Garamond'}
          onchange={(e) => astStore.updateStyling('font_dropcap', (e.target as HTMLSelectElement).value)}
        >
          {#each allFonts as f}
            <option value={f}>{f}</option>
          {/each}
        </select>
      </div>

      <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
        <div class="field">
          <label for="font-size-body">Body Size (pt)</label>
          <input
            id="font-size-body"
            type="number"
            class="input-sm"
            step="0.5"
            value={styling.font_size_body || 11.0}
            oninput={(e) => astStore.updateStyling('font_size_body', parseFloat((e.target as HTMLInputElement).value))}
          />
        </div>
        <div class="field">
          <label for="font-size-headings">H1 Size (pt)</label>
          <input
            id="font-size-headings"
            type="number"
            class="input-sm"
            step="0.5"
            value={styling.font_size_headings || 20.0}
            oninput={(e) => astStore.updateStyling('font_size_headings', parseFloat((e.target as HTMLInputElement).value))}
          />
        </div>
      </div>

      <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
        <div class="field">
          <label for="font-size-header">Header (pt)</label>
          <input
            id="font-size-header"
            type="number"
            class="input-sm"
            step="0.5"
            value={styling.font_size_header || 9.0}
            oninput={(e) => astStore.updateStyling('font_size_header', parseFloat((e.target as HTMLInputElement).value))}
          />
        </div>
        <div class="field">
          <label for="font-size-footer">Footer (pt)</label>
          <input
            id="font-size-footer"
            type="number"
            class="input-sm"
            step="0.5"
            value={styling.font_size_footer || 10.0}
            oninput={(e) => astStore.updateStyling('font_size_footer', parseFloat((e.target as HTMLInputElement).value))}
          />
        </div>
      </div>

      <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
        <div class="field">
          <label for="font-size-title">Title (pt)</label>
          <input
            id="font-size-title"
            type="number"
            class="input-sm"
            step="0.5"
            value={styling.font_size_title || 28.0}
            oninput={(e) => astStore.updateStyling('font_size_title', parseFloat((e.target as HTMLInputElement).value))}
          />
        </div>
        <div class="field">
          <label for="font-size-subtitle">Subtitle (pt)</label>
          <input
            id="font-size-subtitle"
            type="number"
            class="input-sm"
            step="0.5"
            value={styling.font_size_subtitle || 16.0}
            oninput={(e) => astStore.updateStyling('font_size_subtitle', parseFloat((e.target as HTMLInputElement).value))}
          />
        </div>
      </div>

      <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:4px;">
        <div class="field">
          <label for="font-size-ch-title" style="font-size:0.6rem;">Ch. Title</label>
          <input
            id="font-size-ch-title"
            type="number"
            class="input-sm"
            step="0.5"
            value={styling.font_size_chapter_title || 18.0}
            oninput={(e) => astStore.updateStyling('font_size_chapter_title', parseFloat((e.target as HTMLInputElement).value))}
          />
        </div>
        <div class="field">
          <label for="font-size-ch-num" style="font-size:0.6rem;">Ch. Num</label>
          <input
            id="font-size-ch-num"
            type="number"
            class="input-sm"
            step="0.5"
            value={styling.font_size_chapter_number || 10.0}
            oninput={(e) => astStore.updateStyling('font_size_chapter_number', parseFloat((e.target as HTMLInputElement).value))}
          />
        </div>
        <div class="field">
          <label for="font-size-ch-sub" style="font-size:0.6rem;">Ch. Sub</label>
          <input
            id="font-size-ch-sub"
            type="number"
            class="input-sm"
            step="0.5"
            value={styling.font_size_chapter_subtitle || 11.0}
            oninput={(e) => astStore.updateStyling('font_size_chapter_subtitle', parseFloat((e.target as HTMLInputElement).value))}
          />
        </div>
      </div>

      <div class="field">
        <label for="primary-color-input">Primary Color</label>
        <div style="display:flex; align-items:center; gap:8px;">
          <input
            id="primary-color-input"
            type="color"
            value={styling.primary_color || '#111111'}
            style="width:44px; height:30px; cursor:pointer; background:var(--card-bg); border:1px solid var(--border-color); border-radius:4px;"
            onchange={(e) => astStore.updateStyling('primary_color', (e.target as HTMLInputElement).value)}
          />
          <span style="font-family:monospace; font-size:0.8rem;">{styling.primary_color || '#111111'}</span>
        </div>
      </div>

      <div class="field">
        <label for="secondary-color-input">Secondary Accent</label>
        <div style="display:flex; align-items:center; gap:8px;">
          <input
            id="secondary-color-input"
            type="color"
            value={styling.secondary_color || '#C5A059'}
            style="width:44px; height:30px; cursor:pointer; background:var(--card-bg); border:1px solid var(--border-color); border-radius:4px;"
            onchange={(e) => astStore.updateStyling('secondary_color', (e.target as HTMLInputElement).value)}
          />
          <span style="font-family:monospace; font-size:0.8rem;">{styling.secondary_color || '#C5A059'}</span>
        </div>
      </div>

    <!-- PANEL: PARAGRAPHS & ORNAMENTS -->
    {:else if uiStore.activeRailPanel === 'paragraphs'}
      <div class="flyout-title">
        <span>Paragraphs & Ornaments</span>
        <button class="btn-icon" onclick={() => uiStore.closeFlyout()} title="Close">✕</button>
      </div>

      <div class="field">
        <label for="para-indent">First-Line Indent (em)</label>
        <input
          id="para-indent"
          type="number"
          class="input-sm"
          step="0.1"
          value={styling.paragraph_indent || 1.5}
          oninput={(e) => astStore.updateStyling('paragraph_indent', parseFloat((e.target as HTMLInputElement).value))}
        />
      </div>

      <div class="field">
        <label for="para-line-spacing">Line Spacing / Leading (em)</label>
        <input
          id="para-line-spacing"
          type="number"
          class="input-sm"
          step="0.05"
          value={styling.line_height || 0.65}
          oninput={(e) => astStore.updateStyling('line_height', parseFloat((e.target as HTMLInputElement).value))}
        />
      </div>

      <div class="field">
        <label for="para-text-align">Text Alignment</label>
        <select
          id="para-text-align"
          class="select"
          value={styling.text_alignment || 'justify'}
          onchange={(e) => astStore.updateStyling('text_alignment', (e.target as HTMLSelectElement).value)}
        >
          <option value="justify">Justified (Standard Book)</option>
          <option value="left">Left Aligned (Ragged Right)</option>
        </select>
      </div>

      <div class="field">
        <label for="para-scene-break">Scene Break Flourish</label>
        <select
          id="para-scene-break"
          class="select"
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

      <div class="field" style="margin-top:6px;">
        <label style="display:flex; align-items:center; gap:6px; cursor:pointer; font-size:0.8rem; color:var(--text-muted);">
          <input
            type="checkbox"
            checked={styling.use_dropcap_globally || false}
            onchange={(e) => astStore.updateStyling('use_dropcap_globally', (e.target as HTMLInputElement).checked)}
          />
          <span>Enable Dropcaps Globally on All Chapters</span>
        </label>
      </div>

    <!-- PANEL: PREFIX CONTROL -->
    {:else if uiStore.activeRailPanel === 'prefix'}
      <div class="flyout-title">
        <span>Prefix Control</span>
        <button class="btn-icon" onclick={() => uiStore.closeFlyout()} title="Close">✕</button>
      </div>

      <div class="field">
        <label for="prefix-chapters">Chapters Prefix</label>
        <select
          id="prefix-chapters"
          class="select"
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
        <label for="prefix-subheadings">Subheadings Prefix</label>
        <select
          id="prefix-subheadings"
          class="select"
          value={styling.heading_numbering_sub || 'none'}
          onchange={(e) => astStore.updateStyling('heading_numbering_sub', (e.target as HTMLSelectElement).value)}
        >
          <option value="none">None (Standard)</option>
          <option value="arabic">Arabic (1.1, 1.1.1)</option>
        </select>
      </div>
    {/if}
  </aside>
{/if}

<style>
  .flyout-backdrop {
    position: fixed;
    inset: 0;
    top: 52px;
    z-index: 18;
    background: rgba(0, 0, 0, 0.15);
    backdrop-filter: blur(1px);
  }

  .flyout-panel {
    position: absolute;
    left: 52px;
    top: 0;
    bottom: 0;
    width: 290px;
    background: var(--panel-bg);
    border-right: 1px solid var(--border-color);
    padding: 16px;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 12px;
    z-index: 25;
    box-shadow: 6px 0 24px rgba(0, 0, 0, 0.4);
    animation: slideIn 0.15s ease-out;
  }

  @keyframes slideIn {
    from { transform: translateX(-15px); opacity: 0; }
    to { transform: translateX(0); opacity: 1; }
  }

  .artwork-card {
    background: var(--card-bg);
    border: 1px solid var(--border-color);
    border-radius: 8px;
    padding: 10px 12px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .artwork-upload-btn {
    width: 100%;
    border-style: dashed;
    padding: 8px 12px;
    font-size: 0.78rem;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
  }

  .artwork-preview-row {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .artwork-thumb-cover {
    width: 48px;
    height: 72px;
    object-fit: cover;
    border-radius: 4px;
    border: 1px solid var(--border-color);
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.3);
  }

  .artwork-thumb-logo {
    width: 56px;
    height: 56px;
    object-fit: contain;
    background: rgba(255, 255, 255, 0.05);
    border-radius: 4px;
    border: 1px solid var(--border-color);
    padding: 4px;
  }

  .artwork-btn-col {
    display: flex;
    flex-direction: column;
    gap: 4px;
    flex: 1;
  }

  .btn-xs {
    padding: 3px 8px;
    font-size: 0.72rem;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 4px;
  }
</style>
