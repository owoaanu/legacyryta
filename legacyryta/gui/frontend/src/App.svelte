<script lang="ts">
  import { onMount } from 'svelte';
  import { astStore } from './lib/stores/astStore.svelte';
  import { uiStore } from './lib/stores/uiStore.svelte';
  import Header from './lib/components/layout/Header.svelte';
  import TocSidebar from './lib/components/toc/TocSidebar.svelte';
  import InspectorPanel from './lib/components/layout/InspectorPanel.svelte';
  import ChapterEditor from './lib/components/editor/ChapterEditor.svelte';
  import CorkboardView from './lib/components/editor/CorkboardView.svelte';
  import LivePreviewPane from './lib/components/preview/LivePreviewPane.svelte';
  import CommandPalette from './lib/components/command/CommandPalette.svelte';
  import PreflightModal from './lib/components/modals/PreflightModal.svelte';
  import SnapshotsModal from './lib/components/modals/SnapshotsModal.svelte';
  import PreferencesModal from './lib/components/modals/PreferencesModal.svelte';
  import ThemeDesignerModal from './lib/components/modals/ThemeDesignerModal.svelte';
  import GuideModal from './lib/components/modals/GuideModal.svelte';
  import CropperModal from './lib/components/modals/CropperModal.svelte';
  import WelcomeModal from './lib/components/modals/WelcomeModal.svelte';
  import AIOutlinerModal from './lib/components/ai/AIOutlinerModal.svelte';
  import HouseStyleModal from './lib/components/modals/HouseStyleModal.svelte';
  import AnalyticsModal from './lib/components/analytics/AnalyticsModal.svelte';
  import ReaderSimulatorModal from './lib/components/preview/ReaderSimulatorModal.svelte';
  import CoverStudioModal from './lib/components/cover/CoverStudioModal.svelte';
  import DistributionBundleModal from './lib/components/distribution/DistributionBundleModal.svelte';
  import BuildCompleteModal from './lib/components/modals/BuildCompleteModal.svelte';
  import CollaborationDrawer from './lib/components/collaboration/CollaborationDrawer.svelte';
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
    } else if (isCmdOrCtrl && e.key.toLowerCase() === 'i') {
      e.preventDefault();
      uiStore.toggleInspector();
    } else if (isCmdOrCtrl && e.key.toLowerCase() === 'b') {
      e.preventDefault();
      uiStore.toggleSidebar();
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
  <!-- Left Navigator: Document Outline / Table of Contents -->
  <TocSidebar />

  <!-- Center Stage: Viewport based on selected View Mode -->
  {#if uiStore.viewMode === 'editor'}
    <main class="editor-pane">
      <ChapterEditor />
    </main>
  {:else if uiStore.viewMode === 'corkboard'}
    <main class="editor-pane" style="flex: 1; overflow: hidden;">
      <CorkboardView />
    </main>
  {:else if uiStore.viewMode === 'preview'}
    <div class="preview-pane-wrapper">
      <LivePreviewPane />
    </div>
  {:else}
    <!-- Split View Mode (Default Apple Pages / Writer Studio) -->
    <main class="editor-pane" style="flex: 1.1;">
      <ChapterEditor />
    </main>
    <div class="preview-pane-wrapper" style="flex: 1;">
      <LivePreviewPane />
    </div>
  {/if}

  <!-- Right Inspector: Format, Layout & Metadata (Collapsed by default) -->
  {#if uiStore.inspectorOpen}
    <InspectorPanel />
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
<AIOutlinerModal />
<HouseStyleModal />
<AnalyticsModal />
<ReaderSimulatorModal />
<CoverStudioModal />
<DistributionBundleModal />
<BuildCompleteModal />
<CollaborationDrawer />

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
    backdrop-filter: blur(8px);
    z-index: 200;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .loading-card {
    background: var(--panel-bg);
    border: 1px solid var(--border-color);
    border-radius: 14px;
    padding: 28px 36px;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.6);
  }

  .spinner {
    width: 32px;
    height: 32px;
    border: 3px solid rgba(197, 160, 89, 0.2);
    border-top-color: var(--accent);
    border-radius: 50%;
    animation: spin 0.75s cubic-bezier(0.5, 0.1, 0.5, 0.9) infinite;
    margin-bottom: 14px;
  }

  @keyframes spin {
    to { transform: rotate(360deg); }
  }

  .toast-container {
    position: fixed;
    bottom: 24px;
    right: 24px;
    z-index: 300;
  }

  .toast {
    padding: 10px 18px;
    border-radius: 10px;
    font-size: 0.8rem;
    font-weight: 500;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
    animation: toastSlideUp 0.18s cubic-bezier(0.16, 1, 0.3, 1);
    border: 1px solid transparent;
  }

  .toast.success {
    background: #143521;
    color: #ede6da;
    border-color: rgba(111, 191, 115, 0.4);
  }

  .toast.error {
    background: #3d1414;
    color: #fecaca;
    border-color: rgba(239, 68, 68, 0.4);
  }

  .toast.info {
    background: var(--card-bg);
    color: var(--text-main);
    border-color: var(--border-color);
  }

  @keyframes toastSlideUp {
    from {
      transform: translateY(12px) scale(0.96);
      opacity: 0;
    }
    to {
      transform: translateY(0) scale(1);
      opacity: 1;
    }
  }
</style>
