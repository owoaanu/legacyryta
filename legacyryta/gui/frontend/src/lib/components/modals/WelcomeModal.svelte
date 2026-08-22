<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore } from '../../stores/uiStore.svelte';
  import { parseManuscriptFile, importProject } from '../../stores/api';

  let manuscriptInput: HTMLInputElement;
  let projectInput: HTMLInputElement;
  let isDragging = $state(false);

  async function handleManuscriptFile(file: File) {
    uiStore.setLoading(true, 'Ingesting manuscript (.md / .docx)...');
    try {
      const parsedAst = await parseManuscriptFile(file);
      astStore.loadAST(parsedAst);
      uiStore.showToast(`Manuscript "${file.name}" imported successfully!`, 'success');
      astStore.closeWelcomeModal();
    } catch (err: any) {
      uiStore.showToast(err.message || 'Failed to parse file', 'error');
    } finally {
      uiStore.setLoading(false);
    }
  }

  async function handleProjectFile(file: File) {
    uiStore.setLoading(true, 'Importing project archive (.lrproj)...');
    try {
      const parsedAst = await importProject(file);
      astStore.loadAST(parsedAst);
      uiStore.showToast(`Project "${file.name}" loaded!`, 'success');
      astStore.closeWelcomeModal();
    } catch (err: any) {
      uiStore.showToast(err.message || 'Failed to import project', 'error');
    } finally {
      uiStore.setLoading(false);
    }
  }

  function handleDrop(e: DragEvent) {
    e.preventDefault();
    isDragging = false;
    const file = e.dataTransfer?.files?.[0];
    if (!file) return;

    if (file.name.endsWith('.lrproj')) {
      handleProjectFile(file);
    } else {
      handleManuscriptFile(file);
    }
  }
</script>

{#if astStore.showWelcomeModal}
  <div class="modal-overlay" onclick={() => astStore.closeWelcomeModal()}>
    <div class="modal-content welcome-modal" onclick={(e) => e.stopPropagation()}>
      <!-- Header -->
      <div class="modal-header" style="border-bottom:none; padding-bottom:0;">
        <div style="display:flex; align-items:center; gap:10px;">
          <div class="brand-badge">
            <i class="ti ti-book-2"></i>
          </div>
          <div>
            <h3 style="font-size:1.25rem; font-weight:800; color:var(--text-main); margin-bottom:2px;">
              Welcome to LegacyRyta Studio
            </h3>
            <p style="font-size:0.8rem; color:var(--text-muted); margin:0;">
              Professional Book Typesetting & Print-Ready Publishing
            </p>
          </div>
        </div>
        <button class="btn-icon" onclick={() => astStore.closeWelcomeModal()} title="Close & Start Editing">
          <i class="ti ti-x"></i>
        </button>
      </div>

      <!-- Main Options Grid -->
      <div class="welcome-grid">
        <!-- Option 1: Dropzone for Manuscript -->
        <div
          class="welcome-card dropzone-card {isDragging ? 'dragging' : ''}"
          ondragover={(e) => { e.preventDefault(); isDragging = true; }}
          ondragleave={() => isDragging = false}
          ondrop={handleDrop}
          onclick={() => manuscriptInput.click()}
        >
          <div class="card-icon-wrap upload-icon">
            <i class="ti ti-file-upload"></i>
          </div>
          <h4 class="card-title">Upload Manuscript</h4>
          <p class="card-desc">
            Import a Markdown (<code>.md</code>) or Word (<code>.docx</code>) file to automatically generate chapters, front matter, and format settings.
          </p>
          <button class="btn btn-primary" style="font-size:0.8rem; padding:6px 14px; margin-top:auto;">
            <i class="ti ti-upload"></i>
            <span>Select File (.md / .docx)</span>
          </button>
          <input
            type="file"
            bind:this={manuscriptInput}
            accept=".md,.markdown,.docx"
            style="display:none"
            onchange={(e) => {
              const file = (e.target as HTMLInputElement).files?.[0];
              if (file) handleManuscriptFile(file);
            }}
          />
        </div>

        <!-- Option 2: Start Blank -->
        <div class="welcome-card action-card" onclick={() => astStore.startWithBlank()}>
          <div class="card-icon-wrap blank-icon">
            <i class="ti ti-feather"></i>
          </div>
          <h4 class="card-title">Start Blank Manuscript</h4>
          <p class="card-desc">
            Begin with a clean slate: a single Chapter One and default typography ready for typing or block building.
          </p>
          <button class="btn btn-secondary" style="font-size:0.8rem; padding:6px 14px; margin-top:auto;">
            <i class="ti ti-plus"></i>
            <span>Blank Canvas</span>
          </button>
        </div>

        <!-- Option 3: Load Sample Template -->
        <div class="welcome-card action-card" onclick={() => astStore.startWithSample()}>
          <div class="card-icon-wrap sample-icon">
            <i class="ti ti-sparkles"></i>
          </div>
          <h4 class="card-title">Classic Sample Book</h4>
          <p class="card-desc">
            Explore a pre-populated book manuscript with Title Page, Chapter 1, drop caps, scene breaks, and ornaments.
          </p>
          <button class="btn btn-secondary" style="font-size:0.8rem; padding:6px 14px; margin-top:auto;">
            <i class="ti ti-book"></i>
            <span>Load Sample</span>
          </button>
        </div>

        <!-- Option 4: Open Project Archive -->
        <div class="welcome-card action-card" onclick={() => projectInput.click()}>
          <div class="card-icon-wrap project-icon">
            <i class="ti ti-folder"></i>
          </div>
          <h4 class="card-title">Open Project Archive</h4>
          <p class="card-desc">
            Resume from an existing <code>.lrproj</code> package containing your AST, styling presets, and image assets.
          </p>
          <button class="btn btn-secondary" style="font-size:0.8rem; padding:6px 14px; margin-top:auto;">
            <i class="ti ti-folder-open"></i>
            <span>Open .lrproj</span>
          </button>
          <input
            type="file"
            bind:this={projectInput}
            accept=".lrproj"
            style="display:none"
            onchange={(e) => {
              const file = (e.target as HTMLInputElement).files?.[0];
              if (file) handleProjectFile(file);
            }}
          />
        </div>
      </div>

      <!-- Footer with Template Downloads -->
      <div class="welcome-footer">
        <div style="display:flex; align-items:center; gap:8px; font-size:0.78rem; color:var(--text-muted);">
          <i class="ti ti-template" style="color:var(--accent);"></i>
          <span>Starter Templates:</span>
          <a href="/static/templates/sample_template.md" download class="template-link">Markdown (.md)</a>
          <span>•</span>
          <a href="/static/templates/sample_template.docx" download class="template-link">Word (.docx)</a>
        </div>

        <button class="btn btn-secondary" style="font-size:0.75rem;" onclick={() => astStore.closeWelcomeModal()}>
          Skip to Editor →
        </button>
      </div>
    </div>
  </div>
{/if}

<style>
  .welcome-modal {
    max-width: 780px;
    width: 92%;
    background: #111713;
    border: 1px solid rgba(197, 160, 89, 0.3);
    box-shadow: 0 16px 48px rgba(0, 0, 0, 0.6);
    display: flex;
    flex-direction: column;
    gap: 16px;
    padding: 24px;
  }

  .brand-badge {
    width: 36px;
    height: 36px;
    border-radius: 8px;
    background: rgba(197, 160, 89, 0.18);
    color: var(--accent);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.4rem;
  }

  .welcome-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 14px;
    margin-top: 4px;
  }

  .welcome-card {
    background: var(--card-bg);
    border: 1px solid var(--border-color);
    border-radius: 10px;
    padding: 18px 16px;
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    text-align: left;
    cursor: pointer;
    transition: all 0.18s ease;
  }

  .welcome-card:hover {
    border-color: var(--accent);
    background: var(--card-bg-hover);
    transform: translateY(-2px);
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.35);
  }

  .dropzone-card {
    border: 1.5px dashed rgba(197, 160, 89, 0.4);
    background: rgba(197, 160, 89, 0.04);
  }

  .dropzone-card.dragging {
    border-color: var(--accent);
    background: rgba(197, 160, 89, 0.12);
  }

  .card-icon-wrap {
    width: 38px;
    height: 38px;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.25rem;
    margin-bottom: 10px;
  }

  .upload-icon { background: rgba(197, 160, 89, 0.2); color: var(--accent); }
  .blank-icon { background: rgba(56, 189, 248, 0.15); color: #38bdf8; }
  .sample-icon { background: rgba(168, 85, 247, 0.15); color: #a855f7; }
  .project-icon { background: rgba(34, 197, 94, 0.15); color: #22c55e; }

  .card-title {
    font-size: 0.95rem;
    font-weight: 700;
    color: var(--text-main);
    margin-bottom: 4px;
  }

  .card-desc {
    font-size: 0.78rem;
    color: var(--text-muted);
    line-height: 1.45;
    margin-bottom: 14px;
  }

  .welcome-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-top: 14px;
    border-top: 1px solid var(--border-color);
  }

  .template-link {
    color: var(--accent);
    text-decoration: none;
    font-weight: 600;
  }

  .template-link:hover {
    text-decoration: underline;
  }
</style>
