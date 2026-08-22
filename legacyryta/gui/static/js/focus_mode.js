// Distraction-Free Focus Mode Module for LegacyRyta Studio
class FocusModeManager {
  constructor() {
    this.isFocusMode = false;
    this.wordTarget = 1000;
    this.currentTheme = "dark";
    this.init();
  }

  init() {
    // Escape key exits focus mode
    window.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && this.isFocusMode) {
        this.toggleFocusMode(false);
      }
    });
  }

  toggleFocusMode(enable = null) {
    this.isFocusMode = enable !== null ? enable : !this.isFocusMode;
    const body = document.body;
    
    if (this.isFocusMode) {
      body.classList.add("focus-mode-active");
      this.createFocusOverlay();
    } else {
      body.classList.remove("focus-mode-active");
      const overlay = document.getElementById("focus-mode-overlay");
      if (overlay) overlay.remove();
    }
  }

  createFocusOverlay() {
    if (document.getElementById("focus-mode-overlay")) return;

    const overlay = document.createElement("div");
    overlay.id = "focus-mode-overlay";
    overlay.className = `focus-mode-overlay theme-${this.currentTheme}`;

    const currentChapter = (window.activeAST && window.activeAST.chapters) ? 
      window.activeAST.chapters[window.activeChapterIndex] : null;
    const title = currentChapter ? currentChapter.title : "Manuscript Focus";
    const textContent = currentChapter ? currentChapter.blocks.map(b => b.text || "").join(" ") : "";
    const words = textContent.trim() ? textContent.trim().split(/\s+/).length : 0;
    const readingTime = Math.ceil(words / 225);

    overlay.innerHTML = `
      <div class="focus-mode-header">
        <div class="focus-title">${title}</div>
        <div class="focus-actions">
          <button class="btn btn-sm btn-secondary" onclick="window.focusModeManager.setTheme('dark')">Dark</button>
          <button class="btn btn-sm btn-secondary" onclick="window.focusModeManager.setTheme('sepia')">Sepia</button>
          <button class="btn btn-sm btn-secondary" onclick="window.focusModeManager.setTheme('cream')">Cream</button>
          <button class="btn btn-sm btn-secondary" onclick="window.focusModeManager.setTheme('oled')">OLED</button>
          <button class="btn btn-sm btn-danger" onclick="window.focusModeManager.toggleFocusMode(false)"><i class="ti ti-x"></i> Exit Focus (Esc)</button>
        </div>
      </div>

      <div class="focus-editor-container">
        <div class="focus-editor" contenteditable="true" id="focus-editor-content" oninput="window.focusModeManager.handleInput(this)">
          ${currentChapter ? currentChapter.blocks.map(b => `<p>${b.text}</p>`).join("") : "<p>Start writing...</p>"}
        </div>
      </div>

      <div class="focus-mode-footer">
        <div class="focus-stats">
          <span><strong>Words:</strong> <span id="focus-word-count">${words}</span> / ${this.wordTarget}</span>
          <span><strong>Reading Time:</strong> ~${readingTime} min</span>
        </div>
        <div class="focus-progress-bar">
          <div class="focus-progress-fill" id="focus-progress-fill" style="width: ${Math.min(100, (words / this.wordTarget) * 100)}%;"></div>
        </div>
      </div>
    `;

    document.body.appendChild(overlay);
  }

  setTheme(themeName) {
    this.currentTheme = themeName;
    const overlay = document.getElementById("focus-mode-overlay");
    if (overlay) {
      overlay.className = `focus-mode-overlay theme-${themeName}`;
    }
  }

  handleInput(element) {
    const text = element.innerText || "";
    const words = text.trim() ? text.trim().split(/\s+/).length : 0;
    const wordEl = document.getElementById("focus-word-count");
    if (wordEl) wordEl.innerText = words;

    const fillEl = document.getElementById("focus-progress-fill");
    if (fillEl) {
      fillEl.style.width = `${Math.min(100, (words / this.wordTarget) * 100)}%`;
    }
  }
}

window.focusModeManager = new FocusModeManager();
