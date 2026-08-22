// Keyboard Shortcuts Module for LegacyRyta Studio
class ShortcutManager {
  constructor() {
    this.init();
  }

  init() {
    window.addEventListener("keydown", (e) => {
      const isCmdOrCtrl = e.ctrlKey || e.metaKey;
      if (!isCmdOrCtrl) return;

      const key = e.key.toLowerCase();
      
      if (key === 'z') {
        e.preventDefault();
        if (e.shiftKey) {
          if (window.stateManager) window.stateManager.redo();
          else if (typeof window.redo === 'function') window.redo();
        } else {
          if (window.stateManager) window.stateManager.undo();
          else if (typeof window.undo === 'function') window.undo();
        }
      } else if (key === 'y') {
        e.preventDefault();
        if (window.stateManager) window.stateManager.redo();
        else if (typeof window.redo === 'function') window.redo();
      } else if (key === 's') {
        e.preventDefault();
        if (typeof window.triggerAutoSave === 'function') {
          window.triggerAutoSave();
        }
        if (typeof window.showNotify === 'function') {
          window.showNotify('success', 'Saved', 'Manuscript state auto-saved.');
        }
      } else if (key === 'b') {
        e.preventDefault();
        document.execCommand('bold', false, null);
      } else if (key === 'i') {
        e.preventDefault();
        document.execCommand('italic', false, null);
      } else if (key === 'u') {
        e.preventDefault();
        document.execCommand('underline', false, null);
      } else if (key === 'p') {
        e.preventDefault();
        if (typeof window.openCompileModal === 'function') {
          window.openCompileModal();
        }
      }
    });
  }
}

window.shortcutManager = new ShortcutManager();
