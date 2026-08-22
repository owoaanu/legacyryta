<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore } from '../../stores/uiStore.svelte';
  import { runPreflight } from '../../stores/api';

  let loading = $state(false);
  let result = $state<any>(null);

  async function handleAudit() {
    loading = true;
    try {
      result = await runPreflight(astStore.ast);
      uiStore.showToast('Audit complete', 'success');
    } catch (err: any) {
      uiStore.showToast(err.message || 'Audit failed', 'error');
    } finally {
      loading = false;
    }
  }

  $effect(() => {
    if (uiStore.activeModal === 'preflight') {
      handleAudit();
    }
  });
</script>

{#if uiStore.activeModal === 'preflight'}
  <div class="modal-overlay" onclick={() => uiStore.closeModal()}>
    <div class="modal-content" onclick={(e) => e.stopPropagation()}>
      <div class="modal-header">
        <div style="display:flex; align-items:center; gap:8px;">
          <i class="ti ti-shield-check" style="color:var(--accent);"></i>
          <span>Print-on-Demand (POD) Preflight Audit</span>
        </div>
        <button class="btn-icon" onclick={() => uiStore.closeModal()}>✕</button>
      </div>

      <div class="modal-body">
        {#if loading}
          <div style="text-align:center; padding:30px; color:var(--text-muted);">
            Analyzing manuscript compliance (KDP, IngramSpark, Lulu)...
          </div>
        {:else if result}
          <div style="display:flex; gap:16px; margin-bottom:20px; align-items:center;">
            <div style="padding:12px 20px; border-radius:8px; background:{result.compliant ? 'rgba(111,191,115,0.15)' : 'rgba(239,68,68,0.15)'}; border:1px solid {result.compliant ? 'var(--success)' : 'var(--danger)'};">
              <div style="font-size:0.75rem; text-transform:uppercase; color:var(--text-muted);">Status</div>
              <div style="font-size:1.2rem; font-weight:700; color:{result.compliant ? 'var(--success)' : 'var(--danger)'};">
                {result.compliant ? 'POD Ready ✓' : 'Issues Found ⚠'}
              </div>
            </div>

            <div style="font-size:0.85rem; color:var(--text-muted);">
              <div>Trim Size: <strong>{result.paper_size || astStore.ast.styling.paper_size}</strong></div>
              <div>Estimated Pages: <strong>{result.estimated_pages || '~'}</strong></div>
            </div>
          </div>

          {#if result.issues && result.issues.length > 0}
            <h4 style="font-size:0.85rem; margin-bottom:8px;">Findings ({result.issues.length})</h4>
            <div style="display:flex; flex-direction:column; gap:8px;">
              {#each result.issues as issue}
                <div style="padding:10px 14px; border-radius:6px; background:var(--card-bg); border-left:3px solid {issue.level === 'error' ? 'var(--danger)' : 'var(--warning)'}; font-size:0.82rem;">
                  <div style="font-weight:600; color:var(--text-main); margin-bottom:2px;">{issue.title || issue.message}</div>
                  {#if issue.recommendation}
                    <div style="color:var(--text-muted);">{issue.recommendation}</div>
                  {/if}
                </div>
              {/each}
            </div>
          {:else}
            <div style="padding:20px; text-align:center; color:var(--success);">
              All layout, margin, and typography checks passed standard commercial printing guidelines.
            </div>
          {/if}
        {/if}
      </div>
    </div>
  </div>
{/if}
