<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';

  interface Character {
    id: string;
    name: string;
    role: string;
    notes: string;
  }

  interface LocationLore {
    id: string;
    name: string;
    desc: string;
  }

  let activeTab = $state<'characters' | 'world' | 'scratchpad'>('characters');

  let characters = $state<Character[]>([
    { id: '1', name: 'Protagonist', role: 'Main Lead', notes: 'Determined, seeking the truth behind the ancient manuscript.' },
    { id: '2', name: 'Mentor', role: 'Guide', notes: 'Wise scholar with knowledge of typographic secrets.' }
  ]);

  let locations = $state<LocationLore[]>([
    { id: '1', name: 'The Royal Scriptorium', desc: 'Grand archive housing the oldest print scrolls.' },
    { id: '2', name: 'The Whispering Spire', desc: 'A secluded tower where the guild master writes.' }
  ]);

  let scratchpadNote = $state(
    '### Chapter Scene Goals\n- Reveal the lost chapter mystery\n- Build tension before the third scene break\n- Key dialogue: "The typography speaks before the words are read."'
  );

  function addCharacter() {
    characters.push({
      id: Date.now().toString(),
      name: 'New Character',
      role: 'Supporting',
      notes: 'Character background...'
    });
  }

  function deleteCharacter(idx: number) {
    characters.splice(idx, 1);
  }

  function addLocation() {
    locations.push({
      id: Date.now().toString(),
      name: 'New Location',
      desc: 'Location description...'
    });
  }

  function deleteLocation(idx: number) {
    locations.splice(idx, 1);
  }
</script>

<aside class="story-bible-drawer">
  <!-- Header & Tabs -->
  <div class="bible-header">
    <div style="display:flex; align-items:center; gap:6px;">
      <i class="ti ti-notebook" style="color:var(--accent); font-size:1.1rem;"></i>
      <span style="font-size:0.85rem; font-weight:700; color:var(--text-main);">Story Bible</span>
    </div>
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
      class="bible-tab-btn {activeTab === 'scratchpad' ? 'active' : ''}"
      onclick={() => activeTab = 'scratchpad'}
    >
      <i class="ti ti-notes"></i>
      <span>Scratchpad</span>
    </button>
  </div>

  <!-- Body Content -->
  <div class="bible-body">
    {#if activeTab === 'characters'}
      <div class="tab-pane">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
          <span style="font-size:0.72rem; color:var(--text-muted); font-weight:600; text-transform:uppercase;">Characters & Roles</span>
          <button class="btn btn-secondary btn-xs" onclick={addCharacter}>
            <i class="ti ti-plus"></i>
            <span>Add</span>
          </button>
        </div>

        <div class="cards-list">
          {#each characters as char, idx}
            <div class="bible-card">
              <div style="display:flex; justify-content:space-between; align-items:center; gap:6px;">
                <input
                  type="text"
                  class="bible-card-title"
                  bind:value={char.name}
                  placeholder="Character Name"
                />
                <button class="btn-icon-xs" onclick={() => deleteCharacter(idx)} title="Delete">
                  <i class="ti ti-trash"></i>
                </button>
              </div>
              <input
                type="text"
                class="bible-card-sub"
                bind:value={char.role}
                placeholder="Role / Archetype"
              />
              <textarea
                class="bible-card-notes"
                rows="2"
                bind:value={char.notes}
                placeholder="Background & traits..."
              ></textarea>
            </div>
          {/each}
        </div>
      </div>

    {:else if activeTab === 'world'}
      <div class="tab-pane">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
          <span style="font-size:0.72rem; color:var(--text-muted); font-weight:600; text-transform:uppercase;">Locations & Lore</span>
          <button class="btn btn-secondary btn-xs" onclick={addLocation}>
            <i class="ti ti-plus"></i>
            <span>Add</span>
          </button>
        </div>

        <div class="cards-list">
          {#each locations as loc, idx}
            <div class="bible-card">
              <div style="display:flex; justify-content:space-between; align-items:center; gap:6px;">
                <input
                  type="text"
                  class="bible-card-title"
                  bind:value={loc.name}
                  placeholder="Location Name"
                />
                <button class="btn-icon-xs" onclick={() => deleteLocation(idx)} title="Delete">
                  <i class="ti ti-trash"></i>
                </button>
              </div>
              <textarea
                class="bible-card-notes"
                rows="2"
                bind:value={loc.desc}
                placeholder="Description & lore..."
              ></textarea>
            </div>
          {/each}
        </div>
      </div>

    {:else if activeTab === 'scratchpad'}
      <div class="tab-pane" style="height:100%; display:flex; flex-direction:column;">
        <span style="font-size:0.72rem; color:var(--text-muted); font-weight:600; text-transform:uppercase; margin-bottom:6px;">
          Chapter Scratchpad & Ideas
        </span>
        <textarea
          class="scratchpad-textarea"
          bind:value={scratchpadNote}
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
