<script lang="ts">
  import { onMount } from 'svelte';
  import { astStore } from './lib/stores/astStore.svelte';
  import { uiStore } from './lib/stores/uiStore.svelte';
  import Header from './lib/components/layout/Header.svelte';
  import IconRail from './lib/components/layout/IconRail.svelte';
  import FlyoutPanel from './lib/components/layout/FlyoutPanel.svelte';
  import TocSidebar from './lib/components/toc/TocSidebar.svelte';
  import ChapterEditor from './lib/components/editor/ChapterEditor.svelte';
  import LivePreviewPane from './lib/components/preview/LivePreviewPane.svelte';
  import CommandPalette from './lib/components/command/CommandPalette.svelte';
  import PreflightModal from './lib/components/modals/PreflightModal.svelte';
  import SnapshotsModal from './lib/components/modals/SnapshotsModal.svelte';
  import PreferencesModal from './lib/components/modals/PreferencesModal.svelte';
  import ThemeDesignerModal from './lib/components/modals/ThemeDesignerModal.svelte';
  import GuideModal from './lib/components/modals/GuideModal.svelte';
  import CropperModal from './lib/components/modals/CropperModal.svelte';
  import WelcomeModal from './lib/components/modals/WelcomeModal.svelte';
  import AutoRecoveryBanner from './lib/components/layout/AutoRecoveryBanner.svelte';

  function handleGlobalKeyDown(e: KeyboardEvent) {
    const isMac = typeof navigator !== 'undefined' && navigator.platform.toUpperCase().indexOf('MAC') >= 0;
    const isCmdOrCtrl = isMac ? e.metaKey : e.ctrlKey;

    if (isCmdOrCtrl && e.key.toLowerCase() === 'z') {
      if (e.shiftKey) {
        e.preventDefault();
        astStore.redo();
      } else {
        e.preventDefault();
        astStore.undo();
      }
    } else if (isCmdOrCtrl && e.key.toLowerCase() === 'y') {
      e.preventDefault();
      astStore.redo();
    } else if (isCmdOrCtrl && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      uiStore.openModal('command');
    }
  }

  onMount(() => {
    astStore.init();
  });
</script>

<svelte:window onkeydown={handleGlobalKeyDown} />

<Header />
<AutoRecoveryBanner />

<div class="main-container">
  <IconRail />
  <FlyoutPanel />
  <TocSidebar />

  {#if uiStore.viewMode === 'editor'}
    <main class="editor-pane">
      <ChapterEditor />
    </main>
  {:else if uiStore.viewMode === 'preview'}
    <div class="preview-pane-wrapper">
      <LivePreviewPane />
    </div>
  {:else}
    <!-- Split View Mode (Default) -->
    <main class="editor-pane" style="flex: 1.1;">
      <ChapterEditor />
    </main>
    <div class="preview-pane-wrapper" style="flex: 1;">
      <LivePreviewPane />
    </div>
  {/if}
</div>


<!-- Universal Modals & Overlays -->
<CommandPalette />
<PreflightModal />
<SnapshotsModal />
<PreferencesModal />
<ThemeDesignerModal />
<GuideModal />
<CropperModal />
<WelcomeModal />




<!-- Loading Overlay -->
{#if uiStore.isLoading}
  <div class="loading-overlay">
    <div class="loading-card">
      <div class="spinner"></div>
      <h3 style="font-size:1rem; font-weight:600; color:var(--text-main); margin-bottom:4px;">{uiStore.loadingText}</h3>
      <p style="font-size:0.75rem; color:var(--text-muted);">Please wait a moment...</p>
    </div>
  </div>
{/if}

<!-- Toast Notification -->
{#if uiStore.toast}
  <div class="toast-container">
    <div class="toast {uiStore.toast.type}">
      <span>{uiStore.toast.message}</span>
    </div>
  </div>
{/if}

<style>
  .loading-overlay {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.7);
    backdrop-filter: blur(6px);
    z-index: 200;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .loading-card {
    background: var(--panel-bg);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    padding: 30px 40px;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.7);
  }

  .spinner {
    width: 36px;
    height: 36px;
    border: 3px solid rgba(197, 160, 89, 0.2);
    border-top-color: var(--accent);
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
    margin-bottom: 16px;
  }

  @keyframes spin {
    to { transform: rotate(360deg); }
  }
</style>
