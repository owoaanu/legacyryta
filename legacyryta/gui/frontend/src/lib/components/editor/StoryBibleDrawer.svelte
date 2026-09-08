<script lang="ts">
  import { onMount } from 'svelte';
  import { astStore } from '../../stores/astStore.svelte';
  import type { CharacterEntry, LocationEntry, PlotThreadEntry } from '../../types';

  let activeTab = $state<'characters' | 'world' | 'plots' | 'scratchpad'>('characters');

  onMount(() => {
    astStore.ensureStoryBible();
  });

  let bible = $derived(astStore.ast.story_bible || {
    characters: [],
    locations: [],
    plot_threads: [],
    scratchpad: ''
  });

  let characters = $derived(bible.characters || []);
  let locations = $derived(bible.locations || []);
  let plotThreads = $derived(bible.plot_threads || []);
  let scratchpad = $derived(bible.scratchpad || '');
</script>

<aside class="story-bible-drawer">
  <!-- Header & Tabs -->
  <div class="bible-header">
    <div style="display:flex; align-items:center; gap:6px;">
      <i class="ti ti-notebook" style="color:var(--accent); font-size:1.1rem;"></i>
      <span style="font-size:0.85rem; font-weight:700; color:var(--text-main);">Story Bible</span>
    </div>
    <span style="font-size:0.68rem; color:var(--text-muted); background:rgba(214,199,177,0.06); padding:2px 6px; border-radius:10px;">Persistent</span>
  </div>

  <div class="bible-tabs">
    <button
      class="bible-tab-btn {activeTab === 'characters' ? 'active' : ''}"
      onclick={() => activeTab = 'characters'}
    >
      <i class="ti ti-users"></i>
      <span>Cast ({characters.length})</span>
    </button>
    <button
      class="bible-tab-btn {activeTab === 'world' ? 'active' : ''}"
      onclick={() => activeTab = 'world'}
    >
      <i class="ti ti-world"></i>
      <span>World ({locations.length})</span>
    </button>
    <button
      class="bible-tab-btn {activeTab === 'plots' ? 'active' : ''}"
      onclick={() => activeTab = 'plots'}
    >
      <i class="ti ti-git-branch"></i>
      <span>Plots ({plotThreads.length})</span>
    </button>
    <button
      class="bible-tab-btn {activeTab === 'scratchpad' ? 'active' : ''}"
      onclick={() => activeTab = 'scratchpad'}
    >
      <i class="ti ti-notes"></i>
      <span>Notes</span>
    </button>
  </div>

  <!-- Body Content -->
  <div class="bible-body">
    {#if activeTab === 'characters'}
      <div class="tab-pane">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
          <span style="font-size:0.72rem; color:var(--text-muted); font-weight:600; text-transform:uppercase;">Characters & Roles</span>
          <button class="btn btn-secondary btn-xs" onclick={() => astStore.addCharacter()}>
            <i class="ti ti-plus"></i>
            <span>Add</span>
          </button>
        </div>

        <div class="cards-list">
          {#each characters as char (char.id)}
            <div class="bible-card">
              <div style="display:flex; justify-content:space-between; align-items:center; gap:6px;">
                <input
                  type="text"
                  class="bible-card-title"
                  value={char.name}
                  oninput={(e) => astStore.updateCharacter(char.id, { name: (e.target as HTMLInputElement).value })}
                  placeholder="Character Name"
                />
                <button class="btn-icon-xs" onclick={() => astStore.deleteCharacter(char.id)} title="Delete">
                  <i class="ti ti-trash"></i>
                </button>
              </div>
              <input
                type="text"
                class="bible-card-sub"
                value={char.role || ''}
                oninput={(e) => astStore.updateCharacter(char.id, { role: (e.target as HTMLInputElement).value })}
                placeholder="Role / Archetype"
              />
              <textarea
                class="bible-card-notes"
                rows="2"
                value={char.notes || ''}
                oninput={(e) => astStore.updateCharacter(char.id, { notes: (e.target as HTMLTextAreaElement).value })}
                placeholder="Background & traits..."
              ></textarea>
            </div>
          {/each}
          {#if characters.length === 0}
            <div style="text-align:center; padding:20px; font-size:0.78rem; color:var(--text-muted);">
              No characters yet. Click + Add to start your cast bible.
            </div>
          {/if}
        </div>
      </div>

    {:else if activeTab === 'world'}
      <div class="tab-pane">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
          <span style="font-size:0.72rem; color:var(--text-muted); font-weight:600; text-transform:uppercase;">Locations & Lore</span>
          <button class="btn btn-secondary btn-xs" onclick={() => astStore.addLocation()}>
            <i class="ti ti-plus"></i>
            <span>Add</span>
          </button>
        </div>

        <div class="cards-list">
          {#each locations as loc (loc.id)}
            <div class="bible-card">
              <div style="display:flex; justify-content:space-between; align-items:center; gap:6px;">
                <input
                  type="text"
                  class="bible-card-title"
                  value={loc.name}
                  oninput={(e) => astStore.updateLocation(loc.id, { name: (e.target as HTMLInputElement).value })}
                  placeholder="Location Name"
                />
                <button class="btn-icon-xs" onclick={() => astStore.deleteLocation(loc.id)} title="Delete">
                  <i class="ti ti-trash"></i>
                </button>
              </div>
              <textarea
                class="bible-card-notes"
                rows="2"
                value={loc.desc || ''}
                oninput={(e) => astStore.updateLocation(loc.id, { desc: (e.target as HTMLTextAreaElement).value })}
                placeholder="Description & lore..."
              ></textarea>
            </div>
          {/each}
          {#if locations.length === 0}
            <div style="text-align:center; padding:20px; font-size:0.78rem; color:var(--text-muted);">
              No world locations yet. Click + Add to track settings and lore.
            </div>
          {/if}
        </div>
      </div>

    {:else if activeTab === 'plots'}
      <div class="tab-pane">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
          <span style="font-size:0.72rem; color:var(--text-muted); font-weight:600; text-transform:uppercase;">Plot Threads</span>
          <button class="btn btn-secondary btn-xs" onclick={() => astStore.addPlotThread()}>
            <i class="ti ti-plus"></i>
            <span>Add</span>
          </button>
        </div>

        <div class="cards-list">
          {#each plotThreads as thread (thread.id)}
            <div class="bible-card">
              <div style="display:flex; justify-content:space-between; align-items:center; gap:6px;">
                <input
                  type="text"
                  class="bible-card-title"
                  value={thread.title}
                  oninput={(e) => astStore.updatePlotThread(thread.id, { title: (e.target as HTMLInputElement).value })}
                  placeholder="Plot Thread Title"
                />
                <button class="btn-icon-xs" onclick={() => astStore.deletePlotThread(thread.id)} title="Delete">
                  <i class="ti ti-trash"></i>
                </button>
              </div>
              <div style="display:flex; align-items:center; gap:6px; margin:4px 0;">
                <select
                  class="select"
                  style="font-size:0.7rem; padding:2px 4px; height:24px;"
                  value={thread.status || 'active'}
                  onchange={(e) => astStore.updatePlotThread(thread.id, { status: (e.target as HTMLSelectElement).value })}
                >
                  <option value="active">🟢 Active</option>
                  <option value="resolved">🔵 Resolved</option>
                  <option value="abandoned">⚪ Abandoned</option>
                </select>
              </div>
              <textarea
                class="bible-card-notes"
                rows="2"
                value={thread.notes || ''}
                oninput={(e) => astStore.updatePlotThread(thread.id, { notes: (e.target as HTMLTextAreaElement).value })}
                placeholder="Key plot beats and resolution notes..."
              ></textarea>
            </div>
          {/each}
          {#if plotThreads.length === 0}
            <div style="text-align:center; padding:20px; font-size:0.78rem; color:var(--text-muted);">
              No plot threads yet. Track character arcs, mysteries, and subplots here.
            </div>
          {/if}
        </div>
      </div>

    {:else if activeTab === 'scratchpad'}
      <div class="tab-pane" style="height:100%; display:flex; flex-direction:column;">
        <span style="font-size:0.72rem; color:var(--text-muted); font-weight:600; text-transform:uppercase; margin-bottom:6px;">
          Chapter Scratchpad & Ideas
        </span>
        <textarea
          class="scratchpad-textarea"
          value={scratchpad}
          oninput={(e) => astStore.updateScratchpad((e.target as HTMLTextAreaElement).value)}
          placeholder="Freeform thoughts, dialogue snippets, scene checklists..."
        ></textarea>
      </div>
    {/if}
  </div>
</aside>

<style>
  .story-bible-drawer {
    width: 280px;
    background: #121914;
    border-left: 1px solid var(--border-color);
    display: flex;
    flex-direction: column;
    height: 100%;
    z-index: 12;
    animation: slideInRight 0.15s ease-out;
  }

  @keyframes slideInRight {
    from { transform: translateX(20px); opacity: 0; }
    to { transform: translateX(0); opacity: 1; }
  }

  .bible-header {
    padding: 10px 14px;
    border-bottom: 1px solid var(--border-color);
  }

  .bible-tabs {
    display: flex;
    border-bottom: 1px solid var(--border-color);
    background: rgba(0, 0, 0, 0.15);
  }

  .bible-tab-btn {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 4px;
    padding: 7px 4px;
    border: none;
    border-bottom: 2px solid transparent;
    background: transparent;
    color: var(--text-muted);
    font-size: 0.72rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.12s ease;
  }

  .bible-tab-btn:hover {
    color: var(--text-main);
  }

  .bible-tab-btn.active {
    color: var(--accent);
    border-bottom-color: var(--accent);
    background: rgba(197, 160, 89, 0.08);
  }

  .bible-body {
    flex: 1;
    overflow-y: auto;
    padding: 12px;
  }

  .tab-pane {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .cards-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }

  .bible-card {
    background: var(--card-bg);
    border: 1px solid var(--border-color);
    border-radius: 6px;
    padding: 8px 10px;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .bible-card-title {
    background: transparent;
    border: none;
    font-weight: 700;
    font-size: 0.82rem;
    color: var(--text-main);
    outline: none;
    flex: 1;
  }

  .bible-card-sub {
    background: transparent;
    border: none;
    font-size: 0.72rem;
    color: var(--accent);
    outline: none;
  }

  .bible-card-notes {
    background: rgba(0, 0, 0, 0.2);
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 4px;
    padding: 4px 6px;
    font-size: 0.75rem;
    color: var(--text-muted);
    outline: none;
    resize: vertical;
  }

  .scratchpad-textarea {
    flex: 1;
    width: 100%;
    min-height: 250px;
    background: rgba(0, 0, 0, 0.2);
    border: 1px solid var(--border-color);
    border-radius: 6px;
    padding: 10px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    line-height: 1.5;
    color: var(--text-main);
    outline: none;
    resize: none;
  }

  .btn-xs {
    padding: 2px 6px;
    font-size: 0.7rem;
    display: flex;
    align-items: center;
    gap: 4px;
  }

  .btn-icon-xs {
    background: transparent;
    border: none;
    color: var(--text-muted);
    cursor: pointer;
    padding: 2px;
  }

  .btn-icon-xs:hover {
    color: var(--danger);
  }
</style>
