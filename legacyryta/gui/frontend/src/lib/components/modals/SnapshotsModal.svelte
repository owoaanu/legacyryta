<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore } from '../../stores/uiStore.svelte';
  import { listSnapshots, createSnapshot, deleteSnapshot } from '../../stores/api';

  let snapshots = $state<any[]>([]);
  let snapshotLabel = $state('');
  let loading = $state(false);

  async function loadList() {
    loading = true;
    snapshots = await listSnapshots();
    loading = false;
  }

  async function handleCreate() {
    if (!snapshotLabel.trim()) return;
    try {
      await createSnapshot(astStore.ast, snapshotLabel.trim());
      snapshotLabel = '';
      await loadList();
      uiStore.showToast('Snapshot created', 'success');
    } catch (err: any) {
      uiStore.showToast('Failed to create snapshot', 'error');
    }
  }

  async function handleDelete(id: string) {
    await deleteSnapshot(id);
    await loadList();
    uiStore.showToast('Snapshot deleted', 'info');
  }

  $effect(() => {
    if (uiStore.activeModal === 'snapshots') {
      loadList();
    }
  });
</script>

{#if uiStore.activeModal === 'snapshots'}
  <div class="modal-overlay" onclick={() => uiStore.closeModal()}>
    <div class="modal-content" onclick={(e) => e.stopPropagation()}>
      <div class="modal-header">
        <div style="display:flex; align-items:center; gap:8px;">
          <i class="ti ti-history" style="color:var(--accent);"></i>
          <span>Manuscript Snapshots & Versioning</span>
        </div>
        <button class="btn-icon" onclick={() => uiStore.closeModal()}>✕</button>
      </div>

      <div class="modal-body">
        <div style="display:flex; gap:10px; margin-bottom:16px;">
          <input
            type="text"
            class="input-sm"
            placeholder="Snapshot label (e.g. Chapter 3 Draft 2)..."
            bind:value={snapshotLabel}
          />
          <button class="btn btn-primary" onclick={handleCreate}>
            <i class="ti ti-camera"></i> Snapshot
          </button>
        </div>

        {#if loading}
          <div style="text-align:center; padding:20px; color:var(--text-muted);">Loading snapshots...</div>
        {:else if snapshots.length === 0}
          <div style="text-align:center; padding:30px; color:var(--text-muted);">No snapshots saved yet.</div>
        {:else}
          <div style="display:flex; flex-direction:column; gap:8px;">
            {#each snapshots as snap}
              <div style="padding:10px 14px; border-radius:6px; background:var(--card-bg); border:1px solid var(--border-color); display:flex; justify-content:space-between; align-items:center;">
                <div>
                  <div style="font-weight:600; font-size:0.85rem;">{snap.label || 'Untitled Snapshot'}</div>
                  <div style="font-size:0.72rem; color:var(--text-muted);">{snap.timestamp || snap.id}</div>
                </div>
                <div style="display:flex; gap:6px;">
                  <button class="btn-icon" style="color:var(--danger);" onclick={() => handleDelete(snap.id)} title="Delete">
                    <i class="ti ti-trash"></i>
                  </button>
                </div>
              </div>
            {/each}
          </div>
        {/if}
      </div>
    </div>
  </div>
{/if}
