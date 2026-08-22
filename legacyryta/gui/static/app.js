// Global State
let activeAST = null;
let activeChapterIndex = 0;
let activeBlockIndex = null;
let presetsCache = {};
let currentViewMode = "split";
let previewZoom = 0.8;
let autosaveTimer = null;
let lastStateHash = "";

// Rail Flyout Navigation State & Renderers
window.activeRailPanel = null;

function toggleRailFlyout(panelId) {
  const flyout = document.getElementById("flyout-panel");
  if (!flyout) return;

  const currentActive = window.activeRailPanel;
  
  document.querySelectorAll(".rail-btn").forEach(btn => btn.classList.remove("active"));

  if (currentActive === panelId) {
    flyout.classList.remove("open");
    window.activeRailPanel = null;
  } else {
    window.activeRailPanel = panelId;
    const btn = document.getElementById(`rail-btn-${panelId}`);
    if (btn) btn.classList.add("active");
    
    renderFlyoutContent(panelId);
    if (panelId === "typography") {
      populateFontDropdowns();
    }
    flyout.classList.add("open");
  }
}

function renderFlyoutContent(panelId) {
  const container = document.getElementById("flyout-inner-content");
  if (!container || !activeAST) return;

  const meta = activeAST.metadata || {};
  const st = activeAST.styling || {};

  let contentHtml = "";

  if (panelId === "meta") {
    contentHtml = `
      <div class="flyout-title">
        <span>Book Properties</span>
        <span class="close-flyout" onclick="toggleRailFlyout('meta')">✕</span>
      </div>
      <div class="field">
        <label>Book Name / Title</label>
        <input type="text" class="input-sm" id="book-meta-title" value="${meta.title || ''}" placeholder="Book Title" oninput="updateBookMetadata('title', this.value)">
      </div>
      <div class="field">
        <label>Subtitle</label>
        <input type="text" class="input-sm" id="book-meta-subtitle" value="${meta.subtitle || ''}" placeholder="Subtitle" oninput="updateBookMetadata('subtitle', this.value)">
      </div>
      <div class="field">
        <label>Author</label>
        <input type="text" class="input-sm" id="book-meta-author" value="${meta.author || ''}" placeholder="Author Name" oninput="updateBookMetadata('author', this.value)">
      </div>
      <div class="field">
        <label>Publisher</label>
        <input type="text" class="input-sm" id="book-meta-publisher" value="${meta.publisher || ''}" placeholder="Publisher Name" oninput="updateBookMetadata('publisher', this.value)">
      </div>
      <div class="field">
        <label>Publisher Logo Path</label>
        <input type="text" class="input-sm" id="book-meta-publisher-logo" value="${meta.publisher_logo || ''}" placeholder="assets/logo.png" oninput="updateBookMetadata('publisher_logo', this.value)">
      </div>
      <div class="field">
        <label>Cover Image Path</label>
        <input type="text" class="input-sm" id="book-meta-cover-image" value="${meta.cover_image || ''}" placeholder="assets/cover.png" oninput="updateBookMetadata('cover_image', this.value)">
      </div>
      <div class="field">
        <label>Back Cover Image Path</label>
        <input type="text" class="input-sm" id="book-meta-back-cover-image" value="${meta.back_cover_image || ''}" placeholder="assets/back_cover.png" oninput="updateBookMetadata('back_cover_image', this.value)">
      </div>
      <div class="field">
        <label>ISBN</label>
        <input type="text" class="input-sm" id="book-meta-isbn" value="${meta.isbn || ''}" placeholder="978-3-16-148410-0" oninput="updateBookMetadata('isbn', this.value)">
      </div>
      <div class="field">
        <label>ISBN (Print)</label>
        <input type="text" class="input-sm" id="book-meta-isbn-print" value="${meta.isbn_print || ''}" placeholder="Print ISBN" oninput="updateBookMetadata('isbn_print', this.value)">
      </div>
      <div class="field">
        <label>ISBN (E-Book)</label>
        <input type="text" class="input-sm" id="book-meta-isbn-ecopy" value="${meta.isbn_ecopy || ''}" placeholder="E-Book ISBN" oninput="updateBookMetadata('isbn_ecopy', this.value)">
      </div>
      <div class="field">
        <label>Edition</label>
        <input type="text" class="input-sm" id="book-meta-edition" value="${meta.edition || ''}" placeholder="Edition" oninput="updateBookMetadata('edition', this.value)">
      </div>
      <div class="field">
        <label>Copyright Year</label>
        <input type="text" class="input-sm" id="book-meta-copyright-year" value="${meta.copyright_year || ''}" placeholder="2026" oninput="updateBookMetadata('copyright_year', this.value)">
      </div>
      <div class="field">
        <label>Copyright Holder</label>
        <input type="text" class="input-sm" id="book-meta-copyright-holder" value="${meta.copyright_holder || ''}" placeholder="Holder Name" oninput="updateBookMetadata('copyright_holder', this.value)">
      </div>
      <div class="field">
        <label>Language</label>
        <input type="text" class="input-sm" id="book-meta-language" value="${meta.language || 'en'}" placeholder="en" oninput="updateBookMetadata('language', this.value)">
      </div>
      <div class="field">
        <label>Series Name</label>
        <input type="text" class="input-sm" id="book-meta-series-name" value="${meta.series_name || ''}" placeholder="Series Name" oninput="updateBookMetadata('series_name', this.value)">
      </div>
      <div class="field">
        <label>Series Number / Vol</label>
        <input type="text" class="input-sm" id="book-meta-series-number" value="${meta.series_number || ''}" placeholder="Vol. 1" oninput="updateBookMetadata('series_number', this.value)">
      </div>
    `;
  } else if (panelId === "presets") {
    contentHtml = `
      <div class="flyout-title">
        <span>Design Presets</span>
        <span class="close-flyout" onclick="toggleRailFlyout('presets')">✕</span>
      </div>
      <div class="field">
        <label>Interior Style Preset</label>
        <select class="select" id="preset-select" onchange="applyPresetSelection(this.value)">
          ${Object.keys(presetsCache || {}).map(p => `<option value="${p}" ${st.preset === p ? 'selected' : ''}>${presetsCache[p].name || p}</option>`).join('')}
        </select>
      </div>
      <p style="font-size:0.75rem; color:var(--text-muted); margin-bottom:14px; font-style:italic;">Select a preset to configure typography, margins, and header styles.</p>
      <div style="display:flex; gap:6px;">
        <button class="btn btn-secondary" onclick="openPresetDesignerModal()" style="flex:1; font-size:0.75rem;"><i class="ti ti-palette"></i> Theme Builder</button>
        <button class="btn btn-secondary" onclick="cloneCurrentPreset()" style="font-size:0.75rem;" title="Clone preset"><i class="ti ti-copy"></i></button>
      </div>
    `;
  } else if (panelId === "page") {
    contentHtml = `
      <div class="flyout-title">
        <span>Page Setup</span>
        <span class="close-flyout" onclick="toggleRailFlyout('page')">✕</span>
      </div>
      <div class="field">
        <label>Trim Size</label>
        <select class="select" id="paper-size" onchange="updateStyleProperty('paper_size', this.value)">
          <option value="6x9" ${st.paper_size === '6x9' ? 'selected' : ''}>6 x 9 in (Trade Book)</option>
          <option value="5.5x8.5" ${st.paper_size === '5.5x8.5' ? 'selected' : ''}>5.5 x 8.5 in (Digest)</option>
          <option value="a5" ${st.paper_size === 'a5' ? 'selected' : ''}>A5 (148 x 210 mm)</option>
        </select>
      </div>
      <div class="field">
        <label>Margins Preset</label>
        <select class="select" onchange="applyMarginPreset(this.value)">
          <option value="standard">Standard (0.75 in)</option>
          <option value="compact">Compact (0.5 in)</option>
          <option value="spacious">Spacious (1.0 in)</option>
        </select>
      </div>
      <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
        <div class="field">
          <label>Top (in)</label>
          <input type="number" class="input-sm" step="0.05" id="margin-top" value="${st.margin_top || 0.75}" oninput="updateStyleProperty('margin_top', parseFloat(this.value))">
        </div>
        <div class="field">
          <label>Bottom (in)</label>
          <input type="number" class="input-sm" step="0.05" id="margin-bottom" value="${st.margin_bottom || 0.75}" oninput="updateStyleProperty('margin_bottom', parseFloat(this.value))">
        </div>
        <div class="field">
          <label>Left (in)</label>
          <input type="number" class="input-sm" step="0.05" id="margin-left" value="${st.margin_left || 0.75}" oninput="updateStyleProperty('margin_left', parseFloat(this.value))">
        </div>
        <div class="field">
          <label>Right (in)</label>
          <input type="number" class="input-sm" step="0.05" id="margin-right" value="${st.margin_right || 0.75}" oninput="updateStyleProperty('margin_right', parseFloat(this.value))">
        </div>
      </div>
      <div class="field">
        <label>Gutter (in)</label>
        <input type="number" class="input-sm" step="0.025" id="gutter" value="${st.gutter || 0.125}" oninput="updateStyleProperty('gutter', parseFloat(this.value))">
      </div>
      <div class="field">
        <label>Numbering Style</label>
        <select class="select" id="page-numbering-style" onchange="updateStyleProperty('page_numbering_style', this.value)">
          <option value="split" ${st.page_numbering_style === 'split' ? 'selected' : ''}>Split (Roman -> Arabic)</option>
          <option value="all_arabic" ${st.page_numbering_style === 'all_arabic' ? 'selected' : ''}>All Arabic</option>
          <option value="all_roman" ${st.page_numbering_style === 'all_roman' ? 'selected' : ''}>All Roman</option>
        </select>
      </div>
      <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
        <div class="field">
          <label>Body Start No.</label>
          <input type="number" class="input-sm" id="page-numbering-start" step="1" value="${st.page_numbering_start || 1}" oninput="updateStyleProperty('page_numbering_start', parseInt(this.value))">
        </div>
        <div class="field">
          <label>Position</label>
          <select class="select" id="page-number-position" onchange="updateStyleProperty('page_number_position', this.value)">
            <option value="bottom_center" ${st.page_number_position === 'bottom_center' ? 'selected' : ''}>Bottom Center</option>
            <option value="bottom_outside" ${st.page_number_position === 'bottom_outside' ? 'selected' : ''}>Bottom Outside</option>
            <option value="top_center" ${st.page_number_position === 'top_center' ? 'selected' : ''}>Top Center</option>
            <option value="top_outside" ${st.page_number_position === 'top_outside' ? 'selected' : ''}>Top Outside</option>
          </select>
        </div>
      </div>
    `;
  } else if (panelId === "typography") {
    contentHtml = `
      <div class="flyout-title">
        <span>Typography & Colors</span>
        <span class="close-flyout" onclick="toggleRailFlyout('typography')">✕</span>
      </div>
      <div class="field">
        <label>Body Font</label>
        <select class="select" id="font-body" onchange="updateStyleProperty('font_body', this.value)">
          <!-- Populated dynamically -->
        </select>
      </div>
      <div class="field">
        <label>Headings Font</label>
        <select class="select" id="font-headings" onchange="updateStyleProperty('font_headings', this.value)">
          <!-- Populated dynamically -->
        </select>
      </div>
      <div class="field">
        <label>Drop Cap Font</label>
        <select class="select" id="font-dropcap" onchange="updateStyleProperty('font_dropcap', this.value)">
          <!-- Populated dynamically -->
        </select>
      </div>
      <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
        <div class="field">
          <label>Body Size (pt)</label>
          <input type="number" class="input-sm" id="font-size-body" step="0.5" value="${st.font_size_body || 10.5}" oninput="updateStyleProperty('font_size_body', parseFloat(this.value))">
        </div>
        <div class="field">
          <label>H1 Size (pt)</label>
          <input type="number" class="input-sm" id="font-size-headings" step="0.5" value="${st.font_size_headings || 20.0}" oninput="updateStyleProperty('font_size_headings', parseFloat(this.value))">
        </div>
      </div>
      <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
        <div class="field">
          <label>Header Size (pt)</label>
          <input type="number" class="input-sm" id="font-size-header" step="0.5" value="${st.font_size_header || 9.0}" oninput="updateStyleProperty('font_size_header', parseFloat(this.value))">
        </div>
        <div class="field">
          <label>Footer Size (pt)</label>
          <input type="number" class="input-sm" id="font-size-footer" step="0.5" value="${st.font_size_footer || 10.0}" oninput="updateStyleProperty('font_size_footer', parseFloat(this.value))">
        </div>
      </div>
      <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
        <div class="field">
          <label>Title Size (pt)</label>
          <input type="number" class="input-sm" id="font-size-title" step="0.5" value="${st.font_size_title || 28.0}" oninput="updateStyleProperty('font_size_title', parseFloat(this.value))">
        </div>
        <div class="field">
          <label>Subtitle Size (pt)</label>
          <input type="number" class="input-sm" id="font-size-subtitle" step="0.5" value="${st.font_size_subtitle || 16.0}" oninput="updateStyleProperty('font_size_subtitle', parseFloat(this.value))">
        </div>
      </div>
      <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
        <div class="field">
          <label>Author Size (pt)</label>
          <input type="number" class="input-sm" id="font-size-author" step="0.5" value="${st.font_size_author || 16.0}" oninput="updateStyleProperty('font_size_author', parseFloat(this.value))">
        </div>
        <div class="field">
          <label>Publisher Size (pt)</label>
          <input type="number" class="input-sm" id="font-size-publisher" step="0.5" value="${st.font_size_publisher || 12.0}" oninput="updateStyleProperty('font_size_publisher', parseFloat(this.value))">
        </div>
      </div>
      <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:4px;">
        <div class="field">
          <label style="font-size:0.6rem;">Ch. Title</label>
          <input type="number" class="input-sm" id="font-size-chapter-title" step="0.5" value="${st.font_size_chapter_title || 18.0}" oninput="updateStyleProperty('font_size_chapter_title', parseFloat(this.value))">
        </div>
        <div class="field">
          <label style="font-size:0.6rem;">Ch. Num</label>
          <input type="number" class="input-sm" id="font-size-chapter-number" step="0.5" value="${st.font_size_chapter_number || 10.0}" oninput="updateStyleProperty('font_size_chapter_number', parseFloat(this.value))">
        </div>
        <div class="field">
          <label style="font-size:0.6rem;">Ch. Sub</label>
          <input type="number" class="input-sm" id="font-size-chapter-subtitle" step="0.5" value="${st.font_size_chapter_subtitle || 11.0}" oninput="updateStyleProperty('font_size_chapter_subtitle', parseFloat(this.value))">
        </div>
      </div>
      <div class="field">
        <label>Primary Color</label>
        <div style="display:flex; align-items:center; gap:8px;">
          <input type="color" id="primary-color" value="${st.primary_color || '#111111'}" style="width:50px; height:32px; cursor:pointer; background:var(--card-bg); border:1px solid var(--border-color); border-radius:6px;" onchange="updateStyleProperty('primary_color', this.value); document.getElementById('primary-hex').textContent = this.value;">
          <span id="primary-hex" style="font-family:monospace; font-size:0.8rem;">${st.primary_color || '#111111'}</span>
        </div>
      </div>
      <div class="field">
        <label>Secondary Accent</label>
        <div style="display:flex; align-items:center; gap:8px;">
          <input type="color" id="secondary-color" value="${st.secondary_color || '#C5A059'}" style="width:50px; height:32px; cursor:pointer; background:var(--card-bg); border:1px solid var(--border-color); border-radius:6px;" onchange="updateStyleProperty('secondary_color', this.value); document.getElementById('secondary-hex').textContent = this.value;">
          <span id="secondary-hex" style="font-family:monospace; font-size:0.8rem;">${st.secondary_color || '#C5A059'}</span>
        </div>
      </div>
    `;
  } else if (panelId === "paragraphs") {
    contentHtml = `
      <div class="flyout-title">
        <span>Paragraphs & Ornaments</span>
        <span class="close-flyout" onclick="toggleRailFlyout('paragraphs')">✕</span>
      </div>
      <div class="field">
        <label>First-Line Indent (em)</label>
        <input type="number" class="input-sm" id="indent-size" step="0.1" value="${st.paragraph_indent || 1.5}" oninput="updateStyleProperty('paragraph_indent', parseFloat(this.value))">
      </div>
      <div class="field">
        <label>Line Spacing / Leading (em)</label>
        <input type="number" class="input-sm" id="line-spacing" step="0.05" value="${st.line_height || 0.65}" oninput="updateStyleProperty('line_height', parseFloat(this.value))">
      </div>
      <div class="field">
        <label>Scene Break Flourish</label>
        <select class="select" id="scene-break-ornament" onchange="updateStyleProperty('scene_break_ornament', this.value)">
          <option value="⁂" ${st.scene_break_ornament === '⁂' ? 'selected' : ''}>⁂ Asterism (⁂)</option>
          <option value="***" ${st.scene_break_ornament === '***' ? 'selected' : ''}>*** Three Asterisks</option>
          <option value="• • •" ${st.scene_break_ornament === '• • •' ? 'selected' : ''}>• • • Bullets</option>
          <option value="⚜" ${st.scene_break_ornament === '⚜' ? 'selected' : ''}>⚜ Fleur-de-lis</option>
          <option value="❦" ${st.scene_break_ornament === '❦' ? 'selected' : ''}>❦ Hedera Leaf</option>
          <option value="❖" ${st.scene_break_ornament === '❖' ? 'selected' : ''}>❖ Diamond</option>
          <option value="───" ${st.scene_break_ornament === '───' ? 'selected' : ''}>─── Rule Line</option>
        </select>
      </div>
      <div class="field">
        <label style="display:flex; align-items:center; gap:6px; cursor:pointer;">
          <input type="checkbox" id="use-dropcap-globally" ${st.use_dropcap_globally ? 'checked' : ''} onchange="updateStyleProperty('use_dropcap_globally', this.checked)">
          <span>Enable Dropcaps Globally</span>
        </label>
      </div>
    `;
  } else if (panelId === "prefix") {
    contentHtml = `
      <div class="flyout-title">
        <span>Prefix Control</span>
        <span class="close-flyout" onclick="toggleRailFlyout('prefix')">✕</span>
      </div>
      <div class="field">
        <label>Chapters Prefix</label>
        <select class="select" id="prefix-top" onchange="updateStyleProperty('heading_numbering_top', this.value)">
          <option value="arabic" ${st.heading_numbering_top === 'arabic' ? 'selected' : ''}>Arabic (Chapter 1)</option>
          <option value="words" ${st.heading_numbering_top === 'words' ? 'selected' : ''}>Words (Chapter One)</option>
          <option value="roman" ${st.heading_numbering_top === 'roman' ? 'selected' : ''}>Roman (Chapter I)</option>
          <option value="none" ${st.heading_numbering_top === 'none' ? 'selected' : ''}>None (Plain Titles)</option>
        </select>
      </div>
      <div class="field">
        <label>Subheadings Prefix</label>
        <select class="select" id="prefix-sub" onchange="updateStyleProperty('heading_numbering_sub', this.value)">
          <option value="none" ${st.heading_numbering_sub === 'none' ? 'selected' : ''}>None (Standard)</option>
          <option value="arabic" ${st.heading_numbering_sub === 'arabic' ? 'selected' : ''}>Arabic (1.1, 1.1.1)</option>
        </select>
      </div>
    `;
  }

  container.innerHTML = contentHtml;
}

function selectBlock(bIdx) {
  if (activeBlockIndex === bIdx) return;
  activeBlockIndex = bIdx;

  document.querySelectorAll(".block").forEach((el, idx) => {
    if (idx === bIdx) {
      el.classList.add("selected");
    } else {
      el.classList.remove("selected");
    }
  });
}

function toggleBlockOption(bIdx, propKey) {
  if (!activeAST || !activeAST.chapters[activeChapterIndex]) return;
  const block = activeAST.chapters[activeChapterIndex].blocks[bIdx];
  if (!block) return;
  block[propKey] = !block[propKey];
  renderActiveChapterEditor();
  renderLivePreview();
  triggerAutoSave();
}

// Undo/Redo Stacks
const undoStack = [];
const redoStack = [];

function saveStateToUndoStack() {
  if (!activeAST) return;
  const stateStr = JSON.stringify({
    ast: activeAST,
    activeChapterIndex: activeChapterIndex,
    activeBlockIndex: activeBlockIndex
  });
  if (undoStack.length > 0 && undoStack[undoStack.length - 1] === stateStr) {
    return;
  }
  undoStack.push(stateStr);
  if (undoStack.length > 50) {
    undoStack.shift();
  }
  redoStack.length = 0; // Clear redo
  updateUndoRedoButtons();
}

function undo() {
  if (undoStack.length <= 1) return;
  const currentState = undoStack.pop();
  redoStack.push(currentState);
  
  const prevState = JSON.parse(undoStack[undoStack.length - 1]);
  activeAST = prevState.ast;
  activeChapterIndex = prevState.activeChapterIndex;
  activeBlockIndex = prevState.activeBlockIndex;
  
  renderWorkspace();
  triggerAutoSave();
  updateUndoRedoButtons();
}

function redo() {
  if (redoStack.length === 0) return;
  const nextStateStr = redoStack.pop();
  undoStack.push(nextStateStr);
  
  const nextState = JSON.parse(nextStateStr);
  activeAST = nextState.ast;
  activeChapterIndex = nextState.activeChapterIndex;
  activeBlockIndex = nextState.activeBlockIndex;
  
  renderWorkspace();
  triggerAutoSave();
  updateUndoRedoButtons();
}

function updateUndoRedoButtons() {
  const undoBtn = document.getElementById("btn-undo");
  const redoBtn = document.getElementById("btn-redo");
  if (undoBtn) {
    undoBtn.disabled = undoStack.length <= 1;
    undoBtn.style.opacity = undoStack.length <= 1 ? "0.5" : "1";
  }
  if (redoBtn) {
    redoBtn.disabled = redoStack.length === 0;
    redoBtn.style.opacity = redoStack.length === 0 ? "0.5" : "1";
  }
}

// Bind keyboard shortcuts
window.addEventListener("keydown", (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'z') {
    e.preventDefault();
    if (e.shiftKey) {
      redo();
    } else {
      undo();
    }
  } else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'y') {
    e.preventDefault();
    redo();
  }
});

const defaultSystemFonts = [
  "EB Garamond", "Georgia", "Times New Roman", "Garamond", "Cinzel", "Playfair Display", "Lora", "Merriweather", "Crimson Pro", "Cardo",
  "Inter", "Montserrat", "Roboto", "Open Sans", "Lato", "Poppins", "Oswald", "Outfit", "Serif", "Sans-Serif"
];
let customFonts = [];

// Toast Notifications Wrapper using Simple Notify
function showNotify(status, title, text) {
  new Notify({
    status: status, // 'success', 'error', 'warning', 'info'
    title: title,
    text: text,
    effect: 'fade',
    speed: 300,
    showIcon: true,
    showCloseButton: true,
    autoclose: true,
    autotime: 3500,
    position: 'right bottom',
    gap: 15,
    distance: 15
  });
}

// Confirmation Promise Wrapper
function showConfirm(title, message, okText = "Delete") {
  return new Promise((resolve) => {
    const overlay = document.getElementById("confirm-modal-overlay");
    const titleEl = document.getElementById("confirm-modal-title");
    const msgEl = document.getElementById("confirm-modal-message");
    const okBtn = document.getElementById("confirm-modal-ok");
    const cancelBtn = document.getElementById("confirm-modal-cancel");

    titleEl.textContent = title;
    msgEl.textContent = message;
    okBtn.textContent = okText;

    overlay.classList.add("active");

    function cleanUp() {
      overlay.classList.remove("active");
      okBtn.onclick = null;
      cancelBtn.onclick = null;
    }

    okBtn.onclick = () => {
      cleanUp();
      resolve(true);
    };

    cancelBtn.onclick = () => {
      cleanUp();
      resolve(false);
    };
  });
}

// Toggle Theme
function toggleTheme() {
  const htmlEl = document.documentElement;
  const currentTheme = htmlEl.getAttribute("data-theme") || "dark";
  const nextTheme = currentTheme === "dark" ? "light" : "dark";
  htmlEl.setAttribute("data-theme", nextTheme);
  document.getElementById("theme-icon").className = nextTheme === "dark" ? "ti ti-moon" : "ti ti-sun";
}

// Toggle Sidebar / Flyout Panel
function toggleSidebar() {
  const flyout = document.getElementById("flyout-panel");
  if (!flyout) return;
  if (flyout.classList.contains("open")) {
    flyout.classList.remove("open");
    window.activeRailPanel = null;
    document.querySelectorAll(".rail-btn").forEach(btn => btn.classList.remove("active"));
  } else {
    toggleRailFlyout('meta');
  }
  window.dispatchEvent(new Event("resize"));
}

function toggleCardCollapse(cardId) {
  const card = document.getElementById(cardId);
  if (card) {
    card.classList.toggle("collapsed");
  }
}

// Resizable Sidebar Setup
function initSidebarResizer() {
  const resizer = document.querySelector(".sidebar-resizer");
  const container = document.querySelector(".main-container");
  if (!resizer || !container) return;

  // Load persistent width from localStorage
  const savedWidth = localStorage.getItem("legacyryta_sidebar_width");
  if (savedWidth) {
    container.style.setProperty("--sidebar-width", savedWidth);
  }

  let startX, startWidth;

  resizer.addEventListener("mousedown", (e) => {
    startX = e.clientX;
    const computedColumns = document.defaultView.getComputedStyle(container).gridTemplateColumns;
    startWidth = parseInt(computedColumns.split(" ")[0]) || 220;
    resizer.classList.add("dragging");
    document.documentElement.addEventListener("mousemove", onMouseMove);
    document.documentElement.addEventListener("mouseup", onMouseUp);
    e.preventDefault();
  });

  function onMouseMove(e) {
    const newWidth = Math.max(160, Math.min(500, startWidth + (e.clientX - startX)));
    container.style.setProperty("--sidebar-width", `${newWidth}px`);
  }

  function onMouseUp() {
    resizer.classList.remove("dragging");
    document.documentElement.removeEventListener("mousemove", onMouseMove);
    document.documentElement.removeEventListener("mouseup", onMouseUp);
    
    // Save to localStorage
    const finalWidth = container.style.getPropertyValue("--sidebar-width");
    localStorage.setItem("legacyryta_sidebar_width", finalWidth);
  }
}

// Preferences & Font Management Modal
function openPreferencesModal() {
  document.getElementById("preferences-overlay").classList.add("active");
  loadCustomFontsList();
}

function closePreferencesModal() {
  document.getElementById("preferences-overlay").classList.remove("active");
}

function openGuideModal() {
  document.getElementById("guide-overlay").classList.add("active");
  switchGuideTab('overview');
}

function closeGuideModal() {
  document.getElementById("guide-overlay").classList.remove("active");
}

function switchGuideTab(tabName) {
  // Hide all panes
  document.querySelectorAll(".guide-tab-pane").forEach(pane => {
    pane.style.display = "none";
  });
  // Deactivate all tab buttons
  document.querySelectorAll(".guide-tabs .tab-btn").forEach(btn => {
    btn.classList.remove("active");
    btn.style.background = "transparent";
    btn.style.color = "var(--text-muted)";
  });

  // Show active pane
  const activePane = document.getElementById(`guide-content-${tabName}`);
  if (activePane) {
    activePane.style.display = "block";
  }
  // Activate clicked tab button
  const activeBtn = document.getElementById(`tab-btn-${tabName}`);
  if (activeBtn) {
    activeBtn.classList.add("active");
    activeBtn.style.background = "var(--border-color)";
    activeBtn.style.color = "var(--text-main)";
  }
}

async function loadCustomFontsList() {
  try {
    const res = await fetch("/api/fonts");
    if (res.ok) {
      const data = await res.json();
      customFonts = data.fonts || [];
      renderPreferencesFontsList();
      populateFontDropdowns();
    }
  } catch (err) {
    console.error("Failed to load custom fonts list", err);
  }
}

function renderPreferencesFontsList() {
  const container = document.getElementById("installed-fonts-list");
  if (!container) return;
  container.innerHTML = "";

  if (customFonts.length === 0) {
    container.innerHTML = `<div style="padding: 0.75rem; text-align: center; color: var(--text-muted); font-size: 0.8rem;">No custom fonts installed.</div>`;
    return;
  }

  customFonts.forEach(font => {
    const row = document.createElement("div");
    row.className = "font-item-row";
    row.innerHTML = `
      <span>${font}</span>
      <button class="btn-icon" onclick="deleteInstalledFont('${font}')" title="Delete Font" style="color: var(--danger); border: none; background: none; cursor: pointer;">
        <i class="ti ti-trash" style="font-size: 1.1rem;"></i>
      </button>
    `;
    container.appendChild(row);
  });
}

// Google Fonts Autocomplete list
const curatedGoogleFonts = [
  "Cinzel", "Cinzel Decorative", "EB Garamond", "Playfair Display", "Lora", "Merriweather", "PT Serif", 
  "Crimson Pro", "Cardo", "Alegreya", "Cormorant Garamond", "Gentium Book Plus", "Prata", "Domine",
  "Libre Baskerville", "Inter", "Montserrat", "Roboto", "Open Sans", "Lato", "Poppins", "Oswald", 
  "Work Sans", "Outfit", "Raleway", "Nunito", "Rubik", "Fira Sans", "Quicksand", "Playfair Display SC"
];

function handleFontSearchInput(query) {
  const container = document.getElementById("font-search-autocomplete");
  if (!container) return;
  container.innerHTML = "";
  
  const val = query.trim().toLowerCase();
  if (!val) {
    container.style.display = "none";
    return;
  }

  const filtered = curatedGoogleFonts.filter(f => f.toLowerCase().includes(val));
  if (filtered.length === 0) {
    container.innerHTML = `<div style="padding: 0.35rem 0.6rem; color: var(--text-muted); font-size: 0.8rem;">Press Enter to add "${query}"</div>`;
    container.style.display = "block";
    return;
  }

  filtered.forEach(font => {
    const item = document.createElement("div");
    item.className = "font-search-item";
    item.textContent = font;
    item.onclick = () => {
      document.getElementById("font-search-input").value = font;
      container.style.display = "none";
    };
    container.appendChild(item);
  });
  container.style.display = "block";
}

async function addCustomGoogleFont() {
  const input = document.getElementById("font-search-input");
  const family = input.value.trim();
  if (!family) {
    showNotify("warning", "Empty Font Name", "Please enter a valid font family name.");
    return;
  }

  setLoader(true, `Downloading font "${family}" from Google Fonts...`);
  try {
    const res = await fetch("/api/fonts/add", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ family })
    });
    if (res.ok) {
      const data = await res.json();
      customFonts = data.fonts || [];
      input.value = "";
      document.getElementById("font-search-autocomplete").style.display = "none";
      renderPreferencesFontsList();
      populateFontDropdowns();
      
      // Inject dynamically loaded font stylesheet to DOM
      let fontLink = document.getElementById("dynamic-fonts-stylesheet");
      if (!fontLink) {
        fontLink = document.createElement("link");
        fontLink.id = "dynamic-fonts-stylesheet";
        fontLink.rel = "stylesheet";
        fontLink.href = "/static/fonts/fonts.css?t=" + new Date().getTime();
        document.head.appendChild(fontLink);
      } else {
        fontLink.href = "/static/fonts/fonts.css?t=" + new Date().getTime();
      }
      
      showNotify("success", "Font Installed", `Font "${family}" downloaded and ready to use offline.`);
    } else {
      const err = await res.json();
      showNotify("error", "Failed to Install Font", err.detail || "Make sure spelling matches Google Fonts catalog.");
    }
  } catch (err) {
    showNotify("error", "Network Error", err.message);
  } finally {
    setLoader(false);
  }
}

async function deleteInstalledFont(family) {
  const confirmed = await showConfirm("Delete Custom Font", `Are you sure you want to delete "${family}"? This will remove all downloaded files offline.`, "Delete");
  if (!confirmed) return;

  setLoader(true, `Deleting font "${family}"...`);
  try {
    const res = await fetch("/api/fonts/delete", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ family })
    });
    if (res.ok) {
      const data = await res.json();
      customFonts = data.fonts || [];
      renderPreferencesFontsList();
      populateFontDropdowns();
      
      // Force reload fonts.css
      const fontLink = document.getElementById("dynamic-fonts-stylesheet");
      if (fontLink) {
        fontLink.href = "/static/fonts/fonts.css?t=" + new Date().getTime();
      }
      
      showNotify("success", "Font Deleted", `Font "${family}" successfully deleted.`);
    } else {
      const err = await res.json();
      showNotify("error", "Deletion Failed", err.detail || "Server error");
    }
  } catch (err) {
    showNotify("error", "Error", err.message);
  } finally {
    setLoader(false);
  }
}

function populateFontDropdowns() {
  const allFonts = Array.from(new Set([...defaultSystemFonts, ...customFonts])).sort();

  const selects = [
    document.getElementById("font-body"),
    document.getElementById("font-headings"),
    document.getElementById("font-dropcap"), // global drop cap
    document.getElementById("preset-design-fontbody"),
    document.getElementById("preset-design-fontheadings"),
    document.getElementById("preset-design-fontdropcap")
  ];

  selects.forEach(select => {
    if (!select) return;
    const currentVal = select.value;
    select.innerHTML = "";
    allFonts.forEach(font => {
      const opt = document.createElement("option");
      opt.value = font;
      opt.textContent = font;
      select.appendChild(opt);
    });
    if (currentVal && allFonts.includes(currentVal)) {
      select.value = currentVal;
    }
  });
}

// View Modes
function setViewMode(mode) {
  currentViewMode = mode;
  const container = document.getElementById("view-layout-container");
  const editorBtn = document.getElementById("view-mode-editor");
  const splitBtn = document.getElementById("view-mode-split");
  const previewBtn = document.getElementById("view-mode-preview");

  // Reset active states
  editorBtn.classList.remove("active");
  splitBtn.classList.remove("active");
  previewBtn.classList.remove("active");

  if (mode === "editor") {
    container.className = "view-layout-container";
    container.style.gridTemplateColumns = "1fr";
    container.children[0].style.display = "flex"; // Show editor
    container.children[1].style.display = "none"; // Hide preview
    editorBtn.classList.add("active");
  } else if (mode === "preview") {
    container.className = "view-layout-container";
    container.style.gridTemplateColumns = "1fr";
    container.children[0].style.display = "none"; // Hide editor
    container.children[1].style.display = "flex"; // Show preview
    previewBtn.classList.add("active");
  } else {
    // Split view
    container.className = "view-layout-container split-screen";
    container.style.gridTemplateColumns = "1fr 1fr";
    container.children[0].style.display = "flex";
    container.children[1].style.display = "flex";
    splitBtn.classList.add("active");
  }
  renderLivePreview();
}

// Zoom adjustments
function adjustPreviewZoom(amount) {
  previewZoom = Math.max(0.3, Math.min(2.0, previewZoom + amount));
  document.getElementById("zoom-label").textContent = `${Math.round(previewZoom * 100)}%`;
  renderLivePreview();
}

// Load available presets immediately
async function loadPresets(selectedPresetName = null) {
  try {
    const res = await fetch("/api/presets");
    if (res.ok) {
      presetsCache = await res.json();
      renderPresetDropdown(selectedPresetName);
    }
  } catch (err) {
    console.error("Failed to load presets", err);
  }
}

function renderPresetDropdown(selectedPresetName = null) {
  const select = document.getElementById("preset-select");
  select.innerHTML = "";

  Object.keys(presetsCache).forEach(name => {
    const opt = document.createElement("option");
    opt.value = name;
    opt.textContent = name.charAt(0).toUpperCase() + name.slice(1);
    select.appendChild(opt);
  });

  if (selectedPresetName && presetsCache[selectedPresetName]) {
    select.value = selectedPresetName;
  } else if (activeAST && activeAST.styling.preset) {
    select.value = activeAST.styling.preset;
  }
  updatePresetActionButtons();
}

function updatePresetActionButtons() {
  const select = document.getElementById("preset-select");
  const editBtn = document.getElementById("btn-edit-preset");
  const deleteBtn = document.getElementById("btn-delete-preset");
  if (!select || !editBtn || !deleteBtn) return;
  
  const current = select.value;
  editBtn.disabled = false;
  editBtn.style.opacity = "1";
  
  const defaults = ["classic", "christian", "inspirational", "modern", "academic"];
  const isDefault = defaults.includes(current);
  
  deleteBtn.disabled = false;
  deleteBtn.style.opacity = "1";
  if (isDefault) {
    deleteBtn.innerHTML = `<i class="ti ti-rotate-back"></i> Restore`;
    deleteBtn.title = "Restore Default Base Preset";
  } else {
    deleteBtn.innerHTML = `<i class="ti ti-trash"></i> Delete`;
    deleteBtn.title = "Delete Custom Preset";
  }
}

// Preset Designer Modal handling
let isCreatingNewPreset = true;

function openPresetDesigner(isNew = true) {
  isCreatingNewPreset = isNew;
  const overlay = document.getElementById("preset-designer-overlay");
  overlay.classList.add("active");

  const modalTitle = document.getElementById("preset-modal-title");
  const nameInput = document.getElementById("preset-design-name");

  if (isNew) {
    modalTitle.textContent = "Design Style Preset";
    nameInput.value = "";
    nameInput.disabled = false;

    // Load default values
    document.getElementById("preset-design-paper").value = "6x9";
    document.getElementById("preset-design-gutter").value = "0.125";
    document.getElementById("preset-design-margintop").value = "0.8";
    document.getElementById("preset-design-marginbottom").value = "0.8";
    document.getElementById("preset-design-marginleft").value = "0.8";
    document.getElementById("preset-design-marginright").value = "0.8";
    document.getElementById("preset-design-fontbody").value = "EB Garamond";
    document.getElementById("preset-design-fontheadings").value = "EB Garamond";
    document.getElementById("preset-design-fontdropcap").value = "EB Garamond";
    document.getElementById("preset-design-sizebody").value = "11";
    document.getElementById("preset-design-sizeheadings").value = "20";
    document.getElementById("preset-design-sizeheader").value = "9";
    document.getElementById("preset-design-sizefooter").value = "10";
    document.getElementById("preset-design-sizetitle").value = "28";
    document.getElementById("preset-design-sizesubtitle").value = "16";
    document.getElementById("preset-design-sizeauthor").value = "16";
    document.getElementById("preset-design-sizepublisher").value = "12";
    document.getElementById("preset-design-sizechtitle").value = "18";
    document.getElementById("preset-design-sizechnum").value = "10";
    document.getElementById("preset-design-sizechsub").value = "11";
    document.getElementById("preset-design-colorprimary").value = "#000000";
    document.getElementById("preset-design-colorsecondary").value = "#555555";
    document.getElementById("preset-design-prefix-top").value = "arabic";
    document.getElementById("preset-design-prefix-sub").value = "none";
    document.getElementById("preset-design-use-dropcap-globally").checked = false;
  } else {
    const current = document.getElementById("preset-select").value;
    const config = presetsCache[current];
    if (!config) return;

    modalTitle.textContent = `Edit Preset: ${current}`;
    nameInput.value = current;
    nameInput.disabled = true;

    document.getElementById("preset-design-paper").value = config.paper_size || "6x9";
    document.getElementById("preset-design-gutter").value = config.gutter || "0";
    document.getElementById("preset-design-margintop").value = config.margin_top || "0.8";
    document.getElementById("preset-design-marginbottom").value = config.margin_bottom || "0.8";
    document.getElementById("preset-design-marginleft").value = config.margin_left || "0.8";
    document.getElementById("preset-design-marginright").value = config.margin_right || "0.8";
    document.getElementById("preset-design-fontbody").value = config.font_body || "EB Garamond";
    document.getElementById("preset-design-fontheadings").value = config.font_headings || "EB Garamond";
    document.getElementById("preset-design-fontdropcap").value = config.font_dropcap || "EB Garamond";
    document.getElementById("preset-design-sizebody").value = config.font_size_body || "11";
    document.getElementById("preset-design-sizeheadings").value = config.font_size_headings || "20";
    document.getElementById("preset-design-sizeheader").value = config.font_size_header || "9";
    document.getElementById("preset-design-sizefooter").value = config.font_size_footer || "10";
    document.getElementById("preset-design-sizetitle").value = config.font_size_title || "28";
    document.getElementById("preset-design-sizesubtitle").value = config.font_size_subtitle || "16";
    document.getElementById("preset-design-sizeauthor").value = config.font_size_author || "16";
    document.getElementById("preset-design-sizepublisher").value = config.font_size_publisher || "12";
    document.getElementById("preset-design-sizechtitle").value = config.font_size_chapter_title || "18";
    document.getElementById("preset-design-sizechnum").value = config.font_size_chapter_number || "10";
    document.getElementById("preset-design-sizechsub").value = config.font_size_chapter_subtitle || "11";
    document.getElementById("preset-design-colorprimary").value = config.primary_color || "#000000";
    document.getElementById("preset-design-colorsecondary").value = config.secondary_color || "#555555";
    document.getElementById("preset-design-prefix-top").value = config.heading_numbering_top || "arabic";
    document.getElementById("preset-design-prefix-sub").value = config.heading_numbering_sub || "none";
    document.getElementById("preset-design-use-dropcap-globally").checked = config.use_dropcap_globally || false;
  }
  
  // Render live preview initially
  updatePresetDesignerPreview();
}

function closePresetDesigner() {
  document.getElementById("preset-designer-overlay").classList.remove("active");
}

function updatePresetDesignerPreview() {
  const previewBox = document.getElementById("preset-design-preview-box");
  if (!previewBox) return;

  const fontBody = document.getElementById("preset-design-fontbody").value;
  const fontHeadings = document.getElementById("preset-design-fontheadings").value;
  const fontDropcap = document.getElementById("preset-design-fontdropcap").value;
  const sizeBody = document.getElementById("preset-design-sizebody").value;
  const sizeChTitle = document.getElementById("preset-design-sizechtitle").value;
  const sizeChNum = document.getElementById("preset-design-sizechnum").value;
  const sizeChSub = document.getElementById("preset-design-sizechsub").value;
  const colorPrimary = document.getElementById("preset-design-colorprimary").value;
  const colorSecondary = document.getElementById("preset-design-colorsecondary").value;
  const useDropcap = document.getElementById("preset-design-use-dropcap-globally").checked;

  // Apply typography values to sample preview elements
  previewBox.style.fontFamily = `"${fontBody}", Georgia, serif`;
  previewBox.style.color = colorPrimary;

  const numEl = previewBox.querySelector(".preview-ch-num");
  if (numEl) {
    numEl.style.fontFamily = `"${fontHeadings}", sans-serif`;
    numEl.style.fontSize = `${sizeChNum}pt`;
    numEl.style.color = colorSecondary;
  }

  const titleEl = previewBox.querySelector(".preview-ch-title");
  if (titleEl) {
    titleEl.style.fontFamily = `"${fontHeadings}", sans-serif`;
    titleEl.style.fontSize = `${sizeChTitle}pt`;
    titleEl.style.color = colorPrimary;
  }

  const subEl = previewBox.querySelector(".preview-ch-sub");
  if (subEl) {
    subEl.style.fontFamily = `"${fontHeadings}", sans-serif`;
    subEl.style.fontSize = `${sizeChSub}pt`;
    subEl.style.color = colorSecondary;
  }

  const pEl = previewBox.querySelector(".preview-paragraph");
  if (pEl) {
    pEl.style.fontSize = `${sizeBody}pt`;
    pEl.style.lineHeight = "1.6";

    const dropcapEl = pEl.querySelector(".preview-dropcap");
    if (dropcapEl) {
      if (useDropcap) {
        dropcapEl.style.display = "block";
        dropcapEl.style.fontFamily = `"${fontDropcap}", Georgia, serif`;
        dropcapEl.style.color = colorPrimary;
      } else {
        dropcapEl.style.display = "none";
      }
    }
  }
}

async function saveDesignedPreset() {
  const name = document.getElementById("preset-design-name").value.trim().toLowerCase();
  if (!name) {
    showNotify("warning", "Invalid Preset Name", "Please enter a valid unique name for the preset.");
    return;
  }

  const presetData = {
    preset: name,
    paper_size: document.getElementById("preset-design-paper").value,
    margin_top: parseFloat(document.getElementById("preset-design-margintop").value),
    margin_bottom: parseFloat(document.getElementById("preset-design-marginbottom").value),
    margin_left: parseFloat(document.getElementById("preset-design-marginleft").value),
    margin_right: parseFloat(document.getElementById("preset-design-marginright").value),
    gutter: parseFloat(document.getElementById("preset-design-gutter").value),
    font_body: document.getElementById("preset-design-fontbody").value,
    font_headings: document.getElementById("preset-design-fontheadings").value,
    font_dropcap: document.getElementById("preset-design-fontdropcap").value,
    font_size_body: parseFloat(document.getElementById("preset-design-sizebody").value),
    font_size_headings: parseFloat(document.getElementById("preset-design-sizeheadings").value),
    font_size_header: parseFloat(document.getElementById("preset-design-sizeheader").value),
    font_size_footer: parseFloat(document.getElementById("preset-design-sizefooter").value),
    font_size_title: parseFloat(document.getElementById("preset-design-sizetitle").value),
    font_size_subtitle: parseFloat(document.getElementById("preset-design-sizesubtitle").value),
    font_size_author: parseFloat(document.getElementById("preset-design-sizeauthor").value),
    font_size_publisher: parseFloat(document.getElementById("preset-design-sizepublisher").value),
    font_size_chapter_title: parseFloat(document.getElementById("preset-design-sizechtitle").value),
    font_size_chapter_number: parseFloat(document.getElementById("preset-design-sizechnum").value),
    font_size_chapter_subtitle: parseFloat(document.getElementById("preset-design-sizechsub").value),
    primary_color: document.getElementById("preset-design-colorprimary").value,
    secondary_color: document.getElementById("preset-design-colorsecondary").value,
    heading_numbering_top: document.getElementById("preset-design-prefix-top").value,
    heading_numbering_sub: document.getElementById("preset-design-prefix-sub").value,
    use_dropcap_globally: document.getElementById("preset-design-use-dropcap-globally").checked
  };

  try {
    const res = await fetch("/api/presets", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(presetData)
    });
    if (res.ok) {
      const body = await res.json();
      presetsCache = body.presets;
      renderPresetDropdown(name);
      closePresetDesigner();
      if (activeAST) {
        applyPresetSelection(name);
      }
      showNotify("success", "Preset Saved", `Custom preset "${name}" saved successfully.`);
    } else {
      const err = await res.json();
      showNotify("error", "Error Saving Preset", err.detail || "Server error");
    }
  } catch (err) {
    showNotify("error", "Request Failed", err.message);
  }
}

async function deleteActivePreset() {
  const name = document.getElementById("preset-select").value;
  const defaults = ["classic", "christian", "inspirational", "modern", "academic"];
  const isDefault = defaults.includes(name);

  let confirmMsg = `Are you sure you want to delete the custom preset "${name}"?`;
  let okText = "Delete";
  if (isDefault) {
    confirmMsg = `Are you sure you want to restore the base default settings for the "${name}" preset? This deletes your custom overrides.`;
    okText = "Restore";
  }

  const confirmed = await showConfirm(isDefault ? "Restore Default Preset" : "Delete Preset", confirmMsg, okText);
  if (!confirmed) return;

  try {
    const res = await fetch(`/api/presets/${name}`, {
      method: "DELETE"
    });
    if (res.ok) {
      const body = await res.json();
      presetsCache = body.presets;
      renderPresetDropdown(name);
      if (activeAST) {
        applyPresetSelection(name);
      }
      showNotify("success", isDefault ? "Preset Restored" : "Preset Deleted", isDefault ? `Preset "${name}" restored to system default.` : `Custom preset "${name}" has been deleted.`);
    } else {
      const err = await res.json();
      showNotify("error", "Action Failed", err.detail || "Server error");
    }
  } catch (err) {
    showNotify("error", "Error", err.message);
  }
}

// Toggle loader modal
function setLoader(show, text = "Processing...") {
  const overlay = document.getElementById("loader-overlay");
  document.getElementById("loader-text").textContent = text;
  if (show) {
    overlay.classList.add("active");
  } else {
    overlay.classList.remove("active");
  }
}

// Ingest a fresh manuscript file (.docx or .md)
async function parseManuscriptFile(event) {
  const file = event.target.files[0];
  if (!file) return;

  const formData = new FormData();
  formData.append("file", file);

  setLoader(true, "Ingesting manuscript file...");
  try {
    const res = await fetch("/api/parse", {
      method: "POST",
      body: formData
    });
    if (res.ok) {
      activeAST = await res.json();
      activeChapterIndex = 0;

      undoStack.length = 0;
      redoStack.length = 0;
      saveStateToUndoStack();

      // Clear any old autosave now that a fresh book is parsed
      fetch("/api/project/autosave", { method: "DELETE" });
      localStorage.removeItem("legacyryta_autosave");

      renderWorkspace();
      startAutosaveLoop();
      showNotify("success", "Manuscript Ingested", "Manuscript loaded successfully.");
    } else {
      const err = await res.json();
      showNotify("error", "Ingestion Failed", err.detail || "Failed to parse file");
    }
  } catch (err) {
    showNotify("error", "Request Failed", err.message);
  } finally {
    setLoader(false);
    event.target.value = ""; // reset input
  }
}

// Import project file (.lrproj)
async function importProjectFile(event) {
  const file = event.target.files[0];
  if (!file) return;

  const formData = new FormData();
  formData.append("file", file);

  setLoader(true, "Importing project package...");
  try {
    const res = await fetch("/api/project/import", {
      method: "POST",
      body: formData
    });
    if (res.ok) {
      activeAST = await res.json();
      activeChapterIndex = 0;
      
      undoStack.length = 0;
      redoStack.length = 0;
      saveStateToUndoStack();

      // Load fonts list in case the import extracted custom fonts offline!
      await loadCustomFontsList();
      
      renderWorkspace();
      startAutosaveLoop();
      showNotify("success", "Project Imported", "LegacyRyta project imported successfully.");
    } else {
      const err = await res.json();
      showNotify("error", "Import Failed", err.detail || "Failed to import project");
    }
  } catch (err) {
    showNotify("error", "Request Failed", err.message);
  } finally {
    setLoader(false);
    event.target.value = ""; // reset input
  }
}

// Export current project file
async function exportProjectFile() {
  if (!activeAST) {
    showNotify("warning", "No Project", "Please load or import a manuscript project first.");
    return;
  }

  setLoader(true, "Exporting project package...");
  try {
    const res = await fetch("/api/project/export", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(activeAST)
    });
    if (res.ok) {
      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `${activeAST.metadata.title.toLowerCase().replace(/[^a-z0-9]/g, "_")}.lrproj`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      showNotify("success", "Project Exported", "Project downloaded successfully.");
    } else {
      showNotify("error", "Export Failed", "Failed to export project.");
    }
  } catch (err) {
    showNotify("error", "Error", err.message);
  } finally {
    setLoader(false);
  }
}

// Compile and download document
async function compileBookOutput(target) {
  if (!activeAST) {
    showNotify("warning", "No Project", "Please load a manuscript project first.");
    return;
  }

  const realTarget = document.getElementById("target-select").value;

  setLoader(true, `Compiling output using Typst/EPUB (${realTarget})...`);
  try {
    const res = await fetch(`/api/compile?target=${realTarget}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(activeAST)
    });
    if (res.ok) {
      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = realTarget === "epub" ? "output.epub" : `output_${realTarget}.pdf`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      showNotify("success", "Compilation Successful", `${realTarget.toUpperCase()} build completed.`);
    } else {
      const err = await res.json();
      showNotify("error", "Compilation Failed", err.detail || "Server error");
    }
  } catch (err) {
    showNotify("error", "Error", err.message);
  } finally {
    setLoader(false);
  }
}

// Update styling fields based on preset selection
function applyPresetSelection(presetName) {
  if (!activeAST) return;
  const presetData = presetsCache[presetName];
  if (presetData) {
    activeAST.styling = { ...presetData };
    syncStyleFieldsToUI();
    renderLivePreview();
  }
}

function applyMarginPreset(preset) {
  if (!activeAST) return;
  saveStateToUndoStack();
  
  let top = 0.75, bottom = 0.75, left = 0.75, right = 0.75;
  
  if (preset === "compact") {
    top = 0.5; bottom = 0.5; left = 0.625; right = 0.5;
  } else if (preset === "spacious") {
    top = 1.0; bottom = 1.0; left = 1.125; right = 0.875;
  }
  
  activeAST.styling.margin_top = top;
  activeAST.styling.margin_bottom = bottom;
  activeAST.styling.margin_left = left;
  activeAST.styling.margin_right = right;
  
  setVal("margin-top", top);
  setVal("margin-bottom", bottom);
  setVal("margin-left", left);
  setVal("margin-right", right);
  
  renderLivePreview();
  triggerAutoSave();
}

// Helper to update cover and back cover image previews in the sidebar
function syncCoverPreviews() {
  if (!activeAST) return;
  
  const coverImg = activeAST.metadata.cover_image;
  const coverContainer = document.getElementById("cover-image-preview-container");
  const coverPreview = document.getElementById("cover-image-preview");
  if (coverContainer && coverPreview) {
    if (coverImg) {
      coverPreview.src = coverImg;
      coverContainer.style.display = "block";
    } else {
      coverContainer.style.display = "none";
    }
  }

  const backCoverImg = activeAST.metadata.back_cover_image;
  const backCoverContainer = document.getElementById("back-cover-image-preview-container");
  const backCoverPreview = document.getElementById("back-cover-image-preview");
  if (backCoverContainer && backCoverPreview) {
    if (backCoverImg) {
      backCoverPreview.src = backCoverImg;
      backCoverContainer.style.display = "block";
    } else {
      backCoverContainer.style.display = "none";
    }
  }
}

// Sync active AST metadata and styling options back to input fields
function setVal(id, val) {
  const el = document.getElementById(id);
  if (el) el.value = (val !== undefined && val !== null) ? val : "";
}

function setText(id, txt) {
  const el = document.getElementById(id);
  if (el) el.textContent = (txt !== undefined && txt !== null) ? txt : "";
}

function setChecked(id, chk) {
  const el = document.getElementById(id);
  if (el) el.checked = !!chk;
}

function syncStyleFieldsToUI() {
  if (!activeAST) return;

  // Metadata
  setVal("book-meta-title", activeAST.metadata.title);
  setVal("book-meta-subtitle", activeAST.metadata.subtitle);
  setVal("book-meta-author", activeAST.metadata.author);
  setVal("book-meta-publisher", activeAST.metadata.publisher);
  setVal("book-meta-publisher-logo", activeAST.metadata.publisher_logo);
  setVal("book-meta-cover-image", activeAST.metadata.cover_image);
  setVal("book-meta-back-cover-image", activeAST.metadata.back_cover_image);
  setVal("book-meta-language", activeAST.metadata.language || "en");
  setVal("book-meta-series-name", activeAST.metadata.series_name);
  setVal("book-meta-series-number", activeAST.metadata.series_number);
  setVal("book-meta-isbn-print", activeAST.metadata.isbn_print);
  setVal("book-meta-isbn-ecopy", activeAST.metadata.isbn_ecopy);
  setVal("book-meta-edition", activeAST.metadata.edition);
  setVal("book-meta-copyright-year", activeAST.metadata.copyright_year);
  setVal("book-meta-copyright-holder", activeAST.metadata.copyright_holder);

  const style = activeAST.styling || {};
  setVal("preset-select", style.preset);
  setVal("paper-size", style.paper_size);
  setVal("margin-top", style.margin_top);
  setVal("margin-bottom", style.margin_bottom);
  setVal("margin-left", style.margin_left);
  setVal("margin-right", style.margin_right);
  setVal("gutter", style.gutter);
  setVal("font-body", style.font_body);
  setVal("font-headings", style.font_headings);
  setVal("font-dropcap", style.font_dropcap || style.font_body);
  setChecked("use-dropcap-globally", style.use_dropcap_globally);

  setVal("font-size-body", style.font_size_body || 11.0);
  setVal("font-size-headings", style.font_size_headings || 20.0);
  setVal("font-size-header", style.font_size_header || 9.0);
  setVal("font-size-footer", style.font_size_footer || 10.0);
  setVal("font-size-title", style.font_size_title || 28.0);
  setVal("font-size-subtitle", style.font_size_subtitle || 16.0);
  setVal("font-size-author", style.font_size_author || 16.0);
  setVal("font-size-publisher", style.font_size_publisher || 12.0);
  setVal("font-size-chapter-title", style.font_size_chapter_title || 18.0);
  setVal("font-size-chapter-number", style.font_size_chapter_number || 10.0);
  setVal("font-size-chapter-subtitle", style.font_size_chapter_subtitle || 11.0);

  setVal("primary-color", style.primary_color);
  setText("primary-hex", style.primary_color);
  setVal("secondary-color", style.secondary_color);
  setText("secondary-hex", style.secondary_color);

  setVal("prefix-top", style.heading_numbering_top || "arabic");
  setVal("prefix-sub", style.heading_numbering_sub || "none");

  setVal("page-numbering-style", style.page_numbering_style || "split");
  setVal("page-numbering-start", style.page_numbering_start || 1);
  setVal("page-number-position", style.page_number_position || "bottom_center");

  setVal("first-paragraph-style", style.first_paragraph_style);
  setVal("scene-break-style", style.scene_break_style);
  setVal("scene-break-ornament", style.scene_break_ornament);

  updatePresetActionButtons();
  syncCoverPreviews();
}

// Update metadata properties
function updateBookMetadata(key, val) {
  if (!activeAST) return;
  activeAST.metadata[key] = val;
  if (key === 'title') {
    document.getElementById("book-title-display").textContent = val || "Untethered Manuscript";
  }
  if (key === 'author') {
    document.getElementById("book-author-display").textContent = `By ${val || "Anonymous"}`;
  }
  if (key === 'cover_image' || key === 'back_cover_image') {
    syncCoverPreviews();
  }
  renderLivePreview();
}

// Update styling options
function updateStyleProperty(key, val) {
  if (!activeAST) return;
  activeAST.styling[key] = val;
  renderLivePreview();
}

function updateColorProperty(key, val) {
  if (!activeAST) return;
  activeAST.styling[key] = val;
  document.getElementById(`${key.replace('_', '-')}-hex`).textContent = val;
  renderLivePreview();
}

function updateCompileButton(val) {
  const btn = document.getElementById("btn-compile");
  if (val === "epub") {
    btn.innerHTML = `<i class="ti ti-book" style="font-size:1.1rem; margin-right:0.25rem;"></i> Build EPUB`;
  } else {
    btn.innerHTML = `<i class="ti ti-file-type-pdf" style="font-size:1.1rem; margin-right:0.25rem;"></i> Build PDF`;
  }
}

// WYSIWYG Exec cmd helper
function execCmd(command) {
  document.execCommand(command, false, null);
}

// Render entire workspace after AST loading
function renderWorkspace() {
  if (!activeAST) return;

  // Auto-sort chapters list such that Front Matter is first, then Body, then Back Matter
  const frontMatterTypes = ["half_title", "title_page", "copyright", "dedication", "epigraph", "foreword", "preface", "acknowledgements", "toc", "introduction"];
  const backMatterTypes = ["appendix", "bibliography", "references", "glossary", "index", "about_author", "other_books", "colophon"];

  const frontMatter = [];
  const body = [];
  const back = [];

  activeAST.chapters.forEach(ch => {
    const sType = ch.section_type || "chapter";
    if (frontMatterTypes.includes(sType)) {
      frontMatter.push(ch);
    } else if (backMatterTypes.includes(sType)) {
      back.push(ch);
    } else {
      body.push(ch);
    }
  });

  const currentActiveCh = activeAST.chapters[activeChapterIndex];
  activeAST.chapters = [...frontMatter, ...body, ...back];
  
  if (currentActiveCh) {
    activeChapterIndex = activeAST.chapters.indexOf(currentActiveCh);
    if (activeChapterIndex === -1) activeChapterIndex = 0;
  }

  // Rebuild TOC while preserving existing settings if any
  const oldToc = activeAST.toc || [];
  activeAST.toc = activeAST.chapters.map((ch, idx) => {
    const existing = oldToc.find(t => t.title === ch.title && t.chapter_index === idx) || 
                     oldToc.find(t => t.title === ch.title) || 
                     oldToc[idx];
    return {
      chapter_index: idx,
      title: ch.title,
      visible: existing ? existing.visible : true,
      level: existing ? existing.level : (ch.section_type === "part" ? 1 : (ch.section_type === "chapter" ? 2 : 3))
    };
  });

  // Update book titles
  document.getElementById("book-title-display").textContent = activeAST.metadata.title || "Untethered Manuscript";
  document.getElementById("book-author-display").textContent = `By ${activeAST.metadata.author || "Anonymous"}`;

  // Update sidebar controls
  syncStyleFieldsToUI();

  // Render chapters list grouped by section category
  const listContainer = document.getElementById("chapter-list");
  listContainer.innerHTML = "";

  const frontMatterItems = [];
  const bodyItems = [];
  const backMatterItems = [];

  activeAST.chapters.forEach((ch, idx) => {
    const item = { ch, idx };
    const sType = ch.section_type || "chapter";
    if (frontMatterTypes.includes(sType)) {
      frontMatterItems.push(item);
    } else if (backMatterTypes.includes(sType)) {
      backMatterItems.push(item);
    } else {
      bodyItems.push(item);
    }
  });

  function renderGroup(title, items, defaultType) {
    const groupHeader = document.createElement("div");
    groupHeader.className = "sidebar-group-header";
    groupHeader.style.cssText = "display:flex; justify-content:space-between; align-items:center; font-size:0.7rem; font-weight:600; color:var(--text-muted); text-transform:uppercase; margin-top:0.75rem; margin-bottom:0.35rem; padding-left:0.5rem; padding-right:0.5rem; letter-spacing:0.05em;";
    
    groupHeader.innerHTML = `
      <span>${title}</span>
      <button class="btn-icon" onclick="addNewSection('${defaultType}')" title="Add Section to ${title}" style="color:var(--primary); padding:2px; display:flex; align-items:center; border:none; background:none; cursor:pointer;">
        <i class="ti ti-circle-plus" style="font-size:1.1rem; color:var(--accent);"></i>
      </button>
    `;
    listContainer.appendChild(groupHeader);

    if (items.length === 0) {
      const emptyLi = document.createElement("li");
      emptyLi.style.cssText = "font-size:0.75rem; color:var(--text-muted); padding:0.5rem; text-align:center; border:1px dashed var(--border-color); border-radius:4px; margin-bottom:0.25rem; list-style:none;";
      emptyLi.textContent = "Empty";
      listContainer.appendChild(emptyLi);
      return;
    }

    let chapterIndexCounter = 1;
    items.forEach(({ ch, idx }) => {
      const li = document.createElement("li");
      li.className = `toc-item ${idx === activeChapterIndex ? 'active' : ''}`;
      li.onclick = () => {
        activeChapterIndex = idx;
        activeBlockIndex = null;
        renderWorkspace();
      };

      let badgeNum = "";
      if (title === "Front Matter") {
        badgeNum = ch.title ? ch.title.charAt(0).toUpperCase() : "F";
      } else if (title === "Back Matter") {
        badgeNum = ch.title ? ch.title.charAt(0).toUpperCase() : "B";
      } else if (title === "Manuscript Body" && (!ch.section_type || ch.section_type === "chapter")) {
        badgeNum = `${chapterIndexCounter}`;
        chapterIndexCounter++;
      } else {
        badgeNum = "•";
      }

      const subtitleHtml = ch.subtitle ? `<span class="chapter-item-subtitle" data-chapter-index="${idx}" style="font-size:0.7rem; color:var(--text-muted); overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${ch.subtitle}</span>` : "";

      li.innerHTML = `
        <div class="num">${badgeNum}</div>
        <div class="chapter-item-details" style="display:flex; flex-direction:column; min-width:0; flex:1;">
          <span class="chapter-item-title" data-chapter-index="${idx}" style="align-items:center; gap:0.25rem; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; font-size:0.8rem; font-weight:${idx === activeChapterIndex ? '600' : '400'}; color:${idx === activeChapterIndex ? 'var(--text-main)' : 'var(--text-muted)'};">
            ${ch.title}
          </span>
          ${subtitleHtml}
        </div>
        <div class="chapter-actions-inline" onclick="event.stopPropagation()">
          <button class="btn-icon" onclick="moveChapter(${idx}, -1)" title="Move Up" style="border:none; background:none; cursor:pointer; color:var(--text-main);">
            <i class="ti ti-arrow-narrow-up" style="font-size:1.1rem;"></i>
          </button>
          <button class="btn-icon" onclick="moveChapter(${idx}, 1)" title="Move Down" style="border:none; background:none; cursor:pointer; color:var(--text-main);">
            <i class="ti ti-arrow-narrow-down" style="font-size:1.1rem;"></i>
          </button>
          <button class="btn-icon" style="color:var(--danger); border:none; background:none; cursor:pointer;" onclick="deleteChapter(${idx})" title="Delete Section">
            <i class="ti ti-trash" style="font-size:1.1rem;"></i>
          </button>
        </div>
      `;
      listContainer.appendChild(li);
    });
  }

  renderGroup("Front Matter", frontMatterItems, "preface");
  renderGroup("Manuscript Body", bodyItems, "chapter");
  renderGroup("Back Matter", backMatterItems, "appendix");

  renderActiveChapterEditor();
  renderLivePreview();
}

/// Update section title smoothly without losing input focus
function updateSectionTitle(value) {
  if (!activeAST || activeAST.chapters.length === 0 || activeChapterIndex < 0 || activeChapterIndex >= activeAST.chapters.length) return;
  activeAST.chapters[activeChapterIndex].title = value;

  const titleSpan = document.querySelector(`.chapter-item-title[data-chapter-index='${activeChapterIndex}']`);
  if (titleSpan) {
    const ch = activeAST.chapters[activeChapterIndex];
    const sType = ch.section_type || "chapter";
    const frontMatterTypes = ["half_title", "title_page", "copyright", "dedication", "epigraph", "foreword", "preface", "acknowledgements", "toc", "introduction"];
    const backMatterTypes = ["appendix", "bibliography", "references", "glossary", "index", "about_author", "other_books", "colophon"];
    const isBody = !frontMatterTypes.includes(sType) && !backMatterTypes.includes(sType);

    let displayTitle = value;
    if (isBody && (!sType || sType === "chapter")) {
      let bodyNum = 1;
      for (let i = 0; i < activeChapterIndex; i++) {
        const cType = activeAST.chapters[i].section_type || "chapter";
        if (!frontMatterTypes.includes(cType) && !backMatterTypes.includes(cType) && (!cType || cType === "chapter")) {
          bodyNum++;
        }
      }
      displayTitle = `${bodyNum}. ${value}`;
    }

    const badge = titleSpan.querySelector('span');
    titleSpan.innerHTML = '';
    if (badge) titleSpan.appendChild(badge);
    titleSpan.appendChild(document.createTextNode(displayTitle));
  }

  renderLivePreview();
  triggerAutoSave();
}

// Render active chapter fields and its blocks
function renderActiveChapterEditor() {
  const workspace = document.getElementById("editor-workspace");
  if (!activeAST || activeAST.chapters.length === 0) {
    workspace.innerHTML = `
    <div class="empty-state">
      <h2>No Chapters Available</h2>
      <button class="btn" onclick="addNewChapter()">Create Chapter</button>
    </div>
  `;
    return;
  }

  const chapter = activeAST.chapters[activeChapterIndex];
  if (!chapter) return;

  window.sectionConfigExpanded = window.sectionConfigExpanded || false;

  workspace.innerHTML = `
  <div class="chapter-details-card">
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.5rem;">
      <div style="display:flex; align-items:center; gap:0.5rem;">
        <h3 class="section-title" style="margin-bottom:0; border-bottom:none; padding-bottom:0;">Section Configuration</h3>
        <span class="badge" style="background:var(--primary); color:white; padding:0.25rem 0.5rem; border-radius:4px; font-size:0.7rem; text-transform:uppercase; font-weight:bold; letter-spacing:0.5px;">${(chapter.section_type || 'chapter').replace('_', ' ')}</span>
      </div>
      <button class="btn-icon" onclick="window.sectionConfigExpanded = !window.sectionConfigExpanded; renderActiveChapterEditor();" title="Toggle Section Settings" style="padding:0.25rem 0.5rem; display:flex; align-items:center; gap:4px; font-size:0.75rem; background:var(--panel-bg); border:1px solid var(--border-color); border-radius:4px; cursor:pointer; color:var(--text-main);">
        <i class="ti ti-settings" style="font-size:16px;"></i>
        Settings
        <i class="${window.sectionConfigExpanded ? 'ti ti-chevron-up' : 'ti ti-chevron-down'}" style="font-size:16px;"></i>
      </button>
    </div>
    
    <div style="display:grid; grid-template-columns:1fr 1fr; gap:0.75rem;">
      <div class="form-group">
        <label>Section Title</label>
        <input type="text" id="editor-chapter-title" value="${chapter.title}" oninput="updateSectionTitle(this.value)">
      </div>
      <div class="form-group">
        <label>Section Type</label>
        <select onchange="activeAST.chapters[${activeChapterIndex}].section_type = this.value; renderWorkspace(); triggerAutoSave();">
           <option value="half_title" ${chapter.section_type === 'half_title' ? 'selected' : ''}>Half Title</option>
           <option value="title_page" ${chapter.section_type === 'title_page' ? 'selected' : ''}>Title Page</option>
           <option value="copyright" ${chapter.section_type === 'copyright' ? 'selected' : ''}>Copyright Page</option>
           <option value="dedication" ${chapter.section_type === 'dedication' ? 'selected' : ''}>Dedication</option>
           <option value="epigraph" ${chapter.section_type === 'epigraph' ? 'selected' : ''}>Epigraph</option>
           <option value="foreword" ${chapter.section_type === 'foreword' ? 'selected' : ''}>Foreword</option>
           <option value="preface" ${chapter.section_type === 'preface' ? 'selected' : ''}>Preface</option>
           <option value="acknowledgements" ${chapter.section_type === 'acknowledgements' ? 'selected' : ''}>Acknowledgements</option>
           <option value="toc" ${chapter.section_type === 'toc' ? 'selected' : ''}>Table of Contents</option>
           <option value="introduction" ${chapter.section_type === 'introduction' ? 'selected' : ''}>Introduction</option>
           <option value="part" ${chapter.section_type === 'part' ? 'selected' : ''}>Part Divider</option>
           <option value="chapter" ${chapter.section_type === 'chapter' ? 'selected' : ''}>Chapter</option>
           <option value="appendix" ${chapter.section_type === 'appendix' ? 'selected' : ''}>Appendix</option>
           <option value="bibliography" ${chapter.section_type === 'bibliography' ? 'selected' : ''}>Bibliography</option>
           <option value="references" ${chapter.section_type === 'references' ? 'selected' : ''}>References</option>
           <option value="glossary" ${chapter.section_type === 'glossary' ? 'selected' : ''}>Glossary</option>
           <option value="index" ${chapter.section_type === 'index' ? 'selected' : ''}>Index</option>
           <option value="about_author" ${chapter.section_type === 'about_author' ? 'selected' : ''}>About the Author</option>
           <option value="other_books" ${chapter.section_type === 'other_books' ? 'selected' : ''}>Other Books</option>
           <option value="colophon" ${chapter.section_type === 'colophon' ? 'selected' : ''}>Colophon</option>
        </select>
      </div>
    </div>

    ${window.sectionConfigExpanded ? `
    <div style="display:grid; grid-template-columns:1fr 1fr; gap:0.75rem; margin-top:0.5rem; border-top:1px dashed var(--border-color); padding-top:0.5rem;">
      <div class="form-group">
        <label>Section Subtitle</label>
        <input type="text" id="editor-chapter-subtitle" value="${chapter.subtitle || ''}" oninput="activeAST.chapters[${activeChapterIndex}].subtitle = this.value; const span = document.querySelector('.chapter-item-subtitle[data-chapter-index=\'${activeChapterIndex}\']'); if (span) { span.textContent = this.value || 'No subtitle'; } renderLivePreview();">
      </div>
      <div class="form-group">
        <label>Author (Override)</label>
        <input type="text" value="${chapter.author || ''}" placeholder="Anonymous" oninput="activeAST.chapters[${activeChapterIndex}].author = this.value || null; renderLivePreview();">
      </div>
    </div>
    
    <div style="display:grid; grid-template-columns:1fr 1fr; gap:0.75rem; margin-top:0.35rem;">
      <div class="form-group">
        <label>Heading Image Path</label>
        <input type="text" value="${chapter.heading_image || ''}" placeholder="assets/heading.png" oninput="activeAST.chapters[${activeChapterIndex}].heading_image = this.value || null; renderLivePreview();">
      </div>
      <div class="form-group" style="grid-column: span 2;">
        <label>Paragraph & Opening Styling Options</label>
        <div style="display:flex; align-items:center; gap:1.25rem; height:36px; flex-wrap:wrap;">
          <label style="display:flex; align-items:center; gap:0.35rem; margin-bottom:0; cursor:pointer; font-weight:normal; font-size:0.8rem;">
            <input type="checkbox" ${chapter.use_dropcap ? 'checked' : ''} onchange="activeAST.chapters[${activeChapterIndex}].use_dropcap = this.checked; renderLivePreview(); triggerAutoSave();">
            <span>Drop Cap Opening</span>
          </label>
          <label style="display:flex; align-items:center; gap:0.35rem; margin-bottom:0; cursor:pointer; font-weight:normal; font-size:0.8rem;">
            <input type="checkbox" ${chapter.small_caps_first_line ? 'checked' : ''} onchange="activeAST.chapters[${activeChapterIndex}].small_caps_first_line = this.checked; renderLivePreview(); triggerAutoSave();">
            <span>Small Caps Opening Line</span>
          </label>
          <label style="display:flex; align-items:center; gap:0.35rem; margin-bottom:0; cursor:pointer; font-weight:normal; font-size:0.8rem;">
            <input type="checkbox" ${chapter.no_indent_first_paragraph ? 'checked' : ''} onchange="activeAST.chapters[${activeChapterIndex}].no_indent_first_paragraph = this.checked; renderLivePreview(); triggerAutoSave();">
            <span>No Indent First Paragraph</span>
          </label>
        </div>
      </div>
    </div>

    <div style="display:grid; grid-template-columns:1fr 1fr; gap:0.75rem; margin-top:0.35rem;">
      <div class="form-group">
        <label>Chapter Alignment</label>
        <select onchange="activeAST.chapters[${activeChapterIndex}].align = this.value || null; renderLivePreview(); triggerAutoSave();">
          <option value="" ${!chapter.align ? 'selected' : ''}>Preset Default</option>
          <option value="left" ${chapter.align === 'left' ? 'selected' : ''}>Left</option>
          <option value="center" ${chapter.align === 'center' ? 'selected' : ''}>Center</option>
          <option value="right" ${chapter.align === 'right' ? 'selected' : ''}>Right</option>
          <option value="justify" ${chapter.align === 'justify' ? 'selected' : ''}>Justify</option>
        </select>
      </div>
      <div class="form-group">
        <label>Chapter Line Height</label>
        <select onchange="activeAST.chapters[${activeChapterIndex}].line_height = this.value ? parseFloat(this.value) : null; renderLivePreview(); triggerAutoSave();">
          <option value="" ${!chapter.line_height ? 'selected' : ''}>Preset Default</option>
          <option value="1.15" ${chapter.line_height === 1.15 ? 'selected' : ''}>1.15</option>
          <option value="1.25" ${chapter.line_height === 1.25 ? 'selected' : ''}>1.25</option>
          <option value="1.5" ${chapter.line_height === 1.5 ? 'selected' : ''}>1.5</option>
          <option value="1.75" ${chapter.line_height === 1.75 ? 'selected' : ''}>1.75</option>
          <option value="2.0" ${chapter.line_height === 2.0 ? 'selected' : ''}>2.0</option>
        </select>
      </div>
    </div>` : ''}
  </div>

  <div style="display:flex; justify-content:space-between; align-items:center; margin-top:0.85rem; margin-bottom:0.85rem;">
    <h3 style="font-family:var(--font-ui); font-size:1.05rem; font-weight:600; margin:0;">Manuscript Content Blocks</h3>
    <div style="position:relative; display:inline-block;">
      <select id="static-add-block-select" class="btn btn-secondary" onchange="if(this.value){ addBlockToActiveChapter(this.value); this.value=''; }" style="padding:0.45rem 0.85rem; font-size:0.82rem; cursor:pointer; font-weight:500; appearance:auto;">
        <option value="" disabled selected>+ Add Block ...</option>
        <option value="paragraph">¶ Paragraph</option>
        <option value="heading">H2 Subheading</option>
        <option value="quote">“ Quote Block</option>
        <option value="callout">💡 Callout Box</option>
        <option value="comment">💬 Comment</option>
        <option value="table">📊 Table</option>
        <option value="list">• Bullet / Numbered List</option>
        <option value="image">🖼 Image</option>
        <option value="code_block">⌨ Code Block</option>
        <option value="scene_break">⁂ Scene Break</option>
        <option value="page_break">📄 Page Break</option>
        <option value="footnote">📌 Footnote</option>
      </select>
    </div>
  </div>

  <!-- WYSIWYG Inline Formatting Toolbar -->
  <div class="wysiwyg-toolbar" style="display:flex; flex-wrap:wrap; gap:0.25rem; align-items:center;">
    <button class="wysiwyg-btn" onclick="execCmd('bold')" title="Bold">
      <i class="ti ti-bold" style="font-size:1.1rem;"></i>
    </button>
    <button class="wysiwyg-btn" onclick="execCmd('italic')" title="Italic">
      <i class="ti ti-italic" style="font-size:1.1rem;"></i>
    </button>
    <button class="wysiwyg-btn" onclick="execCmd('underline')" title="Underline">
      <i class="ti ti-underline" style="font-size:1.1rem;"></i>
    </button>
    <button class="wysiwyg-btn" onclick="execCmd('removeFormat')" title="Clear Formatting">
      <i class="ti ti-clear-formatting" style="font-size:1.1rem;"></i>
    </button>
    <span style="width:1px; height:18px; background:rgba(255,255,255,0.15); margin:0 0.25rem;"></span>
    
    <button class="wysiwyg-btn" onclick="applyActiveBlockAlignment('left')" title="Align Left">
      <i class="ti ti-align-left" style="font-size:1.1rem;"></i>
    </button>
    <button class="wysiwyg-btn" onclick="applyActiveBlockAlignment('center')" title="Align Center">
      <i class="ti ti-align-center" style="font-size:1.1rem;"></i>
    </button>
    <button class="wysiwyg-btn" onclick="applyActiveBlockAlignment('right')" title="Align Right">
      <i class="ti ti-align-right" style="font-size:1.1rem;"></i>
    </button>
    <button class="wysiwyg-btn" onclick="applyActiveBlockAlignment('justify')" title="Align Justify">
      <i class="ti ti-align-justified" style="font-size:1.1rem;"></i>
    </button>
    
    <span style="width:1px; height:18px; background:rgba(255,255,255,0.15); margin:0 0.25rem;"></span>
    
    <select id="toolbar-line-height" onchange="applyActiveBlockLineHeight(this.value)" style="width:auto; padding:0.15rem 0.35rem; font-size:0.75rem; height:26px; border:1px solid rgba(255,255,255,0.15); background:transparent; color:inherit; border-radius:4px;">
      <option value="" style="background:var(--panel-bg); color:var(--text-main);">Line Height</option>
      <option value="1.15" style="background:var(--panel-bg); color:var(--text-main);">1.15</option>
      <option value="1.25" style="background:var(--panel-bg); color:var(--text-main);">1.25</option>
      <option value="1.5" style="background:var(--panel-bg); color:var(--text-main);">1.5</option>
      <option value="1.75" style="background:var(--panel-bg); color:var(--text-main);">1.75</option>
      <option value="2.0" style="background:var(--panel-bg); color:var(--text-main);">2.0</option>
    </select>
  </div>

  <div class="editor-blocks-container" id="blocks-container">
    <!-- Populated dynamically below -->
  </div>
`;

  const blocksContainer = document.getElementById("blocks-container");
  if (chapter.section_type === 'toc') {
    const listHtml = activeAST.toc.map((item, idx) => {
      if (activeAST.chapters[idx] && activeAST.chapters[idx].section_type === 'toc') {
        return '';
      }
      const chType = activeAST.chapters[idx] ? (activeAST.chapters[idx].section_type || 'chapter') : 'chapter';
      return `
      <div style="display: flex; align-items: center; justify-content: space-between; padding: 0.5rem 0.75rem; border: 1px solid var(--border-color); border-radius: 6px; background: var(--workspace-bg); margin-bottom: 0.4rem;">
        <div style="display: flex; align-items: center; gap: 0.5rem; min-width: 0; flex: 1;">
          <input type="checkbox" id="toc-visible-${idx}" ${item.visible ? 'checked' : ''} onchange="updateTocItemVisibility(${idx}, this.checked)" style="width: 16px; height: 16px; cursor: pointer;">
          <span style="font-size: 0.85rem; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-weight: 500; color: var(--text-main);">
            <span class="badge" style="font-size: 0.6rem; padding: 2px 4px; border-radius: 3px; background: rgba(0,0,0,0.1); color: var(--text-main); margin-right: 0.35rem; text-transform: uppercase; font-weight: bold;">${chType.replace('_', ' ')}</span>
            ${item.title || 'Untitled Section'}
          </span>
        </div>
        <div style="display: flex; align-items: center; gap: 0.35rem;">
          <span style="font-size: 0.75rem; color: var(--text-muted);">Outline Level:</span>
          <select style="font-size: 0.75rem; padding: 2px 4px; border-radius: 4px; border: 1px solid var(--border-color); background: var(--panel-bg); color: var(--text-main);" onchange="updateTocItemLevel(${idx}, parseInt(this.value))">
            <option value="1" ${item.level === 1 ? 'selected' : ''}>Level 1 (Part)</option>
            <option value="2" ${item.level === 2 ? 'selected' : ''}>Level 2 (Chapter)</option>
            <option value="3" ${item.level === 3 ? 'selected' : ''}>Level 3 (Sub-section)</option>
          </select>
        </div>
      </div>
      `;
    }).join('');

    blocksContainer.innerHTML = `
      <div style="padding: 1.5rem; border: 1px solid var(--border-color); border-radius: 8px; background: var(--panel-bg); margin-top: 1rem;">
        <h4 style="margin: 0 0 0.5rem 0; color: var(--text-main); font-weight: 600; font-family: 'Outfit';">Table of Contents outline</h4>
        <p style="margin: 0 0 1.25rem 0; font-size: 0.85rem; color: var(--text-muted); line-height: 1.4;">
          Check which chapters/sections to include and specify their hierarchical level in the Table of Contents outline.
        </p>
        <div style="display: flex; flex-direction: column; max-height: 400px; overflow-y: auto; padding-right: 0.25rem;">
          ${listHtml}
        </div>
      </div>
    `;
    return;
  }
  chapter.blocks.forEach((block, bIdx) => {
    const isSelected = (bIdx === activeBlockIndex);
    const blockDiv = document.createElement("div");
    blockDiv.className = `block ${isSelected ? 'selected' : ''} ${block.type === 'comment' ? 'comment-block' : ''}`;
    blockDiv.onclick = (e) => { e.stopPropagation(); selectBlock(bIdx); };

    let fieldsHtml = "";
    let blockControlsHtml = "";

    if (block.type === 'paragraph' || block.type === 'comment') {
      fieldsHtml = `
      <div class="block-content-editable" id="editor-block-text-${bIdx}" contenteditable="true" onfocus="activeBlockIndex = ${bIdx}" onblur="updateBlockContent(${bIdx}, this.innerHTML)">${block.text || ''}</div>
    `;

      if (block.type === 'paragraph') {
        blockControlsHtml = `
        <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; margin-top:0.45rem; padding-top:0.45rem; border-top:1px solid rgba(255,255,255,0.05); gap:0.5rem;">
          <div style="display:flex; gap:0.25rem;">
            <button class="btn-icon ${block.align === 'left' ? 'active' : ''}" onclick="setBlockAlignment(${bIdx}, 'left')" title="Align Left">
              <i class="ti ti-align-left" style="font-size:0.95rem;"></i>
            </button>
            <button class="btn-icon ${block.align === 'center' ? 'active' : ''}" onclick="setBlockAlignment(${bIdx}, 'center')" title="Align Center">
              <i class="ti ti-align-center" style="font-size:0.95rem;"></i>
            </button>
            <button class="btn-icon ${block.align === 'right' ? 'active' : ''}" onclick="setBlockAlignment(${bIdx}, 'right')" title="Align Right">
              <i class="ti ti-align-right" style="font-size:0.95rem;"></i>
            </button>
            <button class="btn-icon ${block.align === 'justify' ? 'active' : ''}" onclick="setBlockAlignment(${bIdx}, 'justify')" title="Align Justify">
              <i class="ti ti-align-justified" style="font-size:0.95rem;"></i>
            </button>
          </div>
          <div style="display:flex; align-items:center; gap:0.75rem;">
            <div style="display:flex; align-items:center; gap:0.35rem;">
              <span style="font-size:0.65rem; text-transform:uppercase; color:var(--text-muted);">Line Height</span>
              <select style="width:auto; padding:0.15rem 0.35rem; font-size:0.7rem; height:24px;" onchange="setBlockLineHeight(${bIdx}, this.value)">
                <option value="" ${!block.line_height ? 'selected' : ''}>Default</option>
                <option value="1.15" ${block.line_height === 1.15 ? 'selected' : ''}>1.15</option>
                <option value="1.25" ${block.line_height === 1.25 ? 'selected' : ''}>1.25</option>
                <option value="1.5" ${block.line_height === 1.5 ? 'selected' : ''}>1.5</option>
                <option value="1.75" ${block.line_height === 1.75 ? 'selected' : ''}>1.75</option>
                <option value="2.0" ${block.line_height === 2.0 ? 'selected' : ''}>2.0</option>
              </select>
            </div>
          </div>
        </div>
      `;
      }
    } else if (block.type === 'quote') {
      fieldsHtml = `
      <div style="display:flex; flex-direction:column; gap:0.5rem;">
        <div style="display:grid; grid-template-columns: 140px 1fr 1fr; gap:0.5rem;">
          <select onfocus="activeBlockIndex = ${bIdx}" onchange="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].quote_style = this.value; renderLivePreview();">
            <option value="classic" ${block.quote_style === 'classic' ? 'selected' : ''}>Classic Indented</option>
            <option value="epigraph" ${block.quote_style === 'epigraph' ? 'selected' : ''}>Centered Epigraph</option>
            <option value="pull_quote" ${block.quote_style === 'pull_quote' ? 'selected' : ''}>Pull Quote</option>
            <option value="poetry" ${block.quote_style === 'poetry' ? 'selected' : ''}>Poetry / Verse</option>
          </select>
          <input type="text" placeholder="Author (e.g. Albert Einstein)" value="${block.author || ''}" onfocus="activeBlockIndex = ${bIdx}" oninput="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].author = this.value; renderLivePreview();">
          <input type="text" placeholder="Source Work (e.g. Relativity)" value="${block.source_work || ''}" onfocus="activeBlockIndex = ${bIdx}" oninput="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].source_work = this.value; renderLivePreview();">
        </div>
        <div class="block-content-editable" id="editor-block-text-${bIdx}" contenteditable="true" onfocus="activeBlockIndex = ${bIdx}" onblur="updateBlockContent(${bIdx}, this.innerHTML)">${block.text || ''}</div>
      </div>
    `;
    } else if (block.type === 'heading') {
      fieldsHtml = `
      <div style="display:flex; flex-direction:column; gap:0.5rem;">
        <div style="display:grid; grid-template-columns: 110px 1fr; gap:0.75rem;">
          <select onfocus="activeBlockIndex = ${bIdx}" onchange="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].level = parseInt(this.value); renderLivePreview();">
            <option value="1" ${block.level === 1 ? 'selected' : ''}>H2 (Section)</option>
            <option value="2" ${block.level === 2 ? 'selected' : ''}>H3 (Subhead)</option>
            <option value="3" ${block.level === 3 ? 'selected' : ''}>H4 (Minor)</option>
            <option value="4" ${block.level === 4 ? 'selected' : ''}>H5 (Paragraph)</option>
            <option value="5" ${block.level === 5 ? 'selected' : ''}>H6 (Sub-paragraph)</option>
          </select>
          <div class="block-content-editable" id="editor-block-text-${bIdx}" contenteditable="true" onfocus="activeBlockIndex = ${bIdx}" onblur="updateBlockContent(${bIdx}, this.innerHTML)">${block.text || ''}</div>
        </div>
        <div style="display:flex; gap:1rem; align-items:center; font-size:0.72rem;">
          <label style="display:flex; align-items:center; gap:0.25rem; cursor:pointer;">
            <input type="checkbox" ${block.include_in_toc !== false ? 'checked' : ''} onchange="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].include_in_toc = this.checked; renderLivePreview();"> Include in TOC
          </label>
          <label style="display:flex; align-items:center; gap:0.25rem; cursor:pointer;">
            <input type="checkbox" ${block.page_break_before ? 'checked' : ''} onchange="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].page_break_before = this.checked; renderLivePreview();"> Page Break Before
          </label>
        </div>
      </div>
    `;

      blockControlsHtml = `
      <div style="display:flex; justify-content:space-between; align-items:center; margin-top:0.45rem; padding-top:0.45rem; border-top:1px solid rgba(255,255,255,0.05);">
        <div style="display:flex; gap:0.25rem;">
          <button class="btn-icon ${block.align === 'left' ? 'active' : ''}" onclick="setBlockAlignment(${bIdx}, 'left')" title="Align Left">
            <i class="ti ti-align-left" style="font-size:0.95rem;"></i>
          </button>
          <button class="btn-icon ${block.align === 'center' ? 'active' : ''}" onclick="setBlockAlignment(${bIdx}, 'center')" title="Align Center">
            <i class="ti ti-align-center" style="font-size:0.95rem;"></i>
          </button>
          <button class="btn-icon ${block.align === 'right' ? 'active' : ''}" onclick="setBlockAlignment(${bIdx}, 'right')" title="Align Right">
            <i class="ti ti-align-right" style="font-size:0.95rem;"></i>
          </button>
        </div>
      </div>
    `;
    } else if (block.type === 'callout') {
      fieldsHtml = `
      <div class="callout-fields-wrapper">
        <div style="display:flex; flex-direction:column; gap:0.5rem;">
          <select onfocus="activeBlockIndex = ${bIdx}" onchange="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].callout_type = this.value; renderLivePreview();">
            <option value="inherit" ${block.callout_type === 'inherit' || !block.callout_type ? 'selected' : ''}>Inherit (Theme Colors)</option>
            <option value="note" ${block.callout_type === 'note' ? 'selected' : ''}>Note</option>
            <option value="tip" ${block.callout_type === 'tip' ? 'selected' : ''}>Tip</option>
            <option value="warning" ${block.callout_type === 'warning' ? 'selected' : ''}>Warning</option>
            <option value="info" ${block.callout_type === 'info' ? 'selected' : ''}>Info</option>
            <option value="important" ${block.callout_type === 'important' ? 'selected' : ''}>Important</option>
            <option value="caution" ${block.callout_type === 'caution' ? 'selected' : ''}>Caution</option>
            <option value="sidebar" ${block.callout_type === 'sidebar' ? 'selected' : ''}>Sidebar Box</option>
            <option value="key_takeaway" ${block.callout_type === 'key_takeaway' ? 'selected' : ''}>Key Takeaway</option>
            <option value="definition" ${block.callout_type === 'definition' ? 'selected' : ''}>Definition</option>
          </select>
          <input type="text" id="editor-block-title-${bIdx}" placeholder="Title (e.g. Key Concept)" value="${block.title || ''}" onfocus="activeBlockIndex = ${bIdx}" oninput="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].title = this.value; renderLivePreview();">
        </div>
        <div class="block-content-editable" id="editor-block-body-${bIdx}" contenteditable="true" onfocus="activeBlockIndex = ${bIdx}" onblur="updateCalloutBody(${bIdx}, this.innerHTML)">${block.body || ''}</div>
      </div>
    `;
    } else if (block.type === 'list') {
      fieldsHtml = `
      <div style="display:flex; flex-direction:column; gap:0.5rem;">
        <div style="display:flex; gap:1rem; align-items:center;">
          <label style="display:flex; align-items:center; gap:0.5rem; font-size:0.75rem;">
            <input type="checkbox" ${block.ordered ? 'checked' : ''} onfocus="activeBlockIndex = ${bIdx}" onchange="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].ordered = this.checked; renderLivePreview();"> Numbered List
          </label>
          <select style="width:auto; padding:0.2rem 0.5rem; font-size:0.72rem;" onchange="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].bullet_style = this.value; renderLivePreview();">
            <option value="disc" ${block.bullet_style === 'disc' ? 'selected' : ''}>Bullet: Disc (•)</option>
            <option value="circle" ${block.bullet_style === 'circle' ? 'selected' : ''}>Bullet: Circle (◦)</option>
            <option value="square" ${block.bullet_style === 'square' ? 'selected' : ''}>Bullet: Square (▪)</option>
            <option value="dash" ${block.bullet_style === 'dash' ? 'selected' : ''}>Bullet: Dash (–)</option>
            <option value="arrow" ${block.bullet_style === 'arrow' ? 'selected' : ''}>Bullet: Arrow (➔)</option>
            <option value="checkmark" ${block.bullet_style === 'checkmark' ? 'selected' : ''}>Bullet: Checkmark (✓)</option>
          </select>
        </div>
        <textarea class="block-content-editable" id="editor-block-list-items-${bIdx}" style="font-family: monospace;" placeholder="One item per line" onfocus="activeBlockIndex = ${bIdx}" oninput="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].items = this.value.split('\\n'); renderLivePreview();">${(block.items || []).join('\n')}</textarea>
      </div>
    `;
    } else if (block.type === 'image') {
      fieldsHtml = `
      <div style="display:flex; flex-direction:column; gap:0.5rem;">
        <div style="display:grid; grid-template-columns: 1fr 1fr 130px; gap:0.5rem;">
          <div class="form-group">
            <label>Image Source / Path</label>
            <input type="text" id="editor-block-src-${bIdx}" value="${block.src || ''}" placeholder="assets/image.png" onfocus="activeBlockIndex = ${bIdx}" oninput="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].src = this.value; renderLivePreview();">
          </div>
          <div class="form-group">
            <label>Caption</label>
            <input type="text" id="editor-block-caption-${bIdx}" value="${block.caption || ''}" placeholder="Figure 1..." onfocus="activeBlockIndex = ${bIdx}" oninput="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].caption = this.value; renderLivePreview();">
          </div>
          <div class="form-group">
            <label>Width Mode</label>
            <select onfocus="activeBlockIndex = ${bIdx}" onchange="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].width_mode = this.value; renderLivePreview();">
              <option value="inline" ${block.width_mode === 'inline' ? 'selected' : ''}>Inline (80%)</option>
              <option value="full_width" ${block.width_mode === 'full_width' ? 'selected' : ''}>Full Width (100%)</option>
              <option value="full_bleed" ${block.width_mode === 'full_bleed' ? 'selected' : ''}>Full Bleed (Page)</option>
              <option value="spread" ${block.width_mode === 'spread' ? 'selected' : ''}>2-Page Spread</option>
            </select>
          </div>
        </div>
      </div>
    `;
    } else if (block.type === 'scene_break') {
      fieldsHtml = `
      <div style="display:grid; grid-template-columns: 1fr 120px 120px; gap:0.5rem; align-items:center;">
        <div class="form-group">
          <label>Scene Break Ornament Gallery</label>
          <select onfocus="activeBlockIndex = ${bIdx}" onchange="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].ornament = this.value; renderLivePreview();">
            <option value="⁂" ${block.ornament === '⁂' || !block.ornament ? 'selected' : ''}>⁂ Asterism</option>
            <option value="***" ${block.ornament === '***' ? 'selected' : ''}>*** Three Asterisks</option>
            <option value="• • •" ${block.ornament === '• • •' ? 'selected' : ''}>• • • Three Dots</option>
            <option value="⚜" ${block.ornament === '⚜' ? 'selected' : ''}>⚜ Fleur-de-lis</option>
            <option value="❦" ${block.ornament === '❦' ? 'selected' : ''}>❦ Hedera / Leaf</option>
            <option value="❖" ${block.ornament === '❖' ? 'selected' : ''}>❖ Diamond Cluster</option>
            <option value="───" ${block.ornament === '───' ? 'selected' : ''}>─── Decorative Rule</option>
          </select>
        </div>
        <div class="form-group">
          <label>Top Space (em)</label>
          <input type="number" step="0.5" value="${block.spacing_top || 1.0}" oninput="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].spacing_top = parseFloat(this.value); renderLivePreview();">
        </div>
        <div class="form-group">
          <label>Bottom Space (em)</label>
          <input type="number" step="0.5" value="${block.spacing_bottom || 1.0}" oninput="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].spacing_bottom = parseFloat(this.value); renderLivePreview();">
        </div>
      </div>
    `;
    } else if (block.type === 'table') {
      fieldsHtml = `
      <div style="display:flex; flex-direction:column; gap:0.5rem;">
        <div style="display:flex; gap:1rem; align-items:center; font-size:0.75rem;">
          <label style="display:flex; align-items:center; gap:0.35rem; cursor:pointer;">
            <input type="checkbox" ${block.stripe_rows ? 'checked' : ''} onchange="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].stripe_rows = this.checked; renderLivePreview();"> Alternating Row Colors
          </label>
          <label style="display:flex; align-items:center; gap:0.35rem; cursor:pointer;">
            <input type="checkbox" ${block.bordered ? 'checked' : ''} onchange="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].bordered = this.checked; renderLivePreview();"> Full Grid Borders
          </label>
        </div>
        <div class="form-group">
          <label>Table Headers (comma separated)</label>
          <input type="text" value="${(block.headers || []).join(', ')}" onfocus="activeBlockIndex = ${bIdx}" oninput="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].headers = this.value.split(',').map(s=>s.trim()); renderLivePreview(); triggerAutoSave();">
        </div>
        <div class="form-group">
          <label>Table Rows (columns separated by '|', new line for each row)</label>
          <textarea class="block-content-editable" style="font-family:monospace; min-height:80px;" onfocus="activeBlockIndex = ${bIdx}" oninput="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].rows = this.value.split('\\n').map(r => r.split('|').map(s=>s.trim())); renderLivePreview(); triggerAutoSave();">${(block.rows || []).map(r => r.join(' | ')).join('\n')}</textarea>
        </div>
        <div class="form-group">
          <label>Table Caption</label>
          <input type="text" value="${block.caption || ''}" onfocus="activeBlockIndex = ${bIdx}" oninput="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].caption = this.value; renderLivePreview(); triggerAutoSave();">
        </div>
      </div>
    `;
    } else if (block.type === 'code_block') {
      fieldsHtml = `
      <div style="display:flex; flex-direction:column; gap:0.5rem;">
        <div style="display:grid; grid-template-columns: 140px 1fr 140px; gap:0.5rem; align-items:center;">
          <input type="text" placeholder="Language (python, js)" value="${block.language || ''}" onfocus="activeBlockIndex = ${bIdx}" oninput="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].language = this.value; renderLivePreview();">
          <input type="text" placeholder="Caption (optional)" value="${block.caption || ''}" onfocus="activeBlockIndex = ${bIdx}" oninput="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].caption = this.value; renderLivePreview();">
          <label style="display:flex; align-items:center; gap:0.35rem; font-size:0.72rem; cursor:pointer;">
            <input type="checkbox" ${block.show_line_numbers ? 'checked' : ''} onchange="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].show_line_numbers = this.checked; renderLivePreview();"> Line Numbers
          </label>
        </div>
        <textarea class="block-content-editable" style="font-family:monospace; min-height:100px; white-space:pre;" onfocus="activeBlockIndex = ${bIdx}" oninput="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].code = this.value; renderLivePreview(); triggerAutoSave();">${block.code || ''}</textarea>
      </div>
    `;
    } else if (block.type === 'page_break') {
      fieldsHtml = `
      <div style="display:flex; align-items:center; gap:1rem;">
        <label style="font-size:0.75rem; font-weight:600; text-transform:uppercase; color:var(--text-muted); margin:0;">Break Type:</label>
        <select style="width:auto; padding:0.25rem 0.5rem; font-size:0.75rem;" onfocus="activeBlockIndex = ${bIdx}" onchange="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].break_type = this.value; renderLivePreview();">
          <option value="standard" ${block.break_type === 'standard' || !block.break_type ? 'selected' : ''}>Standard Page Break</option>
          <option value="odd_page" ${block.break_type === 'odd_page' ? 'selected' : ''}>Odd Page (Recto / Right-Hand)</option>
          <option value="even_page" ${block.break_type === 'even_page' ? 'selected' : ''}>Even Page (Verso / Left-Hand)</option>
          <option value="column" ${block.break_type === 'column' ? 'selected' : ''}>Column Break</option>
        </select>
      </div>
    `;
    } else if (block.type === 'footnote') {
      fieldsHtml = `
      <div style="display:grid; grid-template-columns: 80px 1fr; gap:0.5rem;">
        <input type="text" placeholder="Marker" value="${block.marker || '1'}" onfocus="activeBlockIndex = ${bIdx}" oninput="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].marker = this.value; renderLivePreview();">
        <input type="text" placeholder="Footnote text..." value="${block.content || ''}" onfocus="activeBlockIndex = ${bIdx}" oninput="activeAST.chapters[${activeChapterIndex}].blocks[${bIdx}].content = this.value; renderLivePreview();">
      </div>
    `;
    }

    blockDiv.innerHTML = `
    <div class="block-toolbar">
      <span class="tb-tag">${block.type}</span>
      <div class="tb-sep"></div>
      <button class="tb-btn" onclick="execCmd('bold')" title="Bold">B</button>
      <button class="tb-btn" onclick="execCmd('italic')" title="Italic"><i>I</i></button>
      <button class="tb-btn" onclick="execCmd('underline')" title="Underline"><span style="text-decoration:underline;">U</span></button>
      <div class="tb-sep"></div>
      <button class="tb-btn ${block.align === 'left' ? 'on' : ''}" onclick="setBlockAlignment(${bIdx}, 'left')" title="Align Left"><i class="ti ti-align-left"></i></button>
      <button class="tb-btn ${block.align === 'center' ? 'on' : ''}" onclick="setBlockAlignment(${bIdx}, 'center')" title="Align Center"><i class="ti ti-align-center"></i></button>
      <button class="tb-btn ${block.align === 'right' ? 'on' : ''}" onclick="setBlockAlignment(${bIdx}, 'right')" title="Align Right"><i class="ti ti-align-right"></i></button>
      <button class="tb-btn ${block.align === 'justify' ? 'on' : ''}" onclick="setBlockAlignment(${bIdx}, 'justify')" title="Align Justify"><i class="ti ti-align-justified"></i></button>
      <select class="tb-select" onchange="setBlockLineHeight(${bIdx}, this.value)">
        <option value="" ${!block.line_height ? 'selected' : ''}>Line Height: Default</option>
        <option value="1.15" ${block.line_height === 1.15 ? 'selected' : ''}>1.15</option>
        <option value="1.25" ${block.line_height === 1.25 ? 'selected' : ''}>1.25</option>
        <option value="1.5" ${block.line_height === 1.5 ? 'selected' : ''}>1.5</option>
        <option value="1.75" ${block.line_height === 1.75 ? 'selected' : ''}>1.75</option>
        <option value="2.0" ${block.line_height === 2.0 ? 'selected' : ''}>2.0</option>
      </select>
      <div class="tb-spacer"></div>
      <div class="overflow-wrap">
        <button class="tb-btn" title="More Options"><i class="ti ti-dots"></i></button>
        <div class="overflow-menu">
          <div class="overflow-item" onclick="toggleBlockOption(${bIdx}, 'use_dropcap')">
            <span>Drop cap</span>
            <div class="mini-toggle ${block.use_dropcap ? 'on' : ''}"></div>
          </div>
          <div class="overflow-item" onclick="toggleBlockOption(${bIdx}, 'small_caps_first_line')">
            <span>Small caps start</span>
            <div class="mini-toggle ${block.small_caps_first_line ? 'on' : ''}"></div>
          </div>
          <div class="overflow-item" onclick="toggleBlockOption(${bIdx}, 'no_indent')">
            <span>No indent</span>
            <div class="mini-toggle ${block.no_indent ? 'on' : ''}"></div>
          </div>
        </div>
      </div>
      <div class="tb-sep"></div>
      <div class="block-actions" style="display:flex; gap:2px;">
        <button class="tb-btn" onclick="moveBlock(${bIdx}, -1)" title="Move Up"><i class="ti ti-arrow-narrow-up"></i></button>
        <button class="tb-btn" onclick="moveBlock(${bIdx}, 1)" title="Move Down"><i class="ti ti-arrow-narrow-down"></i></button>
        <button class="tb-btn danger" onclick="deleteBlock(${bIdx})" title="Delete Block" style="color:var(--danger);"><i class="ti ti-trash"></i></button>
      </div>
    </div>
    <div class="block-body" style="padding:12px 14px;">
      ${fieldsHtml}
    </div>
  `;
    blocksContainer.appendChild(blockDiv);
  });

  const fabDiv = document.createElement("div");
  fabDiv.id = "floating-add-block-fab";
  fabDiv.className = "floating-add-block-fab";
  fabDiv.innerHTML = `
    <i class="ti ti-plus" style="font-size:1rem; stroke-width: 2.5;"></i>
    <span>Add Block</span>
    <select onchange="if(this.value){ addBlockToActiveChapter(this.value); this.value=''; }" title="Add Block">
      <option value="" disabled selected>+ Add Block ...</option>
      <option value="paragraph">¶ Paragraph</option>
      <option value="heading">H2 Subheading</option>
      <option value="quote">“ Quote Block</option>
      <option value="callout">💡 Callout Box</option>
      <option value="comment">💬 Comment</option>
      <option value="table">📊 Table</option>
      <option value="list">• Bullet / Numbered List</option>
      <option value="image">🖼 Image</option>
      <option value="code_block">⌨ Code Block</option>
      <option value="scene_break">⁂ Scene Break</option>
      <option value="page_break">📄 Page Break</option>
      <option value="footnote">📌 Footnote</option>
    </select>
  `;
  workspace.appendChild(fabDiv);

  setupAddBlockObserver();
}

function setupAddBlockObserver() {
  const staticSelect = document.getElementById("static-add-block-select");
  const fab = document.getElementById("floating-add-block-fab");
  if (!staticSelect || !fab) return;

  if (window.addBlockObserver) {
    window.addBlockObserver.disconnect();
  }

  const editorPane = document.querySelector(".editor-pane");

  window.addBlockObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        fab.classList.remove("visible");
      } else {
        fab.classList.add("visible");
      }
    });
  }, {
    root: editorPane,
    threshold: 0.1
  });

  window.addBlockObserver.observe(staticSelect);
}

function updateBlockContent(bIdx, html) {
  if (!activeAST) return;
  activeAST.chapters[activeChapterIndex].blocks[bIdx].text = html;
  renderLivePreview();
  triggerAutoSave();
}

function updateCalloutBody(bIdx, html) {
  if (!activeAST) return;
  activeAST.chapters[activeChapterIndex].blocks[bIdx].body = html;
  renderLivePreview();
  triggerAutoSave();
}

// Render simulated multi-page PDF preview with dynamic page-breaks and inline editing
function renderLivePreview() {
  const container = document.getElementById("live-preview-container");
  if (!container) return;

  if (!activeAST || activeAST.chapters.length === 0) {
    container.innerHTML = `<div class="empty-state" style="padding: 1.5rem; background: var(--panel-bg); border-radius: 8px;">No active manuscript. Ingest a file to see preview.</div>`;
    return;
  }

  const ch = activeAST.chapters[activeChapterIndex];
  const style = activeAST.styling;

  // Helper to convert to Roman numerals
  function toRoman(num) {
    if (num <= 0) return "";
    const map = [
      { v: 1000, c: 'm' }, { v: 900, c: 'cm' }, { v: 500, c: 'd' }, { v: 400, c: 'cd' },
      { v: 100, c: 'c' }, { v: 90, c: 'xc' }, { v: 50, c: 'l' }, { v: 40, c: 'xl' },
      { v: 10, c: 'x' }, { v: 9, c: 'ix' }, { v: 5, c: 'v' }, { v: 4, c: 'iv' }, { v: 1, c: 'i' }
    ];
    let res = "";
    let val = num;
    for (const item of map) {
      while (val >= item.v) {
        res += item.c;
        val -= item.v;
      }
    }
    return res;
  }

  // Helper to layout a chapter offscreen and compute page count
  function calculateChapterPages(c, wPx, hPx, tPx, bPx, lPx, rPx, st) {
    const tempContainer = document.createElement("div");
    tempContainer.style.position = "absolute";
    tempContainer.style.top = "-9999px";
    tempContainer.style.left = "-9999px";
    tempContainer.style.width = `${wPx}px`;
    tempContainer.style.height = `${hPx}px`;
    document.body.appendChild(tempContainer);

    const maxH = hPx - tPx - bPx - 15;
    let pCount = 0;
    let currentContent = null;

    function createTempPage() {
      pCount++;
      const page = document.createElement("div");
      page.style.width = `${wPx}px`;
      page.style.height = `${hPx}px`;
      page.style.paddingTop = `${tPx}px`;
      page.style.paddingBottom = `${bPx}px`;
      page.style.paddingLeft = `${lPx}px`;
      page.style.paddingRight = `${rPx}px`;
      page.style.boxSizing = "border-box";
      tempContainer.appendChild(page);

      const content = document.createElement("div");
      content.style.boxSizing = "border-box";
      content.style.maxHeight = `${maxH}px`;
      content.style.overflow = "hidden";
      page.appendChild(content);
      return content;
    }

    currentContent = createTempPage();
    
    if (c.section_type === 'title_page') {
      const hasCopyright = activeAST.metadata.copyright_year || activeAST.metadata.copyright_holder || activeAST.metadata.isbn_print || activeAST.metadata.isbn_ecopy;
      document.body.removeChild(tempContainer);
      return hasCopyright ? 2 : 1;
    }

    const preset = st.preset ? st.preset.toLowerCase() : "classic";
    const title = c.title;
    const subtitle = c.subtitle || "";
    const chapterAlign = c.align || (preset === "christian" || preset === "classic" ? "center" : "left");
    const chapterLh = c.line_height || 1.25;

    const headerDiv = document.createElement("div");
    headerDiv.style.marginTop = "3cm";
    headerDiv.style.textAlign = chapterAlign;
    headerDiv.style.lineHeight = chapterLh;
    headerDiv.innerHTML = `<h2>${title}</h2>${subtitle ? `<div>${subtitle}</div>` : ''}`;
    currentContent.appendChild(headerDiv);

    let lastBlockType = 'heading';
    let firstPRendered = false;

    c.blocks.forEach((block) => {
      if (block.type === 'comment') return;
      let blockEl = document.createElement("div");
      blockEl.style.boxSizing = "border-box";
      blockEl.style.width = "100%";

      if (block.type === 'paragraph') {
        const bAlign = block.align || "justify";
        const bLh = block.line_height || 1.6;
        const hasIndent = lastBlockType === 'paragraph';
        const indentVal = hasIndent ? "1.5em" : "0";
        const fsBody = st.font_size_body || 11.0;

        let pEl = document.createElement("p");
        pEl.style.lineHeight = bLh;
        pEl.style.textIndent = indentVal;
        pEl.style.textAlign = bAlign;
        pEl.style.fontSize = `${fsBody}pt`;
        pEl.style.margin = "0 0 0.5em 0";

        let pText = block.text || '...';
        let hasDropcap = false;
        const useDropcapGlobally = st.use_dropcap_globally && c.section_type === "chapter";
        const useDropcap = c.use_dropcap || useDropcapGlobally;

        if (useDropcap && !firstPRendered && pText && pText !== '...') {
          firstPRendered = true;
          hasDropcap = true;
        }

        blockEl.appendChild(pEl);
        currentContent.appendChild(blockEl);

        if (currentContent.scrollHeight > maxH) {
          currentContent.removeChild(blockEl);
          currentContent = createTempPage();
          currentContent.appendChild(blockEl);
        }

        const words = pText.split(/\s+/);
        let currentWords = [];
        let dropcapHtmlPrefix = "";

        if (hasDropcap && words.length > 0) {
          const tempDiv = document.createElement("div");
          tempDiv.innerHTML = words[0];
          const plainWord = tempDiv.textContent || "";
          if (plainWord.length > 0) {
            const firstChar = plainWord[0];
            const restOfWord = words[0].slice(words[0].indexOf(firstChar) + 1);
            const dropcapFont = st.font_dropcap || st.font_body;
            dropcapHtmlPrefix = `<span style="float: left; font-size: 3.2rem; line-height: 0.82; margin-top: 0.12em; margin-right: 6px; font-family: '${dropcapFont}', serif; font-weight: bold;">${firstChar}</span>`;
            words[0] = restOfWord;
          }
        }

        let addedAnyWord = false;
        for (let i = 0; i < words.length; i++) {
          currentWords.push(words[i]);
          pEl.innerHTML = (hasDropcap ? dropcapHtmlPrefix : "") + currentWords.join(" ");

          if (currentContent.scrollHeight > maxH) {
            if (currentWords.length > 1 || addedAnyWord) {
              currentWords.pop();
              pEl.innerHTML = (hasDropcap ? dropcapHtmlPrefix : "") + currentWords.join(" ");
              
              currentContent = createTempPage();
              
              const newBlockEl = document.createElement("div");
              newBlockEl.style.boxSizing = "border-box";
              newBlockEl.style.width = "100%";
              
              const newPEl = document.createElement("p");
              newPEl.style.lineHeight = bLh;
              newPEl.style.textIndent = "0";
              newPEl.style.textAlign = bAlign;
              newPEl.style.fontSize = `${fsBody}pt`;
              newPEl.style.margin = "0 0 0.5em 0";
              
              newBlockEl.appendChild(newPEl);
              currentContent.appendChild(newBlockEl);
              
              pEl = newPEl;
              blockEl = newBlockEl;
              currentWords = [words[i]];
              pEl.innerHTML = currentWords.join(" ");
              hasDropcap = false;
              addedAnyWord = true;
            } else {
              addedAnyWord = true;
            }
          } else {
            addedAnyWord = true;
          }
        }
      } else {
        let innerHtml = "";
        if (block.type === 'heading') {
          let lvl = block.level;
          let txt = block.text || '';
          const headingsBase = st.font_size_headings || 20.0;
          let fs = `${headingsBase * 0.75}pt`;
          if (lvl === 2) fs = `${headingsBase * 0.65}pt`;
          if (lvl === 3) fs = `${headingsBase * 0.55}pt`;
          const bAlign = block.align || "left";
          const bLh = block.line_height || 1.2;
          innerHtml = `<h3 style="font-weight: 700; font-size: ${fs}; margin-top: 1.5em; margin-bottom: 0.5em; line-height: ${bLh}; text-align: ${bAlign};">${txt}</h3>`;
        } else if (block.type === 'quote') {
          const fsBody = st.font_size_body || 11.0;
          innerHtml = `<blockquote style="margin: 1.5em 1.5em; padding-left: 1em; font-style: italic; font-size: ${fsBody * 0.9}pt; line-height: 1.5;">${block.text || ''}</blockquote>`;
        } else if (block.type === 'callout') {
          const fsBody = st.font_size_body || 11.0;
          innerHtml = `<div style="padding: 12px; margin: 1.25em 0; font-size: ${fsBody * 0.85}pt; line-height: 1.4;"><strong>${block.title || ''}</strong><div>${block.body || ''}</div></div>`;
        } else if (block.type === 'list') {
          const tag = block.ordered ? 'ol' : 'ul';
          const itemsHtml = (block.items || []).map(it => `<li>${it || ''}</li>`).join('');
          innerHtml = `<${tag}>${itemsHtml}</${tag}>`;
        } else if (block.type === 'image') {
          innerHtml = `<div style="text-align: center; margin: 1.5em 0;">[Image]<div>${block.caption || ''}</div></div>`;
        } else if (block.type === 'table') {
          let headersHtml = "";
          const fsBody = st.font_size_body || 11.0;
          if (block.headers && block.headers.length > 0) {
            headersHtml = `<thead><tr>${block.headers.map(h => `<th style="border: 1px solid #ccc; padding: 6px; font-weight: bold; background: rgba(0,0,0,0.05); text-align: left;">${h}</th>`).join('')}</tr></thead>`;
          }
          const rowsHtml = (block.rows || []).map(r => `<tr>${r.map(c => `<td style="border: 1px solid #ccc; padding: 6px; text-align: left;">${c || ''}</td>`).join('')}</tr>`).join('');
          const captionHtml = block.caption ? `<caption style="font-size: 0.85em; color: #555; margin-top: 4px; caption-side: bottom;">${block.caption}</caption>` : "";
          innerHtml = `<div style="margin: 1.5em 0; overflow-x: auto;"><table style="width: 100%; border-collapse: collapse; font-size: ${fsBody * 0.85}pt; color: #000; background: #fff;">${headersHtml}<tbody>${rowsHtml}</tbody>${captionHtml}</table></div>`;
        }

        blockEl.innerHTML = innerHtml;
        currentContent.appendChild(blockEl);

        if (currentContent.scrollHeight > maxH) {
          currentContent.removeChild(blockEl);
          currentContent = createTempPage();
          currentContent.appendChild(blockEl);
        }
      }

      if (block.type !== 'comment') {
        lastBlockType = block.type;
      }
    });

    document.body.removeChild(tempContainer);
    return pCount;
  }

  // Map paper size to pixels at 96 DPI
  let w = 576, h = 864; // Default 6x9 in (Trade Book)
  const sizeStr = style.paper_size.toLowerCase();
  if (sizeStr === "a4") { w = 794; h = 1122; }
  else if (sizeStr === "a5") { w = 560; h = 794; }
  else if (sizeStr === "5.5x8.5") { w = 528; h = 816; }

  const topPx = Math.round(style.margin_top * 96);
  const bottomPx = Math.round(style.margin_bottom * 96);
  const leftPx = Math.round((style.margin_left + (style.gutter || 0)) * 96);
  const rightPx = Math.round(style.margin_right * 96);

  const maxContentH = h - topPx - bottomPx - 15;

  let firstChapterIdx = activeAST.chapters.findIndex(c => c.section_type === 'chapter');
  if (firstChapterIdx === -1) firstChapterIdx = 0;

  let startPageNum = 1;
  let isRoman = false;

  if (activeChapterIndex < firstChapterIdx) {
    isRoman = true;
    for (let i = 0; i < activeChapterIndex; i++) {
      startPageNum += calculateChapterPages(activeAST.chapters[i], w, h, topPx, bottomPx, leftPx, rightPx, style);
    }
  } else {
    isRoman = false;
    for (let i = firstChapterIdx; i < activeChapterIndex; i++) {
      startPageNum += calculateChapterPages(activeAST.chapters[i], w, h, topPx, bottomPx, leftPx, rightPx, style);
    }
  }

  container.innerHTML = "";
  let pageCount = 0;

  const hideHeaderFooter = ch.section_type === 'title_page';

  function createPageElement() {
    pageCount++;

    const page = document.createElement("div");
    page.className = "preview-page-canvas";
    page.style.width = `${w}px`;
    page.style.height = `${h}px`;
    page.style.minHeight = `${h}px`;
    page.style.paddingTop = `${topPx}px`;
    page.style.paddingBottom = `${bottomPx}px`;
    page.style.paddingLeft = `${leftPx}px`;
    page.style.paddingRight = `${rightPx}px`;
    page.style.fontFamily = `"${style.font_body}", Georgia, serif`;
    page.style.color = style.primary_color;
    page.style.position = "relative";
    page.style.boxSizing = "border-box";
    page.style.transform = `scale(${previewZoom})`;
    page.style.transformOrigin = "top left";

    const wrapper = document.createElement("div");
    wrapper.className = "preview-page-wrapper";
    wrapper.style.width = `${w * previewZoom}px`;
    wrapper.style.height = `${h * previewZoom}px`;
    wrapper.style.overflow = "hidden";
    wrapper.style.marginBottom = "2rem";
    wrapper.style.boxShadow = "0 8px 30px rgba(0,0,0,0.3)";
    wrapper.style.borderRadius = "4px";
    wrapper.style.background = "#ffffff";
    wrapper.appendChild(page);

    const content = document.createElement("div");
    content.className = "preview-page-content";
    content.style.boxSizing = "border-box";
    content.style.maxHeight = `${maxContentH}px`;
    content.style.overflow = "hidden";
    page.appendChild(content);

    if (!hideHeaderFooter) {
      const footer = document.createElement("div");
      footer.style.position = "absolute";
      footer.style.bottom = "0.4in";
      footer.style.left = "0";
      footer.style.right = "0";
      footer.style.textAlign = "center";
      footer.style.fontSize = `${style.font_size_footer || 10.0}pt`;
      footer.style.color = style.primary_color;
      const currentNum = startPageNum + pageCount - 1;
      footer.textContent = isRoman ? toRoman(currentNum) : currentNum.toString();
      page.appendChild(footer);
    }

    container.appendChild(wrapper);
    return content;
  }

  let currentContentArea = createPageElement();

  if (ch.section_type === "toc") {
    let tocPageHtml = `
      <div style="font-family: '${style.font_headings}', sans-serif; color: ${style.primary_color}; box-sizing: border-box; padding: 2rem; width: 100%;">
        <h2 style="font-size: ${style.font_size_headings || 20.0}pt; font-weight: 700; text-align: center; margin-bottom: 2.5rem; text-transform: uppercase; letter-spacing: 1px;">Table of Contents</h2>
        <div style="display: flex; flex-direction: column; gap: 0.75rem; font-family: '${style.font_body}', serif; font-size: ${style.font_size_body || 11.0}pt;">
    `;
    
    let firstChapterIdx = activeAST.chapters.findIndex(c => c.section_type === 'chapter');
    if (firstChapterIdx === -1) firstChapterIdx = 0;
    
    let cumulativePage = 1;
    activeAST.chapters.forEach((chapter, index) => {
      const pages = calculateChapterPages(chapter, w, h, topPx, bottomPx, leftPx, rightPx, style);
      
      const tocItem = activeAST.toc && activeAST.toc[index];
      const showInTOC = tocItem ? tocItem.visible : !["title_page", "dedication", "epigraph", "half_title", "toc", "copyright", "colophon"].includes(chapter.section_type);
      const tocLevel = tocItem ? tocItem.level : (chapter.section_type === "part" ? 1 : (chapter.section_type === "chapter" ? 2 : 3));
      
      if (showInTOC) {
        const isRoman = index < firstChapterIdx;
        const pageStr = isRoman ? toRoman(cumulativePage) : cumulativePage.toString();
        
        let indent = "0px";
        let weight = "normal";
        if (tocLevel === 1) {
          indent = "0px";
          weight = "bold";
        } else if (tocLevel === 2) {
          indent = "12px";
          weight = "normal";
        } else {
          indent = "24px";
          weight = "normal";
        }
        
        tocPageHtml += `
          <div style="display: flex; justify-content: space-between; align-items: baseline; padding-left: ${indent}; font-weight: ${weight};">
            <span style="overflow: hidden; text-overflow: ellipsis; white-space: nowrap; flex: 1;">
              ${chapter.title}
            </span>
            <span style="border-bottom: 1px dotted ${style.secondary_color || '#888'}; flex: 1; margin: 0 8px; align-self: stretch; height: 1em;"></span>
            <span style="font-family: monospace; font-size: ${style.font_size_body || 11.0}pt;">${pageStr}</span>
          </div>
        `;
      }
      cumulativePage += pages;
    });
    
    tocPageHtml += `
        </div>
      </div>
    `;
    
    currentContentArea.innerHTML = tocPageHtml;
    return;
  }

  if (ch.section_type === "title_page") {
    let titlePageHtml = `
      <div style="display: flex; flex-direction: column; justify-content: center; align-items: center; height: 100%; text-align: center; font-family: '${style.font_headings}', sans-serif; color: ${style.primary_color}; box-sizing: border-box; padding: 2rem;">
        ${activeAST.metadata.series_name ? `
          <div style="font-size: ${(style.font_size_body || 11.0) + 1.0}pt; letter-spacing: 2px; text-transform: uppercase; font-style: italic; color: ${style.secondary_color}; margin-bottom: 2rem;">
            ${activeAST.metadata.series_name}${activeAST.metadata.series_number ? `, Vol. ${activeAST.metadata.series_number}` : ''}
          </div>
        ` : ''}
        
        <h1 style="font-size: ${style.font_size_title || 28.0}pt; font-weight: 700; margin: 0 0 1rem 0;">${activeAST.metadata.title || "Untitled Book"}</h1>
        
        ${activeAST.metadata.subtitle ? `
          <div style="font-size: ${style.font_size_subtitle || 16.0}pt; font-style: italic; color: ${style.secondary_color}; margin-bottom: 3rem;">
            ${activeAST.metadata.subtitle}
          </div>
        ` : ''}
        
        <div style="font-size: ${style.font_size_author || 16.0}pt; margin-bottom: 2rem;">
          By ${activeAST.metadata.author || "Anonymous"}
        </div>
        
        ${activeAST.metadata.edition ? `
          <div style="font-size: ${style.font_size_body || 11.0}pt; color: ${style.secondary_color}; margin-bottom: 4rem;">
            ${activeAST.metadata.edition}
          </div>
        ` : ''}
        
        ${activeAST.metadata.publisher_logo ? `
          <div style="margin-bottom: 1rem;">
            <img src="${activeAST.metadata.publisher_logo}" style="max-width: 150px; max-height: 80px;" alt="Publisher Logo">
          </div>
        ` : ''}
        
        ${activeAST.metadata.publisher ? `
          <div style="font-size: ${style.font_size_publisher || 12.0}pt; font-weight: 500; text-transform: uppercase; letter-spacing: 1px;">
            ${activeAST.metadata.publisher}
          </div>
        ` : ''}
      </div>
    `;
    
    currentContentArea.innerHTML = titlePageHtml;
    
    if (activeAST.metadata.copyright_year || activeAST.metadata.copyright_holder || activeAST.metadata.isbn_print || activeAST.metadata.isbn_ecopy) {
      let copyrightContentArea = createPageElement();
      let copyrightHtml = `
        <div style="display: flex; flex-direction: column; justify-content: flex-end; height: 100%; text-align: left; font-size: ${(style.font_size_body || 11.0) * 0.8}pt; line-height: 1.6; color: ${style.primary_color}; box-sizing: border-box; padding: 2rem;">
          <div style="font-weight: bold; margin-bottom: 0.5rem; font-size: ${style.font_size_body || 11.0}pt;">${activeAST.metadata.title}</div>
          ${activeAST.metadata.subtitle ? `<div style="margin-bottom: 0.5rem; font-style: italic;">${activeAST.metadata.subtitle}</div>` : ''}
          <div style="margin-bottom: 1.5rem;">by ${activeAST.metadata.author}</div>
          
          ${(activeAST.metadata.copyright_year || activeAST.metadata.copyright_holder) ? `
            <div style="margin-bottom: 1rem;">
              Copyright © ${activeAST.metadata.copyright_year || ''} ${activeAST.metadata.copyright_holder || ''}. All rights reserved.
            </div>
          ` : ''}
          
          ${activeAST.metadata.publisher ? `
            <div style="margin-bottom: 1rem;">
              Published by ${activeAST.metadata.publisher}
            </div>
          ` : ''}
          
          <div style="font-family: monospace; font-size: ${(style.font_size_body || 11.0) * 0.8}pt; margin-top: 1rem;">
            ${activeAST.metadata.isbn_print ? `<div>ISBN (Print): ${activeAST.metadata.isbn_print}</div>` : ''}
            ${activeAST.metadata.isbn_ecopy ? `<div>ISBN (E-Book): ${activeAST.metadata.isbn_ecopy}</div>` : ''}
          </div>
        </div>
      `;
      copyrightContentArea.innerHTML = copyrightHtml;
    }
    return;
  }

  // Compute Chapter Prefix
  let chNumStr = "";
  if (ch.section_type === "chapter") {
    let bodyChapterCount = 0;
    for (let i = 0; i <= activeChapterIndex; i++) {
      if (activeAST.chapters[i].section_type === "chapter") {
        bodyChapterCount++;
      }
    }
    if (style.heading_numbering_top === "arabic") chNumStr = bodyChapterCount.toString();
    else if (style.heading_numbering_top === "roman") chNumStr = intToRoman(bodyChapterCount);
    else if (style.heading_numbering_top === "words") chNumStr = intToWord(bodyChapterCount);
  }

  const preset = style.preset ? style.preset.toLowerCase() : "classic";
  const title = ch.title;
  const subtitle = ch.subtitle || "";
  const chapterAlign = ch.align || (preset === "christian" || preset === "classic" ? "center" : "left");
  const chapterLh = ch.line_height || 1.25;

  let headerHtml = "";
  const isSpecialPage = ["half_title", "dedication", "epigraph", "part", "colophon"].includes(ch.section_type);

  if (ch.section_type === "half_title") {
    headerHtml = `
    <div style="text-align:center; color: ${style.primary_color};">
      <h2 class="preview-editable-title" contenteditable="true" onfocus="activeBlockIndex = -1" onblur="syncPreviewChapterTitle(this.innerHTML)" style="font-family: '${style.font_headings}', sans-serif; font-weight: 700; font-size: ${style.font_size_headings || 24.0}pt; outline: none; margin: 0;">${title}</h2>
    </div>
    `;
  } else if (ch.section_type === "dedication") {
    headerHtml = `
    <div style="text-align:center; color: ${style.primary_color};">
      <h2 class="preview-editable-title" contenteditable="true" onfocus="activeBlockIndex = -1" onblur="syncPreviewChapterTitle(this.innerHTML)" style="font-family: '${style.font_body}', serif; font-style: italic; font-size: ${(style.font_size_body || 11.0) + 2.0}pt; outline: none; margin: 0; font-weight: normal;">${title}</h2>
    </div>
    `;
  } else if (ch.section_type === "epigraph") {
    headerHtml = `
    <div style="color: ${style.primary_color}; display: flex; justify-content: flex-end; padding-right: 15%;">
      <div style="max-width: 60%; text-align: right;">
        <h2 class="preview-editable-title" contenteditable="true" onfocus="activeBlockIndex = -1" onblur="syncPreviewChapterTitle(this.innerHTML)" style="font-family: '${style.font_body}', serif; font-style: italic; font-size: ${(style.font_size_body || 11.0) + 1.0}pt; outline: none; margin: 0; font-weight: normal; line-height: 1.5;">${title}</h2>
      </div>
    </div>
    `;
  } else if (ch.section_type === "part") {
    let partIdx = 0;
    for (let i = 0; i <= activeChapterIndex; i++) {
      if (activeAST.chapters[i].section_type === "part") {
        partIdx++;
      }
    }
    const partNum = intToRoman(partIdx);
    headerHtml = `
    <div style="text-align:center; color: ${style.primary_color};">
      <div style="font-family: '${style.font_headings}', sans-serif; font-size: ${(style.font_size_body || 11.0) + 2.0}pt; letter-spacing: 2px; color: ${style.secondary_color}; text-transform: uppercase;">PART ${partNum}</div>
      <h2 class="preview-editable-title" contenteditable="true" onfocus="activeBlockIndex = -1" onblur="syncPreviewChapterTitle(this.innerHTML)" style="font-family: '${style.font_headings}', sans-serif; font-weight: 700; font-size: ${style.font_size_headings || 24.0}pt; outline: none; margin: 15px 0 0 0;">${title}</h2>
    </div>
    `;
  } else if (ch.section_type === "colophon") {
    headerHtml = `
    <div style="text-align:center; color: ${style.primary_color};">
      <h2 class="preview-editable-title" contenteditable="true" onfocus="activeBlockIndex = -1" onblur="syncPreviewChapterTitle(this.innerHTML)" style="font-family: '${style.font_headings}', sans-serif; font-weight: 700; font-size: ${style.font_size_headings || 18.0}pt; outline: none; margin: 0;">${title}</h2>
    </div>
    `;
  } else if (preset === "christian") {
    headerHtml = `
    <div style="text-align:inherit; margin-bottom: 2.2rem; color: ${style.primary_color};">
      <div style="color: ${style.secondary_color}; font-size: ${(style.font_size_headings || 20.0) * 1.2}pt; text-align:center;">❖</div>
      ${chNumStr ? `<div style="font-family: '${style.font_headings}', sans-serif; font-style: italic; font-size: ${style.font_size_chapter_number || 13.0}pt; margin-top: 5px; text-align:center;">Chapter ${chNumStr}</div>` : ''}
      <h2 class="preview-editable-title" contenteditable="true" onfocus="activeBlockIndex = -1" onblur="syncPreviewChapterTitle(this.innerHTML)" style="font-family: '${style.font_headings}', sans-serif; font-weight: 700; font-size: ${style.font_size_chapter_title || 20.0}pt; margin: 10px 0; outline: none; text-align:inherit;">${title}</h2>
      ${subtitle ? `
      <div style="text-align:inherit;">
        <div class="preview-editable-subtitle" contenteditable="true" onfocus="activeBlockIndex = -1" onblur="syncPreviewChapterSubtitle(this.innerHTML)" style="font-family: '${style.font_headings}', sans-serif; font-style: italic; font-size: ${style.font_size_chapter_subtitle || 11.0}pt; color: ${style.secondary_color}; outline: none; min-width: 80px; display: inline-block; text-align:inherit;">${subtitle}</div>
      </div>` : ''}
      <div style="color: ${style.secondary_color}; font-size: ${(style.font_size_body || 11.0) * 1.1}pt; margin-top: 10px; text-align:center;">❦ ❦ ❦</div>
    </div>
  `;
  } else if (preset === "inspirational") {
    headerHtml = `
    <div style="border-top: 1px solid ${style.secondary_color}; padding-top: 12px; margin-bottom: 2.2rem; display: flex; justify-content: space-between; align-items: flex-end; color: ${style.primary_color}; text-align:inherit;">
      <div style="flex:1; text-align:inherit;">
        <h2 class="preview-editable-title" contenteditable="true" onfocus="activeBlockIndex = -1" onblur="syncPreviewChapterTitle(this.innerHTML)" style="font-family: '${style.font_headings}', sans-serif; font-weight: 700; font-size: ${style.font_size_chapter_title || 22.0}pt; margin: 0; outline: none; text-align:inherit;">${title}</h2>
        ${subtitle ? `<div class="preview-editable-subtitle" contenteditable="true" onfocus="activeBlockIndex = -1" onblur="syncPreviewChapterSubtitle(this.innerHTML)" style="font-style: italic; font-size: ${style.font_size_chapter_subtitle || 12.0}pt; color: ${style.secondary_color}; margin-top: 4px; outline: none; min-width: 80px; display: inline-block; text-align:inherit;">${subtitle}</div>` : ''}
      </div>
      ${chNumStr ? `<div style="color: ${style.secondary_color}; opacity: 0.35; font-family: '${style.font_headings}', sans-serif; font-size: ${style.font_size_chapter_number || 38.0}pt; line-height: 1; font-weight: 300; margin-left:15px;">${chNumStr}</div>` : ''}
    </div>
  `;
  } else if (preset === "modern") {
    headerHtml = `
    <div style="background: ${style.primary_color}10; border-left: 6px solid ${style.primary_color}; padding: 14px; border-radius: 4px; margin-bottom: 2.2rem; display: flex; align-items: center; gap: 15px; color: ${style.primary_color}; text-align:inherit;">
      ${chNumStr ? `<div style="font-family: '${style.font_headings}', sans-serif; font-weight: 700; font-size: ${style.font_size_chapter_number || 28.0}pt; line-height:1;">${chNumStr}</div>` : ''}
      <div style="flex:1; text-align:inherit;">
        <h2 class="preview-editable-title" contenteditable="true" onfocus="activeBlockIndex = -1" onblur="syncPreviewChapterTitle(this.innerHTML)" style="font-family: '${style.font_headings}', sans-serif; font-weight: 700; font-size: ${style.font_size_chapter_title || 18.0}pt; margin: 0; outline: none; text-align:inherit;">${title}</h2>
        ${subtitle ? `<div class="preview-editable-subtitle" contenteditable="true" onfocus="activeBlockIndex = -1" onblur="syncPreviewChapterSubtitle(this.innerHTML)" style="font-family: '${style.font_headings}', sans-serif; font-size: ${style.font_size_chapter_subtitle || 10.0}pt; color: ${style.secondary_color}; margin-top: 2px; outline: none; min-width: 80px; display: inline-block; text-align:inherit;">${subtitle}</div>` : ''}
      </div>
    </div>
  `;
  } else if (preset === "academic") {
    headerHtml = `
    <div style="margin-bottom: 2.2rem; color: ${style.primary_color}; text-align:inherit;">
      ${chNumStr ? `<div style="font-family: '${style.font_headings}', sans-serif; font-weight: 700; font-size: ${style.font_size_chapter_number || 10.0}pt; letter-spacing: 1px; text-transform: uppercase;">CHAPTER ${chNumStr}</div>` : ''}
      <h2 class="preview-editable-title" contenteditable="true" onfocus="activeBlockIndex = -1" onblur="syncPreviewChapterTitle(this.innerHTML)" style="font-family: '${style.font_headings}', sans-serif; font-weight: 700; font-size: ${style.font_size_chapter_title || 18.0}pt; margin: 5px 0 10px 0; outline: none; text-align:inherit;">${title}</h2>
      ${subtitle ? `<div class="preview-editable-subtitle" contenteditable="true" onfocus="activeBlockIndex = -1" onblur="syncPreviewChapterSubtitle(this.innerHTML)" style="font-style: italic; font-size: ${style.font_size_chapter_subtitle || 11.0}pt; color: ${style.secondary_color}; outline: none; min-width: 80px; display: inline-block; text-align:inherit;">${subtitle}</div>` : ''}
      <hr style="border: none; border-top: 1.5px solid ${style.primary_color}; margin-top: 8px;">
    </div>
  `;
  } else {
    // Classic
    headerHtml = `
    <div style="margin-bottom: 2.2rem; color: ${style.primary_color}; text-align:inherit;">
      ${chNumStr ? `<div style="font-family: '${style.font_headings}', sans-serif; font-size: ${style.font_size_chapter_number || 10.0}pt; letter-spacing: 2px; color: ${style.secondary_color}; text-transform: uppercase; text-align:center;">CHAPTER ${chNumStr}</div>` : ''}
      <h2 class="preview-editable-title" contenteditable="true" onfocus="activeBlockIndex = -1" onblur="syncPreviewChapterTitle(this.innerHTML)" style="font-family: '${style.font_headings}', sans-serif; font-weight: 700; font-size: ${style.font_size_chapter_title || 18.0}pt; margin: 8px 0; outline: none; text-align:inherit;">${title}</h2>
      ${subtitle ? `<div class="preview-editable-subtitle" contenteditable="true" onfocus="activeBlockIndex = -1" onblur="syncPreviewChapterSubtitle(this.innerHTML)" style="font-family: '${style.font_headings}', sans-serif; font-style: italic; font-size: ${style.font_size_chapter_subtitle || 11.0}pt; color: ${style.secondary_color}; outline: none; min-width: 80px; display: inline-block; text-align:inherit;">${subtitle}</div>` : ''}
      <div style="width: 25%; height: 1px; background: ${style.secondary_color}; margin: 15px auto 0 auto;"></div>
    </div>
  `;
  }

  const headerDiv = document.createElement("div");
  headerDiv.style.marginTop = isSpecialPage ? "25%" : "3cm";
  headerDiv.style.textAlign = chapterAlign;
  headerDiv.style.lineHeight = chapterLh;
  headerDiv.innerHTML = headerHtml;
  currentContentArea.appendChild(headerDiv);

  let firstPRendered = false;
  let lastBlockType = 'heading'; // Start as heading to prevent indenting the first paragraph of the chapter

  ch.blocks.forEach((block, bIdx) => {
    if (block.type === 'comment') return;

    // Container wrapper for layout measurement
    let blockEl = document.createElement("div");
    blockEl.style.boxSizing = "border-box";
    blockEl.style.width = "100%";

    if (block.type === 'paragraph') {
      const bAlign = block.align || "justify";
      const bLh = block.line_height || 1.6;
      const hasIndent = lastBlockType === 'paragraph';
      const indentVal = hasIndent ? "1.5em" : "0";
      const fsBody = style.font_size_body || 11.0;

      let pEl = document.createElement("p");
      pEl.className = "preview-editable";
      pEl.contentEditable = "true";
      pEl.setAttribute("data-block-index", bIdx);
      pEl.setAttribute("data-field", "text");
      pEl.setAttribute("onfocus", `activeBlockIndex = ${bIdx}`);
      pEl.style.lineHeight = bLh;
      pEl.style.textIndent = indentVal;
      pEl.style.textAlign = bAlign;
      pEl.style.fontSize = `${fsBody}pt`;
      pEl.style.margin = "0 0 0.5em 0";
      pEl.style.outline = "none";

      let pText = block.text || '...';
      let hasDropcap = false;
      const useDropcapGlobally = style.use_dropcap_globally && ch.section_type === "chapter";
      const useDropcap = ch.use_dropcap || useDropcapGlobally;

      if (useDropcap && !firstPRendered && pText && pText !== '...') {
        firstPRendered = true;
        hasDropcap = true;
      }

      blockEl.appendChild(pEl);
      currentContentArea.appendChild(blockEl);

      if (currentContentArea.scrollHeight > maxContentH) {
        currentContentArea.removeChild(blockEl);
        currentContentArea = createPageElement();
        currentContentArea.appendChild(blockEl);
      }

      const words = pText.split(/\s+/);
      let currentWords = [];
      let dropcapHtmlPrefix = "";

      if (hasDropcap && words.length > 0) {
        const tempDiv = document.createElement("div");
        tempDiv.innerHTML = words[0];
        const plainWord = tempDiv.textContent || "";
        if (plainWord.length > 0) {
          const firstChar = plainWord[0];
          const restOfWord = words[0].slice(words[0].indexOf(firstChar) + 1);
          const dropcapFont = style.font_dropcap || style.font_body;
          dropcapHtmlPrefix = `<span style="float: left; font-size: 3.2rem; line-height: 0.82; margin-top: 0.12em; margin-right: 6px; font-family: '${dropcapFont}', serif; font-weight: bold; color: ${style.primary_color};">${firstChar}</span>`;
          words[0] = restOfWord;
        }
      }

      let addedAnyWord = false;
      for (let i = 0; i < words.length; i++) {
        currentWords.push(words[i]);
        pEl.innerHTML = (hasDropcap ? dropcapHtmlPrefix : "") + currentWords.join(" ");

        if (currentContentArea.scrollHeight > maxContentH) {
          if (currentWords.length > 1 || addedAnyWord) {
            currentWords.pop();
            pEl.innerHTML = (hasDropcap ? dropcapHtmlPrefix : "") + currentWords.join(" ");
            pEl.setAttribute("onblur", `syncPreviewEdit(${bIdx}, this.innerHTML, 'text')`);
            
            currentContentArea = createPageElement();
            
            const newBlockEl = document.createElement("div");
            newBlockEl.style.boxSizing = "border-box";
            newBlockEl.style.width = "100%";
            
            const newPEl = document.createElement("p");
            newPEl.className = "preview-editable";
            newPEl.contentEditable = "true";
            newPEl.setAttribute("data-block-index", bIdx);
            newPEl.setAttribute("data-field", "text");
            newPEl.setAttribute("onfocus", `activeBlockIndex = ${bIdx}`);
            newPEl.style.lineHeight = bLh;
            newPEl.style.textIndent = "0";
            newPEl.style.textAlign = bAlign;
            newPEl.style.fontSize = `${fsBody}pt`;
            newPEl.style.margin = "0 0 0.5em 0";
            newPEl.style.outline = "none";
            
            newBlockEl.appendChild(newPEl);
            currentContentArea.appendChild(newBlockEl);
            
            pEl = newPEl;
            blockEl = newBlockEl;
            currentWords = [words[i]];
            pEl.innerHTML = currentWords.join(" ");
            hasDropcap = false;
            addedAnyWord = true;
          } else {
            addedAnyWord = true;
          }
        } else {
          addedAnyWord = true;
        }
      }
      pEl.setAttribute("onblur", `syncPreviewEdit(${bIdx}, this.innerHTML, 'text')`);
    } else {
      let innerHtml = "";
      if (block.type === 'heading') {
        let lvl = block.level;
        let txt = block.text || '...';
        const headingsBase = style.font_size_headings || 20.0;
        let fs = `${headingsBase * 0.75}pt`;
        if (lvl === 2) fs = `${headingsBase * 0.65}pt`;
        if (lvl === 3) fs = `${headingsBase * 0.55}pt`;
        const bAlign = block.align || "left";
        const bLh = block.line_height || 1.2;
        innerHtml = `<h3 class="preview-editable" contenteditable="true" data-block-index="${bIdx}" data-field="text" onfocus="activeBlockIndex = ${bIdx}" onblur="syncPreviewEdit(${bIdx}, this.innerHTML, 'text')" onkeydown="handlePreviewKeydown(event, ${bIdx})" style="font-family: '${style.font_headings}', sans-serif; font-weight: 700; font-size: ${fs}; color: ${style.primary_color}; margin-top: 1.5em; margin-bottom: 0.5em; outline: none; line-height: ${bLh}; text-align: ${bAlign};">${txt}</h3>`;
      } else if (block.type === 'quote') {
        innerHtml = `
        <blockquote class="preview-editable" contenteditable="true" data-block-index="${bIdx}" data-field="text" onfocus="activeBlockIndex = ${bIdx}" onblur="syncPreviewEdit(${bIdx}, this.innerHTML, 'text')" onkeydown="handlePreviewKeydown(event, ${bIdx})" style="border-left: 3px solid ${style.secondary_color}; margin: 1.5em 1.5em; padding-left: 1em; font-style: italic; color: #444; font-size: ${(style.font_size_body || 11.0) * 0.9}pt; line-height: 1.5; outline: none;">
          ${block.text || '...'}
        </blockquote>
      `;
      } else if (block.type === 'callout') {
        let bg = "rgba(197, 160, 89, 0.08)", border = style.primary_color || "var(--accent)";
        const ct = (block.callout_type || 'inherit').toLowerCase();
        if (ct === 'warning' || ct === 'caution' || ct === 'danger') { bg = "#fdf2e9"; border = "#e67e22"; }
        else if (ct === 'tip' || ct === 'success') { bg = "#e8f8f5"; border = "#1abc9c"; }
        else if (ct === 'info' || ct === 'note') { bg = "#ebf5fb"; border = "#2980b9"; }
        else if (ct === 'inherit') { bg = "rgba(197, 160, 89, 0.08)"; border = style.primary_color || "#C5A059"; }

        const titleHtml = (block.title && block.title.trim()) ? `<strong class="preview-editable" contenteditable="true" data-block-index="${bIdx}" data-field="title" onfocus="activeBlockIndex = ${bIdx}" onblur="syncPreviewEdit(${bIdx}, this.innerHTML, 'title')" style="display:block; margin-bottom: 4px; font-family: '${style.font_headings}', sans-serif; outline: none;">${block.title}</strong>` : '';

        innerHtml = `
        <div style="border-left: 4px solid ${border}; background-color: ${bg}; padding: 12px; margin: 1.25em 0; border-radius: 0 4px 4px 0; font-size: ${(style.font_size_body || 11.0) * 0.85}pt; line-height: 1.4; color: #222;">
          ${titleHtml}
          <div class="preview-editable" contenteditable="true" data-block-index="${bIdx}" data-field="body" onfocus="activeBlockIndex = ${bIdx}" onblur="syncPreviewEdit(${bIdx}, this.innerHTML, 'body')" style="outline:none;">${block.body || ''}</div>
        </div>
      `;
      } else if (block.type === 'list') {
        const tag = block.ordered ? 'ol' : 'ul';
        const itemsHtml = (block.items || []).map((it, itemIdx) =>
          `<li class="preview-editable" contenteditable="true" data-block-index="${bIdx}" data-field="list-item" data-item-index="${itemIdx}" onfocus="activeBlockIndex = ${bIdx}" onblur="syncPreviewEdit(${bIdx}, this.innerHTML, 'list-item', ${itemIdx})" style="margin-bottom: 0.25em; outline: none;">${it || '...'}</li>`
        ).join('');
        innerHtml = `<${tag} style="margin: 0.85em 0 0.85em 2rem; padding: 0; font-size: ${(style.font_size_body || 11.0) * 0.9}pt; line-height: 1.5;">${itemsHtml}</${tag}>`;
      } else if (block.type === 'image') {
        innerHtml = `
        <div style="text-align: center; margin: 1.5em 0;">
          <div style="border: 1px solid #ddd; padding: 4px; display: inline-block; background: #fafafa;">
            <div style="width: 100px; height: 70px; background: #eee; display: flex; align-items: center; justify-content: center; font-size: 10px; color: #999;">[Image File]</div>
          </div>
          <div class="preview-editable" contenteditable="true" data-block-index="${bIdx}" data-field="caption" onfocus="activeBlockIndex = ${bIdx}" onblur="syncPreviewEdit(${bIdx}, this.innerHTML, 'caption')" style="font-size: 8.5pt; font-style: italic; margin-top: 5px; color: #666; outline: none;">${block.caption || 'Image caption'}</div>
        </div>
      `;
      } else if (block.type === 'table') {
        let headersHtml = "";
        if (block.headers && block.headers.length > 0) {
          headersHtml = `<thead><tr>${block.headers.map((h, hIdx) => `<th class="preview-editable" contenteditable="true" data-block-index="${bIdx}" data-field="header" data-header-index="${hIdx}" onfocus="activeBlockIndex = ${bIdx}" onblur="syncPreviewEdit(${bIdx}, this.innerHTML, 'header', ${hIdx})" style="border: 1px solid #ccc; padding: 6px; font-weight: bold; background: rgba(0,0,0,0.05); text-align: left; outline: none;">${h}</th>`).join('')}</tr></thead>`;
        }
        const rowsHtml = (block.rows || []).map((r, rIdx) => `<tr>${r.map((c, cIdx) => `<td class="preview-editable" contenteditable="true" data-block-index="${bIdx}" data-field="cell" data-row-index="${rIdx}" data-cell-index="${cIdx}" onfocus="activeBlockIndex = ${bIdx}" onblur="syncPreviewEdit(${bIdx}, this.innerHTML, 'cell', ${rIdx}, ${cIdx})" style="border: 1px solid #ccc; padding: 6px; text-align: left; outline: none;">${c || ''}</td>`).join('')}</tr>`).join('');
        const captionHtml = block.caption ? `<caption class="preview-editable" contenteditable="true" data-block-index="${bIdx}" data-field="caption" onfocus="activeBlockIndex = ${bIdx}" onblur="syncPreviewEdit(${bIdx}, this.innerHTML, 'caption')" style="font-size: 0.85em; color: #555; margin-top: 4px; caption-side: bottom; outline: none;">${block.caption}</caption>` : "";
        innerHtml = `<div style="margin: 1.5em 0; overflow-x: auto;"><table style="width: 100%; border-collapse: collapse; font-size: ${(style.font_size_body || 11.0) * 0.85}pt; color: #000; background: #fff;">${headersHtml}<tbody>${rowsHtml}</tbody>${captionHtml}</table></div>`;
      }

      blockEl.innerHTML = innerHtml;
      currentContentArea.appendChild(blockEl);

      // Check if layout space exceeded
      if (currentContentArea.scrollHeight > maxContentH) {
        currentContentArea.removeChild(blockEl);
        currentContentArea = createPageElement();
        currentContentArea.appendChild(blockEl);
      }
    }

    if (block.type !== 'comment') {
      lastBlockType = block.type;
    }
  });
}

// Two-way sync editing handlers
function syncPreviewEdit(bIdx, html, field, itemIdx = null, cellIdx = null) {
  if (!activeAST) return;
  const block = activeAST.chapters[activeChapterIndex].blocks[bIdx];
  if (!block) return;

  // Clean browser artifacts and strip dropcap span wrapper if present
  let cleanHtml = html.replace(/<br\s*\/?>$/i, '').trim();
  cleanHtml = cleanHtml.replace(/<span style="[^"]*float:\s*left[^"]*">([\s\S]*?)<\/span>/gi, '$1');

  if (field === "text") {
    const parts = document.querySelectorAll(`[data-block-index='${bIdx}'][data-field='text']`);
    if (parts.length > 1) {
      let combined = "";
      parts.forEach((part, pIdx) => {
        let partHtml = part.innerHTML.replace(/<br\s*\/?>$/i, '').trim();
        partHtml = partHtml.replace(/<span style="[^"]*float:\s*left[^"]*">([\s\S]*?)<\/span>/gi, '$1');
        combined += (pIdx > 0 ? " " : "") + partHtml;
      });
      block.text = combined;
    } else {
      block.text = cleanHtml;
    }
  } else if (field === "title") {
    block.title = cleanHtml;
  } else if (field === "body") {
    block.body = cleanHtml;
  } else if (field === "list-item" && itemIdx !== null) {
    block.items[itemIdx] = cleanHtml;
  } else if (field === "caption") {
    block.caption = cleanHtml;
  } else if (field === "header" && itemIdx !== null) {
    block.headers[itemIdx] = cleanHtml;
  } else if (field === "cell" && itemIdx !== null && cellIdx !== null) {
    block.rows[itemIdx][cellIdx] = cleanHtml;
  }

  // Re-render editor blocks grid to reflect sync
  renderActiveChapterEditor();
  triggerAutoSave();
}

function syncPreviewChapterTitle(html) {
  if (!activeAST) return;
  const cleanHtml = html.replace(/<br\s*\/?>$/i, '').trim();
  activeAST.chapters[activeChapterIndex].title = cleanHtml;

  const titleInput = document.getElementById("editor-chapter-title");
  if (titleInput) titleInput.value = cleanHtml;
  
  const span = document.querySelector(`.chapter-item-title[data-chapter-index='${activeChapterIndex}']`);
  if (span) {
    const badge = span.querySelector('span');
    span.innerHTML = '';
    if (badge) span.appendChild(badge);
    span.appendChild(document.createTextNode(cleanHtml));
  }

  triggerAutoSave();
}

function syncPreviewChapterSubtitle(html) {
  if (!activeAST) return;
  let cleanHtml = html.replace(/<br\s*\/?>$/i, '').trim();
  if (cleanHtml === "[Add Subtitle]") cleanHtml = "";
  activeAST.chapters[activeChapterIndex].subtitle = cleanHtml;

  const subtitleInput = document.getElementById("editor-chapter-subtitle");
  if (subtitleInput) subtitleInput.value = cleanHtml;

  const span = document.querySelector(`.chapter-item-subtitle[data-chapter-index='${activeChapterIndex}']`);
  if (span) {
    span.textContent = cleanHtml || 'No subtitle';
  }

  triggerAutoSave();
}

// Floating format toolbar logic
let activeFloatingBlockIdx = null;
let activeFloatingType = null; // 'block' or 'chapter'

function initFloatingToolbar() {
  const container = document.getElementById("live-preview-container");
  if (!container) return;

  container.addEventListener("focusin", (e) => {
    const target = e.target;
    if (target.classList.contains("preview-editable") || target.classList.contains("preview-editable-title") || target.classList.contains("preview-editable-subtitle")) {
      showFloatingToolbar(target);
    }
  });

  document.addEventListener("mousedown", (e) => {
    const toolbar = document.getElementById("preview-floating-toolbar");
    if (!toolbar) return;
    if (toolbar.contains(e.target)) return;
    const target = e.target;
    if (target.classList.contains("preview-editable") || target.classList.contains("preview-editable-title") || target.classList.contains("preview-editable-subtitle")) {
      return;
    }
    toolbar.style.display = "none";
  });
}

function showFloatingToolbar(el) {
  const toolbar = document.getElementById("preview-floating-toolbar");
  if (!toolbar) return;

  const rect = el.getBoundingClientRect();
  toolbar.style.display = "flex";

  const tw = toolbar.offsetWidth || 210;
  let topPos = rect.top - 40;
  if (topPos < 10) {
    topPos = rect.bottom + 10;
  }

  toolbar.style.top = `${topPos}px`;
  toolbar.style.left = `${rect.left + (rect.width - tw) / 2}px`;

  if (el.classList.contains("preview-editable-title") || el.classList.contains("preview-editable-subtitle")) {
    activeFloatingType = 'chapter';
    activeFloatingBlockIdx = activeChapterIndex;

    const chapter = activeAST.chapters[activeChapterIndex];
    updateToolbarButtons(chapter.align, chapter.line_height);
  } else {
    activeFloatingType = 'block';
    const bIdx = parseInt(el.getAttribute("data-block-index"));
    activeFloatingBlockIdx = bIdx;

    const block = activeAST.chapters[activeChapterIndex].blocks[bIdx];
    updateToolbarButtons(block.align, block.line_height);
  }
}

function updateToolbarButtons(align, lh) {
  ['left', 'center', 'right', 'justify'].forEach(pos => {
    const btn = document.getElementById(`btn-fl-${pos}`);
    if (btn) {
      if (align === pos) {
        btn.classList.add("active");
        btn.style.color = "var(--border-focus)";
      } else {
        btn.classList.remove("active");
        btn.style.color = "";
      }
    }
  });
  const select = document.getElementById("select-fl-lh");
  if (select) select.value = lh || "";
}

function handleFloatingAlign(alignment) {
  if (!activeAST) return;
  if (activeFloatingType === 'chapter') {
    const ch = activeAST.chapters[activeFloatingBlockIdx];
    ch.align = ch.align === alignment ? null : alignment;
  } else {
    const block = activeAST.chapters[activeChapterIndex].blocks[activeFloatingBlockIdx];
    if (block) {
      block.align = block.align === alignment ? null : alignment;
    }
  }
  renderLivePreview();
  renderActiveChapterEditor();
  refocusPreviewElement();
  triggerAutoSave();
}

function handleFloatingLh(value) {
  if (!activeAST) return;
  const lh = value ? parseFloat(value) : null;
  if (activeFloatingType === 'chapter') {
    activeAST.chapters[activeFloatingBlockIdx].line_height = lh;
  } else {
    const block = activeAST.chapters[activeChapterIndex].blocks[activeFloatingBlockIdx];
    if (block) {
      block.line_height = lh;
    }
  }
  renderLivePreview();
  renderActiveChapterEditor();
  refocusPreviewElement();
  triggerAutoSave();
}

function refocusPreviewElement() {
  let el;
  if (activeFloatingType === 'chapter') {
    el = document.querySelector(`.preview-editable-title`);
  } else {
    el = document.querySelector(`.preview-editable[data-block-index="${activeFloatingBlockIdx}"]`);
  }
  if (el) {
    setTimeout(() => {
      el.focus();
      const range = document.createRange();
      const sel = window.getSelection();
      range.selectNodeContents(el);
      range.collapse(false);
      sel.removeAllRanges();
      sel.addRange(range);
    }, 50);
  }
}

function handlePreviewKeydown(event, bIdx) {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();

    activeAST.chapters[activeChapterIndex].blocks.splice(bIdx + 1, 0, {
      type: "paragraph",
      text: ""
    });

    triggerAutoSave();
    renderWorkspace();

    setTimeout(() => {
      const nextEl = document.querySelector(`.preview-editable[data-block-index="${bIdx + 1}"][data-field="text"]`);
      if (nextEl) {
        nextEl.focus();
      }
    }, 100);
  } else if (event.key === "Backspace") {
    const cleanText = event.target.innerText.trim();
    if (cleanText === "") {
      event.preventDefault();

      activeAST.chapters[activeChapterIndex].blocks.splice(bIdx, 1);

      triggerAutoSave();
      renderWorkspace();

      setTimeout(() => {
        const prevEl = document.querySelector(`.preview-editable[data-block-index="${bIdx - 1}"][data-field="text"]`);
        if (prevEl) {
          prevEl.focus();
        }
      }, 100);
    }
  }
}

// Numbering helpers
function intToRoman(num) {
  const lookup = { M: 1000, CM: 900, D: 500, CD: 400, C: 100, XC: 90, L: 50, XL: 40, X: 10, IX: 9, V: 5, IV: 4, I: 1 };
  let roman = '';
  for (let i in lookup) {
    while (num >= lookup[i]) {
      roman += i;
      num -= lookup[i];
    }
  }
  return roman;
}
function intToWord(num) {
  const words = ["One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen", "Twenty"];
  if (num <= words.length) return words[num - 1];
  return num.toString();
}

// Chapters manipulation functions
function addNewChapter() {
  addNewSection("chapter");
}

function addNewSection(sectionType) {
  if (!activeAST) {
    activeAST = {
      metadata: { title: "New Book", author: "Author", subtitle: null, publisher: null, language: "en", keywords: [] },
      styling: { preset: "classic", paper_size: "6x9", margin_top: 0.75, margin_bottom: 0.75, margin_left: 0.75, margin_right: 0.75, gutter: 0.125, font_body: "EB Garamond", font_headings: "EB Garamond", font_dropcap: "EB Garamond", use_dropcap_globally: false, primary_color: "#000000", secondary_color: "#555555", heading_numbering_top: "arabic", heading_numbering_sub: "none", page_numbering_style: "split", page_numbering_front_matter: "roman", page_numbering_body: "arabic", page_numbering_start: 1, page_number_position: "bottom_center" },
      chapters: [],
      toc: []
    };
  }

  const chIdx = activeAST.chapters.length;
  
  let defaultTitle = "New Section";
  if (sectionType === "half_title") defaultTitle = "Half Title";
  else if (sectionType === "title_page") defaultTitle = "Title Page";
  else if (sectionType === "copyright") defaultTitle = "Copyright";
  else if (sectionType === "dedication") defaultTitle = "Dedication";
  else if (sectionType === "epigraph") defaultTitle = "Epigraph";
  else if (sectionType === "foreword") defaultTitle = "Foreword";
  else if (sectionType === "preface") defaultTitle = "Preface";
  else if (sectionType === "acknowledgements") defaultTitle = "Acknowledgements";
  else if (sectionType === "toc") defaultTitle = "Table of Contents";
  else if (sectionType === "introduction") defaultTitle = "Introduction";
  else if (sectionType === "part") defaultTitle = "Part";
  else if (sectionType === "appendix") defaultTitle = "Appendix";
  else if (sectionType === "bibliography") defaultTitle = "Bibliography";
  else if (sectionType === "references") defaultTitle = "References";
  else if (sectionType === "glossary") defaultTitle = "Glossary";
  else if (sectionType === "index") defaultTitle = "Index";
  else if (sectionType === "about_author") defaultTitle = "About the Author";
  else if (sectionType === "other_books") defaultTitle = "Other Books";
  else if (sectionType === "colophon") defaultTitle = "Colophon";
  else if (sectionType === "chapter") defaultTitle = `Chapter ${chIdx + 1}`;

  activeAST.chapters.push({
    title: defaultTitle,
    subtitle: "",
    section_type: sectionType,
    blocks: [
      { type: "paragraph", text: "Write your section contents here..." }
    ]
  });
  activeAST.toc.push({
    chapter_index: chIdx,
    title: defaultTitle,
    visible: true,
    level: 1
  });

  activeChapterIndex = chIdx;
  activeBlockIndex = null;
  renderWorkspace();
  triggerAutoSave();
}

function moveChapter(idx, direction) {
  const frontMatterTypes = ["half_title", "title_page", "copyright", "dedication", "epigraph", "foreword", "preface", "acknowledgements", "toc", "introduction"];
  const backMatterTypes = ["appendix", "bibliography", "references", "glossary", "index", "about_author", "other_books", "colophon"];

  const ch = activeAST.chapters[idx];
  const sType = ch.section_type || "chapter";
  const isFront = frontMatterTypes.includes(sType);
  const isBack = backMatterTypes.includes(sType);
  const isBody = !isFront && !isBack;
  
  // Find all chapters in the same category
  const sameCategoryIndices = [];
  activeAST.chapters.forEach((c, i) => {
    const t = c.section_type || "chapter";
    const f = frontMatterTypes.includes(t);
    const b = backMatterTypes.includes(t);
    const bd = !f && !b;
    if ((isFront && f) || (isBack && b) || (isBody && bd)) {
      sameCategoryIndices.push(i);
    }
  });
  
  const catIdx = sameCategoryIndices.indexOf(idx);
  const targetCatIdx = catIdx + direction;
  if (targetCatIdx < 0 || targetCatIdx >= sameCategoryIndices.length) return;
  
  const targetIdx = sameCategoryIndices[targetCatIdx];
  
  saveStateToUndoStack();

  // Swap in chapters array
  const temp = activeAST.chapters[idx];
  activeAST.chapters[idx] = activeAST.chapters[targetIdx];
  activeAST.chapters[targetIdx] = temp;

  // Swap in TOC array
  if (activeAST.toc && activeAST.toc[idx] && activeAST.toc[targetIdx]) {
    const tempToc = activeAST.toc[idx];
    activeAST.toc[idx] = activeAST.toc[targetIdx];
    activeAST.toc[targetIdx] = tempToc;
  }

  // Update TOC indices
  if (activeAST.toc) {
    activeAST.toc.forEach((item, index) => {
      if (item) item.chapter_index = index;
    });
  }
  
  // Update activeChapterIndex if it was moved
  if (activeChapterIndex === idx) {
    activeChapterIndex = targetIdx;
  } else if (activeChapterIndex === targetIdx) {
    activeChapterIndex = idx;
  }
  
  activeBlockIndex = null;
  renderWorkspace();
  triggerAutoSave();
}

async function deleteChapter(idx) {
  const confirmed = await showConfirm("Delete Section", "Are you sure you want to delete this section?", "Delete");
  if (!confirmed) return;
  
  saveStateToUndoStack();
  activeAST.chapters.splice(idx, 1);
  activeAST.toc.splice(idx, 1);

  activeAST.toc.forEach((item, index) => {
    item.chapter_index = index;
  });

  activeChapterIndex = Math.max(0, activeChapterIndex - 1);
  activeBlockIndex = null;
  renderWorkspace();
  triggerAutoSave();
  showNotify("success", "Section Deleted", "The section was successfully deleted.");
}

// Blocks manipulation functions
function addBlockToActiveChapter(type) {
  if (!activeAST || activeAST.chapters.length === 0) return;

  saveStateToUndoStack();

  let newBlock = { type: type };
  if (type === 'paragraph') {
    newBlock.text = "";
    newBlock.use_dropcap = false;
    newBlock.small_caps_first_line = false;
    newBlock.no_indent = false;
  } else if (type === 'quote') {
    newBlock.text = "";
    newBlock.author = "";
    newBlock.source_work = "";
    newBlock.quote_style = "classic";
  } else if (type === 'comment') {
    newBlock.text = "";
  } else if (type === 'heading') {
    newBlock.level = 1;
    newBlock.text = "";
    newBlock.include_in_toc = true;
    newBlock.page_break_before = false;
  } else if (type === 'callout') {
    newBlock.callout_type = "inherit";
    newBlock.title = "";
    newBlock.body = "";
  } else if (type === 'list') {
    newBlock.ordered = false;
    newBlock.bullet_style = "disc";
    newBlock.items = ["List item 1"];
  } else if (type === 'image') {
    newBlock.src = "";
    newBlock.caption = "";
    newBlock.alt = "";
    newBlock.width_mode = "inline";
  } else if (type === 'table') {
    newBlock.headers = ["Header 1", "Header 2"];
    newBlock.rows = [["Row 1 Col 1", "Row 1 Col 2"]];
    newBlock.caption = "";
    newBlock.stripe_rows = false;
    newBlock.bordered = false;
  } else if (type === 'scene_break') {
    newBlock.ornament = "⁂";
    newBlock.spacing_top = 1.0;
    newBlock.spacing_bottom = 1.0;
  } else if (type === 'code_block') {
    newBlock.language = "python";
    newBlock.code = "# Write code here";
    newBlock.caption = "";
    newBlock.show_line_numbers = false;
  } else if (type === 'page_break') {
    newBlock.break_type = "standard";
  } else if (type === 'footnote') {
    newBlock.marker = "1";
    newBlock.content = "Footnote content";
  }

  activeAST.chapters[activeChapterIndex].blocks.push(newBlock);
  activeBlockIndex = activeAST.chapters[activeChapterIndex].blocks.length - 1;
  renderActiveChapterEditor();
  renderLivePreview();
  triggerAutoSave();
}

function moveBlock(idx, direction) {
  const blocks = activeAST.chapters[activeChapterIndex].blocks;
  const targetIdx = idx + direction;
  if (targetIdx < 0 || targetIdx >= blocks.length) return;

  saveStateToUndoStack();

  const temp = blocks[idx];
  blocks[idx] = blocks[targetIdx];
  blocks[targetIdx] = temp;

  activeBlockIndex = null;
  renderActiveChapterEditor();
  renderLivePreview();
  triggerAutoSave();
}

async function deleteBlock(idx) {
  const confirmed = await showConfirm("Delete Block", "Are you sure you want to delete this block?", "Delete");
  if (!confirmed) return;

  saveStateToUndoStack();
  activeAST.chapters[activeChapterIndex].blocks.splice(idx, 1);
  activeBlockIndex = null;
  renderActiveChapterEditor();
  renderLivePreview();
  triggerAutoSave();
  showNotify("success", "Block Deleted", "The block was successfully deleted.");
}

function setBlockAlignment(bIdx, alignment) {
  if (!activeAST) return;
  const block = activeAST.chapters[activeChapterIndex].blocks[bIdx];
  if (block) {
    saveStateToUndoStack();
    block.align = block.align === alignment ? null : alignment;
    renderActiveChapterEditor();
    renderLivePreview();
    triggerAutoSave();
  }
}

// WYSIWYG align tools
function applyActiveBlockAlignment(alignment) {
  if (!activeAST || activeBlockIndex === null) return;
  saveStateToUndoStack();
  if (activeBlockIndex === -1) {
    activeAST.chapters[activeChapterIndex].align = alignment;
    renderWorkspace();
    triggerAutoSave();
  } else {
    const block = activeAST.chapters[activeChapterIndex].blocks[activeBlockIndex];
    if (block) {
      block.align = alignment;
      renderActiveChapterEditor();
      renderLivePreview();
      triggerAutoSave();
    }
  }
}

function applyActiveBlockLineHeight(value) {
  if (!activeAST || activeBlockIndex === null) return;
  const valParsed = value ? parseFloat(value) : null;
  if (activeBlockIndex === -1) {
    activeAST.chapters[activeChapterIndex].line_height = valParsed;
    renderWorkspace();
  } else {
    const block = activeAST.chapters[activeChapterIndex].blocks[activeBlockIndex];
    if (block) {
      block.line_height = valParsed;
      renderActiveChapterEditor();
      renderLivePreview();
      triggerAutoSave();
    }
  }
}

function setBlockLineHeight(bIdx, value) {
  if (!activeAST) return;
  const block = activeAST.chapters[activeChapterIndex].blocks[bIdx];
  if (block) {
    block.line_height = value ? parseFloat(value) : null;
    renderActiveChapterEditor();
    renderLivePreview();
    triggerAutoSave();
  }
}

// Auto-save logic
function triggerAutoSave() {
  if (!activeAST) return;

  const stateStr = JSON.stringify(activeAST);
  if (stateStr === lastStateHash) return;
  lastStateHash = stateStr;

  localStorage.setItem("legacyryta_autosave", stateStr);

  const pill = document.getElementById("autosave-pill");
  const indicator = document.getElementById("autosave-indicator");
  indicator.textContent = "Saving...";
  pill.classList.add("saving");

  fetch("/api/project/autosave", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: stateStr
  })
    .then(res => {
      if (res.ok) {
        setTimeout(() => {
          indicator.textContent = "Saved";
          pill.classList.remove("saving");
        }, 600);
      }
    })
    .catch(err => {
      indicator.textContent = "Error saving";
      console.error("Auto-save failed", err);
    });
}

function startAutosaveLoop() {
  if (autosaveTimer) clearInterval(autosaveTimer);
  autosaveTimer = setInterval(triggerAutoSave, 5000);
}

async function checkAutosave() {
  try {
    const res = await fetch("/api/project/autosave");
    if (res.ok) {
      const autosaveData = await res.json();
      if (autosaveData && autosaveData.autosave && autosaveData.ast) {
        showAutosaveRestoreToast(autosaveData.ast);
        return;
      }
    }
  } catch (err) {
    console.error("Failed to check server autosave", err);
  }

  // Fallback local storage
  const localJson = localStorage.getItem("legacyryta_autosave");
  if (localJson) {
    try {
      const localData = JSON.parse(localJson);
      if (localData && localData.metadata && localData.metadata.title) {
        showAutosaveRestoreToast(localData);
        return;
      }
    } catch (e) { }
  }

  createDefaultManuscript();
}

function createDefaultManuscript() {
  activeAST = {
    metadata: {
      title: "Untethered Manuscript",
      author: "Anonymous",
      subtitle: "A Modern Publication",
      publisher: "LegacyRyta Press",
      language: "en",
      keywords: []
    },
    styling: {
      preset_id: "classic",
      page_size: "6x9",
      margin_top: 0.75,
      margin_bottom: 0.75,
      margin_inside: 0.875,
      margin_outside: 0.625,
      font_body: "EB Garamond",
      font_headings: "Inter",
      font_size_body: 10.5,
      font_size_h1: 22,
      primary_color: "#0F1B14",
      secondary_color: "#C5A059",
      paragraph_indent: 1.5,
      line_height: 0.65,
      scene_break_ornament: "⁂",
      heading_numbering_top: "arabic",
      heading_numbering_sub: "none"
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
        blocks: [
          { type: "paragraph", text: "It was a dark and story-filled night. The words flowed effortlessly across the screen as the editor came to life." },
          { type: "scene_break" },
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

  activeChapterIndex = 0;
  activeBlockIndex = 0;
  saveStateToUndoStack();
  renderWorkspace();
  startAutosaveLoop();
}

function showAutosaveRestoreToast(data) {
  document.getElementById("autosave-title-name").textContent = data.metadata.title;
  const toast = document.getElementById("autosave-toast");
  toast.classList.add("active");
  toast.dataset.recovered = JSON.stringify(data);
}

function restoreAutosave() {
  const toast = document.getElementById("autosave-toast");
  const recovered = JSON.parse(toast.dataset.recovered);
  activeAST = recovered;
  activeChapterIndex = 0;
  
  undoStack.length = 0;
  redoStack.length = 0;
  saveStateToUndoStack();

  renderWorkspace();
  startAutosaveLoop();
  toast.classList.remove("active");
}

function discardAutosave() {
  const toast = document.getElementById("autosave-toast");
  toast.classList.remove("active");
  localStorage.removeItem("legacyryta_autosave");
  fetch("/api/project/autosave", { method: "DELETE" });
}

// Cover/Back cover cropper functionality
let cropTargetMetadataKey = ""; // 'cover_image' or 'back_cover_image'
let cropperImg = null;
let cropperZoomInput = null;
let zoomLevel = 1.0;
let panX = 0;
let panY = 0;
let isDragging = false;
let startX = 0;
let startY = 0;
let cropBoxW = 0;
let cropBoxH = 0;

function triggerImageCrop(key) {
  cropTargetMetadataKey = key;
  
  const fileInput = document.createElement("input");
  fileInput.type = "file";
  fileInput.accept = "image/*";
  fileInput.onchange = (e) => {
    const file = e.target.files[0];
    if (!file) return;
    
    const reader = new FileReader();
    reader.onload = (event) => {
      openCropperModal(event.target.result);
    };
    reader.readAsDataURL(file);
  };
  fileInput.click();
}

function openCropperModal(imageSrc) {
  const overlay = document.getElementById("cropper-overlay");
  cropperImg = document.getElementById("cropper-image");
  cropperZoomInput = document.getElementById("cropper-zoom-slider");
  
  cropperImg.src = imageSrc;
  cropperZoomInput.value = 100;
  zoomLevel = 1.0;
  panX = 0;
  panY = 0;
  
  overlay.classList.add("active");
  
  cropperImg.onload = () => {
    updateCropperDimensions();
  };
}

function updateCropperDimensions() {
  if (!activeAST || !cropperImg) return;
  
  const style = activeAST.styling;
  let aspect = 6 / 9; // Default
  const sizeStr = style.paper_size.toLowerCase();
  if (sizeStr === "a4") aspect = 210 / 297;
  else if (sizeStr === "a5") aspect = 148 / 210;
  else if (sizeStr === "5.5x8.5") aspect = 5.5 / 8.5;
  
  const container = document.getElementById("cropper-viewport-container");
  const contW = container.clientWidth;
  const contH = container.clientHeight;
  
  const maxBoxW = contW - 40;
  const maxBoxH = contH - 40;
  
  if (maxBoxW / maxBoxH > aspect) {
    cropBoxH = maxBoxH;
    cropBoxW = maxBoxH * aspect;
  } else {
    cropBoxW = maxBoxW;
    cropBoxH = maxBoxW / aspect;
  }
  
  const frame = document.getElementById("cropper-frame");
  frame.style.width = `${cropBoxW}px`;
  frame.style.height = `${cropBoxH}px`;
  frame.style.left = `${(contW - cropBoxW) / 2}px`;
  frame.style.top = `${(contH - cropBoxH) / 2}px`;
  
  const imgNatW = cropperImg.naturalWidth;
  const imgNatH = cropperImg.naturalHeight;
  
  const scaleX = cropBoxW / imgNatW;
  const scaleY = cropBoxH / imgNatH;
  const baseScale = Math.max(scaleX, scaleY);
  
  window.cropperBaseScale = baseScale;
  
  updateImageTransform();
}

function updateImageTransform() {
  if (!cropperImg) return;
  const scale = window.cropperBaseScale * zoomLevel;
  cropperImg.style.transform = `translate(${panX}px, ${panY}px) scale(${scale})`;
}

// Dragging logic inside cropper viewport
(function() {
  const vp = document.getElementById("cropper-viewport-container");
  if (!vp) return;
  
  vp.addEventListener("mousedown", (e) => {
    if (e.target === document.getElementById("cropper-image")) {
      isDragging = true;
      startX = e.clientX - panX;
      startY = e.clientY - panY;
      e.preventDefault();
    }
  });

  window.addEventListener("mousemove", (e) => {
    if (isDragging) {
      panX = e.clientX - startX;
      panY = e.clientY - startY;
      updateImageTransform();
    }
  });

  window.addEventListener("mouseup", () => {
    isDragging = false;
  });

  document.getElementById("cropper-zoom-slider").addEventListener("input", (e) => {
    zoomLevel = parseFloat(e.target.value) / 100;
    updateImageTransform();
  });
})();

function closeCropperModal() {
  document.getElementById("cropper-overlay").classList.remove("active");
}

document.getElementById("cropper-save-btn").onclick = () => {
  if (!cropperImg) return;
  
  const canvas = document.createElement("canvas");
  const targetW = 1200;
  const targetH = Math.round(targetW / (cropBoxW / cropBoxH));
  canvas.width = targetW;
  canvas.height = targetH;
  
  const ctx = canvas.getContext("2d");
  
  const scale = window.cropperBaseScale * zoomLevel;
  const currentImgW = cropperImg.naturalWidth * scale;
  const currentImgH = cropperImg.naturalHeight * scale;
  
  const viewportCenterW = document.getElementById("cropper-viewport-container").clientWidth / 2;
  const viewportCenterH = document.getElementById("cropper-viewport-container").clientHeight / 2;
  
  const imgLeft = viewportCenterW + panX - currentImgW / 2;
  const imgTop = viewportCenterH + panY - currentImgH / 2;
  
  const cropBoxLeft = viewportCenterW - cropBoxW / 2;
  const cropBoxTop = viewportCenterH - cropBoxH / 2;
  
  const sx = (cropBoxLeft - imgLeft) / scale;
  const sy = (cropBoxTop - imgTop) / scale;
  const sw = cropBoxW / scale;
  const sh = cropBoxH / scale;
  
  ctx.drawImage(cropperImg, sx, sy, sw, sh, 0, 0, targetW, targetH);
  
  const croppedDataUrl = canvas.toDataURL("image/jpeg", 0.85);
  
  updateBookMetadata(cropTargetMetadataKey, croppedDataUrl);
  
  const inputId = cropTargetMetadataKey === 'cover_image' ? "book-meta-cover-image" : "book-meta-back-cover-image";
  document.getElementById(inputId).value = croppedDataUrl;
  
  closeCropperModal();
  renderLivePreview();
  triggerAutoSave();
};

function updateTocItemVisibility(idx, visible) {
  if (!activeAST || !activeAST.toc[idx]) return;
  saveStateToUndoStack();
  activeAST.toc[idx].visible = visible;
  renderWorkspace();
  triggerAutoSave();
}

function updateTocItemLevel(idx, level) {
  if (!activeAST || !activeAST.toc[idx]) return;
  saveStateToUndoStack();
  activeAST.toc[idx].level = level;
  renderWorkspace();
  triggerAutoSave();
}

// Init
window.addEventListener("load", async () => {
  // Try loading dynamic font link if fonts.css exists
  const dynamicLink = document.createElement("link");
  dynamicLink.id = "dynamic-fonts-stylesheet";
  dynamicLink.rel = "stylesheet";
  dynamicLink.href = "/static/fonts/fonts.css?t=" + new Date().getTime();
  document.head.appendChild(dynamicLink);

  await loadCustomFontsList();
  await loadPresets();
  setViewMode("split");
  await checkAutosave();
  initFloatingToolbar();
  initSidebarResizer();

  // Listen to focus changes to save state to undo stack before editing
  document.addEventListener("focusin", (e) => {
    const target = e.target;
    const isInput = ["input", "textarea", "select"].includes(target.tagName.toLowerCase()) || target.getAttribute("contenteditable") === "true";
    if (isInput) {
      saveStateToUndoStack();
    }
  }, true);
});
