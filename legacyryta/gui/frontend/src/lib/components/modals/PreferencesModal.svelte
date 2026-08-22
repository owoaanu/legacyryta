<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore } from '../../stores/uiStore.svelte';
</script>

{#if uiStore.activeModal === 'preferences'}
  <div class="modal-overlay" onclick={() => uiStore.closeModal()}>
    <div class="modal-content" onclick={(e) => e.stopPropagation()}>
      <div class="modal-header">
        <div style="display:flex; align-items:center; gap:8px;">
          <i class="ti ti-settings" style="color:var(--accent);"></i>
          <span>Preferences & System Fonts</span>
        </div>
        <button class="btn-icon" onclick={() => uiStore.closeModal()}>✕</button>
      </div>

      <div class="modal-body">
        <h4 style="font-size:0.85rem; margin-bottom:8px;">Detected System & Custom Fonts ({astStore.fonts.length})</h4>
        <div style="max-height:200px; overflow-y:auto; background:var(--card-bg); border:1px solid var(--border-color); border-radius:6px; padding:8px 12px; font-family:monospace; font-size:0.8rem; display:flex; flex-direction:column; gap:4px;">
          {#each astStore.fonts as font}
            <div>• {font}</div>
          {:else}
            <div style="color:var(--text-muted);">Scanning local fonts...</div>
          {/each}
        </div>

        <div style="margin-top:20px; font-size:0.82rem; color:var(--text-muted); line-height:1.5;">
          <strong>Custom Fonts:</strong> Place your <code>.ttf</code> or <code>.otf</code> font files inside the <code>~/.local/share/legacyryta/fonts/</code> directory. They will automatically be discovered and embedded into your print PDF and EPUB exports.
        </div>
      </div>
    </div>
  </div>
{/if}
