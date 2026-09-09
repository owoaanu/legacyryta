<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore } from '../../stores/uiStore.svelte';
  import { compileAndSaveBook } from '../../stores/api';

  let query = $state('');
  let selectedIndex = $state(0);

  let commands = $derived.by(() => {
    const list: { id: string; title: string; category: string; icon: string; action: () => void }[] = [];

    // General Actions
    list.push({
      id: 'build-pdf',
      title: 'Build Print PDF',
      category: 'Build',
      icon: 'ti-file-type-pdf',
      action: async () => {
        uiStore.setLoading(true, 'Compiling Print PDF...');
        try {
          const res = await compileAndSaveBook(astStore.ast, 'print');
          uiStore.openBuildCompleteModal(res);
          uiStore.showToast('Print PDF compiled successfully!', 'success');
        } catch (err: any) {
          uiStore.showToast(err.message || 'Build failed', 'error');
        } finally {
          uiStore.setLoading(false);
        }
      }
    });

    list.push({
      id: 'preflight',
      title: 'Run POD Preflight Audit',
      category: 'Audit',
      icon: 'ti-shield-check',
      action: () => uiStore.openModal('preflight')
    });

    list.push({
      id: 'house-style',
      title: 'Check House Style & Consistency',
      category: 'Audit',
      icon: 'ti-spellcheck',
      action: () => uiStore.openModal('house_style')
    });

    list.push({
      id: 'cover-studio',
      title: 'Open POD Wrap-Around Cover Studio (FEAT-012)',
      category: 'Design',
      icon: 'ti-book-2',
      action: () => uiStore.openModal('cover_studio')
    });

    list.push({
      id: 'distribution-packager',
      title: '1-Click POD Submission Packager & Audit (FEAT-015)',
      category: 'Distribution',
      icon: 'ti-package',
      action: () => uiStore.openModal('distribution')
    });

    list.push({
      id: 'collaboration-hub',
      title: 'Toggle Real-Time Collaboration & Presence Hub (FEAT-011)',
      category: 'Collaboration',
      icon: 'ti-users',
      action: () => uiStore.toggleCollaboration()
    });

    list.push({
      id: 'corkboard-view',
      title: 'Open Corkboard & Index Card Outline',
      category: 'View',
      icon: 'ti-layout-board',
      action: () => uiStore.setViewMode('corkboard')
    });

    list.push({
      id: 'reader-simulator',
      title: 'Simulate E-Reader (Kindle / iPad / Kobo / Phone)',
      category: 'View',
      icon: 'ti-device-tablet',
      action: () => uiStore.openModal('reader_simulator')
    });

    list.push({
      id: 'analytics',
      title: 'View Manuscript Reading Analytics & Readability',
      category: 'Analytics',
      icon: 'ti-chart-dots',
      action: () => uiStore.openModal('analytics')
    });

    list.push({
      id: 'ai-outliner',
      title: 'AI Narrative & Chapter Outliner',
      category: 'AI',
      icon: 'ti-sparkles',
      action: () => uiStore.openModal('ai')
    });

    list.push({
      id: 'snapshots',
      title: 'Manuscript Snapshots & Versioning',
      category: 'History',
      icon: 'ti-history',
      action: () => uiStore.openModal('snapshots')
    });

    list.push({
      id: 'theme',
      title: 'Toggle Dark / Light Theme',
      category: 'View',
      icon: 'ti-sun',
      action: () => uiStore.toggleTheme()
    });

    // Preset switches
    ['classic', 'christian', 'inspirational', 'modern', 'academic'].forEach(p => {
      list.push({
        id: `preset-${p}`,
        title: `Switch Theme to ${p.charAt(0).toUpperCase() + p.slice(1)}`,
        category: 'Preset',
        icon: 'ti-palette',
        action: () => astStore.applyPreset(p)
      });
    });

    // Chapter Jumps
    astStore.ast.chapters.forEach((ch, idx) => {
      list.push({
        id: `chapter-${idx}`,
        title: `Jump to: ${ch.title || 'Untitled'}`,
        category: 'Navigation',
        icon: 'ti-book',
        action: () => {
          astStore.activeChapterIndex = idx;
          astStore.activeBlockIndex = null;
        }
      });
    });

    if (!query) return list;
    return list.filter(c =>
      c.title.toLowerCase().includes(query.toLowerCase()) ||
      c.category.toLowerCase().includes(query.toLowerCase())
    );
  });

  function handleKeydown(e: KeyboardEvent) {
    if (e.key === 'Escape') {
      uiStore.commandPaletteOpen = false;
    } else if (e.key === 'ArrowDown') {
      e.preventDefault();
      selectedIndex = (selectedIndex + 1) % Math.max(1, commands.length);
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      selectedIndex = (selectedIndex - 1 + commands.length) % Math.max(1, commands.length);
    } else if (e.key === 'Enter') {
      e.preventDefault();
      const cmd = commands[selectedIndex];
      if (cmd) {
        cmd.action();
        uiStore.commandPaletteOpen = false;
      }
    }
  }
</script>

<svelte:window onkeydown={(e) => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
    e.preventDefault();
    uiStore.toggleCommandPalette();
  }
}} />

{#if uiStore.commandPaletteOpen}
  <div class="command-overlay" onclick={() => uiStore.commandPaletteOpen = false}>
    <div class="command-modal" onclick={(e) => e.stopPropagation()}>
      <div class="command-input-wrap">
        <i class="ti ti-search" style="color:var(--text-muted);"></i>
        <input
          type="text"
          class="command-input"
          placeholder="Type a command or search chapters (Ctrl+K)..."
          bind:value={query}
          onkeydown={handleKeydown}
          autofocus
        />
        <span style="font-size:0.7rem; color:var(--text-deep-muted); border:1px solid var(--border-color); padding:2px 6px; border-radius:4px;">ESC</span>
      </div>

      <ul class="command-list">
        {#each commands as cmd, idx}
          <li
            class="command-item {selectedIndex === idx ? 'active' : ''}"
            onclick={() => { cmd.action(); uiStore.commandPaletteOpen = false; }}
            onmouseenter={() => selectedIndex = idx}
          >
            <i class="ti {cmd.icon}"></i>
            <span style="flex:1;">{cmd.title}</span>
            <span style="font-size:0.68rem; color:var(--text-deep-muted); text-transform:uppercase;">{cmd.category}</span>
          </li>
        {:else}
          <li style="padding:16px; text-align:center; color:var(--text-muted); font-size:0.85rem;">
            No matching commands found.
          </li>
        {/each}
      </ul>
    </div>
  </div>
{/if}
