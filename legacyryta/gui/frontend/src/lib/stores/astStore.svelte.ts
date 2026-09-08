import type { BookAST, Chapter, BlockNode, Metadata, StyleConfig, SectionType } from '../types';
import { fetchAutosave, saveAutosave, fetchPresets, fetchFonts, polishTypographyApi } from './api';
import { uiStore } from './uiStore.svelte';

export function createBlankAST(): BookAST {
  return {
    metadata: {
      title: "Untitled Manuscript",
      subtitle: "",
      author: "Author",
      publisher: "",
      language: "en",
      keywords: [],
    },
    styling: {
      preset: "classic",
      paper_size: "6x9",
      margin_top: 0.75,
      margin_bottom: 0.75,
      margin_left: 0.75,
      margin_right: 0.75,
      gutter: 0.125,
      font_body: "EB Garamond",
      font_headings: "Cinzel",
      font_size_body: 11.0,
      font_size_headings: 20.0,
      font_size_header: 9.0,
      font_size_footer: 10.0,
      font_size_title: 28.0,
      font_size_subtitle: 16.0,
      font_size_author: 16.0,
      font_size_publisher: 12.0,
      font_size_chapter_title: 18.0,
      font_size_chapter_number: 10.0,
      font_size_chapter_subtitle: 11.0,
      primary_color: "#111111",
      secondary_color: "#C5A059",
      page_numbering_style: "split",
      page_numbering_start: 1,
      page_number_position: "bottom_center",
      heading_numbering_top: "words",
      heading_numbering_sub: "none",
      use_dropcap_globally: false,
      line_height: 0.65,
      paragraph_indent: 1.5,
      scene_break_ornament: "⁂",
      scene_break_style: "ornament",
      first_paragraph_style: "normal",
      header_content_verso: "title",
      header_content_recto: "chapter",
      widow_prevention: true,
      orphan_prevention: true,
      widows_cost: 100,
      orphans_cost: 100,
      hyphenate: true,
      hyphenate_lang: "en",
    },
    chapters: [
      {
        title: "Chapter One",
        subtitle: "",
        section_type: "chapter",
        use_dropcap: false,
        blocks: [
          { type: "paragraph", text: "Begin writing your story here..." }
        ]
      }
    ],
    toc: [],
    story_bible: {
      characters: [],
      locations: [],
      plot_threads: [],
      scratchpad: ""
    }
  };
}

export function createDefaultAST(): BookAST {
  return {
    metadata: {
      title: "Untethered Manuscript",
      subtitle: "A Modern Publication",
      author: "Anonymous",
      publisher: "LegacyRyta Press",
      language: "en",
      keywords: [],
    },
    styling: {
      preset: "classic",
      paper_size: "6x9",
      margin_top: 0.75,
      margin_bottom: 0.75,
      margin_left: 0.75,
      margin_right: 0.75,
      gutter: 0.125,
      font_body: "EB Garamond",
      font_headings: "EB Garamond",
      font_size_body: 11.0,
      font_size_headings: 20.0,
      font_size_header: 9.0,
      font_size_footer: 10.0,
      font_size_title: 28.0,
      font_size_subtitle: 16.0,
      font_size_author: 16.0,
      font_size_publisher: 12.0,
      font_size_chapter_title: 18.0,
      font_size_chapter_number: 10.0,
      font_size_chapter_subtitle: 11.0,
      primary_color: "#0F1B14",
      secondary_color: "#C5A059",
      page_numbering_style: "split",
      page_numbering_start: 1,
      page_number_position: "bottom_center",
      heading_numbering_top: "arabic",
      heading_numbering_sub: "none",
      use_dropcap_globally: false,
      line_height: 0.65,
      paragraph_indent: 1.5,
      scene_break_ornament: "⁂",
      scene_break_style: "ornament",
      first_paragraph_style: "normal",
      header_content_verso: "title",
      header_content_recto: "chapter",
    },
    chapters: [
      {
        title: "Title Page",
        subtitle: "",
        section_type: "title_page",
        blocks: [
          { type: "paragraph", text: "Welcome to LegacyRyta Studio. Edit your manuscript blocks here." }
        ]
      },
      {
        title: "The Journey Begins",
        subtitle: "Chapter One",
        section_type: "chapter",
        use_dropcap: true,
        blocks: [
          { type: "paragraph", text: "It was a dark and story-filled night. The words flowed effortlessly across the screen as the editor came to life.", use_dropcap: true },
          { type: "scene_break", ornament: "⁂" },
          { type: "paragraph", text: "Every paragraph is structured as an interactive block card that can be reordered, formatted, or refined." }
        ]
      },
      {
        title: "The Second Step",
        subtitle: "Chapter Two",
        section_type: "chapter",
        blocks: [
          { type: "paragraph", text: "Continuing into the next chapter, typography and layout options react instantaneously in live preview." }
        ]
      }
    ],
    toc: [],
    story_bible: {
      characters: [
        { id: '1', name: 'Protagonist', role: 'Main Lead', notes: 'Determined, seeking the truth behind the ancient manuscript.', tags: ['Lead'] },
        { id: '2', name: 'Mentor', role: 'Guide', notes: 'Wise scholar with knowledge of typographic secrets.', tags: ['Scholar'] }
      ],
      locations: [
        { id: '1', name: 'The Royal Scriptorium', desc: 'Grand archive housing the oldest print scrolls.', tags: ['Archive'] },
        { id: '2', name: 'The Whispering Spire', desc: 'A secluded tower where the guild master writes.', tags: ['Tower'] }
      ],
      plot_threads: [
        { id: '1', title: 'The Lost Chapter', notes: 'Uncovering the missing 13th chapter of the manuscript.', status: 'active' }
      ],
      scratchpad: '### Chapter Scene Goals\n- Reveal the lost chapter mystery\n- Build tension before the third scene break\n- Key dialogue: "The typography speaks before the words are read."'
    }
  };
}

class ASTStore {
  ast = $state<BookAST>(createBlankAST());
  activeChapterIndex = $state<number>(0);
  activeBlockIndex = $state<number | null>(null);
  presets = $state<Record<string, any>>({});
  fonts = $state<string[]>([]);
  isAutosaving = $state<boolean>(false);
  lastSaved = $state<Date | null>(null);

  recoverableSession = $state<BookAST | null>(null);
  showRecoveryBanner = $state<boolean>(false);
  showWelcomeModal = $state<boolean>(false);
  
  undoStack = $state<string[]>([]);
  redoStack = $state<string[]>([]);
  private lastSavedHash: string = '';
  private autosaveTimer: any = null;
  private autosaveDebounceTimer: any = null;
  private typingSnapshotPending: boolean = false;
  private typingSnapshotTimer: any = null;

  isDirty = $derived(JSON.stringify(this.ast) !== this.lastSavedHash);
  autosaveStatusText = $derived.by(() => {
    if (this.isAutosaving) return 'Saving...';
    if (this.isDirty) return 'Unsaved changes';
    if (this.lastSaved) {
      const hours = this.lastSaved.getHours().toString().padStart(2, '0');
      const mins = this.lastSaved.getMinutes().toString().padStart(2, '0');
      return `Saved ${hours}:${mins}`;
    }
    return 'Saved';
  });
  canUndo = $derived(this.undoStack.length > 0);
  canRedo = $derived(this.redoStack.length > 0);
  activeChapter = $derived(this.ast.chapters[this.activeChapterIndex] || null);

  async init() {
    // Load presets and fonts in parallel
    const [loadedPresets, loadedFonts, autosavedData] = await Promise.all([
      fetchPresets(),
      fetchFonts(),
      fetchAutosave(),
    ]);

    if (loadedPresets && Object.keys(loadedPresets).length > 0) {
      this.presets = loadedPresets;
    }
    if (loadedFonts && loadedFonts.length > 0) {
      this.fonts = loadedFonts;
    }

    // Check if there is an autosaved session available
    if (autosavedData && autosavedData.chapters && autosavedData.chapters.length > 0) {
      this.recoverableSession = autosavedData;
      this.showRecoveryBanner = true;
      this.showWelcomeModal = true;
    } else {
      this.showWelcomeModal = true;
    }

    this.activeChapterIndex = 0;
    this.lastSavedHash = JSON.stringify(this.ast);
    if (typeof window !== 'undefined') {
      window.addEventListener('beforeunload', () => {
        const currentHash = JSON.stringify(this.ast);
        if (currentHash !== this.lastSavedHash) {
          try {
            navigator.sendBeacon('/api/project/autosave', new Blob([JSON.stringify(this.ast)], { type: 'application/json' }));
          } catch (e) {
            // ignore
          }
        }
      });
    }
    this.startAutosaveLoop();
  }

  restoreRecoverableSession() {
    if (this.recoverableSession) {
      this.loadAST(this.recoverableSession);
      this.showRecoveryBanner = false;
      this.showWelcomeModal = false;
      uiStore.showToast('Restored previous manuscript progress!', 'success');
    }
  }

  dismissRecovery() {
    this.showRecoveryBanner = false;
  }

  openWelcomeModal() {
    this.showWelcomeModal = true;
  }

  closeWelcomeModal() {
    this.showWelcomeModal = false;
  }

  startWithBlank() {
    this.saveSnapshot();
    this.ast = createBlankAST();
    this.activeChapterIndex = 0;
    this.activeBlockIndex = null;
    this.showWelcomeModal = false;
    this.showRecoveryBanner = false;
    uiStore.showToast('Started blank manuscript', 'info');
  }

  startWithSample() {
    this.saveSnapshot();
    this.ast = createDefaultAST();
    this.activeChapterIndex = 0;
    this.activeBlockIndex = null;
    this.showWelcomeModal = false;
    this.showRecoveryBanner = false;
    uiStore.showToast('Loaded sample manuscript template', 'info');
  }

  saveSnapshot() {
    if (this.typingSnapshotTimer) {
      clearTimeout(this.typingSnapshotTimer);
      this.typingSnapshotTimer = null;
      this.typingSnapshotPending = false;
    }
    const serialized = JSON.stringify(this.ast);
    if (this.undoStack.length === 0 || this.undoStack[this.undoStack.length - 1] !== serialized) {
      this.undoStack = [...this.undoStack, serialized];
      if (this.undoStack.length > 60) {
        this.undoStack = this.undoStack.slice(this.undoStack.length - 60);
      }
      this.redoStack = [];
    }
    this.scheduleAutosave();
  }

  saveDebouncedTextSnapshot() {
    if (!this.typingSnapshotPending) {
      const serialized = JSON.stringify(this.ast);
      this.undoStack = [...this.undoStack, serialized];
      if (this.undoStack.length > 60) {
        this.undoStack = this.undoStack.slice(this.undoStack.length - 60);
      }
      this.redoStack = [];
      this.typingSnapshotPending = true;
    }
    this.scheduleAutosave();
    if (this.typingSnapshotTimer) clearTimeout(this.typingSnapshotTimer);
    this.typingSnapshotTimer = setTimeout(() => {
      this.typingSnapshotPending = false;
      this.typingSnapshotTimer = null;
    }, 750);
  }

  undo() {
    if (this.undoStack.length === 0) return;
    const current = JSON.stringify(this.ast);
    this.redoStack = [...this.redoStack, current];
    const previous = this.undoStack[this.undoStack.length - 1];
    this.undoStack = this.undoStack.slice(0, -1);
    if (previous) {
      this.ast = JSON.parse(previous);
      if (this.activeChapterIndex >= this.ast.chapters.length) {
        this.activeChapterIndex = Math.max(0, this.ast.chapters.length - 1);
      }
      uiStore.showToast('Undone', 'info');
    }
  }

  redo() {
    if (this.redoStack.length === 0) return;
    const current = JSON.stringify(this.ast);
    this.undoStack = [...this.undoStack, current];
    const next = this.redoStack[this.redoStack.length - 1];
    this.redoStack = this.redoStack.slice(0, -1);
    if (next) {
      this.ast = JSON.parse(next);
      if (this.activeChapterIndex >= this.ast.chapters.length) {
        this.activeChapterIndex = Math.max(0, this.ast.chapters.length - 1);
      }
      uiStore.showToast('Redone', 'info');
    }
  }

  loadAST(newAst: BookAST) {
    this.saveSnapshot();
    this.ast = newAst;
    this.activeChapterIndex = 0;
    this.activeBlockIndex = null;
    this.showWelcomeModal = false;
    this.lastSavedHash = JSON.stringify(this.ast);
    this.triggerAutosave();
  }

  selectChapter(idx: number) {
    if (this.activeChapterIndex !== idx) {
      this.triggerAutosave();
      this.activeChapterIndex = idx;
      this.activeBlockIndex = null;
    }
  }

  updateMetadata<K extends keyof Metadata>(key: K, value: Metadata[K]) {
    this.saveSnapshot();
    this.ast.metadata[key] = value;
  }

  updateStyling<K extends keyof StyleConfig>(key: K, value: StyleConfig[K]) {
    this.saveSnapshot();
    this.ast.styling[key] = value;
  }

  ensureStoryBible() {
    if (!this.ast.story_bible) {
      this.ast.story_bible = {
        characters: [],
        locations: [],
        plot_threads: [],
        scratchpad: ""
      };
    }
  }

  addCharacter(char?: Partial<CharacterEntry>) {
    this.ensureStoryBible();
    this.saveSnapshot();
    const newChar: CharacterEntry = {
      id: Date.now().toString(),
      name: char?.name || 'New Character',
      role: char?.role || 'Supporting',
      notes: char?.notes || '',
      tags: char?.tags || [],
      traits: char?.traits || [],
      image: char?.image || null
    };
    this.ast.story_bible!.characters = [...this.ast.story_bible!.characters, newChar];
    this.scheduleAutosave();
  }

  updateCharacter(id: string, fields: Partial<CharacterEntry>) {
    this.ensureStoryBible();
    this.saveDebouncedTextSnapshot();
    const chars = this.ast.story_bible!.characters;
    const idx = chars.findIndex(c => c.id === id);
    if (idx !== -1) {
      Object.assign(chars[idx], fields);
      this.scheduleAutosave();
    }
  }

  deleteCharacter(id: string) {
    this.ensureStoryBible();
    this.saveSnapshot();
    this.ast.story_bible!.characters = this.ast.story_bible!.characters.filter(c => c.id !== id);
    this.scheduleAutosave();
  }

  addLocation(loc?: Partial<LocationEntry>) {
    this.ensureStoryBible();
    this.saveSnapshot();
    const newLoc: LocationEntry = {
      id: Date.now().toString(),
      name: loc?.name || 'New Location',
      desc: loc?.desc || '',
      tags: loc?.tags || []
    };
    this.ast.story_bible!.locations = [...this.ast.story_bible!.locations, newLoc];
    this.scheduleAutosave();
  }

  updateLocation(id: string, fields: Partial<LocationEntry>) {
    this.ensureStoryBible();
    this.saveDebouncedTextSnapshot();
    const locs = this.ast.story_bible!.locations;
    const idx = locs.findIndex(l => l.id === id);
    if (idx !== -1) {
      Object.assign(locs[idx], fields);
      this.scheduleAutosave();
    }
  }

  deleteLocation(id: string) {
    this.ensureStoryBible();
    this.saveSnapshot();
    this.ast.story_bible!.locations = this.ast.story_bible!.locations.filter(l => l.id !== id);
    this.scheduleAutosave();
  }

  addPlotThread(thread?: Partial<PlotThreadEntry>) {
    this.ensureStoryBible();
    this.saveSnapshot();
    const newThread: PlotThreadEntry = {
      id: Date.now().toString(),
      title: thread?.title || 'New Plot Thread',
      notes: thread?.notes || '',
      status: thread?.status || 'active'
    };
    this.ast.story_bible!.plot_threads = [...this.ast.story_bible!.plot_threads, newThread];
    this.scheduleAutosave();
  }

  updatePlotThread(id: string, fields: Partial<PlotThreadEntry>) {
    this.ensureStoryBible();
    this.saveDebouncedTextSnapshot();
    const threads = this.ast.story_bible!.plot_threads;
    const idx = threads.findIndex(t => t.id === id);
    if (idx !== -1) {
      Object.assign(threads[idx], fields);
      this.scheduleAutosave();
    }
  }

  deletePlotThread(id: string) {
    this.ensureStoryBible();
    this.saveSnapshot();
    this.ast.story_bible!.plot_threads = this.ast.story_bible!.plot_threads.filter(t => t.id !== id);
    this.scheduleAutosave();
  }

  updateScratchpad(text: string) {
    this.ensureStoryBible();
    this.saveDebouncedTextSnapshot();
    this.ast.story_bible!.scratchpad = text;
    this.scheduleAutosave();
  }

  applyPreset(presetKey: string) {
    const preset = this.presets[presetKey];
    if (!preset) return;
    this.saveSnapshot();
    
    // Merge preset values into styling
    Object.assign(this.ast.styling, preset);
    this.ast.styling.preset = presetKey;
  }

  addChapter(title: string = "New Chapter", sectionType: SectionType = "chapter") {
    this.saveSnapshot();
    const newChapter: Chapter = {
      title,
      subtitle: "",
      section_type: sectionType,
      use_dropcap: false,
      blocks: [
        { type: "paragraph", text: "Begin writing here..." }
      ]
    };

    const frontMatterTypes: SectionType[] = [
      'half_title', 'title_page', 'copyright', 'dedication', 'epigraph',
      'foreword', 'preface', 'acknowledgements', 'toc', 'introduction'
    ];
    const backMatterTypes: SectionType[] = [
      'appendix', 'bibliography', 'references', 'glossary', 'index',
      'about_author', 'other_books', 'colophon'
    ];

    if (frontMatterTypes.includes(sectionType)) {
      let lastFrontIndex = -1;
      for (let i = 0; i < this.ast.chapters.length; i++) {
        if (frontMatterTypes.includes(this.ast.chapters[i].section_type)) {
          lastFrontIndex = i;
        }
      }
      const insertAt = lastFrontIndex >= 0 ? lastFrontIndex + 1 : 0;
      this.ast.chapters.splice(insertAt, 0, newChapter);
      this.activeChapterIndex = insertAt;
    } else if (backMatterTypes.includes(sectionType)) {
      this.ast.chapters.push(newChapter);
      this.activeChapterIndex = this.ast.chapters.length - 1;
    } else {
      let firstBackIndex = this.ast.chapters.findIndex(c => backMatterTypes.includes(c.section_type));
      if (firstBackIndex >= 0) {
        this.ast.chapters.splice(firstBackIndex, 0, newChapter);
        this.activeChapterIndex = firstBackIndex;
      } else {
        this.ast.chapters.push(newChapter);
        this.activeChapterIndex = this.ast.chapters.length - 1;
      }
    }
  }

  applyOutlineChapters(chapters: Array<{ title: string; subtitle?: string; synopsis?: string; sample_opening?: string }>) {
    if (!chapters || chapters.length === 0) return;
    this.saveSnapshot();
    
    // Find index to insert before back matter, or at the end
    const backMatterTypes: SectionType[] = [
      'appendix', 'bibliography', 'references', 'glossary', 'index',
      'about_author', 'other_books', 'colophon'
    ];
    let insertIndex = this.ast.chapters.findIndex(ch => backMatterTypes.includes(ch.section_type));
    if (insertIndex === -1) {
      insertIndex = this.ast.chapters.length;
    }

    const firstNewIndex = insertIndex;
    for (const chData of chapters) {
      const newChapter: Chapter = {
        title: chData.title || "Chapter",
        subtitle: chData.subtitle || "",
        section_type: "chapter",
        use_dropcap: true,
        blocks: [
          {
            type: "paragraph",
            text: chData.sample_opening || "Begin writing here..."
          }
        ]
      };
      if (chData.synopsis) {
        newChapter.blocks.unshift({
          type: "callout",
          title: "Chapter Synopsis & Beat",
          body: chData.synopsis,
          callout_type: "info"
        } as any);
      }
      this.ast.chapters.splice(insertIndex, 0, newChapter);
      insertIndex++;
    }

    this.selectChapter(firstNewIndex);
  }

  deleteChapter(index: number) {
    if (this.ast.chapters.length <= 1) return;
    this.saveSnapshot();
    this.ast.chapters.splice(index, 1);
    if (this.activeChapterIndex >= this.ast.chapters.length) {
      this.activeChapterIndex = this.ast.chapters.length - 1;
    }
  }

  swapChapters(indexA: number, indexB: number) {
    if (indexA < 0 || indexA >= this.ast.chapters.length || indexB < 0 || indexB >= this.ast.chapters.length) return;
    this.saveSnapshot();
    const temp = this.ast.chapters[indexA];
    this.ast.chapters[indexA] = this.ast.chapters[indexB];
    this.ast.chapters[indexB] = temp;
    if (this.activeChapterIndex === indexA) {
      this.activeChapterIndex = indexB;
    } else if (this.activeChapterIndex === indexB) {
      this.activeChapterIndex = indexA;
    }
  }

  moveChapter(index: number, direction: 'up' | 'down') {
    const targetIndex = direction === 'up' ? index - 1 : index + 1;
    if (targetIndex < 0 || targetIndex >= this.ast.chapters.length) return;
    this.swapChapters(index, targetIndex);
  }

  updateChapterTitle(index: number, title: string) {
    this.saveDebouncedTextSnapshot();
    if (this.ast.chapters[index]) {
      this.ast.chapters[index].title = title;
    }
  }

  updateChapterSubtitle(index: number, subtitle: string) {
    this.saveDebouncedTextSnapshot();
    if (this.ast.chapters[index]) {
      this.ast.chapters[index].subtitle = subtitle;
    }
  }

  updateChapterSectionType(index: number, sectionType: SectionType) {
    this.saveSnapshot();
    if (this.ast.chapters[index]) {
      this.ast.chapters[index].section_type = sectionType;
    }
  }

  updateChapterHeadingImage(index: number, imageBase64OrPath: string | null) {
    this.saveSnapshot();
    if (this.ast.chapters[index]) {
      this.ast.chapters[index].heading_image = imageBase64OrPath;
    }
  }

  addBlock(chapterIndex: number, type: string, insertAfterIndex?: number) {
    this.saveSnapshot();
    const chapter = this.ast.chapters[chapterIndex];
    if (!chapter) return;

    let newBlock: BlockNode;
    switch (type) {
      case 'heading':
        newBlock = { type: 'heading', level: 2, text: 'New Heading' };
        break;
      case 'quote':
        newBlock = { type: 'quote', text: 'Enter inspirational quote...', author: 'Author' };
        break;
      case 'callout':
        newBlock = { type: 'callout', callout_type: 'note', title: 'Note', body: 'Callout content here...' };
        break;
      case 'scene_break':
        newBlock = { type: 'scene_break', ornament: '⁂' };
        break;
      case 'image':
        newBlock = { type: 'image', src: '', caption: 'Figure caption' };
        break;
      case 'comment':
        newBlock = { type: 'comment', text: 'Editorial note...', author: 'Editor' };
        break;
      case 'table':
        newBlock = { type: 'table', headers: ['Column 1', 'Column 2'], rows: [['Data 1', 'Data 2']] };
        break;
      case 'list':
        newBlock = { type: 'list', ordered: false, items: ['First item', 'Second item'] };
        break;
      case 'code_block':
        newBlock = { type: 'code_block', language: 'python', code: '# Code goes here' };
        break;
      case 'page_break':
        newBlock = { type: 'page_break', break_type: 'standard' };
        break;
      case 'paragraph':
      default:
        newBlock = { type: 'paragraph', text: 'New paragraph content...' };
        break;
    }

    if (insertAfterIndex !== undefined && insertAfterIndex >= 0) {
      chapter.blocks.splice(insertAfterIndex + 1, 0, newBlock);
      this.activeBlockIndex = insertAfterIndex + 1;
    } else {
      chapter.blocks.push(newBlock);
      this.activeBlockIndex = chapter.blocks.length - 1;
    }
  }

  updateBlock(chapterIndex: number, blockIndex: number, updatedFields: Partial<BlockNode>, isContinuousText: boolean = false) {
    if (isContinuousText || updatedFields.text !== undefined || updatedFields.body !== undefined) {
      this.saveDebouncedTextSnapshot();
    } else {
      this.saveSnapshot();
    }
    const chapter = this.ast.chapters[chapterIndex];
    if (!chapter || !chapter.blocks[blockIndex]) return;
    Object.assign(chapter.blocks[blockIndex], updatedFields);
  }

  deleteBlock(chapterIndex: number, blockIndex: number) {
    this.saveSnapshot();
    const chapter = this.ast.chapters[chapterIndex];
    if (!chapter) return;
    chapter.blocks.splice(blockIndex, 1);
    this.activeBlockIndex = null;
  }

  removeBlock(chapterIndex: number, blockIndex: number) {
    this.deleteBlock(chapterIndex, blockIndex);
  }

  setBlockAlignment(chapterIndex: number, blockIndex: number, align: string) {
    this.updateBlock(chapterIndex, blockIndex, { align: align as any }, false);
  }

  toggleBlockOption(chapterIndex: number, blockIndex: number, key: string) {
    const chapter = this.ast.chapters[chapterIndex];
    if (!chapter || !chapter.blocks[blockIndex]) return;
    const current = (chapter.blocks[blockIndex] as any)[key];
    this.updateBlock(chapterIndex, blockIndex, { [key]: !current } as any, false);
  }

  moveBlock(chapterIndex: number, blockIndex: number, direction: 'up' | 'down' | number) {
    const chapter = this.ast.chapters[chapterIndex];
    if (!chapter) return;
    const dirStr = typeof direction === 'number' ? (direction > 0 ? 'down' : 'up') : direction;
    const targetIndex = dirStr === 'up' ? blockIndex - 1 : blockIndex + 1;
    if (targetIndex < 0 || targetIndex >= chapter.blocks.length) return;

    this.saveSnapshot();
    const temp = chapter.blocks[blockIndex];
    chapter.blocks[blockIndex] = chapter.blocks[targetIndex];
    chapter.blocks[targetIndex] = temp;
    this.activeBlockIndex = targetIndex;
  }

  scheduleAutosave() {
    if (this.autosaveDebounceTimer) clearTimeout(this.autosaveDebounceTimer);
    this.autosaveDebounceTimer = setTimeout(() => {
      this.triggerAutosave();
    }, 1500);
  }

  async triggerAutosave() {
    if (this.isAutosaving) return;
    const currentHash = JSON.stringify(this.ast);
    if (currentHash === this.lastSavedHash) return;

    this.isAutosaving = true;
    try {
      const ok = await saveAutosave(this.ast);
      if (ok) {
        this.lastSavedHash = currentHash;
        this.lastSaved = new Date();
      }
    } catch (e) {
      console.error('Autosave failed:', e);
    } finally {
      this.isAutosaving = false;
    }
  }

  async polishTypography() {
    this.saveSnapshot();
    try {
      uiStore.setLoading(true);
      const polished = await polishTypographyApi(this.ast);
      if (polished) {
        this.ast = polished;
        this.scheduleAutosave();
        uiStore.showToast('Polished manuscript typography with smart quotes & dashes!', 'success');
      }
    } catch (err: any) {
      uiStore.showToast(err.message || 'Failed to polish typography', 'error');
    } finally {
      uiStore.setLoading(false);
    }
  }

  private startAutosaveLoop() {
    if (this.autosaveTimer) clearInterval(this.autosaveTimer);
    // Heartbeat check every 10s as a fallback to debounced autosave
    this.autosaveTimer = setInterval(() => {
      this.triggerAutosave();
    }, 10000);
  }
}

export const astStore = new ASTStore();
