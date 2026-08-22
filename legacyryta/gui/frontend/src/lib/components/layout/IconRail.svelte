<script lang="ts">
  import { uiStore, type RailPanelId } from '../../stores/uiStore.svelte';

  const items: { id: RailPanelId; icon: string; title: string }[] = [
    { id: 'meta', icon: 'ti-book', title: 'Book Properties' },
    { id: 'presets', icon: 'ti-palette', title: 'Design Presets' },
    { id: 'page', icon: 'ti-page-break', title: 'Page Setup' },
    { id: 'typography', icon: 'ti-typography', title: 'Typography & Colors' },
    { id: 'paragraphs', icon: 'ti-pilcrow', title: 'Paragraphs & Ornaments' },
    { id: 'prefix', icon: 'ti-list-numbers', title: 'Prefix Control' },
  ];
</script>

<nav class="rail">
  {#each items as item}
    <button
      class="rail-btn {uiStore.activeRailPanel === item.id ? 'active' : ''}"
      onclick={() => uiStore.toggleRailPanel(item.id)}
      title={item.title}
    >
      <i class="ti {item.icon}"></i>
    </button>
  {/each}
</nav>
