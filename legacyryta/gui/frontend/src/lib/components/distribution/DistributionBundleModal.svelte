<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore } from '../../stores/uiStore.svelte';
  import { auditDistributionReadiness, downloadDistributionPackage } from '../../stores/api';
  import type { DistributionAuditReport } from '../../types';

  let isOpen = $derived(uiStore.activeModal === 'distribution');

  let targetPlatform = $state<'kdp' | 'ingramspark' | 'lulu'>('kdp');
  let auditReport = $state<DistributionAuditReport | null>(null);
  let isAuditing = $state(false);
  let isPackaging = $state(false);
  let errorMessage = $state<string | null>(null);

  // Run audit whenever modal opens or target platform changes
  $effect(() => {
    if (!isOpen || !astStore.ast) return;

    let cancelled = false;
    isAuditing = true;
    errorMessage = null;

    auditDistributionReadiness(astStore.ast, targetPlatform)
      .then((report) => {
        if (!cancelled) {
          auditReport = report;
          isAuditing = false;
        }
      })
      .catch((err) => {
        if (!cancelled) {
          errorMessage = err.message || 'Audit failed';
          isAuditing = false;
        }
      });

    return () => {
      cancelled = true;
    };
  });

  async function handleDownloadPackage() {
    if (!astStore.ast) return;
    isPackaging = true;
    errorMessage = null;

    try {
      const coverConfig = {
        title: astStore.ast.metadata.title || 'Untitled Manuscript',
        subtitle: astStore.ast.metadata.subtitle || '',
        author: astStore.ast.metadata.author || 'Author Name',
        publisher: astStore.ast.metadata.publisher || '',
        isbn: astStore.ast.metadata.isbn_print || '9781234567897',
        blurb: astStore.ast.metadata.description || 'A remarkable work of literature.',
        trim_size: '6x9',
        page_count: auditReport?.estimated_pages || 220,
        paper_type: 'cream',
        binding: 'paperback',
      };

      const zipBlob = await downloadDistributionPackage(astStore.ast, coverConfig, targetPlatform);
      const url = URL.createObjectURL(zipBlob);
      const a = document.createElement('a');
      a.href = url;
      const safeTitle = (astStore.ast.metadata.title || 'Manuscript')
        .replace(/[^a-z0-9]/gi, '_')
        .toLowerCase();
      a.download = `${safeTitle}_POD_Distribution_Package.zip`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      uiStore.showToast('Distribution package generated and downloaded!', 'success');
    } catch (err: any) {
      errorMessage = err.message || 'Distribution bundle failed';
      uiStore.showToast('Packaging failed: ' + errorMessage, 'error');
    } finally {
      isPackaging = false;
    }
  }

  function handleClose() {
    uiStore.closeModal();
  }
</script>

{#if isOpen}
  <div class="modal-backdrop" role="dialog" aria-modal="true" aria-labelledby="dist-modal-title">
    <div class="modal-window">
      <!-- Header -->
      <div class="modal-header">
        <div class="header-left">
          <div class="icon-badge">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z" />
              <polyline points="3.27 6.96 12 12.01 20.73 6.96" />
              <line x1="12" y1="22.08" x2="12" y2="12" />
            </svg>
          </div>
          <div>
            <h2 id="dist-modal-title">1-Click POD Submission Packager</h2>
            <p class="subtitle">Commercial Preflight Auditor & Multi-Format Bundle Compiler (KDP & IngramSpark)</p>
          </div>
        </div>

        <div class="header-actions">
          <button class="btn btn-secondary" onclick={handleClose}>Close</button>
          <button
            class="btn btn-primary"
            onclick={handleDownloadPackage}
            disabled={isPackaging || isAuditing}
          >
            {#if isPackaging}
              <span class="spinner"></span> Compiling Distribution Bundle...
            {:else}
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                <polyline points="7 10 12 15 17 10" />
                <line x1="12" y1="15" x2="12" y2="3" />
              </svg>
              Download Submission ZIP
            {/if}
          </button>
        </div>
      </div>

      <!-- Body -->
      <div class="modal-body">
        <!-- Target Selector & Audit Score Topbar -->
        <div class="audit-summary-bar">
          <div class="platform-selector">
            <span class="selector-label">Target Press:</span>
            <button
              class="platform-btn"
              class:active={targetPlatform === 'kdp'}
              onclick={() => (targetPlatform = 'kdp')}
            >
              Amazon KDP
            </button>
            <button
              class="platform-btn"
              class:active={targetPlatform === 'ingramspark'}
              onclick={() => (targetPlatform = 'ingramspark')}
            >
              IngramSpark
            </button>
            <button
              class="platform-btn"
              class:active={targetPlatform === 'lulu'}
              onclick={() => (targetPlatform = 'lulu')}
            >
              Lulu Press
            </button>
          </div>

          {#if auditReport}
            <div class="score-pill">
              <div class="score-circle" class:score-green={auditReport.compliance_score >= 90} class:score-amber={auditReport.compliance_score < 90 && auditReport.compliance_score >= 70} class:score-red={auditReport.compliance_score < 70}>
                {auditReport.compliance_score}%
              </div>
              <div class="score-text">
                <span class="score-label">Preflight Compliance</span>
                <span class="score-verdict">
                  {auditReport.status === 'passed' ? 'Zero Rejection Risk' : auditReport.status === 'warning' ? 'Minor Warnings Found' : 'Action Required'}
                </span>
              </div>
            </div>
          {/if}
        </div>

        {#if isAuditing}
          <div class="loading-state">
            <span class="spinner large"></span>
            <p>Auditing manuscript against {targetPlatform.toUpperCase()} printing standards...</p>
          </div>
        {:else if auditReport}
          <div class="dist-grid">
            <!-- Left Column: 7-Point Audit Checklist -->
            <div class="audit-column">
              <h3 class="section-title">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
                  <polyline points="22 4 12 14.01 9 11.01" />
                </svg>
                7-Point POD Compliance Audit
              </h3>

              <!-- Errors if any -->
              {#if auditReport.errors.length > 0}
                <div class="audit-group error-group">
                  <h4 class="group-title error-title">Issues Blocking Submission ({auditReport.errors.length})</h4>
                  {#each auditReport.errors as item}
                    <div class="check-card card-error">
                      <div class="card-icon">✕</div>
                      <div class="card-text">
                        <h5>{item.title}</h5>
                        <p>{item.message}</p>
                      </div>
                    </div>
                  {/each}
                </div>
              {/if}

              <!-- Warnings if any -->
              {#if auditReport.warnings.length > 0}
                <div class="audit-group warning-group">
                  <h4 class="group-title warning-title">Advisories & Recommendations ({auditReport.warnings.length})</h4>
                  {#each auditReport.warnings as item}
                    <div class="check-card card-warning">
                      <div class="card-icon">⚠️</div>
                      <div class="card-text">
                        <h5>{item.title}</h5>
                        <p>{item.message}</p>
                      </div>
                    </div>
                  {/each}
                </div>
              {/if}

              <!-- Passed items -->
              <div class="audit-group passed-group">
                <h4 class="group-title passed-title">Verified Specifications ({auditReport.passed.length})</h4>
                {#each auditReport.passed as item}
                  <div class="check-card card-passed">
                    <div class="card-icon">✓</div>
                    <div class="card-text">
                      <h5>{item.title}</h5>
                      <p>{item.message}</p>
                    </div>
                  </div>
                {/each}
              </div>
            </div>

            <!-- Right Column: Package Manifest & Summary -->
            <div class="package-column">
              <h3 class="section-title">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
                  <polyline points="14 2 14 8 20 8" />
                  <line x1="16" y1="13" x2="8" y2="13" />
                  <line x1="16" y1="17" x2="8" y2="17" />
                  <polyline points="10 9 9 9 8 9" />
                </svg>
                Submission Bundle Manifest
              </h3>

              <div class="manifest-card">
                <p class="manifest-intro">
                  Every asset required for immediate upload to commercial distributors is packaged into a single archive:
                </p>

                <div class="file-item">
                  <div class="file-icon pdf">PDF</div>
                  <div class="file-details">
                    <div class="file-name">interior_print.pdf</div>
                    <div class="file-desc">PDF/X-1a print-ready interior with even page count ({auditReport.estimated_pages} pages) & gutter margins</div>
                  </div>
                </div>

                <div class="file-item">
                  <div class="file-icon cov">PDF</div>
                  <div class="file-details">
                    <div class="file-name">wrap_cover.pdf</div>
                    <div class="file-desc">Full 3-panel wrap ({auditReport.cover_dimensions.total_width}" × {auditReport.cover_dimensions.total_height}") with spine & vector ISBN barcode</div>
                  </div>
                </div>

                <div class="file-item">
                  <div class="file-icon epub">EPUB</div>
                  <div class="file-details">
                    <div class="file-name">interior_ebook.epub</div>
                    <div class="file-desc">EPUB3 compliant eBook with navigation documents and landmarks</div>
                  </div>
                </div>

                <div class="file-item">
                  <div class="file-icon json">JSON</div>
                  <div class="file-details">
                    <div class="file-name">metadata_sheet.json</div>
                    <div class="file-desc">Machine-readable publication metadata, spine calculations, and specs</div>
                  </div>
                </div>

                <div class="file-item">
                  <div class="file-icon html">HTML</div>
                  <div class="file-details">
                    <div class="file-name">submission_report.html</div>
                    <div class="file-desc">Printable distributor preflight audit verification certificate</div>
                  </div>
                </div>
              </div>

              <!-- Metadata Quick Card -->
              <div class="meta-quick-card">
                <h4>Distribution Specs</h4>
                <div class="meta-grid">
                  <div class="meta-field">
                    <span class="label">Trim:</span>
                    <span class="val">{auditReport.cover_dimensions.trim_size.toUpperCase()}</span>
                  </div>
                  <div class="meta-field">
                    <span class="label">Est. Pages:</span>
                    <span class="val">{auditReport.estimated_pages} (Even)</span>
                  </div>
                  <div class="meta-field">
                    <span class="label">Spine Width:</span>
                    <span class="val">{auditReport.cover_dimensions.spine_width}" ({auditReport.cover_dimensions.spine_width_mm}mm)</span>
                  </div>
                  <div class="meta-field">
                    <span class="label">ISBN-13:</span>
                    <span class="val">{auditReport.metadata_summary.isbn_print || 'Not assigned'}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        {/if}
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
    width: 92vw;
    max-width: 1280px;
    height: 90vh;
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
    background: linear-gradient(135deg, #10b981, #059669);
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
    background: linear-gradient(135deg, #059669, #10b981);
    color: white;
  }

  .btn-primary:hover:not(:disabled) {
    background: linear-gradient(135deg, #047857, #059669);
    box-shadow: 0 4px 12px rgba(16, 185, 129, 0.35);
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

  .spinner.large {
    width: 32px;
    height: 32px;
    border-width: 3px;
    border-top-color: #10b981;
  }

  @keyframes spin {
    to { transform: rotate(360deg); }
  }

  .modal-body {
    flex: 1;
    padding: 24px;
    overflow-y: auto;
    background: #090d16;
    display: flex;
    flex-direction: column;
    gap: 20px;
  }

  .audit-summary-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #131c2d;
    border: 1px solid #1e293b;
    border-radius: 12px;
    padding: 12px 20px;
  }

  .platform-selector {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .selector-label {
    font-size: 0.8rem;
    font-weight: 600;
    color: #94a3b8;
    margin-right: 4px;
  }

  .platform-btn {
    background: #1e293b;
    border: 1px solid #334155;
    color: #cbd5e1;
    padding: 6px 14px;
    border-radius: 6px;
    font-size: 0.8rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s;
  }

  .platform-btn:hover {
    background: #334155;
  }

  .platform-btn.active {
    background: #3b82f6;
    border-color: #60a5fa;
    color: white;
  }

  .score-pill {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .score-circle {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    font-size: 0.95rem;
  }

  .score-circle.score-green {
    background: rgba(16, 185, 129, 0.2);
    color: #34d399;
    border: 2px solid #10b981;
  }

  .score-circle.score-amber {
    background: rgba(245, 158, 11, 0.2);
    color: #fbbf24;
    border: 2px solid #f59e0b;
  }

  .score-circle.score-red {
    background: rgba(239, 68, 68, 0.2);
    color: #f87171;
    border: 2px solid #ef4444;
  }

  .score-text {
    display: flex;
    flex-direction: column;
  }

  .score-label {
    font-size: 0.72rem;
    color: #94a3b8;
  }

  .score-verdict {
    font-size: 0.85rem;
    font-weight: 700;
    color: #f1f5f9;
  }

  .loading-state {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 16px;
    color: #94a3b8;
  }

  .dist-grid {
    display: grid;
    grid-template-columns: 1.2fr 0.8fr;
    gap: 24px;
  }

  .section-title {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 0.85rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #cbd5e1;
    margin: 0 0 16px 0;
  }

  .audit-column {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .audit-group {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .group-title {
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin: 0 0 4px 0;
  }

  .error-title { color: #f87171; }
  .warning-title { color: #facc15; }
  .passed-title { color: #4ade80; }

  .check-card {
    display: flex;
    gap: 12px;
    padding: 10px 14px;
    border-radius: 8px;
    border: 1px solid transparent;
  }

  .card-error {
    background: rgba(239, 68, 68, 0.08);
    border-color: rgba(239, 68, 68, 0.25);
  }

  .card-warning {
    background: rgba(245, 158, 11, 0.08);
    border-color: rgba(245, 158, 11, 0.25);
  }

  .card-passed {
    background: rgba(16, 185, 129, 0.06);
    border-color: rgba(16, 185, 129, 0.2);
  }

  .card-icon {
    font-weight: 800;
    font-size: 0.85rem;
  }

  .card-error .card-icon { color: #f87171; }
  .card-warning .card-icon { color: #facc15; }
  .card-passed .card-icon { color: #34d399; }

  .card-text h5 {
    margin: 0 0 2px 0;
    font-size: 0.825rem;
    font-weight: 600;
    color: #f1f5f9;
  }

  .card-text p {
    margin: 0;
    font-size: 0.75rem;
    color: #94a3b8;
    line-height: 1.4;
  }

  /* Right column: Manifest */
  .package-column {
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .manifest-card {
    background: #111827;
    border: 1px solid #1e293b;
    border-radius: 12px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .manifest-intro {
    margin: 0 0 4px 0;
    font-size: 0.78rem;
    color: #94a3b8;
    line-height: 1.4;
  }

  .file-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 12px;
    background: #182234;
    border: 1px solid #283548;
    border-radius: 8px;
  }

  .file-icon {
    width: 38px;
    height: 38px;
    border-radius: 6px;
    font-weight: 800;
    font-size: 0.65rem;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .file-icon.pdf { background: #ef4444; color: white; }
  .file-icon.cov { background: #8b5cf6; color: white; }
  .file-icon.epub { background: #3b82f6; color: white; }
  .file-icon.json { background: #10b981; color: white; }
  .file-icon.html { background: #f59e0b; color: white; }

  .file-details {
    flex: 1;
  }

  .file-name {
    font-family: monospace;
    font-size: 0.825rem;
    font-weight: 600;
    color: #f1f5f9;
  }

  .file-desc {
    font-size: 0.72rem;
    color: #94a3b8;
    margin-top: 2px;
  }

  .meta-quick-card {
    background: #111827;
    border: 1px solid #1e293b;
    border-radius: 12px;
    padding: 16px;
  }

  .meta-quick-card h4 {
    margin: 0 0 10px 0;
    font-size: 0.8rem;
    font-weight: 700;
    text-transform: uppercase;
    color: #cbd5e1;
  }

  .meta-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }

  .meta-field {
    font-size: 0.75rem;
    display: flex;
    justify-content: space-between;
    padding: 4px 8px;
    background: #182234;
    border-radius: 4px;
  }

  .meta-field .label {
    color: #64748b;
  }

  .meta-field .val {
    font-weight: 600;
    color: #e2e8f0;
  }
</style>
