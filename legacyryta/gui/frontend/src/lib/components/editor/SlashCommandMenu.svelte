<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';

  interface Props {
    visible: boolean;
    query: string;
    targetBlockIndex: number;
    top: number;
    left: number;
    onSelect: (blockType: string, extra?: any) => void;
    onClose: () => void;
  }

  let { visible, query, targetBlockIndex, top, left, onSelect, onClose }: Props = $props();

  let selectedIndex = $state(0);

  const commandItems = [
    { type: 'paragraph', icon: 'ti-paragraph', label: 'Paragraph', desc: 'Standard narrative body text' },
    { type: 'heading', level: 1, icon: 'ti-h-1', label: 'Heading 1', desc: 'Major chapter section header' },
    { type: 'heading', level: 2, icon: 'ti-h-2', label: 'Heading 2', desc: 'Subheading or scene title' },
    { type: 'heading', level: 3, icon: 'ti-h-3', label: 'Heading 3', desc: 'Small subsection title' },
    { type: 'quote', icon: 'ti-quote', label: 'Blockquote', desc: 'Inspirational quote or epigraph' },
    { type: 'callout', icon: 'ti-bulb', label: 'Callout Box', desc: 'Highlighted note, tip, or warning box' },
    { type: 'scene_break', icon: 'ti-asterisk', label: 'Scene Break', desc: 'Asterism (⁂) or decorative flourish' },
    { type: 'image', icon: 'ti-photo', label: 'Image & Figure', desc: 'Illustration or photograph with caption' },
    { type: 'page_break', icon: 'ti-scissors', label: 'Page Break', desc: 'Force text onto the next page sheet' },
    { type: 'comment', icon: 'ti-message-circle', label: 'Editorial Comment', desc: 'Internal author or editor note' },
  ];

  let filteredItems = $derived(
    commandItems.filter(item =>
      item.label.toLowerCase().includes(query.toLowerCase()) ||
      item.desc.toLowerCase().includes(query.toLowerCase()) ||
      item.type.toLowerCase().includes(query.toLowerCase())
    )
  );

  $effect(() => {
    if (selectedIndex >= filteredItems.length) {
      selectedIndex = Math.max(0, filteredItems.length - 1);
    }
  });

  export function handleKey(e: KeyboardEvent): boolean {
    if (!visible) return false;

    if (e.key === 'ArrowDown') {
      e.preventDefault();
      selectedIndex = (selectedIndex + 1) % filteredItems.length;
      return true;
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      selectedIndex = (selectedIndex - 1 + filteredItems.length) % filteredItems.length;
      return true;
    } else if (e.key === 'Enter') {
      e.preventDefault();
      if (filteredItems[selectedIndex]) {
        const item = filteredItems[selectedIndex];
        onSelect(item.type, { level: (item as any).level });
      }
      return true;
    } else if (e.key === 'Escape') {
      e.preventDefault();
      onClose();
      return true;
    }
    return false;
  }
</script>

{#if visible && filteredItems.length > 0}
  <div
    class="slash-menu-overlay"
    style:top="{top}px"
    style:left="{left}px"
    onmousedown={(e) => e.preventDefault()}
  >
    <div class="slash-header">
      <span>INSERT BLOCK</span>
      {#if query}
        <span style="color:var(--accent);">"{query}"</span>
      {/if}
    </div>

    <div class="slash-list">
      {#each filteredItems as item, idx}
        <div
          class="slash-item {idx === selectedIndex ? 'active' : ''}"
          onclick={() => onSelect(item.type, { level: (item as any).level })}
          onmouseenter={() => selectedIndex = idx}
        >
          <div class="slash-icon">
            <i class="ti {item.icon}"></i>
          </div>
          <div class="slash-text">
            <div class="slash-label">{item.label}</div>
            <div class="slash-desc">{item.desc}</div>
          </div>
        </div>
      {/each}
    </div>
  </div>
{/if}

<style>
  .slash-menu-overlay {
    position: fixed;
    z-index: 120;
    width: 280px;
    max-height: 320px;
    background: #151e18;
    border: 1px solid rgba(197, 160, 89, 0.4);
    box-shadow: 0 10px 32px rgba(0, 0, 0, 0.6);
    border-radius: 8px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    animation: popIn 0.12s ease-out;
  }

  @keyframes popIn {
    from { opacity: 0; transform: scale(0.96) translateY(-4px); }
    to { opacity: 1; transform: scale(1) translateY(0); }
  }

  .slash-header {
    padding: 6px 10px;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.5px;
    color: var(--text-muted);
    background: rgba(0, 0, 0, 0.25);
    border-bottom: 1px solid var(--border-color);
    display: flex;
    justify-content: space-between;
  }

  .slash-list {
    overflow-y: auto;
    padding: 4px;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .slash-item {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 6px 8px;
    border-radius: 5px;
    cursor: pointer;
    transition: all 0.1s ease;
  }

  .slash-item:hover,
  .slash-item.active {
    background: rgba(197, 160, 89, 0.15);
  }

  .slash-icon {
    width: 26px;
    height: 26px;
    border-radius: 4px;
    background: rgba(255, 255, 255, 0.05);
    color: var(--accent);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.95rem;
  }

  .slash-item.active .slash-icon {
    background: var(--accent);
    color: #111;
  }

  .slash-text {
    flex: 1;
    display: flex;
    flex-direction: column;
  }

  .slash-label {
    font-size: 0.82rem;
    font-weight: 600;
    color: var(--text-main);
  }

  .slash-desc {
    font-size: 0.7rem;
    color: var(--text-muted);
  }
</style>
