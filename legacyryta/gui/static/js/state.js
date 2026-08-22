// State Management Module for LegacyRyta Studio
class StateManager {
  constructor(maxHistory = 50) {
    this.maxHistory = maxHistory;
    this.undoStack = [];
    this.redoStack = [];
  }

  saveState() {
    if (!window.activeAST) return;
    const stateStr = JSON.stringify({
      ast: window.activeAST,
      activeChapterIndex: window.activeChapterIndex,
      activeBlockIndex: window.activeBlockIndex
    });

    if (this.undoStack.length > 0 && this.undoStack[this.undoStack.length - 1] === stateStr) {
      return;
    }

    this.undoStack.push(stateStr);
    if (this.undoStack.length > this.maxHistory) {
      this.undoStack.shift();
    }
    this.redoStack.length = 0;
    this.updateButtons();
  }

  undo() {
    if (this.undoStack.length <= 1) return;
    const currentState = this.undoStack.pop();
    this.redoStack.push(currentState);

    const prevState = JSON.parse(this.undoStack[this.undoStack.length - 1]);
    window.activeAST = prevState.ast;
    window.activeChapterIndex = prevState.activeChapterIndex;
    window.activeBlockIndex = prevState.activeBlockIndex;

    if (typeof window.renderWorkspace === 'function') {
      window.renderWorkspace();
    }
    if (typeof window.triggerAutoSave === 'function') {
      window.triggerAutoSave();
    }
    this.updateButtons();
  }

  redo() {
    if (this.redoStack.length === 0) return;
    const nextStateStr = this.redoStack.pop();
    this.undoStack.push(nextStateStr);

    const nextState = JSON.parse(nextStateStr);
    window.activeAST = nextState.ast;
    window.activeChapterIndex = nextState.activeChapterIndex;
    window.activeBlockIndex = nextState.activeBlockIndex;

    if (typeof window.renderWorkspace === 'function') {
      window.renderWorkspace();
    }
    if (typeof window.triggerAutoSave === 'function') {
      window.triggerAutoSave();
    }
    this.updateButtons();
  }

  updateButtons() {
    const undoBtn = document.getElementById("btn-undo");
    const redoBtn = document.getElementById("btn-redo");
    if (undoBtn) {
      undoBtn.disabled = this.undoStack.length <= 1;
      undoBtn.style.opacity = this.undoStack.length <= 1 ? "0.5" : "1";
    }
    if (redoBtn) {
      redoBtn.disabled = this.redoStack.length === 0;
      redoBtn.style.opacity = this.redoStack.length === 0 ? "0.5" : "1";
    }
  }
}

window.stateManager = new StateManager();
