<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore } from '../../stores/uiStore.svelte';
  import { auditHouseStyle, unifyHouseStyle } from '../../stores/api';

  let loading = $state(false);
  let unifying = $state(false);
  let auditResult = $state<any>(null);
  let customTargets = $state<Record<string, string>>({});

  async function runScan(silent = false) {
    loading = true;
    try {
      auditResult = await auditHouseStyle(astStore.ast);
      if (!silent) {
        uiStore.showToast('House Style scan complete', 'success');
      }
    } catch (err: any) {
      uiStore.showToast(err.message || 'Failed to scan house style', 'error');
    } finally {
      loading = false;
    }
  }

  async function handleUnify(targetTerm: string, replacementTerm: string) {
    if (!targetTerm || !replacementTerm || targetTerm === replacementTerm) return;
    unifying = true;
    try {
      const res = await unifyHouseStyle(astStore.ast, targetTerm, replacementTerm);
      astStore.loadAST(res.ast);
      uiStore.showToast(`Unified ${res.count} occurrence(s) of "${targetTerm}" to "${replacementTerm}"`, 'success');
      await runScan(true);
    } catch (err: any) {
      uiStore.showToast(err.message || 'Failed to unify term', 'error');
    } finally {
      unifying = false;
    }
  }

  $effect(() => {
    if (uiStore.activeModal === 'house_style') {
      runScan(true);
    }
  });
</script>

{#if uiStore.activeModal === 'house_style'}
  <div class="modal-overlay" onclick={() => uiStore.closeModal()}>
    <div class="modal-content house-style-modal" onclick={(e) => e.stopPropagation()}>
      <div class="modal-header">
        <div style="display:flex; align-items:center; gap:8px;">
          <i class="ti ti-spellcheck" style="color:var(--accent); font-size:1.2rem;"></i>
          <span style="font-weight:700;">House Style & Spelling Consistency Checker</span>
        </div>
        <div style="display:flex; align-items:center; gap:8px;">
          <button class="btn btn-secondary btn-xs" onclick={() => runScan()} disabled={loading || unifying}>
            <i class="ti ti-refresh {loading ? 'ti-spin' : ''}"></i> Re-Scan
          </button>
          <button class="btn-icon" onclick={() => uiStore.closeModal()}>✕</button>
        </div>
      </div>

      <div class="modal-body">
        {#if loading && !auditResult}
          <div style="text-align:center; padding:48px 20px; color:var(--text-muted);">
            <i class="ti ti-loader-2 ti-spin" style="font-size:2rem; margin-bottom:10px; display:inline-block;"></i>
            <div>Scanning entire manuscript for name variations and hyphenation inconsistencies...</div>
          </div>
        {:else if auditResult}
          <!-- Top Summary Metrics -->
          <div class="status-summary-grid">
            <div class="summary-card {auditResult.has_discrepancies ? 'card-warning' : 'card-clean'}">
              <div class="card-icon">
                <i class="ti ti-{auditResult.has_discrepancies ? 'alert-triangle' : 'circle-check'}"></i>
              </div>
              <div>
                <div class="card-number">{auditResult.total_discrepancies}</div>
                <div class="card-label">Total Discrepancies</div>
              </div>
            </div>

            <div class="summary-card">
              <div class="card-icon"><i class="ti ti-user-exclamation"></i></div>
              <div>
                <div class="card-number">{auditResult.name_issues?.length || 0}</div>
                <div class="card-label">Name Variations</div>
              </div>
            </div>

            <div class="summary-card">
              <div class="card-icon"><i class="ti ti-separator"></i></div>
              <div>
                <div class="card-number">{auditResult.compound_issues?.length || 0}</div>
                <div class="card-label">Compound Inconsistencies</div>
              </div>
            </div>
          </div>

          {#if !auditResult.has_discrepancies}
            <div class="all-clean-banner">
              <i class="ti ti-award" style="font-size:2.4rem; color:var(--success); margin-bottom:8px;"></i>
              <h3 style="font-size:1.1rem; font-weight:700; color:var(--text-main); margin-bottom:4px;">
                Flawless House Style Consistency!
              </h3>
              <p style="font-size:0.85rem; color:var(--text-muted); max-width:480px; margin:0 auto;">
                No proper noun spelling anomalies, character name variants, or conflicting hyphenated compounds were found across all chapters.
              </p>
            </div>
          {:else}
            <!-- Proper Noun Variations Section -->
            {#if auditResult.name_issues && auditResult.name_issues.length > 0}
              <div class="discrepancy-section">
                <div class="section-heading">
                  <i class="ti ti-user-exclamation" style="color:#f59e0b;"></i>
                  <span>Character & Proper Noun Variations ({auditResult.name_issues.length})</span>
                </div>
                <div class="issues-list">
                  {#each auditResult.name_issues as issue, i}
                    <div class="issue-card">
                      <div class="issue-header">
                        <span class="issue-pill warning">Levenshtein Variation</span>
                        <span class="issue-desc">{issue.message}</span>
                      </div>

                      <div class="comparison-row">
                        <div class="term-box {issue.term_a === issue.preferred ? 'term-preferred' : ''}">
                          <div class="term-title">
                            <strong>{issue.term_a}</strong>
                            <span class="term-badge">{issue.count_a}×</span>
                          </div>
                          <button
                            class="btn btn-secondary btn-xs unify-btn"
                            onclick={() => handleUnify(issue.term_b, issue.term_a)}
                            disabled={unifying}
                          >
                            <i class="ti ti-check"></i> Make All "{issue.term_a}"
                          </button>
                        </div>

                        <div class="term-vs">vs</div>

                        <div class="term-box {issue.term_b === issue.preferred ? 'term-preferred' : ''}">
                          <div class="term-title">
                            <strong>{issue.term_b}</strong>
                            <span class="term-badge">{issue.count_b}×</span>
                          </div>
                          <button
                            class="btn btn-secondary btn-xs unify-btn"
                            onclick={() => handleUnify(issue.term_a, issue.term_b)}
                            disabled={unifying}
                          >
                            <i class="ti ti-check"></i> Make All "{issue.term_b}"
                          </button>
                        </div>
                      </div>
                    </div>
                  {/each}
                </div>
              </div>
            {/if}

            <!-- Compound Inconsistencies Section -->
            {#if auditResult.compound_issues && auditResult.compound_issues.length > 0}
              <div class="discrepancy-section">
                <div class="section-heading">
                  <i class="ti ti-separator" style="color:var(--accent);"></i>
                  <span>Compound & Hyphenation Inconsistencies ({auditResult.compound_issues.length})</span>
                </div>
                <div class="issues-list">
                  {#each auditResult.compound_issues as issue, i}
                    <div class="issue-card">
                      <div class="issue-header">
                        <span class="issue-pill accent">Hyphenation Conflict</span>
                        <span class="issue-desc">{issue.message}</span>
                      </div>

                      <div class="comparison-row">
                        <div class="term-box {issue.term_a === issue.preferred ? 'term-preferred' : ''}">
                          <div class="term-title">
                            <strong>{issue.term_a}</strong>
                            <span class="term-badge">{issue.count_a}×</span>
                          </div>
                          <button
                            class="btn btn-secondary btn-xs unify-btn"
                            onclick={() => handleUnify(issue.term_b, issue.term_a)}
                            disabled={unifying}
                          >
                            <i class="ti ti-check"></i> Unify as "{issue.term_a}"
                          </button>
                        </div>

                        <div class="term-vs">vs</div>

                        <div class="term-box {issue.term_b === issue.preferred ? 'term-preferred' : ''}">
                          <div class="term-title">
                            <strong>{issue.term_b}</strong>
                            <span class="term-badge">{issue.count_b}×</span>
                          </div>
                          <button
                            class="btn btn-secondary btn-xs unify-btn"
                            onclick={() => handleUnify(issue.term_a, issue.term_b)}
                            disabled={unifying}
                          >
                            <i class="ti ti-check"></i> Unify as "{issue.term_b}"
                          </button>
                        </div>
                      </div>
                    </div>
                  {/each}
                </div>
              </div>
            {/if}
          {/if}
        {/if}
      </div>

      <div class="modal-footer">
        <div style="font-size:0.75rem; color:var(--text-muted); display:flex; align-items:center; gap:6px;">
          <i class="ti ti-info-circle"></i>
          <span>Unifying batch-replaces all instances across all chapters with word-boundary precision.</span>
        </div>
        <button class="btn btn-secondary" onclick={() => uiStore.closeModal()}>Close</button>
      </div>
    </div>
  </div>
{/if}

<style>
  .house-style-modal {
    max-width: 780px;
    width: 92%;
    max-height: 85vh;
    display: flex;
    flex-direction: column;
  }

  .status-summary-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 10px;
    margin-bottom: 18px;
  }

  .summary-card {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px 14px;
    border-radius: 8px;
    background: var(--bg-surface-elevated, rgba(255, 255, 255, 0.03));
    border: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.08));
  }

  .summary-card.card-warning {
    border-color: rgba(245, 158, 11, 0.3);
    background: rgba(245, 158, 11, 0.06);
  }

  .summary-card.card-clean {
    border-color: rgba(111, 191, 115, 0.3);
    background: rgba(111, 191, 115, 0.06);
  }

  .card-icon {
    font-size: 1.5rem;
    color: var(--accent);
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .card-warning .card-icon {
    color: #f59e0b;
  }

  .card-clean .card-icon {
    color: var(--success);
  }

  .card-number {
    font-size: 1.3rem;
    font-weight: 700;
    line-height: 1.1;
    color: var(--text-main);
  }

  .card-label {
    font-size: 0.72rem;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-top: 2px;
  }

  .all-clean-banner {
    text-align: center;
    padding: 40px 20px;
    background: rgba(111, 191, 115, 0.04);
    border: 1px dashed rgba(111, 191, 115, 0.25);
    border-radius: 10px;
    margin: 10px 0;
  }

  .discrepancy-section {
    margin-bottom: 20px;
  }

  .section-heading {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 0.82rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    color: var(--text-main);
    margin-bottom: 10px;
  }

  .issues-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .issue-card {
    padding: 12px 14px;
    border-radius: 8px;
    background: var(--bg-surface-elevated, rgba(255, 255, 255, 0.02));
    border: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.06));
  }

  .issue-header {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 10px;
  }

  .issue-pill {
    font-size: 0.68rem;
    font-weight: 600;
    padding: 2px 7px;
    border-radius: 4px;
    text-transform: uppercase;
    letter-spacing: 0.4px;
  }

  .issue-pill.warning {
    background: rgba(245, 158, 11, 0.15);
    color: #f59e0b;
    border: 1px solid rgba(245, 158, 11, 0.3);
  }

  .issue-pill.accent {
    background: rgba(139, 92, 246, 0.15);
    color: var(--accent);
    border: 1px solid rgba(139, 92, 246, 0.3);
  }

  .issue-desc {
    font-size: 0.8rem;
    color: var(--text-muted);
  }

  .comparison-row {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .term-box {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 8px;
    padding: 10px 12px;
    border-radius: 6px;
    background: var(--bg-surface, rgba(0, 0, 0, 0.2));
    border: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.06));
  }

  .term-box.term-preferred {
    border-color: rgba(111, 191, 115, 0.3);
    background: rgba(111, 191, 115, 0.03);
  }

  .term-title {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 0.88rem;
    color: var(--text-main);
  }

  .term-badge {
    font-size: 0.7rem;
    padding: 2px 6px;
    border-radius: 4px;
    background: rgba(255, 255, 255, 0.08);
    color: var(--text-muted);
    font-weight: 600;
  }

  .term-vs {
    font-size: 0.75rem;
    font-weight: 700;
    color: var(--text-muted);
    text-transform: uppercase;
  }

  .unify-btn {
    width: 100%;
    justify-content: center;
  }

  .modal-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 18px;
    border-top: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.08));
  }
</style>
