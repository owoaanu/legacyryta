<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore } from '../../stores/uiStore.svelte';
  import { saveCustomPresets } from '../../stores/api';

  let presetName = $state('');

  async function handleSavePreset() {
    if (!presetName.trim()) return;
    const name = presetName.trim();
    const currentStyling = { ...astStore.ast.styling, name };
    astStore.presets[name] = currentStyling;
    await saveCustomPresets(astStore.presets);
    uiStore.showToast(`Preset "${name}" saved!`, 'success');
    presetName = '';
    uiStore.closeModal();
  }
</script>

{#if uiStore.activeModal === 'designer'}
  <div class="modal-overlay" onclick={() => uiStore.closeModal()}>
    <div class="modal-content" onclick={(e) => e.stopPropagation()}>
      <div class="modal-header">
        <div style="display:flex; align-items:center; gap:8px;">
          <i class="ti ti-palette" style="color:var(--accent);"></i>
          <span>Theme Builder — Save Custom Preset</span>
        </div>
        <button class="btn-icon" onclick={() => uiStore.closeModal()}>✕</button>
      </div>

      <div class="modal-body">
        <p style="font-size:0.85rem; color:var(--text-muted); margin-bottom:16px;">
          Save your current typography, margin, color, and ornamental settings into a reusable preset.
        </p>

        <div class="field">
          <label>Preset Name</label>
          <input
            type="text"
            class="input-sm"
            placeholder="e.g. Vintage Poetry, SciFi Novel..."
            bind:value={presetName}
          />
        </div>

        <div style="display:flex; justify-content:flex-end; gap:8px; margin-top:20px;">
          <button class="btn btn-secondary" onclick={() => uiStore.closeModal()}>Cancel</button>
          <button class="btn btn-primary" onclick={handleSavePreset}>Save Preset</button>
        </div>
      </div>
    </div>
  </div>
{/if}
