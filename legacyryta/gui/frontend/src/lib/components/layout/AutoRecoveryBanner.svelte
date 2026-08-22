<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';

  let rec = $derived(astStore.recoverableSession);
</script>

{#if astStore.showRecoveryBanner && rec}
  <div class="recovery-banner">
    <div class="recovery-content">
      <div class="recovery-icon-badge">
        <i class="ti ti-history"></i>
      </div>
      <div class="recovery-text">
        <span>Previous unsaved session found:</span>
        <strong style="color:var(--accent); margin:0 4px;">"{rec.metadata?.title || 'Untitled Manuscript'}"</strong>
        <span style="color:var(--text-muted); font-size:0.75rem;">({rec.chapters?.length || 0} sections)</span>
      </div>
    </div>

    <div class="recovery-actions">
      <button class="btn btn-sm btn-primary" onclick={() => astStore.restoreRecoverableSession()}>
        <i class="ti ti-arrow-back-up"></i>
        <span>Restore Progress</span>
      </button>
      <button class="btn btn-sm btn-secondary" onclick={() => astStore.dismissRecovery()} title="Dismiss notification">
        <i class="ti ti-x"></i>
        <span>Dismiss</span>
      </button>
    </div>
  </div>
{/if}

<style>
  .recovery-banner {
    position: relative;
    z-index: 30;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    background: #141b17;
    border-bottom: 1px solid rgba(197, 160, 89, 0.35);
    padding: 8px 18px;
    font-size: 0.82rem;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.3);
    animation: slideDown 0.2s ease-out;
  }

  @keyframes slideDown {
    from { transform: translateY(-100%); opacity: 0; }
    to { transform: translateY(0); opacity: 1; }
  }

  .recovery-content {
    display: flex;
    align-items: center;
    gap: 10px;
    flex: 1;
  }

  .recovery-icon-badge {
    width: 26px;
    height: 26px;
    border-radius: 50%;
    background: rgba(197, 160, 89, 0.15);
    color: var(--accent);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.9rem;
  }

  .recovery-text {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    color: var(--text-main);
  }

  .recovery-actions {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .btn-sm {
    padding: 4px 10px;
    font-size: 0.78rem;
    display: flex;
    align-items: center;
    gap: 6px;
  }
</style>
