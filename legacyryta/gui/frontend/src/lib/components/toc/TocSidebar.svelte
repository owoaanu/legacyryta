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
  <aside class="toc-sidebar">
    <div class="toc-header">
      <span>Table of Contents</span>
      <button class="btn-icon" onclick={() => astStore.addChapter('New Chapter', 'chapter')} title="Add Chapter">
        <i class="ti ti-plus"></i>
      </button>
    </div>

    <div class="toc-list-container">
      <!-- Front Matter Group -->
      <div>
        <div class="toc-group-title">
          <span>Front Matter ({frontMatter.length})</span>
          <button
            class="btn-icon"
            style="width:20px; height:20px; font-size:0.75rem;"
            onclick={() => astStore.addChapter('Preface', 'preface')}
            title="Add Front Matter Section"
          >
            +
          </button>
        </div>
        {#if frontMatter.length > 0}
          <ul class="toc-group-list">
            {#each frontMatter as { ch, idx }, gIdx}
              <li
                class="toc-item {astStore.activeChapterIndex === idx ? 'active' : ''}"
                onclick={() => { astStore.activeChapterIndex = idx; astStore.activeBlockIndex = null; }}
              >
                <div class="num">{ch.title ? ch.title.charAt(0).toUpperCase() : 'F'}</div>
                <div style="flex:1; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">
                  {ch.title || 'Untitled'}
                </div>
                <div style="display:flex; gap:2px;" onclick={(e) => e.stopPropagation()}>
                  <button
                    class="btn-icon"
                    style="width:20px; height:20px;"
                    disabled={gIdx === 0}
                    style:opacity={gIdx === 0 ? '0.3' : '1'}
                    onclick={() => moveInGroup(frontMatter, gIdx, -1)}
                    title="Move Up"
                  >▲</button>
                  <button
                    class="btn-icon"
                    style="width:20px; height:20px;"
                    disabled={gIdx === frontMatter.length - 1}
                    style:opacity={gIdx === frontMatter.length - 1 ? '0.3' : '1'}
                    onclick={() => moveInGroup(frontMatter, gIdx, 1)}
                    title="Move Down"
                  >▼</button>
                  <button
                    class="btn-icon"
                    style="width:20px; height:20px; color:var(--danger);"
                    onclick={() => astStore.removeChapter(idx)}
                    title="Delete"
                  >✕</button>
                </div>
              </li>
            {/each}
          </ul>
        {/if}
      </div>

      <!-- Body Chapters Group -->
      <div style="margin-top:12px;">
        <div class="toc-group-title">
          <span>Manuscript Body ({bodyMatter.length})</span>
          <button
            class="btn-icon"
            style="width:20px; height:20px; font-size:0.75rem;"
            onclick={() => astStore.addChapter('Chapter', 'chapter')}
            title="Add Chapter"
          >
            +
          </button>
        </div>
        {#if bodyMatter.length > 0}
          <ul class="toc-group-list">
            {#each bodyMatter as { ch, idx }, gIdx}
              <li
                class="toc-item {astStore.activeChapterIndex === idx ? 'active' : ''}"
                onclick={() => { astStore.activeChapterIndex = idx; astStore.activeBlockIndex = null; }}
              >
                <div class="num">{gIdx + 1}</div>
                <div style="flex:1; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">
                  {ch.title || 'Untitled Chapter'}
                </div>
                <div style="display:flex; gap:2px;" onclick={(e) => e.stopPropagation()}>
                  <button
                    class="btn-icon"
                    style="width:20px; height:20px;"
                    disabled={gIdx === 0}
                    style:opacity={gIdx === 0 ? '0.3' : '1'}
                    onclick={() => moveInGroup(bodyMatter, gIdx, -1)}
                    title="Move Up"
                  >▲</button>
                  <button
                    class="btn-icon"
                    style="width:20px; height:20px;"
                    disabled={gIdx === bodyMatter.length - 1}
                    style:opacity={gIdx === bodyMatter.length - 1 ? '0.3' : '1'}
                    onclick={() => moveInGroup(bodyMatter, gIdx, 1)}
                    title="Move Down"
                  >▼</button>
                  <button
                    class="btn-icon"
                    style="width:20px; height:20px; color:var(--danger);"
                    onclick={() => astStore.removeChapter(idx)}
                    title="Delete"
                  >✕</button>
                </div>
              </li>
            {/each}
          </ul>
        {/if}
      </div>

      <!-- Back Matter Group -->
      <div style="margin-top:12px;">
        <div class="toc-group-title">
          <span>Back Matter ({backMatter.length})</span>
          <button
            class="btn-icon"
            style="width:20px; height:20px; font-size:0.75rem;"
            onclick={() => astStore.addChapter('Appendix', 'appendix')}
            title="Add Back Matter Section"
          >
            +
          </button>
        </div>
        {#if backMatter.length > 0}
          <ul class="toc-group-list">
            {#each backMatter as { ch, idx }, gIdx}
              <li
                class="toc-item {astStore.activeChapterIndex === idx ? 'active' : ''}"
                onclick={() => { astStore.activeChapterIndex = idx; astStore.activeBlockIndex = null; }}
              >
                <div class="num">{ch.title ? ch.title.charAt(0).toUpperCase() : 'B'}</div>
                <div style="flex:1; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">
                  {ch.title || 'Untitled'}
                </div>
                <div style="display:flex; gap:2px;" onclick={(e) => e.stopPropagation()}>
                  <button
                    class="btn-icon"
                    style="width:20px; height:20px;"
                    disabled={gIdx === 0}
                    style:opacity={gIdx === 0 ? '0.3' : '1'}
                    onclick={() => moveInGroup(backMatter, gIdx, -1)}
                    title="Move Up"
                  >▲</button>
                  <button
                    class="btn-icon"
                    style="width:20px; height:20px;"
                    disabled={gIdx === backMatter.length - 1}
                    style:opacity={gIdx === backMatter.length - 1 ? '0.3' : '1'}
                    onclick={() => moveInGroup(backMatter, gIdx, 1)}
                    title="Move Down"
                  >▼</button>
                  <button
                    class="btn-icon"
                    style="width:20px; height:20px; color:var(--danger);"
                    onclick={() => astStore.removeChapter(idx)}
                    title="Delete"
                  >✕</button>
                </div>
              </li>
            {/each}
          </ul>
        {/if}
      </div>
    </div>
  </aside>
{/if}
