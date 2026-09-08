<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore } from '../../stores/uiStore.svelte';
  import { generateAIOutline } from '../../stores/api';

  let premise = $state('');
  let genre = $state('Fiction');
  let chapterCount = $state(5);
  let loading = $state(false);
  let generatedOutline = $state<any>(null);

  const genres = [
    'Fiction',
    'Fantasy',
    'Sci-Fi',
    'Mystery & Detective',
    'Thriller & Suspense',
    'Romance',
    'Historical Fiction',
    'Literary Fiction',
    'Horror',
    'Memoir / Non-Fiction',
  ];

  async function handleGenerate() {
    if (!premise.trim()) {
      uiStore.showToast('Please enter a story premise or hook', 'error');
      return;
    }

    loading = true;
    try {
      const res = await generateAIOutline(
        premise,
        genre,
        chapterCount,
        astStore.ast.story_bible
      );
      generatedOutline = res.chapters || [];
      uiStore.showToast('Narrative outline generated!', 'success');
    } catch (err: any) {
      uiStore.showToast(err.message || 'Failed to generate outline', 'error');
    } finally {
      loading = false;
    }
  }

  function handleApply() {
    if (!generatedOutline || generatedOutline.length === 0) return;
    astStore.applyOutlineChapters(generatedOutline);
    uiStore.showToast(`${generatedOutline.length} chapters created from outline`, 'success');
    uiStore.closeModal();
  }
</script>

{#if uiStore.activeModal === 'ai'}
  <div class="modal-overlay" onclick={() => uiStore.closeModal()}>
    <div class="modal-content outliner-modal" onclick={(e) => e.stopPropagation()}>
      <div class="modal-header">
        <div style="display:flex; align-items:center; gap:8px;">
          <i class="ti ti-sparkles" style="color:var(--accent); font-size:1.2rem;"></i>
          <span style="font-weight:700;">AI Narrative & Chapter Outliner</span>
        </div>
        <button class="btn-icon" onclick={() => uiStore.closeModal()}>✕</button>
      </div>

      <div class="modal-body">
        {#if !generatedOutline}
          <!-- Configuration Form -->
          <div class="outliner-form">
            <div class="form-group">
              <label for="premise-input" class="form-label">
                Story Premise / Core Conflict
              </label>
              <textarea
                id="premise-input"
                class="form-textarea"
                rows="3"
                placeholder="E.g., An archivist discovers that the oldest book in the library writes new pages overnight, describing crimes hours before they occur..."
                bind:value={premise}
              ></textarea>
            </div>

            <div class="form-row">
              <div class="form-group" style="flex:1;">
                <label for="genre-select" class="form-label">Genre</label>
                <select id="genre-select" class="form-select" bind:value={genre}>
                  {#each genres as g}
                    <option value={g}>{g}</option>
                  {/each}
                </select>
              </div>

              <div class="form-group" style="width:140px;">
                <label for="count-input" class="form-label">Chapter Count</label>
                <input
                  id="count-input"
                  type="number"
                  min="3"
                  max="20"
                  class="form-input"
                  bind:value={chapterCount}
                />
              </div>
            </div>

            <!-- Story Bible context badge -->
            {#if astStore.ast.story_bible.characters.length > 0 || astStore.ast.story_bible.locations.length > 0}
              <div class="bible-context-badge">
                <i class="ti ti-bookmarks"></i>
                <span>Injecting Story Bible context ({astStore.ast.story_bible.characters.length} characters, {astStore.ast.story_bible.locations.length} locations)</span>
              </div>
            {/if}

            <div style="margin-top:16px; display:flex; justify-content:flex-end;">
              <button class="btn btn-primary" onclick={handleGenerate} disabled={loading}>
                <i class="ti ti-wand {loading ? 'ti-spin' : ''}"></i>
                <span>{loading ? 'Designing Story Architecture...' : 'Generate Chapter Outline'}</span>
              </button>
            </div>
          </div>
        {:else}
          <!-- Generated Outline Review -->
          <div class="outline-results">
            <div class="results-header">
              <div style="font-size:0.85rem; color:var(--text-muted);">
                Generated <strong>{generatedOutline.length}</strong> chapters for <em>{genre}</em>
              </div>
              <button class="btn btn-secondary btn-xs" onclick={() => generatedOutline = null}>
                <i class="ti ti-adjustments"></i> Modify Premise
              </button>
            </div>

            <div class="chapters-deck">
              {#each generatedOutline as ch, idx}
                <div class="chapter-card">
                  <div class="chapter-card-header">
                    <span class="chapter-badge">Chapter {ch.chapter_number || idx + 1}</span>
                    <span class="chapter-title">{ch.title}</span>
                    {#if ch.subtitle}
                      <span class="chapter-beat">({ch.subtitle})</span>
                    {/if}
                  </div>

                  <p class="chapter-synopsis">{ch.synopsis}</p>

                  <div class="chapter-meta-footer">
                    {#if ch.pov}
                      <span class="meta-tag"><i class="ti ti-user"></i> POV: {ch.pov}</span>
                    {/if}
                    {#if ch.dramatic_question}
                      <span class="meta-tag question-tag"><i class="ti ti-help"></i> {ch.dramatic_question}</span>
                    {/if}
                  </div>
                </div>
              {/each}
            </div>
          </div>
        {/if}
      </div>

      <div class="modal-footer">
        {#if generatedOutline}
          <button class="btn btn-secondary" onclick={() => generatedOutline = null}>
            Back
          </button>
          <button class="btn btn-primary" onclick={handleApply}>
            <i class="ti ti-circle-plus"></i>
            <span>Apply to Manuscript (Create {generatedOutline.length} Chapters)</span>
          </button>
        {:else}
          <button class="btn btn-secondary" onclick={() => uiStore.closeModal()}>
            Cancel
          </button>
        {/if}
      </div>
    </div>
  </div>
{/if}

<style>
  .outliner-modal {
    max-width: 720px;
    width: 90vw;
    max-height: 85vh;
    display: flex;
    flex-direction: column;
  }

  .outliner-form {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .form-group {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .form-row {
    display: flex;
    gap: 12px;
  }

  .form-label {
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    color: var(--text-muted);
  }

  .form-textarea {
    background: var(--bg-surface, rgba(0, 0, 0, 0.25));
    border: 1px solid var(--border-color);
    border-radius: 6px;
    color: var(--text-main);
    padding: 10px 12px;
    font-size: 0.88rem;
    line-height: 1.5;
    outline: none;
    resize: vertical;
  }

  .form-textarea:focus, .form-input:focus, .form-select:focus {
    border-color: var(--accent);
  }

  .form-select, .form-input {
    background: var(--bg-surface, rgba(0, 0, 0, 0.25));
    border: 1px solid var(--border-color);
    border-radius: 6px;
    color: var(--text-main);
    padding: 8px 10px;
    font-size: 0.85rem;
    outline: none;
  }

  .bible-context-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 0.74rem;
    color: var(--accent);
    background: rgba(197, 160, 89, 0.08);
    border: 1px solid rgba(197, 160, 89, 0.2);
    padding: 6px 10px;
    border-radius: 4px;
  }

  .results-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
  }

  .chapters-deck {
    display: flex;
    flex-direction: column;
    gap: 10px;
    max-height: 52vh;
    overflow-y: auto;
    padding-right: 4px;
  }

  .chapter-card {
    background: var(--bg-surface-elevated, rgba(255, 255, 255, 0.03));
    border: 1px solid var(--border-color);
    border-radius: 6px;
    padding: 12px 14px;
  }

  .chapter-card-header {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 6px;
  }

  .chapter-badge {
    font-size: 0.68rem;
    font-weight: 700;
    text-transform: uppercase;
    color: var(--accent);
    background: rgba(197, 160, 89, 0.12);
    padding: 2px 6px;
    border-radius: 4px;
  }

  .chapter-title {
    font-size: 0.92rem;
    font-weight: 700;
    color: var(--text-main);
  }

  .chapter-beat {
    font-size: 0.78rem;
    font-style: italic;
    color: var(--text-muted);
  }

  .chapter-synopsis {
    font-size: 0.82rem;
    line-height: 1.5;
    color: var(--text-muted);
    margin: 0 0 8px 0;
  }

  .chapter-meta-footer {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }

  .meta-tag {
    font-size: 0.7rem;
    padding: 2px 6px;
    border-radius: 4px;
    background: rgba(255, 255, 255, 0.05);
    color: var(--text-muted);
    display: inline-flex;
    align-items: center;
    gap: 4px;
  }

  .question-tag {
    color: var(--accent);
    background: rgba(197, 160, 89, 0.08);
  }

  .modal-footer {
    display: flex;
    justify-content: flex-end;
    gap: 8px;
    padding-top: 14px;
    border-top: 1px solid var(--border-color);
    margin-top: 14px;
  }
</style>
