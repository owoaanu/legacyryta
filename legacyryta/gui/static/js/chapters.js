// Drag-and-Drop Chapter Reordering Module for LegacyRyta Studio
class ChapterDragManager {
  constructor() {
    this.draggedIndex = null;
  }

  makeDraggable(element, index) {
    element.setAttribute("draggable", "true");
    element.dataset.chapterIndex = index;

    element.addEventListener("dragstart", (e) => {
      this.draggedIndex = index;
      element.classList.add("dragging");
      e.dataTransfer.effectAllowed = "move";
      e.dataTransfer.setData("text/plain", index);
    });

    element.addEventListener("dragend", () => {
      element.classList.remove("dragging");
      this.draggedIndex = null;
      document.querySelectorAll(".chapter-item").forEach(item => item.classList.remove("drag-over"));
    });

    element.addEventListener("dragover", (e) => {
      e.preventDefault();
      e.dataTransfer.dropEffect = "move";
      if (this.draggedIndex !== null && this.draggedIndex !== index) {
        element.classList.add("drag-over");
      }
    });

    element.addEventListener("dragleave", () => {
      element.classList.remove("drag-over");
    });

    element.addEventListener("drop", (e) => {
      e.preventDefault();
      element.classList.remove("drag-over");
      if (this.draggedIndex !== null && this.draggedIndex !== index) {
        this.reorderChapters(this.draggedIndex, index);
      }
    });
  }

  reorderChapters(fromIndex, toIndex) {
    if (!window.activeAST || !window.activeAST.chapters) return;
    
    if (typeof window.saveStateToUndoStack === 'function') {
      window.saveStateToUndoStack();
    } else if (window.stateManager) {
      window.stateManager.saveState();
    }

    const [movedChapter] = window.activeAST.chapters.splice(fromIndex, 1);
    window.activeAST.chapters.splice(toIndex, 0, movedChapter);

    if (window.activeAST.toc && window.activeAST.toc.length > 0) {
      const [movedToc] = window.activeAST.toc.splice(fromIndex, 1);
      window.activeAST.toc.splice(toIndex, 0, movedToc);
      window.activeAST.toc.forEach((item, idx) => {
        item.chapter_index = idx;
      });
    }

    window.activeChapterIndex = toIndex;
    
    if (typeof window.renderSidebarChapters === 'function') {
      window.renderSidebarChapters();
    }
    if (typeof window.renderWorkspace === 'function') {
      window.renderWorkspace();
    }
    if (typeof window.triggerAutoSave === 'function') {
      window.triggerAutoSave();
    }
  }
}

window.chapterDragManager = new ChapterDragManager();
