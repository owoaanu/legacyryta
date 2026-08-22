<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore, type CompileTarget, type ViewMode } from '../../stores/uiStore.svelte';
  import { compileBook, exportProject, importProject, parseManuscriptFile } from '../../stores/api';

  let projectFileInput: HTMLInputElement;
  let manuscriptFileInput: HTMLInputElement;
  let isBuilding = $state(false);

  async function handleBuild() {
    isBuilding = true;
    uiStore.setLoading(true, `Compiling ${uiStore.compileTarget.toUpperCase()}...`);
    try {
      const blob = await compileBook(astStore.ast, uiStore.compileTarget);
      const ext = uiStore.compileTarget === 'epub' ? 'epub' : 'pdf';
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${astStore.ast.metadata.title || 'book'}_${uiStore.compileTarget}.${ext}`;
      a.click();
      URL.revokeObjectURL(url);
      uiStore.showToast(`${uiStore.compileTarget.toUpperCase()} generated successfully!`, 'success');
    } catch (err: any) {
      uiStore.showToast(err.message || 'Build failed', 'error');
    } finally {
      isBuilding = false;
      uiStore.setLoading(false);
    }
  }

  async function handleExport() {
    try {
      const blob = await exportProject(astStore.ast);
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${astStore.ast.metadata.title || 'project'}.lrproj`;
      a.click();
      URL.revokeObjectURL(url);
      uiStore.showToast('Project exported as .lrproj', 'success');
    } catch (err: any) {
      uiStore.showToast('Export failed', 'error');
    }
  }

  async function handleProjectImport(event: Event) {
    const target = event.target as HTMLInputElement;
    const file = target.files?.[0];
    if (!file) return;
    uiStore.setLoading(true, 'Importing project archive...');
    try {
      const newAst = await importProject(file);
      astStore.loadAST(newAst);
      uiStore.showToast('Project imported successfully!', 'success');
    } catch (err: any) {
      uiStore.showToast(err.message || 'Import failed', 'error');
    } finally {
      target.value = '';
      uiStore.setLoading(false);
    }
  }

  async function handleManuscriptParse(event: Event) {
    const target = event.target as HTMLInputElement;
    const file = target.files?.[0];
    if (!file) return;
    uiStore.setLoading(true, 'Ingesting manuscript (.md / .docx)...');
    try {
      const parsedAst = await parseManuscriptFile(file);
      astStore.loadAST(parsedAst);
      uiStore.showToast(`Manuscript "${file.name}" parsed successfully!`, 'success');
    } catch (err: any) {
      uiStore.showToast(err.message || 'Failed to parse manuscript', 'error');
    } finally {
      target.value = '';
      uiStore.setLoading(false);
    }
  }
</script>

<header>
  <div class="brand">
    <button class="btn-icon" onclick={() => uiStore.toggleSidebar()} title="Toggle Sidebar">
      <i class="ti ti-menu-2"></i>
    </button>
    <div class="logo-mark">L</div>
    <div class="brand-title">LegacyRyta Studio</div>
    <div class="autosave-pill">
      <span class="pulse-dot {astStore.isAutosaving ? 'saving' : ''}"></span>
      <span>{astStore.isAutosaving ? 'Saving...' : 'Saved'}</span>
    </div>
  </div>

  <!-- Center View Mode & Target Selectors -->
  <div style="display:flex; align-items:center; gap:12px;">
    <!-- View Mode Toggle -->
    <div class="view-mode-toggle">
      <button
        class="view-mode-btn {uiStore.viewMode === 'editor' ? 'active' : ''}"
        onclick={() => uiStore.setViewMode('editor')}
        title="Editor Only View"
      >
        <i class="ti ti-pencil"></i>
        <span>Editor</span>
      </button>
      <button
        class="view-mode-btn {uiStore.viewMode === 'split' ? 'active' : ''}"
        onclick={() => uiStore.setViewMode('split')}
        title="Split Screen View"
      >
        <i class="ti ti-layout-columns"></i>
        <span>Split</span>
      </button>
      <button
        class="view-mode-btn {uiStore.viewMode === 'preview' ? 'active' : ''}"
        onclick={() => uiStore.setViewMode('preview')}
        title="Live Page Preview"
      >
        <i class="ti ti-eye"></i>
        <span>Preview</span>
      </button>
    </div>

    <!-- Compile Target Select -->
    <div style="display:flex; align-items:center; gap:6px;">
      <span style="font-size:0.75rem; color:var(--text-muted); text-transform:uppercase;">Target:</span>
      <select
        class="select"
        style="width:130px; padding:3px 8px; font-size:0.78rem;"
        value={uiStore.compileTarget}
        onchange={(e) => uiStore.setCompileTarget((e.target as HTMLSelectElement).value as CompileTarget)}
      >
        <option value="print">Print (PDF/X)</option>
        <option value="ecopy">E-Copy (PDF)</option>
        <option value="epub">E-Book (EPUB)</option>
      </select>
    </div>
  </div>

  <!-- Right Actions -->
  <div class="header-actions">
    <!-- New / Start Fresh -->
    <button
      class="btn btn-secondary"
      onclick={() => astStore.openWelcomeModal()}
      title="Start New Manuscript or Upload"
    >
      <i class="ti ti-file-plus"></i>
      <span>New Book</span>
    </button>

    <!-- Ingest Manuscript File -->
    <button
      class="btn btn-secondary"
      onclick={() => manuscriptFileInput.click()}
      title="Upload Manuscript (.md or .docx)"
    >
      <i class="ti ti-file-upload"></i>
      <span>Import</span>
    </button>
    <input
      type="file"
      bind:this={manuscriptFileInput}
      accept=".md,.markdown,.docx"
      style="display:none"
      onchange={handleManuscriptParse}
    />

    <button class="btn-icon" onclick={() => uiStore.toggleCommandPalette()} title="Command Palette (Ctrl+K)">
      <i class="ti ti-command"></i>
    </button>

    <button class="btn-icon" onclick={() => uiStore.toggleTheme()} title="Toggle Theme">
      <i class="ti ti-{uiStore.theme === 'dark' ? 'moon' : 'sun'}"></i>
    </button>

    <button
      class="btn-icon"
      onclick={() => astStore.undo()}
      disabled={!astStore.canUndo}
      style:opacity={astStore.canUndo ? '1' : '0.4'}
      title="Undo (Ctrl+Z)"
    >
      <i class="ti ti-arrow-back"></i>
    </button>

    <button
      class="btn-icon"
      onclick={() => astStore.redo()}
      disabled={!astStore.canRedo}
      style:opacity={astStore.canRedo ? '1' : '0.4'}
      title="Redo (Ctrl+Y)"
    >
      <i class="ti ti-arrow-forward"></i>
    </button>

    <button class="btn-icon" onclick={() => uiStore.toggleFocusMode()} title="Distraction-Free Focus Mode">
      <i class="ti ti-maximize"></i>
    </button>

    <button class="btn-icon" onclick={() => uiStore.openModal('preflight')} title="POD Preflight Compliance Audit">
      <i class="ti ti-shield-check"></i>
    </button>

    <button class="btn-icon" onclick={() => uiStore.openModal('snapshots')} title="Manuscript Snapshots">
      <i class="ti ti-history"></i>
    </button>

    <button class="btn-icon" onclick={() => uiStore.openModal('preferences')} title="Preferences & Fonts">
      <i class="ti ti-settings"></i>
    </button>

    <button class="btn-icon" onclick={() => uiStore.openModal('guide')} title="Manuscript Formatting Guide">
      <i class="ti ti-help-circle"></i>
    </button>

    <button class="btn btn-secondary" onclick={handleExport} title="Export .lrproj Project">
      <i class="ti ti-download"></i>
      <span>Export</span>
    </button>

    <button class="btn btn-secondary" onclick={() => projectFileInput.click()} title="Import .lrproj Project">
      <i class="ti ti-upload"></i>
      <span>Project</span>
    </button>
    <input type="file" bind:this={projectFileInput} accept=".lrproj" style="display:none" onchange={handleProjectImport} />

    <!-- Dynamic Build Button -->
    <button class="btn btn-success" onclick={handleBuild} disabled={isBuilding}>
      {#if uiStore.compileTarget === 'epub'}
        <i class="ti ti-book-2"></i>
        <span>{isBuilding ? 'Building EPUB...' : 'Build EPUB'}</span>
      {:else}
        <i class="ti ti-file-type-pdf"></i>
        <span>{isBuilding ? 'Building PDF...' : 'Build PDF'}</span>
      {/if}
    </button>
  </div>
</header>

<style>
  .view-mode-toggle {
    display: flex;
    background: rgba(0, 0, 0, 0.2);
    border: 1px solid var(--border-color);
    border-radius: 6px;
    padding: 2px;
    gap: 2px;
  }

  .view-mode-btn {
    display: flex;
    align-items: center;
    gap: 4px;
    padding: 3px 8px;
    border-radius: 4px;
    border: none;
    background: transparent;
    color: var(--text-muted);
    font-size: 0.75rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.12s;
  }

  .view-mode-btn:hover {
    color: var(--text-main);
  }

  .view-mode-btn.active {
    background: rgba(197, 160, 89, 0.2);
    color: var(--accent);
    font-weight: 600;
  }
</style>
