# Phase-by-Phase Implementation Plan: LegacyRyta Studio Feature Roadmap

This document defines an end-to-end, phased execution blueprint for the 20 roadmap features outlined in [FEATURE_ROADMAP.md](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/FEATURE_ROADMAP.md). 

Each phase is designed to be **self-contained, testable, and incrementally executable by an AI agent**, ensuring that the codebase remains fully functional and regression-free at every checkpoint.

---

## Strategic Phase Overview & Dependency Graph

```mermaid
graph TD
    P0["Phase 0: Engine & Typography Foundations<br/>(FEAT-004, FEAT-016, FEAT-008, FEAT-007)"]
    P1["Phase 1: Story Architecture & Document Persistence<br/>(FEAT-001, FEAT-005, FEAT-014)"]
    P2["Phase 2: In-Editor AI Copilot & Print Economics<br/>(FEAT-002, FEAT-013, FEAT-009)"]
    P3["Phase 3: Scrivener-Grade Planning & Series Management<br/>(FEAT-006, FEAT-010, FEAT-019, FEAT-020)"]
    P4["Phase 4: Reader Simulation & Global Publishing<br/>(FEAT-003, FEAT-017, FEAT-018)"]
    P5["Phase 5: Studio Ecosystem & Print-On-Demand Direct<br/>(FEAT-012, FEAT-015, FEAT-011)"]

    P0 --> P1
    P0 --> P2
    P1 --> P2
    P1 --> P3
    P2 --> P3
    P0 --> P4
    P3 --> P5
    P4 --> P5
```

| Phase | Focus Area | Features Included | Effort | Impact |
|---|---|---|---|---|
| **Phase 0** | Engine & Typography Foundations | FEAT-004, FEAT-016, FEAT-008, FEAT-007 | Low–Med | Core stability, typography superiority over Vellum/Atticus |
| **Phase 1** | Story Architecture & Manuscript Persistence | FEAT-001, FEAT-005, FEAT-014 | Medium | Solves data-loss in Story Bible, unlocks header art & preflight checks |
| **Phase 2** | In-Editor AI Copilot & Print Economics | FEAT-002, FEAT-013, FEAT-009 | Medium | Contextual writing assistant, chapter outliner, KDP/Ingram cost calculator |
| **Phase 3** | Planning Tools, Series & House Style | FEAT-006, FEAT-010, FEAT-019, FEAT-020 | Med–High | Corkboard outline, series bibles, template sharing, style consistency |
| **Phase 4** | Reader Simulation & Global Typesetting | FEAT-003, FEAT-017, FEAT-018 | Med–High | Device preview (Kindle/iPad/Kobo), reading analytics, RTL language support |
| **Phase 5** | Studio Ecosystem & POD Distribution | FEAT-012, FEAT-015, FEAT-011 | High | Full cover design studio, KDP/Ingram direct bundles, live collaboration |

---

## User Review Required

> [!IMPORTANT]
> **Key Decisions Before Execution:**
> 1. **Phase 0 as Immediate Starter**: We recommend starting with **Phase 0** because it hardens the core data models (`StyleConfig`, `BookAST`, autosave debounce) which all later features touch.
> 2. **Dependency Sequencing**: Features like **FEAT-002 (AI Lens)** and **FEAT-013 (AI Outliner)** will leverage the **Story Bible data model from FEAT-001 (Phase 1)** as context prompt inputs.
> 3. **AI Backend Flexibility**: All AI features will continue supporting both the live Gemini API and the local rule-based fallback when an API key is omitted.

---

## Phase 0: Engine & Typography Foundations

### Objective
Expose Typst's native typographic superpower (widows, orphans, hyphenation) directly in the UI, add manuscript typography normalization (smart quotes/em-dashes), and introduce debounced real-time autosave to prevent data loss.

### Features
1. **FEAT-004: Widow & Orphan Line Control**
   - Expose `orphans` and `widows` settings in `StyleConfig` (default: 2 or 3).
   - Inject `#set par(leading: ..., orphans: 2, widows: 2)` in `typst_builder.py`.
   - Add toggle and slider in the GUI Style Settings panel.
2. **FEAT-016: Hyphenation & Line-Break Control**
   - Add `hyphenate: bool` and `hyphenate_lang: str` to `StyleConfig`.
   - Inject `#set text(hyphenate: true, lang: "en")` in `typst_builder.py`.
   - Expose in the GUI Style Settings panel.
3. **FEAT-008: Automatic Typography Improvement (Smart Quotes & Ligatures)**
   - Add clean text normalization pipeline in `legacyryta/parser/typography.py` (converting straight quotes `'` and `"` to curly `’` and `”`, `--` to en-dash `–`, `---` to em-dash `—`, ellipsis `...` to `…`).
   - Run optionally on import (`md_parser.py`, `docx_parser.py`) and on explicit button press ("Polish Typography") in the GUI toolbar.
4. **FEAT-007: Real-Time Word-Level Autosave (Debounced)**
   - Introduce a 1.5s debounced reactive watcher in `astStore.svelte.ts`.
   - Add visual save indicator badge in the top navigation bar (`Saving...`, `Saved`, `Unsaved changes`).
   - Prevent unnecessary duplicate API calls via SHA-256 dirty checking.

### Proposed File Modifications
- [NEW] [`legacyryta/parser/typography.py`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/parser/typography.py)
- [MODIFY] [`legacyryta/models/ast.py`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/models/ast.py)
- [MODIFY] [`legacyryta/print_engine/typst_builder.py`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/print_engine/typst_builder.py)
- [MODIFY] [`legacyryta/parser/md_parser.py`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/parser/md_parser.py)
- [MODIFY] [`legacyryta/gui/frontend/src/lib/types.ts`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/frontend/src/lib/types.ts)
- [MODIFY] [`legacyryta/gui/frontend/src/lib/stores/astStore.svelte.ts`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/frontend/src/lib/stores/astStore.svelte.ts)
- [MODIFY] [`legacyryta/gui/frontend/src/lib/components/editor/Toolbar.svelte`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/frontend/src/lib/components/editor/Toolbar.svelte)
- [MODIFY] [`legacyryta/gui/frontend/src/lib/components/settings/StyleSettings.svelte`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/frontend/src/lib/components/settings/StyleSettings.svelte)

### Verification Plan
- **Unit Tests**:
  - `pytest tests/test_typography.py`: Test smart quotes, en-dashes, em-dashes, ellipsis conversion.
  - `pytest tests/test_typst_builder.py`: Verify that `#set par(orphans: ..., widows: ...)` and `#set text(hyphenate: ...)` appear in emitted Typst code.
- **Frontend Verification**:
  - Open browser, edit a block, confirm autosave badge transitions `Saved` -> `Saving...` -> `Saved` after 1.5s idle.
  - Toggle hyphenation and widow/orphan count in Style Settings, trigger PDF compilation, confirm compilation succeeds without Typst syntax errors.

---

## Phase 1: Story Architecture & Manuscript Persistence

### Objective
Eliminate data-loss in the Story Bible by embedding characters, locations, and plot threads directly into `BookAST` and project files (`.lrproj`), activate chapter header art in Typst and EPUB engines, and add automated typography/widow audit in the preflight inspector.

### Features
1. **FEAT-001: Story Bible — Full AST Persistence**
   - Define `CharacterEntry`, `LocationEntry`, `PlotThreadEntry`, and `StoryBible` in `models/ast.py`.
   - Add `story_bible: StoryBible = Field(default_factory=StoryBible)` to `BookAST`.
   - Update `StoryBibleDrawer.svelte` to bind directly to `astStore.ast.story_bible`.
   - Add a "Plot Threads" management tab (status: active, resolved, abandoned).
   - Ensure project import/export preserves story bible data.
2. **FEAT-005: Heading Image / Chapter Header Art**
   - Connect the existing `heading_image: Optional[str]` field in `Chapter` to `typst_builder.py`.
   - Render ornamental header images or chapter vignettes directly above the chapter title with customizable height (`#image(..., width: 40%, fit: "contain")`).
   - Wire image rendering in `epub_builder.py` for EPUB3 format.
   - Add image upload / asset picker inside `ChapterHeader.svelte`.
3. **FEAT-014: Advanced Preflight — Typography & Formatting Audit**
   - Extend `pod_validator.py` with preflight checks:
     - Detect straight quotes (`'` and `"`) remaining in text.
     - Detect double hyphens (`--`) that should be em-dashes.
     - Detect excessive consecutive blank paragraphs.
     - Detect chapters missing synopses or POV tags.
   - Surface audit results as interactive warnings with a 1-click "Fix All" action.

### Proposed File Modifications
- [MODIFY] [`legacyryta/models/ast.py`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/models/ast.py)
- [MODIFY] [`legacyryta/print_engine/typst_builder.py`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/print_engine/typst_builder.py)
- [MODIFY] [`legacyryta/ebook/epub_builder.py`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/ebook/epub_builder.py)
- [MODIFY] [`legacyryta/preflight/pod_validator.py`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/preflight/pod_validator.py)
- [MODIFY] [`legacyryta/gui/frontend/src/lib/types.ts`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/frontend/src/lib/types.ts)
- [MODIFY] [`legacyryta/gui/frontend/src/lib/stores/astStore.svelte.ts`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/frontend/src/lib/stores/astStore.svelte.ts)
- [MODIFY] [`legacyryta/gui/frontend/src/lib/components/editor/StoryBibleDrawer.svelte`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/frontend/src/lib/components/editor/StoryBibleDrawer.svelte)
- [MODIFY] [`legacyryta/gui/frontend/src/lib/components/editor/ChapterHeader.svelte`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/frontend/src/lib/components/editor/ChapterHeader.svelte)
- [MODIFY] [`legacyryta/gui/frontend/src/lib/components/preflight/PreflightModal.svelte`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/frontend/src/lib/components/preflight/PreflightModal.svelte)

### Verification Plan
- **Persistence Test**: Add character "Elena", refresh browser, verify "Elena" persists in drawer. Save project to `.lrproj`, reload in clean session, verify character exists.
- **Compilation Test**: Assign an image to Chapter 1 header, compile PDF and EPUB, verify image renders cleanly above chapter title.
- **Preflight Audit Test**: Insert straight quotes and double hyphens, run Preflight Validator, verify warnings trigger, click "Fix All", verify text cleans up.

---

## Phase 2: In-Editor AI Copilot & Print Economics

### Objective
Transform LegacyRyta's AI from a detached modal into a seamless, inline contextual co-writer, add structured AI-assisted chapter outlining, and provide authors with an accurate print-on-demand cost calculator.

### Features
1. **FEAT-002: In-Line AI Suggestions Panel**
   - Expand `gemini_assistant.py` actions from 4 to 10: `polish`, `summarize`, `tone`, `pacing`, `expand`, `condense`, `rewrite`, `continue`, `chapter_hook`, `dialogue_check`.
   - Add floating "AI Lens" context panel triggered on text selection in `BlockItem.svelte`.
   - Inline diff preview overlay: Show AI suggestion with Accept, Reject, and Regenerate buttons.
   - Inject Story Bible characters & world context into AI prompts for voice consistency.
2. **FEAT-013: AI-Powered Chapter Outliner**
   - Create outline generator modal taking premise, genre, target chapter count, and Story Bible as inputs.
   - Prompt Gemini to produce a structured JSON chapter outline (title, synopsis, POV, dramatic question).
   - 1-click conversion from generated outline into full `BookAST` chapter skeleton.
3. **FEAT-009: Print Cost Estimator**
   - Create `legacyryta/calculator/print_cost.py` implementing exact KDP and IngramSpark pricing formulas:
     - KDP B&W, Standard Color, Premium Color rates by page count and marketplace (USD, GBP, EUR).
     - IngramSpark trim-based print costs.
   - Integrate cost calculator widget into Preflight & Export views with spine width calculation.

### Proposed File Modifications
- [NEW] [`legacyryta/calculator/print_cost.py`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/calculator/print_cost.py)
- [MODIFY] [`legacyryta/ai/gemini_assistant.py`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/ai/gemini_assistant.py)
- [MODIFY] [`legacyryta/gui/server.py`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/server.py)
- [MODIFY] [`legacyryta/gui/frontend/src/lib/components/editor/BlockItem.svelte`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/frontend/src/lib/components/editor/BlockItem.svelte)
- [MODIFY] [`legacyryta/gui/frontend/src/lib/components/editor/FloatingFormatToolbar.svelte`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/frontend/src/lib/components/editor/FloatingFormatToolbar.svelte)
- [NEW] [`legacyryta/gui/frontend/src/lib/components/ai/AIOutlinerModal.svelte`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/frontend/src/lib/components/ai/AIOutlinerModal.svelte)
- [NEW] [`legacyryta/gui/frontend/src/lib/components/preflight/PrintCostWidget.svelte`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/frontend/src/lib/components/preflight/PrintCostWidget.svelte)

### Verification Plan
- **AI Action Tests**: Run `pytest tests/test_ai_actions.py` testing each of the 10 actions with mock responses.
- **Outliner Test**: Trigger AI Outliner in GUI with 5 chapters requested, verify new chapters populate the sidebar with synopses.
- **Cost Calculator Test**: Test 250-page 6x9 B&W book against KDP formula (fixed $1.00 + $0.012 * 250 = $4.00), verify math matches expected values within 1 cent.

---

## Phase 3: Scrivener-Grade Author Planning & Series Management

### Objective
Give pantser and plotter authors Scrivener-class organizational capabilities: an interactive drag-and-drop corkboard, multi-book series support, preset theme sharing, and manuscript-wide house style checking.

### Features
1. **FEAT-006: Chapter Outline / Corkboard View**
   - Add `synopsis: str`, `pov_character: Optional[str]`, `color_label: Optional[str]`, and `status: str` to `Chapter` AST.
   - Build full-screen / toggleable `CorkboardView.svelte` with index cards arranged in a grid or timeline.
   - Drag-and-drop reordering of chapters that syncs directly with `astStore.ast.chapters`.
2. **FEAT-010: Multi-Part / Book Series Support**
   - Add `SeriesMetadata` to `BookMetadata` (series title, book number, total books).
   - Allow exporting/importing a Shared Series Bible across separate `.lrproj` files.
3. **FEAT-019: Template Export / Import for Preset Sharing**
   - Add API endpoints `/api/presets/export/{name}` and `/api/presets/import`.
   - Export custom presets as portable `.lrpreset` JSON files.
   - Add "Export Preset" and "Import Preset" buttons in `PresetPicker.svelte`.
4. **FEAT-020: Automated "House Style" Consistency Checker**
   - Scan manuscript for character name spelling variations (e.g., "Elena" vs "Elana" via Levenshtein distance).
   - Check consistency of hyphenated words (e.g., "e-mail" vs "email", "good-bye" vs "goodbye").
   - Highlight discrepancies with 1-click unification across all chapters.

### Proposed File Modifications
- [MODIFY] [`legacyryta/models/ast.py`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/models/ast.py)
- [NEW] [`legacyryta/preflight/style_checker.py`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/preflight/style_checker.py)
- [MODIFY] [`legacyryta/styles/presets.py`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/styles/presets.py)
- [MODIFY] [`legacyryta/gui/server.py`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/server.py)
- [NEW] [`legacyryta/gui/frontend/src/lib/components/editor/CorkboardView.svelte`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/frontend/src/lib/components/editor/CorkboardView.svelte)
- [NEW] [`legacyryta/gui/frontend/src/lib/components/editor/IndexCard.svelte`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/frontend/src/lib/components/editor/IndexCard.svelte)
- [MODIFY] [`legacyryta/gui/frontend/src/lib/components/settings/PresetPicker.svelte`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/frontend/src/lib/components/settings/PresetPicker.svelte)
- [NEW] [`legacyryta/gui/frontend/src/lib/components/preflight/HouseStyleModal.svelte`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/frontend/src/lib/components/preflight/HouseStyleModal.svelte)

### Verification Plan
- **Corkboard Reordering Test**: Rearrange Chapter 1 and Chapter 2 on the corkboard, switch back to editor view, confirm chapter order and compilation reflect the change.
- **House Style Test**: Intentionally insert "Jonathan" in Chapter 1 and "Johnathan" in Chapter 3, run House Style audit, verify warning flags the potential typo and offers replacement.
- **Preset Transfer Test**: Export a custom preset to `.lrpreset`, import on another profile, verify all fonts, margins, and chapter heading styles load identically.

---

## Phase 4: Reader Simulation & Global Publishing

### Objective
Allow authors to view their EPUB exactly as their readers will on e-readers and tablets, track reading analytics, and support right-to-left (RTL) global typesetting.

### Features
1. **FEAT-003: EPUB Device Preview (Reader Simulator)**
   - Integrate `epub.js` into the GUI frontend.
   - Add realistic device frames (Kindle Paperwhite, iPad, Kobo Clara, iPhone).
   - Provide reader controls: font size, font family (serif, sans, open-dyslexic), light/sepia/dark themes, pagination.
2. **FEAT-017: Reading Statistics & Analytics Dashboard**
   - Compute manuscript metrics:
     - Estimated reading time (average 225 wpm).
     - Readability indices: Flesch Reading Ease & Flesch-Kincaid Grade Level.
     - Narrative-to-dialogue ratio.
     - Per-chapter word count progression graph.
   - Display in a dedicated "Book Analytics" view.
3. **FEAT-018: Localization & RTL Language Support**
   - Add `direction: "ltr" | "rtl"` to `StyleConfig`.
   - Emit `#set text(dir: rtl)` in `typst_builder.py` when RTL is enabled.
   - Support Arabic and Hebrew typography with appropriate font fallbacks (Amiri, Noto Sans Arabic, David).
   - Set editor input `dir="rtl"` dynamically when RTL mode is active.

### Proposed File Modifications
- [MODIFY] [`legacyryta/print_engine/typst_builder.py`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/print_engine/typst_builder.py)
- [NEW] [`legacyryta/analytics/reading_stats.py`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/analytics/reading_stats.py)
- [MODIFY] [`legacyryta/gui/server.py`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/server.py)
- [NEW] [`legacyryta/gui/frontend/src/lib/components/preview/EpubReaderModal.svelte`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/frontend/src/lib/components/preview/EpubReaderModal.svelte)
- [NEW] [`legacyryta/gui/frontend/src/lib/components/preview/DeviceFrame.svelte`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/frontend/src/lib/components/preview/DeviceFrame.svelte)
- [NEW] [`legacyryta/gui/frontend/src/lib/components/analytics/AnalyticsDashboard.svelte`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/frontend/src/lib/components/analytics/AnalyticsDashboard.svelte)

### Verification Plan
- **EPUB Preview Test**: Compile EPUB, launch reader simulator, paginate through 5 chapters, toggle sepia and dark mode, verify no rendering glitch.
- **Analytics Test**: Verify reading stats calculate accurately against known benchmark texts.
- **RTL Compilation Test**: Set manuscript direction to RTL with Arabic text, compile to PDF via Typst, verify text flows right-to-left and page numbering aligns properly.

---

## Phase 5: Studio Ecosystem & Distribution

### Objective
Complete the all-in-one publishing ecosystem: complete full wrap-around cover generation, 1-click POD submission packaging for KDP/IngramSpark, and multi-user live editing sessions.

### Features
1. **FEAT-012: Cover Design Studio (Basic)**
   - Automated spine width calculation based on exact page count and paper caliper.
   - Interactive canvas (Konva or Fabric.js) showing front cover, spine, and back cover with bleed guides.
   - Export print-ready wrap cover PDF matching KDP/Ingram exact dimension templates.
2. **FEAT-015: Direct KDP & IngramSpark Upload Integration**
   - Generate validated publication distribution bundles:
     - Print PDF (PDF/X-1a, exact POD dimensions).
     - Full wrap cover PDF.
     - EPUB3 file (EPUBCheck validated).
     - Formatted metadata sheet (`metadata.json` + printable submission summary).
   - Pre-submission checklist ensuring 0 rejection risk from KDP automated review.
3. **FEAT-011: Collaboration — Shared Edit Sessions**
   - WebSocket endpoint `/ws/session/{project_id}` in FastAPI.
   - Presence indicators showing who is currently viewing or editing specific chapters.
   - Section-level lock or granular broadcast to enable author-editor co-working.

### Proposed File Modifications
- [NEW] [`legacyryta/cover/cover_generator.py`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/cover/cover_generator.py)
- [NEW] [`legacyryta/distribution/kdp_packager.py`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/distribution/kdp_packager.py)
- [NEW] [`legacyryta/collaboration/session_hub.py`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/collaboration/session_hub.py)
- [MODIFY] [`legacyryta/gui/server.py`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/server.py)
- [NEW] [`legacyryta/gui/frontend/src/lib/components/cover/CoverStudioModal.svelte`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/frontend/src/lib/components/cover/CoverStudioModal.svelte)
- [NEW] [`legacyryta/gui/frontend/src/lib/components/distribution/DistributionBundleModal.svelte`](file:///home/edsu-dev/Documents/dev/python/GFG_Dev/legacyryta/gui/frontend/src/lib/components/distribution/DistributionBundleModal.svelte)

---

## Detailed Step-by-Step Implementation Flow for Agents

When implementing each phase, an AI agent should follow this standard cycle:

```
1. Model Updates (models/ast.py & types.ts)
   └── Add types, defaults, validation rules.
2. Engine / Core Backend Logic
   └── Typst builder emissions, parser logic, or standalone helper module.
3. FastAPI Endpoints & Unit Tests
   └── Test backend functionality thoroughly before touching UI.
4. GUI Component Development
   └── Svelte 5 runes ($state, $derived, $effect) bound to astStore.
5. End-to-End Browser & Compile Verification
   └── Validate with real .md manuscript and inspect output PDF/EPUB.
```

---

## Verification & QA Matrix

| Area | Automated Verification Command | Manual Check |
|---|---|---|
| **Typography & Engine** | `pytest tests/test_typography.py tests/test_typst_builder.py` | Visual inspection of widow/orphan suppression in multi-page PDF output |
| **Story Bible & Persistence** | `pytest tests/test_ast.py tests/test_project_io.py` | Browser reload test with active story bible entries |
| **AI Integration** | `pytest tests/test_gemini_assistant.py` | Triggering inline rewrite on a sample paragraph in the block editor |
| **Preflight & Print Economics** | `pytest tests/test_pod_validator.py tests/test_print_cost.py` | Verifying KDP cost numbers against official Amazon KDP rate cards |
| **EPUB Preview & Analytics** | `pytest tests/test_epub_builder.py tests/test_reading_stats.py` | Navigating device frames and checking reading time statistics |
| **Cover & Distribution** | `pytest tests/test_cover_generator.py` | Validating PDF/X-1a compliance of generated wrap cover via Ghostscript/pdfx |

---

## Recommended Next Step
Approve this plan to begin **Phase 0: Engine & Typography Foundations** (FEAT-004, FEAT-016, FEAT-008, and FEAT-007).
