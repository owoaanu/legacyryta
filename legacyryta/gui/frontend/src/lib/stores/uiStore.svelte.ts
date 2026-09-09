import type { CompileSaveResponse } from '../types';

export type RailPanelId = 'meta' | 'presets' | 'page' | 'typography' | 'paragraphs' | 'prefix' | null;
export type ModalId = 'designer' | 'preflight' | 'snapshots' | 'preferences' | 'guide' | 'ai' | 'cropper' | 'house_style' | 'analytics' | 'reader_simulator' | 'cover_studio' | 'distribution' | 'build_complete' | null;
export type ViewMode = 'split' | 'editor' | 'preview' | 'corkboard';
export type CompileTarget = 'print' | 'ecopy' | 'epub';
export type CropTarget = 'cover_image' | 'back_cover_image' | 'publisher_logo';

export interface CropperState {
  imageSrc: string;
  targetKey: CropTarget;
  title: string;
  isFreeform: boolean;
}

export type InspectorTab = 'style' | 'page' | 'meta';

class UIStore {
  activeRailPanel = $state<RailPanelId>(null);
  inspectorOpen = $state<boolean>(false);
  activeInspectorTab = $state<InspectorTab>('style');
  theme = $state<'dark' | 'light'>('dark');
  viewMode = $state<ViewMode>('split');
  compileTarget = $state<CompileTarget>('print');
  previewZoom = $state<number>(0.8);
  sidebarCollapsed = $state<boolean>(false);
  commandPaletteOpen = $state<boolean>(false);
  activeModal = $state<ModalId>(null);
  focusMode = $state<boolean>(false);
  isLoading = $state<boolean>(false);
  loadingText = $state<string>('Processing...');
  toast = $state<{ message: string; type: 'success' | 'error' | 'info'; id: number } | null>(null);
  collaborationOpen = $state<boolean>(false);
  buildResult = $state<CompileSaveResponse | null>(null);

  cropper = $state<CropperState>({
    imageSrc: '',
    targetKey: 'cover_image',
    title: 'Crop Image',
    isFreeform: false,
  });

  constructor() {
    if (typeof window !== 'undefined') {
      const savedTheme = localStorage.getItem('lr_theme') as 'dark' | 'light' | null;
      if (savedTheme) {
        this.theme = savedTheme;
        document.documentElement.setAttribute('data-theme', savedTheme);
      }
    }
  }

  toggleTheme() {
    this.theme = this.theme === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', this.theme);
    localStorage.setItem('lr_theme', this.theme);
  }

  toggleRailPanel(panel: RailPanelId) {
    if (this.activeRailPanel === panel) {
      this.activeRailPanel = null;
    } else {
      this.activeRailPanel = panel;
    }
  }

  closeFlyout() {
    this.activeRailPanel = null;
  }

  toggleSidebar() {
    this.sidebarCollapsed = !this.sidebarCollapsed;
  }

  setViewMode(mode: ViewMode) {
    this.viewMode = mode;
  }

  setCompileTarget(target: CompileTarget) {
    this.compileTarget = target;
  }

  openModal(modal: ModalId) {
    this.activeModal = modal;
  }

  closeModal() {
    this.activeModal = null;
  }

  openBuildCompleteModal(result: CompileSaveResponse) {
    this.buildResult = result;
    this.activeModal = 'build_complete';
  }

  openCropper(imageSrc: string, targetKey: CropTarget, title: string, isFreeform: boolean = false) {
    this.cropper = { imageSrc, targetKey, title, isFreeform };
    this.activeModal = 'cropper';
  }

  toggleCommandPalette() {
    this.commandPaletteOpen = !this.commandPaletteOpen;
  }

  toggleCollaboration() {
    this.collaborationOpen = !this.collaborationOpen;
  }

  setCollaborationOpen(open: boolean) {
    this.collaborationOpen = open;
  }

  toggleInspector(tab?: InspectorTab) {
    if (tab) {
      if (this.inspectorOpen && this.activeInspectorTab === tab) {
        this.inspectorOpen = false;
      } else {
        this.activeInspectorTab = tab;
        this.inspectorOpen = true;
      }
    } else {
      this.inspectorOpen = !this.inspectorOpen;
    }
  }

  setInspectorOpen(open: boolean) {
    this.inspectorOpen = open;
  }

  setInspectorTab(tab: InspectorTab) {
    this.activeInspectorTab = tab;
    this.inspectorOpen = true;
  }

  toggleFocusMode() {
    this.focusMode = !this.focusMode;
    if (this.focusMode) {
      this.sidebarCollapsed = true;
      this.activeRailPanel = null;
      this.inspectorOpen = false;
    }
  }

  setLoading(loading: boolean, text: string = 'Processing...') {
    this.isLoading = loading;
    this.loadingText = text;
  }

  showToast(message: string, type: 'success' | 'error' | 'info' = 'info') {
    const id = Date.now();
    this.toast = { message, type, id };
    setTimeout(() => {
      if (this.toast?.id === id) {
        this.toast = null;
      }
    }, 4000);
  }
}

export const uiStore = new UIStore();
