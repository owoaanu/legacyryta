<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore } from '../../stores/uiStore.svelte';
  import { runPreflight } from '../../stores/api';
  import PrintCostWidget from './PrintCostWidget.svelte';

  let loading = $state(false);
  let polishing = $state(false);
  let result = $state<any>(null);

  async function handleAudit(silent = false) {
    loading = true;
    try {
      result = await runPreflight(astStore.ast);
      if (!silent) {
        uiStore.showToast('Audit complete', 'success');
      }
    } catch (err: any) {
      uiStore.showToast(err.message || 'Audit failed', 'error');
    } finally {
      loading = false;
    }
  }

  async function handleFixTypography() {
    polishing = true;
    try {
      await astStore.polishTypography();
      await handleAudit(true);
      uiStore.showToast('Typography normalized and re-audited!', 'success');
    } catch (err: any) {
      uiStore.showToast('Failed to polish typography', 'error');
    } finally {
      polishing = false;
    }
  }

  $effect(() => {
    if (uiStore.activeModal === 'preflight') {
      handleAudit(true);
    }
  });
</script>

{#if uiStore.activeModal === 'preflight'}
  <div class="modal-overlay" onclick={() => uiStore.closeModal()}>
    <div class="modal-content preflight-modal" onclick={(e) => e.stopPropagation()}>
      <div class="modal-header">
        <div style="display:flex; align-items:center; gap:8px;">
          <i class="ti ti-shield-check" style="color:var(--accent); font-size:1.2rem;"></i>
          <span style="font-weight:700;">Print-on-Demand (POD) & Typography Preflight</span>
        </div>
        <div style="display:flex; align-items:center; gap:8px;">
          <button class="btn btn-secondary btn-xs" onclick={() => handleAudit()} disabled={loading}>
            <i class="ti ti-refresh {loading ? 'ti-spin' : ''}"></i> Re-Audit
          </button>
          <button class="btn-icon" onclick={() => uiStore.closeModal()}>✕</button>
        </div>
      </div>

      <div class="modal-body">
        {#if loading && !result}
          <div style="text-align:center; padding:40px; color:var(--text-muted);">
            <i class="ti ti-loader-2 ti-spin" style="font-size:2rem; margin-bottom:8px; display:inline-block;"></i>
            <div>Auditing manuscript against POD & Typography standards...</div>
          </div>
        {:else if result}
          <!-- Status Metric Cards -->
          <div class="preflight-status-grid">
            <div class="status-card {result.is_compliant ? 'card-compliant' : 'card-issues'}">
              <div class="status-label">POD Compliance</div>
              <div class="status-val">
                {result.is_compliant ? 'Print Ready ✓' : 'Errors Found ⚠'}
              </div>
              <div class="status-sub">
                {result.is_compliant ? 'Passes standard POD geometry' : `${result.issues.length} critical issue(s)`}
              </div>
            </div>

            <div class="status-card">
              <div class="status-label">Manuscript Geometry</div>
              <div class="status-val" style="font-size:1.05rem;">
                {result.paper_size || astStore.ast.styling.paper_size}
              </div>
              <div class="status-sub">
                ~{result.estimated_pages || 0} pages ({result.total_words?.toLocaleString() || 0} words)
              </div>
            </div>

            <div class="status-card">
              <div class="status-label">Gutter Safety</div>
              <div class="status-val" style="font-size:1.05rem;">
                {astStore.ast.styling.gutter}"
              </div>
              <div class="status-sub">
                Min required: {result.min_recommended_gutter}"
              </div>
            </div>
          </div>

          <!-- Typography Quick Action Banner -->
          {#if result.typography}
            <div class="typography-banner {result.typography.has_issues ? 'banner-issues' : 'banner-clean'}">
              <div class="banner-content">
                <div class="banner-title">
                  <i class="ti {result.typography.has_issues ? 'ti-alert-triangle' : 'ti-circle-check'}"></i>
                  <span>Typography & Punctuation Audit</span>
                </div>
                <div class="banner-meta">
                  <span class="badge-metric">{result.typography.straight_quotes} straight quotes</span>
                  <span class="badge-metric">{result.typography.double_hyphens} unpolished hyphens</span>
                  <span class="badge-metric">{result.typography.triple_dots} unencoded ellipses</span>
                  {#if result.typography.empty_chapters > 0}
                    <span class="badge-metric badge-warn">{result.typography.empty_chapters} empty chapters</span>
                  {/if}
                </div>
              </div>

              {#if result.typography.has_issues}
                <button
                  class="btn btn-primary btn-sm fix-btn"
                  onclick={handleFixTypography}
                  disabled={polishing}
                >
                  <i class="ti ti-sparkles {polishing ? 'ti-spin' : ''}"></i>
                  <span>{polishing ? 'Polishing...' : '1-Click Fix Typography'}</span>
                </button>
              {/if}
            </div>
          {/if}

          <!-- Critical Issues -->
          {#if result.issues && result.issues.length > 0}
            <div class="audit-section">
              <h4 class="section-title error-title">
                <i class="ti ti-x"></i> Critical POD Issues ({result.issues.length})
              </h4>
              <div class="findings-list">
                {#each result.issues as issue}
                  <div class="finding-item item-error">
                    <div class="finding-header">{issue.title || issue.message}</div>
                    {#if issue.recommendation}
                      <div class="finding-rec">{issue.recommendation}</div>
                    {/if}
                  </div>
                {/each}
              </div>
            </div>
          {/if}

          <!-- Warnings & Advisory -->
          {#if result.warnings && result.warnings.length > 0}
            <div class="audit-section">
              <h4 class="section-title warn-title">
                <i class="ti ti-alert-triangle"></i> Warnings & Recommendations ({result.warnings.length})
              </h4>
              <div class="findings-list">
                {#each result.warnings as warning}
                  <div class="finding-item item-warning">
                    <div class="finding-header">{warning.title || warning.message}</div>
                    {#if warning.message && warning.title}
                      <div class="finding-msg">{warning.message}</div>
                    {/if}
                    {#if warning.recommendation}
                      <div class="finding-rec">{warning.recommendation}</div>
                    {/if}
                  </div>
                {/each}
              </div>
            </div>
          {/if}

          <!-- Passed Rules -->
          {#if result.passed && result.passed.length > 0}
            <div class="audit-section">
              <h4 class="section-title pass-title">
                <i class="ti ti-check"></i> Passed Compliance Rules ({result.passed.length})
              </h4>
              <div class="passed-list">
                {#each result.passed as item}
                  <div class="passed-pill">
                    <i class="ti ti-check" style="font-size:0.75rem;"></i>
                    <span>{item}</span>
                  </div>
                {/each}
              </div>
            </div>
          {/if}

          <!-- Print Economics & Spine Width Section -->
          <PrintCostWidget initialPages={result.estimated_pages || 200} />
        {/if}
      </div>

      <div class="modal-footer">
        <button class="btn btn-secondary" onclick={() => uiStore.closeModal()}>
          Close
        </button>
      </div>
    </div>
  </div>
{/if}

<style>
  .preflight-modal {
    max-width: 680px;
    width: 90vw;
    max-height: 85vh;
    display: flex;
    flex-direction: column;
  }

  .preflight-status-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    margin-bottom: 16px;
  }

  .status-card {
    padding: 12px 14px;
    border-radius: 8px;
    background: var(--bg-surface-elevated, rgba(255, 255, 255, 0.03));
    border: 1px solid var(--border-color);
  }

  .card-compliant {
    background: rgba(111, 191, 115, 0.12);
    border-color: rgba(111, 191, 115, 0.3);
  }

  .card-issues {
    background: rgba(239, 68, 68, 0.12);
    border-color: rgba(239, 68, 68, 0.3);
  }

  .status-label {
    font-size: 0.7rem;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    color: var(--text-muted);
    margin-bottom: 4px;
  }

  .status-val {
    font-size: 1.15rem;
    font-weight: 700;
    color: var(--text-main);
  }

  .card-compliant .status-val {
    color: var(--success);
  }

  .card-issues .status-val {
    color: var(--danger);
  }

  .status-sub {
    font-size: 0.72rem;
    color: var(--text-muted);
    margin-top: 2px;
  }

  .typography-banner {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 12px 16px;
    border-radius: 8px;
    margin-bottom: 16px;
  }

  .banner-issues {
    background: rgba(197, 160, 89, 0.1);
    border: 1px solid rgba(197, 160, 89, 0.3);
  }

  .banner-clean {
    background: rgba(111, 191, 115, 0.08);
    border: 1px solid rgba(111, 191, 115, 0.2);
  }

  .banner-title {
    display: flex;
    align-items: center;
    gap: 6px;
    font-weight: 600;
    font-size: 0.88rem;
    margin-bottom: 4px;
    color: var(--text-main);
  }

  .banner-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }

  .badge-metric {
    font-size: 0.72rem;
    padding: 2px 6px;
    border-radius: 4px;
    background: rgba(255, 255, 255, 0.06);
    color: var(--text-muted);
  }

  .badge-warn {
    color: #eab308;
    background: rgba(234, 179, 8, 0.12);
  }

  .fix-btn {
    white-space: nowrap;
    box-shadow: 0 2px 10px rgba(197, 160, 89, 0.25);
  }

  .audit-section {
    margin-top: 14px;
  }

  .section-title {
    font-size: 0.8rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 8px;
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .error-title {
    color: var(--danger);
  }

  .warn-title {
    color: #f59e0b;
  }

  .pass-title {
    color: var(--success);
  }

  .findings-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .finding-item {
    padding: 10px 14px;
    border-radius: 6px;
    background: var(--bg-surface-elevated, rgba(255, 255, 255, 0.02));
    font-size: 0.82rem;
  }

  .item-error {
    border-left: 3px solid var(--danger);
  }

  .item-warning {
    border-left: 3px solid #f59e0b;
  }

  .finding-header {
    font-weight: 600;
    color: var(--text-main);
    margin-bottom: 2px;
  }

  .finding-msg {
    color: var(--text-muted);
    margin-bottom: 4px;
    font-size: 0.8rem;
  }

  .finding-rec {
    color: var(--accent);
    font-size: 0.75rem;
  }

  .passed-list {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }

  .passed-pill {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    font-size: 0.72rem;
    padding: 3px 8px;
    border-radius: 4px;
    background: rgba(111, 191, 115, 0.08);
    color: var(--success);
    border: 1px solid rgba(111, 191, 115, 0.15);
  }

  .modal-footer {
    display: flex;
    justify-content: flex-end;
    padding-top: 16px;
    border-top: 1px solid var(--border-color);
    margin-top: 16px;
  }
</style>
