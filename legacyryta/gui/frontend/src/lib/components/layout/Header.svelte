<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore, type CompileTarget } from '../../stores/uiStore.svelte';
  import { compileBook, exportProject, importProject, parseManuscriptFile } from '../../stores/api';

  let projectFileInput: HTMLInputElement;
  let manuscriptFileInput: HTMLInputElement;
  let isBuilding = $state(false);
  let toolsMenuOpen = $state(false);

  function toggleToolsMenu() {
    toolsMenuOpen = !toolsMenuOpen;
  }

  function closeToolsMenu() {
    toolsMenuOpen = false;
  }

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

  function openTool(modalId: any) {
    closeToolsMenu();
    uiStore.openModal(modalId);
  }
</script>

<header class="apple-header">
  <!-- LEADING (LEFT): Navigator toggle, Branding, Autosave, Quick Doc Actions -->
  <div class="header-leading">
    <button
      class="btn-icon-apple {uiStore.sidebarCollapsed ? '' : 'active'}"
      onclick={() => uiStore.toggleSidebar()}
      title="Toggle Outline Navigator (Ctrl+B)"
      aria-label="Toggle Outline Navigator"
    >
      <i class="ti ti-layout-sidebar"></i>
    </button>

    <div class="brand-badge">
      <div class="logo-mark">L</div>
      <div class="brand-text">
        <span class="brand-title">LegacyRyta</span>
        <span class="doc-title" title={astStore.ast.metadata.title || 'Untitled Manuscript'}>
          {astStore.ast.metadata.title || 'Untitled Manuscript'}
        </span>
      </div>
    </div>

    <div class="autosave-capsule" title={astStore.isDirty ? 'Unsaved changes pending autosave' : 'All changes saved'}>
      <span class="pulse-dot {astStore.isAutosaving ? 'saving' : (astStore.isDirty ? 'dirty' : '')}"></span>
      <span class="autosave-label">{astStore.autosaveStatusText}</span>
    </div>

    <div class="doc-actions-divider"></div>

    <button
      class="btn-apple-subtle"
      onclick={() => astStore.openWelcomeModal()}
      title="Start New Manuscript or Template"
    >
      <i class="ti ti-file-plus"></i>
      <span>New</span>
    </button>

    <button
      class="btn-apple-subtle"
      onclick={() => manuscriptFileInput.click()}
      title="Import Manuscript (.md or .docx)"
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
  </div>

  <!-- CENTER: Apple Segmented View Mode Switcher -->
  <div class="header-center">
    <div class="apple-segmented-control" role="tablist">
      <button
        class="apple-segmented-btn {uiStore.viewMode === 'editor' ? 'active' : ''}"
        role="tab"
        aria-selected={uiStore.viewMode === 'editor'}
        onclick={() => uiStore.setViewMode('editor')}
        title="Distraction-Free Editor View"
      >
        <i class="ti ti-edit"></i>
        <span>Editor</span>
      </button>

      <button
        class="apple-segmented-btn {uiStore.viewMode === 'split' ? 'active' : ''}"
        role="tab"
        aria-selected={uiStore.viewMode === 'split'}
        onclick={() => uiStore.setViewMode('split')}
        title="Split View (Editor & Live Preview)"
      >
        <i class="ti ti-layout-columns"></i>
        <span>Split</span>
      </button>

      <button
        class="apple-segmented-btn {uiStore.viewMode === 'corkboard' ? 'active' : ''}"
        role="tab"
        aria-selected={uiStore.viewMode === 'corkboard'}
        onclick={() => uiStore.setViewMode('corkboard')}
        title="Corkboard Index Cards View"
      >
        <i class="ti ti-layout-board"></i>
        <span>Corkboard</span>
      </button>

      <button
        class="apple-segmented-btn {uiStore.viewMode === 'preview' ? 'active' : ''}"
        role="tab"
        aria-selected={uiStore.viewMode === 'preview'}
        onclick={() => uiStore.setViewMode('preview')}
        title="Full Typeset Page Preview"
      >
        <i class="ti ti-eye"></i>
        <span>Preview</span>
      </button>
    </div>
  </div>

  <!-- TRAILING (RIGHT): Quick controls, Tools popover, Inspector toggle, Build CTA -->
  <div class="header-trailing">
    <!-- Command Palette (⌘K) -->
    <button
      class="btn-icon-apple"
      onclick={() => uiStore.toggleCommandPalette()}
      title="Command Palette (Ctrl+K)"
      aria-label="Command Palette"
    >
      <i class="ti ti-command"></i>
    </button>

    <!-- Undo & Redo -->
    <div class="undo-redo-group">
      <button
        class="btn-icon-apple btn-sm-icon"
        onclick={() => astStore.undo()}
        disabled={!astStore.canUndo}
        style:opacity={astStore.canUndo ? '1' : '0.35'}
        title="Undo (Ctrl+Z)"
        aria-label="Undo"
      >
        <i class="ti ti-arrow-back"></i>
      </button>
      <button
        class="btn-icon-apple btn-sm-icon"
        onclick={() => astStore.redo()}
        disabled={!astStore.canRedo}
        style:opacity={astStore.canRedo ? '1' : '0.35'}
        title="Redo (Ctrl+Y)"
        aria-label="Redo"
      >
        <i class="ti ti-arrow-forward"></i>
      </button>
    </div>

    <!-- Theme Switcher -->
    <button
      class="btn-icon-apple"
      onclick={() => uiStore.toggleTheme()}
      title="Toggle Theme"
      aria-label="Toggle Theme"
    >
      <i class="ti ti-{uiStore.theme === 'dark' ? 'moon' : 'sun'}"></i>
    </button>

    <!-- Unified "Tools" Popover Menu -->
    <div class="tools-menu-wrapper">
      <button
        class="btn-apple-menu {toolsMenuOpen ? 'active' : ''}"
        onclick={toggleToolsMenu}
        title="Tools & Publishing Utilities"
        aria-haspopup="true"
        aria-expanded={toolsMenuOpen}
      >
        <i class="ti ti-grid-dots"></i>
        <span>Tools</span>
        <i class="ti ti-chevron-down" style="font-size:0.65rem; opacity:0.7;"></i>
      </button>

      {#if toolsMenuOpen}
        <!-- Backdrop to close on click-outside -->
        <div class="popover-backdrop" onclick={closeToolsMenu}></div>

        <div class="tools-popover-card">
          <div class="popover-section">
            <div class="popover-section-label">Audit & Quality</div>
            <button class="popover-item" onclick={() => openTool('preflight')}>
              <i class="ti ti-shield-check icon-green"></i>
              <div class="popover-item-text">
                <span class="item-name">Preflight Compliance</span>
                <span class="item-desc">Amazon KDP & IngramSpark audit</span>
              </div>
            </button>
            <button class="popover-item" onclick={() => openTool('house_style')}>
              <i class="ti ti-spellcheck icon-gold"></i>
              <div class="popover-item-text">
                <span class="item-name">House Style Checker</span>
                <span class="item-desc">Editorial consistency verification</span>
              </div>
            </button>
          </div>

          <div class="popover-section">
            <div class="popover-section-label">Preview & Reader Sim</div>
            <button class="popover-item" onclick={() => openTool('reader_simulator')}>
              <i class="ti ti-device-tablet icon-blue"></i>
              <div class="popover-item-text">
                <span class="item-name">Device Simulator</span>
                <span class="item-desc">Kindle, iPad & Phone viewport</span>
              </div>
            </button>
            <button class="popover-item" onclick={() => openTool('analytics')}>
              <i class="ti ti-chart-dots icon-blue"></i>
              <div class="popover-item-text">
                <span class="item-name">Reading Analytics</span>
                <span class="item-desc">Pacing, readability & stats</span>
              </div>
            </button>
          </div>

          <div class="popover-section">
            <div class="popover-section-label">Publishing & Assets</div>
            <button class="popover-item" onclick={() => openTool('cover_studio')}>
              <i class="ti ti-book-2 icon-purple"></i>
              <div class="popover-item-text">
                <span class="item-name">Wrap Cover Studio</span>
                <span class="item-desc">Spine & wrap jacket calculator</span>
              </div>
            </button>
            <button class="popover-item" onclick={() => openTool('distribution')}>
              <i class="ti ti-package icon-purple"></i>
              <div class="popover-item-text">
                <span class="item-name">1-Click Distribution</span>
                <span class="item-desc">Print-ready submission package</span>
              </div>
            </button>
          </div>

          <div class="popover-section">
            <div class="popover-section-label">Authoring Aids</div>
            <button class="popover-item" onclick={() => openTool('ai')}>
              <i class="ti ti-sparkles icon-gold"></i>
              <div class="popover-item-text">
                <span class="item-name">AI Narrative Outliner</span>
                <span class="item-desc">Beat sheet & chapter generator</span>
              </div>
            </button>
            <button class="popover-item" onclick={() => openTool('snapshots')}>
              <i class="ti ti-history"></i>
              <div class="popover-item-text">
                <span class="item-name">Version Snapshots</span>
                <span class="item-desc">Revision history & restore</span>
              </div>
            </button>
            <button class="popover-item" onclick={() => { closeToolsMenu(); uiStore.toggleCollaboration(); }}>
              <i class="ti ti-users"></i>
              <div class="popover-item-text">
                <span class="item-name">Collaboration Hub</span>
                <span class="item-desc">Co-author presence & review</span>
              </div>
            </button>
          </div>

          <div class="popover-section footer-section">
            <button class="popover-sub-item" onclick={() => openTool('preferences')}>
              <i class="ti ti-settings"></i> Preferences
            </button>
            <button class="popover-sub-item" onclick={() => openTool('guide')}>
              <i class="ti ti-help-circle"></i> Guide
            </button>
            <button class="popover-sub-item" onclick={() => { closeToolsMenu(); handleExport(); }}>
              <i class="ti ti-download"></i> Export Project
            </button>
            <button class="popover-sub-item" onclick={() => { closeToolsMenu(); projectFileInput.click(); }}>
              <i class="ti ti-upload"></i> Import Project
            </button>
            <input type="file" bind:this={projectFileInput} accept=".lrproj" style="display:none" onchange={handleProjectImport} />
          </div>
        </div>
      {/if}
    </div>

    <!-- Inspector Toggle Button (⌘I) -->
    <button
      class="btn-apple-inspector {uiStore.inspectorOpen ? 'active' : ''}"
      onclick={() => uiStore.toggleInspector()}
      title="Toggle Format Inspector (Ctrl+I)"
      aria-label="Toggle Format Inspector"
    >
      <i class="ti ti-layout-sidebar-right-collapse"></i>
      <span>Inspector</span>
    </button>

    <!-- Consolidated Primary Build / Export Button with Target Selector -->
    <div class="build-composite-group">
      <select
        class="build-target-select"
        value={uiStore.compileTarget}
        onchange={(e) => uiStore.setCompileTarget((e.target as HTMLSelectElement).value as CompileTarget)}
        title="Document Output Target"
        aria-label="Compilation Target"
      >
        <option value="print">Print (PDF/X)</option>
        <option value="ecopy">Digital (PDF)</option>
        <option value="epub">E-Book (EPUB)</option>
      </select>

      <button
        class="btn-apple-primary"
        onclick={handleBuild}
        disabled={isBuilding}
        title="Compile and download manuscript"
      >
        {#if isBuilding}
          <div class="apple-spinner-sm"></div>
          <span>Building...</span>
        {:else if uiStore.compileTarget === 'epub'}
          <i class="ti ti-book-2"></i>
          <span>Build EPUB</span>
        {:else}
          <i class="ti ti-file-type-pdf"></i>
          <span>Build PDF</span>
        {/if}
      </button>
    </div>

    <!-- Focus Mode -->
    <button
      class="btn-icon-apple btn-focus {uiStore.focusMode ? 'active' : ''}"
      onclick={() => uiStore.toggleFocusMode()}
      title="Distraction-Free Focus Mode"
      aria-label="Distraction-Free Focus Mode"
    >
      <i class="ti ti-maximize"></i>
    </button>
  </div>
</header>

<style>
  .apple-header {
    position: relative;
    background: var(--panel-bg);
    backdrop-filter: blur(20px);
    border-bottom: 1px solid var(--border-color);
    padding: 0 14px;
    height: 48px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    z-index: 100;
    user-select: none;
  }

  .header-leading,
  .header-center,
  .header-trailing {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .header-center {
    flex: 1;
    justify-content: center;
  }

  /* Branding & Emblem */
  .brand-badge {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .logo-mark {
    background: linear-gradient(135deg, var(--accent) 0%, #d6b679 100%);
    color: #0f1b14;
    font-weight: 800;
    font-size: 0.95rem;
    width: 24px;
    height: 24px;
    border-radius: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 2px 6px rgba(197, 160, 89, 0.3);
  }

  .brand-text {
    display: flex;
    align-items: baseline;
    gap: 6px;
  }

  .brand-title {
    font-size: 0.84rem;
    font-weight: 700;
    color: var(--text-main);
    letter-spacing: -0.01em;
  }

  .doc-title {
    font-size: 0.76rem;
    color: var(--text-muted);
    max-width: 140px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    opacity: 0.85;
  }

  /* Autosave Capsule */
  .autosave-capsule {
    display: flex;
    align-items: center;
    gap: 5px;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid var(--border-color);
    padding: 2px 7px;
    border-radius: 12px;
  }

  .autosave-label {
    font-size: 0.68rem;
    color: var(--text-muted);
  }

  .pulse-dot {
    width: 5px;
    height: 5px;
    border-radius: 50%;
    background-color: var(--success);
    box-shadow: 0 0 5px var(--success);
  }

  .pulse-dot.saving {
    background-color: var(--accent);
    box-shadow: 0 0 5px var(--accent);
    animation: pulse 1s infinite alternate;
  }

  .pulse-dot.dirty {
    background-color: #eab308;
    box-shadow: 0 0 5px #eab308;
  }

  @keyframes pulse {
    0% { opacity: 0.4; }
    100% { opacity: 1; }
  }

  .doc-actions-divider {
    width: 1px;
    height: 16px;
    background: var(--border-color);
    margin: 0 2px;
  }

  /* Apple Segmented Control (Center) */
  .apple-segmented-control {
    display: flex;
    background: rgba(0, 0, 0, 0.2);
    border: 1px solid var(--border-color);
    border-radius: 8px;
    padding: 2px;
    gap: 2px;
  }

  .apple-segmented-btn {
    display: flex;
    align-items: center;
    gap: 5px;
    padding: 4px 10px;
    border-radius: 6px;
    border: none;
    background: transparent;
    color: var(--text-muted);
    font-size: 0.74rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.12s ease;
  }

  .apple-segmented-btn:hover {
    color: var(--text-main);
  }

  .apple-segmented-btn.active {
    background: var(--card-bg);
    color: var(--text-main);
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.2);
    font-weight: 600;
  }

  /* Buttons & Icons */
  .btn-icon-apple {
    width: 28px;
    height: 28px;
    border-radius: 6px;
    border: none;
    background: transparent;
    color: var(--text-muted);
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.12s ease;
    font-size: 0.95rem;
  }

  .btn-icon-apple:hover {
    background: rgba(255, 255, 255, 0.08);
    color: var(--text-main);
  }

  .btn-icon-apple.active {
    background: rgba(197, 160, 89, 0.15);
    color: var(--accent);
  }

  .btn-sm-icon {
    width: 24px;
    height: 24px;
    font-size: 0.85rem;
  }

  .undo-redo-group {
    display: flex;
    align-items: center;
    gap: 1px;
    background: rgba(0, 0, 0, 0.12);
    border: 1px solid var(--border-color);
    border-radius: 6px;
    padding: 1px;
  }

  .btn-apple-subtle {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 4px 8px;
    border-radius: 6px;
    border: none;
    background: transparent;
    color: var(--text-muted);
    font-size: 0.74rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.12s ease;
  }

  .btn-apple-subtle:hover {
    background: rgba(255, 255, 255, 0.08);
    color: var(--text-main);
  }

  .btn-apple-menu {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 4px 9px;
    border-radius: 6px;
    border: 1px solid var(--border-color);
    background: rgba(255, 255, 255, 0.04);
    color: var(--text-main);
    font-size: 0.74rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.12s ease;
  }

  .btn-apple-menu:hover,
  .btn-apple-menu.active {
    background: rgba(255, 255, 255, 0.09);
    border-color: rgba(214, 199, 177, 0.25);
  }

  .btn-apple-inspector {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 4px 9px;
    border-radius: 6px;
    border: 1px solid var(--border-color);
    background: rgba(255, 255, 255, 0.04);
    color: var(--text-muted);
    font-size: 0.74rem;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.12s ease;
  }

  .btn-apple-inspector:hover {
    color: var(--text-main);
    background: rgba(255, 255, 255, 0.08);
  }

  .btn-apple-inspector.active {
    background: rgba(197, 160, 89, 0.15);
    border-color: rgba(197, 160, 89, 0.35);
    color: var(--accent);
    font-weight: 600;
  }

  /* Consolidated Build Pill */
  .build-composite-group {
    display: flex;
    align-items: center;
    border: 1px solid rgba(111, 191, 115, 0.35);
    border-radius: 7px;
    background: #143521;
    overflow: hidden;
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.2);
  }

  .build-target-select {
    background: transparent;
    border: none;
    border-right: 1px solid rgba(111, 191, 115, 0.3);
    color: #ede6da;
    font-size: 0.72rem;
    padding: 4px 6px;
    outline: none;
    cursor: pointer;
    font-weight: 500;
  }

  .build-target-select option {
    background: var(--card-bg);
    color: var(--text-main);
  }

  .btn-apple-primary {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 4px 10px;
    border: none;
    background: transparent;
    color: #ede6da;
    font-size: 0.76rem;
    font-weight: 600;
    cursor: pointer;
    transition: background 0.12s ease;
  }

  .btn-apple-primary:hover:not(:disabled) {
    background: rgba(255, 255, 255, 0.1);
  }

  .btn-apple-primary:disabled {
    opacity: 0.65;
    cursor: not-allowed;
  }

  .apple-spinner-sm {
    width: 12px;
    height: 12px;
    border: 2px solid rgba(255, 255, 255, 0.2);
    border-top-color: #ede6da;
    border-radius: 50%;
    animation: spin 0.7s linear infinite;
  }

  @keyframes spin {
    to { transform: rotate(360deg); }
  }

  /* Tools Popover Menu Card */
  .tools-menu-wrapper {
    position: relative;
  }

  .btn-apple-menu.active {
    position: relative;
    z-index: 125;
  }

  .popover-backdrop {
    position: fixed;
    inset: 0;
    z-index: 110;
    background: transparent;
  }

  .tools-popover-card {
    position: absolute;
    top: calc(100% + 6px);
    right: 0;
    width: 275px;
    background: var(--panel-bg);
    backdrop-filter: blur(24px);
    border: 1px solid var(--border-color);
    border-radius: 12px;
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.65), 0 2px 8px rgba(0, 0, 0, 0.4);
    padding: 6px;
    display: flex;
    flex-direction: column;
    gap: 6px;
    z-index: 120;
    animation: popoverFade 0.14s cubic-bezier(0.16, 1, 0.3, 1);
  }

  @keyframes popoverFade {
    from {
      opacity: 0;
      transform: translateY(-6px) scale(0.98);
    }
    to {
      opacity: 1;
      transform: translateY(0) scale(1);
    }
  }

  .popover-section {
    display: flex;
    flex-direction: column;
    gap: 2px;
    border-bottom: 1px solid var(--border-color);
    padding-bottom: 5px;
  }

  .popover-section:last-of-type {
    border-bottom: none;
    padding-bottom: 0;
  }

  .popover-section-label {
    font-size: 0.62rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--text-deep-muted);
    padding: 4px 8px 2px 8px;
  }

  .popover-item {
    display: flex;
    align-items: center;
    gap: 9px;
    padding: 5px 8px;
    border-radius: 6px;
    border: none;
    background: transparent;
    color: var(--text-main);
    cursor: pointer;
    text-align: left;
    transition: background 0.1s ease;
    width: 100%;
  }

  .popover-item:hover {
    background: rgba(255, 255, 255, 0.07);
  }

  .popover-item i {
    font-size: 1rem;
    flex-shrink: 0;
  }

  .popover-item-text {
    display: flex;
    flex-direction: column;
  }

  .item-name {
    font-size: 0.74rem;
    font-weight: 500;
    color: var(--text-main);
  }

  .item-desc {
    font-size: 0.65rem;
    color: var(--text-muted);
  }

  .footer-section {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 3px;
    padding-top: 4px;
  }

  .popover-sub-item {
    display: flex;
    align-items: center;
    gap: 5px;
    padding: 5px 7px;
    border-radius: 5px;
    border: none;
    background: rgba(255, 255, 255, 0.03);
    color: var(--text-muted);
    font-size: 0.7rem;
    cursor: pointer;
    transition: all 0.1s;
  }

  .popover-sub-item:hover {
    color: var(--text-main);
    background: rgba(255, 255, 255, 0.08);
  }

  .icon-green { color: var(--success); }
  .icon-gold { color: var(--accent); }
  .icon-blue { color: #60a5fa; }
  .icon-purple { color: #c084fc; }
</style>
