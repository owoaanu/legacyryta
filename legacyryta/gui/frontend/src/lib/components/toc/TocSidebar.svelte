<script lang="ts">
  import { astStore } from '../../stores/astStore.svelte';
  import { uiStore } from '../../stores/uiStore.svelte';
  import type { SectionType, Chapter } from '../../types';

  const frontMatterTypes: SectionType[] = [
    'half_title', 'title_page', 'copyright', 'dedication', 'epigraph',
    'foreword', 'preface', 'acknowledgements', 'toc', 'introduction'
  ];
  const backMatterTypes: SectionType[] = [
    'appendix', 'bibliography', 'references', 'glossary', 'index',
    'about_author', 'other_books', 'colophon'
  ];

  let frontMatter = $derived(
    astStore.ast.chapters
      .map((ch, idx) => ({ ch, idx }))
      .filter(({ ch }) => frontMatterTypes.includes(ch.section_type))
  );

  let bodyMatter = $derived(
    astStore.ast.chapters
      .map((ch, idx) => ({ ch, idx }))
      .filter(({ ch }) => !frontMatterTypes.includes(ch.section_type) && !backMatterTypes.includes(ch.section_type))
  );

  let backMatter = $derived(
    astStore.ast.chapters
      .map((ch, idx) => ({ ch, idx }))
      .filter(({ ch }) => backMatterTypes.includes(ch.section_type))
  );

  function moveInGroup(group: { ch: Chapter; idx: number }[], groupPos: number, direction: -1 | 1) {
    const targetPos = groupPos + direction;
    if (targetPos < 0 || targetPos >= group.length) return;
    const currentGlobalIdx = group[groupPos].idx;
    const targetGlobalIdx = group[targetPos].idx;
    astStore.swapChapters(currentGlobalIdx, targetGlobalIdx);
  }
</script>

{#if !uiStore.sidebarCollapsed}
  <aside class="toc-sidebar" aria-label="Manuscript Navigator">
    <div class="toc-header">
      <div class="toc-title-group">
        <i class="ti ti-layout-sidebar" style="color:var(--accent); font-size:0.95rem;"></i>
        <span>Outline</span>
      </div>
      <div class="toc-header-actions">
        <button
          class="btn-icon-apple"
          onclick={() => uiStore.openModal('ai')}
          title="AI Narrative & Chapter Outliner"
          aria-label="AI Outliner"
        >
          <i class="ti ti-sparkles" style="color:var(--accent);"></i>
        </button>
        <button
          class="btn-icon-apple"
          onclick={() => astStore.addChapter('New Chapter', 'chapter')}
          title="Add Chapter (+)"
          aria-label="Add Chapter"
        >
          <i class="ti ti-plus"></i>
        </button>
      </div>
    </div>

    <div class="toc-list-container">
      <!-- Front Matter Group -->
      <div class="toc-group">
        <div class="toc-group-title">
          <span>Front Matter <span class="count-pill">{frontMatter.length}</span></span>
          <button
            class="btn-add-group"
            onclick={() => astStore.addChapter('Preface', 'preface')}
            title="Add Front Matter Section"
          >
            <i class="ti ti-plus"></i>
          </button>
        </div>
        {#if frontMatter.length > 0}
          <ul class="toc-group-list">
            {#each frontMatter as { ch, idx }, gIdx}
              <li
                class="toc-item {astStore.activeChapterIndex === idx ? 'active' : ''}"
                onclick={() => astStore.selectChapter(idx)}
              >
                <div class="num-badge front">{ch.title ? ch.title.charAt(0).toUpperCase() : 'F'}</div>
                <div class="title-wrap" title={ch.title || 'Untitled'}>
                  {ch.title || 'Untitled'}
                </div>
                <div class="toc-row-actions" onclick={(e) => e.stopPropagation()}>
                  <button
                    class="btn-row-action"
                    disabled={gIdx === 0}
                    style:opacity={gIdx === 0 ? '0.2' : '1'}
                    onclick={() => moveInGroup(frontMatter, gIdx, -1)}
                    title="Move Up"
                  >
                    <i class="ti ti-chevron-up"></i>
                  </button>
                  <button
                    class="btn-row-action"
                    disabled={gIdx === frontMatter.length - 1}
                    style:opacity={gIdx === frontMatter.length - 1 ? '0.2' : '1'}
                    onclick={() => moveInGroup(frontMatter, gIdx, 1)}
                    title="Move Down"
                  >
                    <i class="ti ti-chevron-down"></i>
                  </button>
                  <button
                    class="btn-row-action delete-action"
                    onclick={() => astStore.removeChapter(idx)}
                    title="Delete Section"
                  >
                    <i class="ti ti-trash"></i>
                  </button>
                </div>
              </li>
            {/each}
          </ul>
        {/if}
      </div>

      <!-- Body Chapters Group -->
      <div class="toc-group">
        <div class="toc-group-title">
          <span>Body Chapters <span class="count-pill">{bodyMatter.length}</span></span>
          <button
            class="btn-add-group"
            onclick={() => astStore.addChapter('Chapter', 'chapter')}
            title="Add Body Chapter"
          >
            <i class="ti ti-plus"></i>
          </button>
        </div>
        {#if bodyMatter.length > 0}
          <ul class="toc-group-list">
            {#each bodyMatter as { ch, idx }, gIdx}
              <li
                class="toc-item {astStore.activeChapterIndex === idx ? 'active' : ''}"
                onclick={() => astStore.selectChapter(idx)}
              >
                <div class="num-badge body">{gIdx + 1}</div>
                <div class="title-wrap" title={ch.title || 'Untitled Chapter'}>
                  {ch.title || 'Untitled Chapter'}
                </div>
                <div class="toc-row-actions" onclick={(e) => e.stopPropagation()}>
                  <button
                    class="btn-row-action"
                    disabled={gIdx === 0}
                    style:opacity={gIdx === 0 ? '0.2' : '1'}
                    onclick={() => moveInGroup(bodyMatter, gIdx, -1)}
                    title="Move Up"
                  >
                    <i class="ti ti-chevron-up"></i>
                  </button>
                  <button
                    class="btn-row-action"
                    disabled={gIdx === bodyMatter.length - 1}
                    style:opacity={gIdx === bodyMatter.length - 1 ? '0.2' : '1'}
                    onclick={() => moveInGroup(bodyMatter, gIdx, 1)}
                    title="Move Down"
                  >
                    <i class="ti ti-chevron-down"></i>
                  </button>
                  <button
                    class="btn-row-action delete-action"
                    onclick={() => astStore.removeChapter(idx)}
                    title="Delete Chapter"
                  >
                    <i class="ti ti-trash"></i>
                  </button>
                </div>
              </li>
            {/each}
          </ul>
        {/if}
      </div>

      <!-- Back Matter Group -->
      <div class="toc-group">
        <div class="toc-group-title">
          <span>Back Matter <span class="count-pill">{backMatter.length}</span></span>
          <button
            class="btn-add-group"
            onclick={() => astStore.addChapter('Appendix', 'appendix')}
            title="Add Back Matter Section"
          >
            <i class="ti ti-plus"></i>
          </button>
        </div>
        {#if backMatter.length > 0}
          <ul class="toc-group-list">
            {#each backMatter as { ch, idx }, gIdx}
              <li
                class="toc-item {astStore.activeChapterIndex === idx ? 'active' : ''}"
                onclick={() => astStore.selectChapter(idx)}
              >
                <div class="num-badge back">{ch.title ? ch.title.charAt(0).toUpperCase() : 'B'}</div>
                <div class="title-wrap" title={ch.title || 'Untitled'}>
                  {ch.title || 'Untitled'}
                </div>
                <div class="toc-row-actions" onclick={(e) => e.stopPropagation()}>
                  <button
                    class="btn-row-action"
                    disabled={gIdx === 0}
                    style:opacity={gIdx === 0 ? '0.2' : '1'}
                    onclick={() => moveInGroup(backMatter, gIdx, -1)}
                    title="Move Up"
                  >
                    <i class="ti ti-chevron-up"></i>
                  </button>
                  <button
                    class="btn-row-action"
                    disabled={gIdx === backMatter.length - 1}
                    style:opacity={gIdx === backMatter.length - 1 ? '0.2' : '1'}
                    onclick={() => moveInGroup(backMatter, gIdx, 1)}
                    title="Move Down"
                  >
                    <i class="ti ti-chevron-down"></i>
                  </button>
                  <button
                    class="btn-row-action delete-action"
                    onclick={() => astStore.removeChapter(idx)}
                    title="Delete Section"
                  >
                    <i class="ti ti-trash"></i>
                  </button>
                </div>
              </li>
            {/each}
          </ul>
        {/if}
      </div>
    </div>
  </aside>
{/if}

<style>
  .toc-sidebar {
    width: 250px;
    background: var(--panel-bg);
    border-right: 1px solid var(--border-color);
    display: flex;
    flex-direction: column;
    flex-shrink: 0;
    overflow: hidden;
    backdrop-filter: blur(16px);
    transition: width 0.2s cubic-bezier(0.16, 1, 0.3, 1);
  }

  .toc-header {
    padding: 10px 14px;
    border-bottom: 1px solid var(--border-color);
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: rgba(0, 0, 0, 0.04);
  }

  .toc-title-group {
    display: flex;
    align-items: center;
    gap: 7px;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: -0.01em;
    color: var(--text-main);
  }

  .toc-header-actions {
    display: flex;
    align-items: center;
    gap: 4px;
  }

  .btn-icon-apple {
    width: 26px;
    height: 26px;
    border-radius: 6px;
    border: none;
    background: transparent;
    color: var(--text-muted);
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.12s ease;
  }

  .btn-icon-apple:hover {
    background: rgba(255, 255, 255, 0.08);
    color: var(--text-main);
  }

  .toc-list-container {
    flex: 1;
    overflow-y: auto;
    padding: 10px 8px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .toc-group {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .toc-group-title {
    font-size: 0.68rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--text-muted);
    padding: 4px 8px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .count-pill {
    font-size: 0.62rem;
    color: var(--text-deep-muted);
    background: rgba(255, 255, 255, 0.05);
    padding: 1px 5px;
    border-radius: 10px;
    margin-left: 4px;
  }

  .btn-add-group {
    background: transparent;
    border: none;
    color: var(--text-muted);
    cursor: pointer;
    font-size: 0.72rem;
    width: 18px;
    height: 18px;
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: center;
    transition: all 0.12s;
  }

  .btn-add-group:hover {
    background: rgba(255, 255, 255, 0.1);
    color: var(--text-main);
  }

  .toc-group-list {
    list-style: none;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }

  .toc-item {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 6px 8px;
    border-radius: 6px;
    cursor: pointer;
    transition: background-color 0.12s ease, border-color 0.12s ease;
    font-size: 0.78rem;
    user-select: none;
    border: 1px solid transparent;
    position: relative;
  }

  .toc-item:hover {
    background: rgba(255, 255, 255, 0.04);
  }

  .toc-item.active {
    background: rgba(197, 160, 89, 0.12);
    border-color: rgba(197, 160, 89, 0.25);
    color: var(--accent);
    font-weight: 500;
  }

  .num-badge {
    width: 20px;
    height: 20px;
    border-radius: 5px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.68rem;
    font-weight: 600;
    background: rgba(0, 0, 0, 0.15);
    color: var(--text-muted);
    flex-shrink: 0;
  }

  .toc-item.active .num-badge {
    background: var(--accent);
    color: #0f1b14;
  }

  .title-wrap {
    flex: 1;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    line-height: 1.3;
  }

  .toc-row-actions {
    display: flex;
    align-items: center;
    gap: 1px;
    opacity: 0;
    transition: opacity 0.14s ease;
  }

  /* Progressive Disclosure: Actions reveal only on hover to keep UI clean */
  .toc-item:hover .toc-row-actions {
    opacity: 1;
  }

  .btn-row-action {
    width: 20px;
    height: 20px;
    border-radius: 4px;
    border: none;
    background: transparent;
    color: var(--text-muted);
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.72rem;
    transition: all 0.1s;
  }

  .btn-row-action:hover {
    background: rgba(255, 255, 255, 0.12);
    color: var(--text-main);
  }

  .btn-row-action.delete-action:hover {
    color: var(--danger);
    background: rgba(239, 68, 68, 0.12);
  }
</style>
