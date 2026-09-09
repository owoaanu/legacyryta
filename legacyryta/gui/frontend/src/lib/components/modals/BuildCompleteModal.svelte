<script lang="ts">
  import { uiStore } from '../../stores/uiStore.svelte';
  import { openSystemFile, showInFolder } from '../../stores/api';

  let copied = $state(false);

  function formatBytes(bytes: number): string {
    if (!bytes || bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  }

  function getTargetBadge(target: string) {
    if (target === 'print') {
      return { label: 'Print PDF / PDF/X', icon: 'ti-printer', color: 'var(--accent)' };
    }
    if (target === 'ecopy') {
      return { label: 'Digital PDF', icon: 'ti-file-type-pdf', color: 'var(--info)' };
    }
    return { label: 'EPUB E-Book', icon: 'ti-book-2', color: 'var(--success)' };
  }

  async function handleOpenFile() {
    if (!uiStore.buildResult?.filepath) return;
    const ok = await openSystemFile(uiStore.buildResult.filepath);
    if (!ok) {
      uiStore.showToast('Could not open file automatically.', 'error');
    }
  }

  async function handleShowInFolder() {
    if (!uiStore.buildResult?.filepath) return;
    const ok = await showInFolder(uiStore.buildResult.filepath);
    if (!ok) {
      uiStore.showToast('Could not open folder in system file manager.', 'error');
    }
  }

  async function handleCopyPath() {
    if (!uiStore.buildResult?.filepath) return;
    try {
      await navigator.clipboard.writeText(uiStore.buildResult.filepath);
      copied = true;
      setTimeout(() => { copied = false; }, 2000);
      uiStore.showToast('File path copied to clipboard', 'success');
    } catch {
      uiStore.showToast('Failed to copy path to clipboard', 'error');
    }
  }
</script>

{#if uiStore.activeModal === 'build_complete' && uiStore.buildResult}
  {@const targetInfo = getTargetBadge(uiStore.buildResult.target)}
  <div class="modal-overlay" onclick={() => uiStore.closeModal()}>
    <div class="modal-content build-modal" onclick={(e) => e.stopPropagation()}>
      <div class="modal-header">
        <div class="modal-title-wrap">
          <span class="success-icon-badge">
            <i class="ti ti-circle-check"></i>
          </span>
          <div>
            <h3 class="modal-title">Publication Ready</h3>
            <span class="target-tag" style="color:{targetInfo.color}">
              <i class="ti {targetInfo.icon}"></i> {targetInfo.label}
            </span>
          </div>
        </div>
        <button class="btn-icon" onclick={() => uiStore.closeModal()} aria-label="Close">✕</button>
      </div>

      <div class="modal-body">
        <div class="file-card">
          <div class="file-icon-box">
            <i class="ti {targetInfo.icon}"></i>
          </div>
          <div class="file-meta">
            <div class="file-name" title={uiStore.buildResult.filename}>
              {uiStore.buildResult.filename}
            </div>
            <div class="file-sub">
              <span>{formatBytes(uiStore.buildResult.size_bytes)}</span>
              <span class="dot">•</span>
              <span class="saved-tag">Saved to disk</span>
            </div>
          </div>
        </div>

        <div class="path-section">
          <div class="path-label">
            <span>Saved Location</span>
            <button class="copy-btn" onclick={handleCopyPath} title="Copy path">
              <i class="ti {copied ? 'ti-check' : 'ti-copy'}"></i>
              <span>{copied ? 'Copied' : 'Copy'}</span>
            </button>
          </div>
          <div class="path-box" title={uiStore.buildResult.filepath}>
            <code>{uiStore.buildResult.filepath}</code>
          </div>
        </div>

        <div class="actions-row">
          <button class="btn btn-primary action-btn" onclick={handleOpenFile}>
            <i class="ti ti-external-link"></i>
            <span>Open Publication</span>
          </button>
          <button class="btn btn-secondary action-btn" onclick={handleShowInFolder}>
            <i class="ti ti-folder-open"></i>
            <span>Show in Folder</span>
          </button>
        </div>
      </div>
    </div>
  </div>
{/if}

<style>
  .build-modal {
    max-width: 520px;
    width: 92vw;
    border: 1px solid var(--border-color);
    background: var(--panel-bg);
    box-shadow: 0 16px 40px var(--shadow-color);
    border-radius: 12px;
    overflow: hidden;
  }

  .modal-title-wrap {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .success-icon-badge {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 36px;
    height: 36px;
    border-radius: 50%;
    background: rgba(74, 222, 128, 0.15);
    color: var(--success);
    font-size: 1.3rem;
  }

  .modal-title {
    font-size: 1.05rem;
    font-weight: 700;
    margin: 0;
    line-height: 1.2;
    color: var(--text-main);
  }

  .target-tag {
    font-size: 0.75rem;
    font-weight: 600;
    display: inline-flex;
    align-items: center;
    gap: 4px;
    margin-top: 2px;
  }

  .file-card {
    display: flex;
    align-items: center;
    gap: 14px;
    background: var(--card-bg);
    border: 1px solid var(--border-color);
    padding: 14px;
    border-radius: 8px;
    margin-bottom: 16px;
  }

  .file-icon-box {
    width: 44px;
    height: 44px;
    background: rgba(197, 160, 89, 0.12);
    border: 1px solid rgba(197, 160, 89, 0.25);
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.4rem;
    color: var(--accent);
    flex-shrink: 0;
  }

  .file-meta {
    min-width: 0;
    flex: 1;
  }

  .file-name {
    font-size: 0.92rem;
    font-weight: 600;
    color: var(--text-main);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .file-sub {
    font-size: 0.78rem;
    color: var(--text-muted);
    margin-top: 3px;
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .dot {
    opacity: 0.5;
  }

  .saved-tag {
    color: var(--success);
    font-weight: 500;
  }

  .path-section {
    margin-bottom: 20px;
  }

  .path-label {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 0.75rem;
    font-weight: 600;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 6px;
  }

  .copy-btn {
    background: transparent;
    border: none;
    color: var(--accent);
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 4px;
    font-size: 0.75rem;
    font-weight: 600;
    padding: 2px 6px;
    border-radius: 4px;
    transition: background 0.15s;
  }

  .copy-btn:hover {
    background: rgba(197, 160, 89, 0.12);
  }

  .path-box {
    background: var(--card-bg);
    border: 1px solid var(--border-color);
    border-radius: 6px;
    padding: 8px 10px;
    overflow-x: auto;
    white-space: nowrap;
    font-size: 0.78rem;
    color: var(--text-main);
  }

  .path-box code {
    font-family: monospace;
    user-select: all;
  }

  .actions-row {
    display: flex;
    gap: 10px;
  }

  .action-btn {
    flex: 1;
    padding: 10px 14px;
    font-size: 0.88rem;
    border-radius: 7px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    cursor: pointer;
  }
</style>
