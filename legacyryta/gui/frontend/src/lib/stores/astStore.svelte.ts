import type { BookAST, Chapter, BlockNode, Metadata, StyleConfig, SectionType } from '../types';
import { fetchAutosave, saveAutosave, fetchPresets, fetchFonts } from './api';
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
    toc: []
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
    toc: []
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
  
  private undoStack: string[] = [];
  private redoStack: string[] = [];
  private lastSavedHash: string = '';
  private autosaveTimer: any = null;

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
      // Show welcome onboarding modal to choose to start fresh, upload, or restore
      this.showWelcomeModal = true;
    } else {
      this.showWelcomeModal = true;
    }

    this.activeChapterIndex = 0;
    this.lastSavedHash = JSON.stringify(this.ast);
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
    const serialized = JSON.stringify(this.ast);
    this.undoStack.push(serialized);
    if (this.undoStack.length > 50) this.undoStack.shift();
    this.redoStack = [];
  }

  undo() {
    if (this.undoStack.length === 0) return;
    const current = JSON.stringify(this.ast);
    this.redoStack.push(current);
    const previous = this.undoStack.pop();
    if (previous) {
      this.ast = JSON.parse(previous);
      if (this.activeChapterIndex >= this.ast.chapters.length) {
        this.activeChapterIndex = Math.max(0, this.ast.chapters.length - 1);
      }
    }
  }

  redo() {
    if (this.redoStack.length === 0) return;
    const current = JSON.stringify(this.ast);
    this.undoStack.push(current);
    const next = this.redoStack.pop();
    if (next) {
      this.ast = JSON.parse(next);
      if (this.activeChapterIndex >= this.ast.chapters.length) {
        this.activeChapterIndex = Math.max(0, this.ast.chapters.length - 1);
      }
    }
  }

  loadAST(newAst: BookAST) {
    this.saveSnapshot();
    this.ast = newAst;
    this.activeChapterIndex = 0;
    this.activeBlockIndex = null;
    this.showWelcomeModal = false;
  }

  updateMetadata<K extends keyof Metadata>(key: K, value: Metadata[K]) {
    this.saveSnapshot();
    this.ast.metadata[key] = value;
  }

  updateStyling<K extends keyof StyleConfig>(key: K, value: StyleConfig[K]) {
    this.saveSnapshot();
    this.ast.styling[key] = value;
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
      // Find the last front matter index to insert after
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
      // Append to the end of chapters
      this.ast.chapters.push(newChapter);
      this.activeChapterIndex = this.ast.chapters.length - 1;
    } else {
      // Body chapter: insert before the first back matter item, or append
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
    this.saveSnapshot();
    if (this.ast.chapters[index]) {
      this.ast.chapters[index].title = title;
    }
  }

  updateChapterSubtitle(index: number, subtitle: string) {
    this.saveSnapshot();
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

  updateBlock(chapterIndex: number, blockIndex: number, updatedFields: Partial<BlockNode>) {
    this.saveSnapshot();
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

  moveBlock(chapterIndex: number, blockIndex: number, direction: 'up' | 'down') {
    const chapter = this.ast.chapters[chapterIndex];
    if (!chapter) return;
    const targetIndex = direction === 'up' ? blockIndex - 1 : blockIndex + 1;
    if (targetIndex < 0 || targetIndex >= chapter.blocks.length) return;

    this.saveSnapshot();
    const temp = chapter.blocks[blockIndex];
    chapter.blocks[blockIndex] = chapter.blocks[targetIndex];
    chapter.blocks[targetIndex] = temp;
    this.activeBlockIndex = targetIndex;
  }

  private startAutosaveLoop() {
    if (this.autosaveTimer) clearInterval(this.autosaveTimer);
    this.autosaveTimer = setInterval(async () => {
      const currentHash = JSON.stringify(this.ast);
      if (currentHash !== this.lastSavedHash) {
        this.isAutosaving = true;
        try {
          await saveAutosave(this.ast);
          this.lastSavedHash = currentHash;
          this.lastSaved = new Date();
        } catch (e) {
          console.error('Autosave failed:', e);
        } finally {
          this.isAutosaving = false;
        }
      }
    }, 5000);
  }
}

export const astStore = new ASTStore();
