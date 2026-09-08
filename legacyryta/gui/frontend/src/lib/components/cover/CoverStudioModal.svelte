<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore } from '../../stores/uiStore.svelte';
  import { fetchCoverDimensions, fetchBarcodeSvg, compileWrapCover } from '../../stores/api';
  import type { CoverDimensions, CoverConfig } from '../../types';

  // Modal visibility
  let isOpen = $derived(uiStore.activeModal === 'cover_studio');

  // Cover configuration state
  let trimSize = $state('6x9');
  let paperType = $state('cream');
  let binding = $state('paperback');
  let pageCount = $state(220);

  // Design tokens & content
  let title = $state('');
  let subtitle = $state('');
  let author = $state('');
  let blurb = $state('');
  let authorBio = $state('');
  let publisher = $state('');
  let isbn = $state('');
  let bgColor = $state('#0f172a');
  let spineColor = $state('#1e293b');
  let textColor = $state('#f8fafc');
  let accentColor = $state('#38bdf8');

  // Visual guide overlays
  let showBleedGuide = $state(true);
  let showTrimGuide = $state(true);
  let showSpineGuide = $state(true);
  let showBarcodeGuide = $state(true);

  // Derived / fetched calculations
  let dimensions = $state<CoverDimensions | null>(null);
  let barcodeSvg = $state<string>('');
  let isCalculating = $state(false);
  let isExporting = $state(false);
  let errorMessage = $state<string | null>(null);

  // Sync initial metadata from AST
  $effect(() => {
    if (isOpen && astStore.ast) {
      title = astStore.ast.metadata.title || 'Untitled Manuscript';
      subtitle = astStore.ast.metadata.subtitle || '';
      author = astStore.ast.metadata.author || 'Author Name';
      publisher = astStore.ast.metadata.publisher || '';
      isbn = astStore.ast.metadata.isbn_print || '9781234567897';
      blurb = astStore.ast.metadata.description || 'A gripping tale of mystery, passion, and resilience. Uncover secrets that will change everything you thought you knew about the truth.';
      authorBio = `${author} is a dedicated storyteller crafting immersive worlds and unforgettable characters.`;
      
      // Rough page count estimation
      const totalWords = astStore.ast.chapters.reduce(
        (acc, ch) => acc + ch.blocks.reduce(
          (bAcc, b) => bAcc + ((b as any).text ? (b as any).text.split(/\s+/).length : 0), 0
        ), 0
      );
      if (totalWords > 0) {
        pageCount = Math.max(48, Math.ceil(totalWords / 280));
      }
    }
  });

  // Re-calculate cover dimensions whenever page count, trim, paper, or binding change
  $effect(() => {
    if (!isOpen) return;

    let cancelled = false;
    isCalculating = true;

    fetchCoverDimensions({
      trim_size: trimSize,
      page_count: pageCount,
      paper_type: paperType,
      binding: binding,
    })
      .then((dims) => {
        if (!cancelled) {
          dimensions = dims;
          isCalculating = false;
        }
      })
      .catch((err) => {
        if (!cancelled) {
          console.error('Dimensions calculation error:', err);
          isCalculating = false;
        }
      });

    return () => {
      cancelled = true;
    };
  });

  // Fetch or regenerate barcode SVG when ISBN changes
  $effect(() => {
    if (!isOpen || !isbn) return;

    let cancelled = false;
    const cleanIsbn = isbn.replace(/[^0-9X]/gi, '');

    if (cleanIsbn.length >= 10) {
      fetchBarcodeSvg(cleanIsbn)
        .then((res) => {
          if (!cancelled) {
            barcodeSvg = res.svg;
          }
        })
        .catch((err) => {
          if (!cancelled) {
            console.error('Barcode generation error:', err);
          }
        });
    }

    return () => {
      cancelled = true;
    };
  });

  // Handle Wrap Cover PDF Export
  async function handleExportCoverPdf() {
    isExporting = true;
    errorMessage = null;

    try {
      const config: CoverConfig = {
        title,
        subtitle,
        author,
        blurb,
        author_bio: authorBio,
        publisher,
        isbn,
        trim_size: trimSize,
        page_count: pageCount,
        paper_type: paperType,
        binding,
        background_color: bgColor,
        spine_color: spineColor,
        show_guides: showBleedGuide || showTrimGuide,
      };

      const pdfBlob = await compileWrapCover(config);
      const blobUrl = URL.createObjectURL(pdfBlob);
      const a = document.createElement('a');
      a.href = blobUrl;
      const safeTitle = title.replace(/[^a-z0-9]/gi, '_').toLowerCase();
      a.download = `${safeTitle}_Wrap_Cover_${trimSize}.pdf`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(blobUrl);
      uiStore.showToast('Wrap Cover PDF compiled successfully!', 'success');
    } catch (err: any) {
      errorMessage = err.message || 'Cover export failed';
      uiStore.showToast('Cover compilation failed: ' + errorMessage, 'error');
    } finally {
      isExporting = false;
    }
  }

  function handleClose() {
    uiStore.closeModal();
  }
</script>

{#if isOpen}
  <div class="modal-backdrop" role="dialog" aria-modal="true" aria-labelledby="cover-studio-title">
    <div class="modal-window">
      <!-- Header -->
      <div class="modal-header">
        <div class="header-left">
          <div class="icon-badge">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20" />
              <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z" />
              <line x1="12" y1="2" x2="12" y2="22" stroke-dasharray="3 3" />
            </svg>
          </div>
          <div>
            <h2 id="cover-studio-title">POD Wrap-Around Cover Studio</h2>
            <p class="subtitle">Parametric 3-Panel Print Wrap Engine (Amazon KDP & IngramSpark Compliant)</p>
          </div>
        </div>

        <div class="header-actions">
          <button class="btn btn-secondary" onclick={handleClose}>Close</button>
          <button class="btn btn-primary" onclick={handleExportCoverPdf} disabled={isExporting}>
            {#if isExporting}
              <span class="spinner"></span> Compiling Vector PDF...
            {:else}
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                <polyline points="7 10 12 15 17 10" />
                <line x1="12" y1="15" x2="12" y2="3" />
              </svg>
              Export Wrap PDF
            {/if}
          </button>
        </div>
      </div>

      <!-- Main Studio Body: Controls Left, Live Wrap Canvas Center/Right -->
      <div class="studio-body">
        <!-- Sidebar Controls -->
        <div class="controls-column">
          <!-- Geometry & Paper Specs -->
          <div class="control-card">
            <h3>Manufacturing Specs</h3>

            <div class="field-row">
              <label for="cov-trim">Trim Size</label>
              <select id="cov-trim" bind:value={trimSize}>
                <option value="6x9">6" × 9" (US Trade Standard)</option>
                <option value="5.5x8.5">5.5" × 8.5" (Digest)</option>
                <option value="5x8">5" × 8" (Pocket Fiction)</option>
                <option value="7x10">7" × 10" (Textbook / Manual)</option>
                <option value="a5">A5 (5.83" × 8.27" International)</option>
                <option value="8.5x11">8.5" × 11" (Letter)</option>
              </select>
            </div>

            <div class="field-row">
              <label for="cov-pages">Interior Pages</label>
              <div class="range-with-number">
                <input
                  type="range"
                  min="24"
                  max="900"
                  step="2"
                  bind:value={pageCount}
                  id="cov-pages-range"
                />
                <input
                  type="number"
                  min="24"
                  max="900"
                  step="2"
                  bind:value={pageCount}
                  id="cov-pages"
                  class="num-input"
                />
              </div>
              <small class="hint">
                {pageCount < 79 ? '⚠️ Spine text disabled (<79 pages on KDP)' : '✓ Full spine typography enabled'}
              </small>
            </div>

            <div class="grid-2">
              <div class="field-row">
                <label for="cov-paper">Paper Stock</label>
                <select id="cov-paper" bind:value={paperType}>
                  <option value="cream">55# Cream (Fiction)</option>
                  <option value="white">50# White (Non-fiction)</option>
                  <option value="color">60# Color (Graphic)</option>
                </select>
              </div>

              <div class="field-row">
                <label for="cov-binding">Binding</label>
                <select id="cov-binding" bind:value={binding}>
                  <option value="paperback">Paperback (0.125" bleed)</option>
                  <option value="hardcover">Hardcover Case (0.625" wrap)</option>
                </select>
              </div>
            </div>
          </div>

          <!-- Color & Aesthetics -->
          <div class="control-card">
            <h3>Palette & Branding</h3>
            <div class="grid-2">
              <div class="field-row">
                <label for="cov-bg">Cover Canvas</label>
                <div class="color-picker-wrap">
                  <input type="color" id="cov-bg" bind:value={bgColor} />
                  <span>{bgColor}</span>
                </div>
              </div>

              <div class="field-row">
                <label for="cov-spine-bg">Spine Accent</label>
                <div class="color-picker-wrap">
                  <input type="color" id="cov-spine-bg" bind:value={spineColor} />
                  <span>{spineColor}</span>
                </div>
              </div>
            </div>

            <div class="field-row">
              <label for="cov-accent">Gold / Title Accent</label>
              <div class="color-picker-wrap">
                <input type="color" id="cov-accent" bind:value={accentColor} />
                <span>{accentColor}</span>
              </div>
            </div>
          </div>

          <!-- Metadata & Copy -->
          <div class="control-card">
            <h3>Book Information & Barcode</h3>

            <div class="field-row">
              <label for="cov-title">Book Title</label>
              <input type="text" id="cov-title" bind:value={title} />
            </div>

            <div class="field-row">
              <label for="cov-subtitle">Subtitle</label>
              <input type="text" id="cov-subtitle" bind:value={subtitle} placeholder="Optional subtitle" />
            </div>

            <div class="field-row">
              <label for="cov-author">Author Name</label>
              <input type="text" id="cov-author" bind:value={author} />
            </div>

            <div class="field-row">
              <label for="cov-blurb">Back Cover Synopsis</label>
              <textarea id="cov-blurb" rows="3" bind:value={blurb}></textarea>
            </div>

            <div class="grid-2">
              <div class="field-row">
                <label for="cov-isbn">ISBN-13</label>
                <input type="text" id="cov-isbn" bind:value={isbn} placeholder="978-..." />
              </div>

              <div class="field-row">
                <label for="cov-pub">Imprint / Publisher</label>
                <input type="text" id="cov-pub" bind:value={publisher} placeholder="LegacyRyta Press" />
              </div>
            </div>
          </div>

          <!-- Guide Overlays Toggle -->
          <div class="control-card">
            <h3>Preflight Guide Overlays</h3>
            <div class="checkbox-grid">
              <label class="check-item">
                <input type="checkbox" bind:checked={showBleedGuide} />
                <span class="guide-indicator bleed"></span> Bleed Margin
              </label>
              <label class="check-item">
                <input type="checkbox" bind:checked={showTrimGuide} />
                <span class="guide-indicator trim"></span> Trim Line
              </label>
              <label class="check-item">
                <input type="checkbox" bind:checked={showSpineGuide} />
                <span class="guide-indicator spine"></span> Spine Folds
              </label>
              <label class="check-item">
                <input type="checkbox" bind:checked={showBarcodeGuide} />
                <span class="guide-indicator barcode"></span> Barcode Safe Box
              </label>
            </div>
          </div>
        </div>

        <!-- Interactive 3-Panel Canvas Area -->
        <div class="canvas-column">
          <!-- Live Metrics Banner -->
          {#if dimensions}
            <div class="metrics-banner">
              <div class="metric-pill">
                <span class="label">Total Dimensions:</span>
                <strong>{dimensions.total_width}" × {dimensions.total_height}"</strong>
              </div>
              <div class="metric-pill">
                <span class="label">Spine Width:</span>
                <strong>{dimensions.spine_width}" ({dimensions.spine_width_mm} mm)</strong>
              </div>
              <div class="metric-pill">
                <span class="label">Safety Bleed:</span>
                <strong>{dimensions.bleed}"</strong>
              </div>
              <div class="metric-pill status-pill">
                {#if dimensions.can_have_spine_text}
                  <span class="badge success">✓ Spine Text Ready</span>
                {:else}
                  <span class="badge warning">⚠️ Spine Too Thin ({pageCount} pgs)</span>
                {/if}
              </div>
            </div>
          {/if}

          <!-- Live 3-Panel Wrap View -->
          <div class="wrap-canvas-container">
            <div
              class="wrap-canvas"
              style="background-color: {bgColor}; color: {textColor};"
            >
              <!-- 1. BACK COVER PANEL -->
              <div class="panel back-cover">
                {#if showTrimGuide}
                  <div class="guide-box trim-guide"></div>
                {/if}
                <div class="panel-content back-content">
                  <div class="blurb-section">
                    <p class="blurb-quote">"{blurb}"</p>
                    {#if authorBio}
                      <p class="author-bio">{authorBio}</p>
                    {/if}
                  </div>

                  <!-- Lower Barcode & Imprint Zone -->
                  <div class="back-footer">
                    {#if publisher}
                      <div class="publisher-mark">{publisher.toUpperCase()}</div>
                    {/if}

                    <div class="barcode-zone" class:show-box={showBarcodeGuide}>
                      {#if barcodeSvg}
                        <div class="barcode-svg-wrapper">
                          {@html barcodeSvg}
                        </div>
                      {:else}
                        <div class="barcode-placeholder">
                          <span>ISBN {isbn || '9781234567897'}</span>
                        </div>
                      {/if}
                    </div>
                  </div>
                </div>
              </div>

              <!-- 2. SPINE PANEL -->
              <div
                class="panel spine-panel"
                style="background-color: {spineColor};"
              >
                {#if showSpineGuide}
                  <div class="spine-fold-line left"></div>
                  <div class="spine-fold-line right"></div>
                {/if}

                {#if dimensions?.can_have_spine_text}
                  <div class="spine-text-vertical">
                    <span class="spine-title">{title}</span>
                    <span class="spine-author">{author}</span>
                  </div>
                {:else}
                  <div class="spine-warning-tag">
                    <span>No Spine Text</span>
                  </div>
                {/if}
              </div>

              <!-- 3. FRONT COVER PANEL -->
              <div class="panel front-cover">
                {#if showTrimGuide}
                  <div class="guide-box trim-guide"></div>
                {/if}
                <div class="panel-content front-content">
                  <div class="front-ornament">✦ ✦ ✦</div>
                  <div class="title-group">
                    <h1 class="front-title" style="color: {accentColor};">{title}</h1>
                    {#if subtitle}
                      <h2 class="front-subtitle">{subtitle}</h2>
                    {/if}
                  </div>

                  <div class="front-spacer"></div>

                  <div class="front-footer">
                    <p class="front-author">{author.toUpperCase()}</p>
                    {#if publisher}
                      <p class="front-imprint">{publisher.toUpperCase()}</p>
                    {/if}
                  </div>
                </div>
              </div>

              <!-- Overall Bleed Guide Overlay -->
              {#if showBleedGuide}
                <div class="bleed-guide-overlay">
                  <span class="bleed-tag">0.125" Bleed Zone</span>
                </div>
              {/if}
            </div>
          </div>

          <!-- Bottom Status / Explanation -->
          <div class="canvas-footer-note">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10" />
              <line x1="12" y1="16" x2="12" y2="12" />
              <line x1="12" y1="8" x2="12.01" y2="8" />
            </svg>
            <span>
              Spine width calculated using exact <strong>{paperType === 'cream' ? '55# Cream (0.0025")' : '50# White (0.002252")'}</strong> paper caliper formula.
              Exported Typst PDF contains full CMYK vector layers, embedded fonts, and print trim boxes.
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
{/if}

<style>
  .modal-backdrop {
    position: fixed;
    inset: 0;
    z-index: 999;
    background: rgba(3, 7, 18, 0.85);
    backdrop-filter: blur(8px);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 24px;
  }

  .modal-window {
    background: #0f172a;
    border: 1px solid #1e293b;
    border-radius: 16px;
    width: 96vw;
    max-width: 1440px;
    height: 92vh;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.7);
  }

  .modal-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 16px 24px;
    background: #1e293b;
    border-bottom: 1px solid #334155;
  }

  .header-left {
    display: flex;
    align-items: center;
    gap: 14px;
  }

  .icon-badge {
    width: 40px;
    height: 40px;
    border-radius: 10px;
    background: linear-gradient(135deg, #6366f1, #a855f7);
    color: white;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .modal-header h2 {
    margin: 0;
    font-size: 1.15rem;
    font-weight: 700;
    color: #f8fafc;
  }

  .modal-header .subtitle {
    margin: 2px 0 0 0;
    font-size: 0.8rem;
    color: #94a3b8;
  }

  .header-actions {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .btn {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 8px 16px;
    border-radius: 8px;
    font-size: 0.85rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s ease;
    border: none;
  }

  .btn-secondary {
    background: #334155;
    color: #e2e8f0;
  }

  .btn-secondary:hover {
    background: #475569;
  }

  .btn-primary {
    background: linear-gradient(135deg, #3b82f6, #6366f1);
    color: white;
  }

  .btn-primary:hover:not(:disabled) {
    background: linear-gradient(135deg, #2563eb, #4f46e5);
    box-shadow: 0 4px 12px rgba(99, 102, 241, 0.35);
  }

  .btn:disabled {
    opacity: 0.6;
    cursor: not-allowed;
  }

  .spinner {
    width: 14px;
    height: 14px;
    border: 2px solid rgba(255, 255, 255, 0.3);
    border-top-color: white;
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
  }

  @keyframes spin {
    to { transform: rotate(360deg); }
  }

  /* Body layout */
  .studio-body {
    flex: 1;
    display: grid;
    grid-template-columns: 380px 1fr;
    overflow: hidden;
    background: #090d16;
  }

  .controls-column {
    background: #0f172a;
    border-right: 1px solid #1e293b;
    padding: 20px;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .control-card {
    background: #182234;
    border: 1px solid #283548;
    border-radius: 10px;
    padding: 14px 16px;
  }

  .control-card h3 {
    margin: 0 0 12px 0;
    font-size: 0.8rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #94a3b8;
  }

  .field-row {
    margin-bottom: 12px;
  }

  .field-row:last-child {
    margin-bottom: 0;
  }

  .field-row label {
    display: block;
    font-size: 0.8rem;
    font-weight: 500;
    color: #cbd5e1;
    margin-bottom: 4px;
  }

  .field-row input[type="text"],
  .field-row textarea,
  .field-row select {
    width: 100%;
    background: #0b1120;
    border: 1px solid #334155;
    border-radius: 6px;
    padding: 7px 10px;
    color: #f1f5f9;
    font-size: 0.825rem;
    box-sizing: border-box;
  }

  .field-row input[type="text"]:focus,
  .field-row textarea:focus,
  .field-row select:focus {
    outline: none;
    border-color: #6366f1;
  }

  .grid-2 {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
  }

  .range-with-number {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .range-with-number input[type="range"] {
    flex: 1;
    accent-color: #6366f1;
  }

  .num-input {
    width: 60px;
    background: #0b1120;
    border: 1px solid #334155;
    border-radius: 6px;
    color: #f1f5f9;
    padding: 4px 6px;
    font-size: 0.825rem;
    text-align: center;
  }

  .hint {
    display: block;
    margin-top: 4px;
    font-size: 0.72rem;
    color: #fbbf24;
  }

  .color-picker-wrap {
    display: flex;
    align-items: center;
    gap: 8px;
    background: #0b1120;
    border: 1px solid #334155;
    border-radius: 6px;
    padding: 4px 8px;
  }

  .color-picker-wrap input[type="color"] {
    background: none;
    border: none;
    width: 24px;
    height: 24px;
    cursor: pointer;
  }

  .color-picker-wrap span {
    font-size: 0.75rem;
    color: #94a3b8;
    font-family: monospace;
  }

  .checkbox-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }

  .check-item {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 0.75rem;
    color: #cbd5e1;
    cursor: pointer;
  }

  .guide-indicator {
    width: 10px;
    height: 10px;
    border-radius: 2px;
  }

  .guide-indicator.bleed { background: #ef4444; }
  .guide-indicator.trim { background: #94a3b8; border: 1px dashed white; }
  .guide-indicator.spine { background: #3b82f6; }
  .guide-indicator.barcode { background: #22c55e; }

  /* Canvas Right Column */
  .canvas-column {
    display: flex;
    flex-direction: column;
    padding: 20px;
    overflow: hidden;
  }

  .metrics-banner {
    display: flex;
    align-items: center;
    gap: 12px;
    background: #111827;
    border: 1px solid #1f2937;
    border-radius: 8px;
    padding: 8px 16px;
    margin-bottom: 16px;
  }

  .metric-pill {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 0.8rem;
    color: #cbd5e1;
  }

  .metric-pill .label {
    color: #64748b;
  }

  .status-pill {
    margin-left: auto;
  }

  .badge {
    font-size: 0.72rem;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 4px;
  }

  .badge.success {
    background: rgba(34, 197, 94, 0.15);
    color: #4ade80;
    border: 1px solid rgba(34, 197, 94, 0.3);
  }

  .badge.warning {
    background: rgba(234, 179, 8, 0.15);
    color: #facc15;
    border: 1px solid rgba(234, 179, 8, 0.3);
  }

  /* Wrap Canvas */
  .wrap-canvas-container {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #030712;
    border: 1px solid #1e293b;
    border-radius: 12px;
    padding: 30px;
    overflow: hidden;
    position: relative;
  }

  .wrap-canvas {
    display: flex;
    height: 82%;
    aspect-ratio: 1.55;
    position: relative;
    border-radius: 4px;
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.8);
    overflow: hidden;
  }

  .panel {
    position: relative;
    height: 100%;
    display: flex;
    flex-direction: column;
    box-sizing: border-box;
  }

  .back-cover {
    flex: 1;
    border-right: 1px dashed rgba(255, 255, 255, 0.15);
  }

  .spine-panel {
    width: 6.5%;
    min-width: 30px;
    display: flex;
    align-items: center;
    justify-content: center;
    position: relative;
    border-left: 1px dashed rgba(255, 255, 255, 0.2);
    border-right: 1px dashed rgba(255, 255, 255, 0.2);
  }

  .front-cover {
    flex: 1;
    border-left: 1px dashed rgba(255, 255, 255, 0.15);
  }

  .guide-box.trim-guide {
    position: absolute;
    inset: 12px;
    border: 1px dashed rgba(255, 255, 255, 0.25);
    pointer-events: none;
  }

  .bleed-guide-overlay {
    position: absolute;
    inset: 0;
    border: 2px dashed rgba(239, 68, 68, 0.5);
    pointer-events: none;
  }

  .bleed-tag {
    position: absolute;
    top: 4px;
    left: 8px;
    font-size: 0.65rem;
    color: #ef4444;
    font-family: monospace;
  }

  .panel-content {
    flex: 1;
    padding: 24px 20px;
    display: flex;
    flex-direction: column;
    z-index: 2;
  }

  .back-content {
    justify-content: space-between;
  }

  .blurb-quote {
    font-size: 0.82rem;
    line-height: 1.5;
    font-style: italic;
    color: #e2e8f0;
    margin: 0 0 14px 0;
  }

  .author-bio {
    font-size: 0.72rem;
    line-height: 1.4;
    color: #94a3b8;
    margin: 0;
  }

  .back-footer {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    margin-top: auto;
  }

  .publisher-mark {
    font-size: 0.65rem;
    letter-spacing: 0.1em;
    color: #64748b;
    font-weight: 700;
  }

  .barcode-zone {
    width: 110px;
    height: 66px;
    background: white;
    border-radius: 2px;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 4px;
    box-sizing: border-box;
  }

  .barcode-zone.show-box {
    box-shadow: 0 0 0 2px #22c55e;
  }

  .barcode-svg-wrapper {
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .barcode-svg-wrapper :global(svg) {
    width: 100%;
    height: 100%;
  }

  .barcode-placeholder {
    font-size: 0.6rem;
    color: #0f172a;
    font-family: monospace;
    text-align: center;
  }

  /* Spine elements */
  .spine-text-vertical {
    writing-mode: vertical-rl;
    text-orientation: mixed;
    transform: rotate(180deg);
    display: flex;
    align-items: center;
    justify-content: space-between;
    height: 80%;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.05em;
    color: white;
  }

  .spine-title {
    max-width: 240px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .spine-author {
    font-size: 0.65rem;
    color: #cbd5e1;
  }

  .spine-warning-tag {
    writing-mode: vertical-rl;
    font-size: 0.6rem;
    color: #facc15;
    opacity: 0.8;
  }

  /* Front cover elements */
  .front-content {
    text-align: center;
    align-items: center;
  }

  .front-ornament {
    font-size: 0.8rem;
    letter-spacing: 0.3em;
    color: #94a3b8;
    margin-bottom: 24px;
  }

  .front-title {
    margin: 0;
    font-size: 1.45rem;
    font-weight: 800;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    font-family: 'Cinzel', serif, system-ui;
  }

  .front-subtitle {
    margin: 8px 0 0 0;
    font-size: 0.82rem;
    font-style: italic;
    color: #f1f5f9;
    font-weight: 400;
  }

  .front-spacer {
    flex: 1;
  }

  .front-footer {
    margin-top: auto;
  }

  .front-author {
    margin: 0;
    font-size: 0.9rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    color: white;
  }

  .front-imprint {
    margin: 6px 0 0 0;
    font-size: 0.65rem;
    letter-spacing: 0.12em;
    color: #64748b;
  }

  .canvas-footer-note {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 0.75rem;
    color: #64748b;
    margin-top: 12px;
  }

  .canvas-footer-note strong {
    color: #94a3b8;
  }
</style>
