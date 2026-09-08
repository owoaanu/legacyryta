# LegacyRyta Studio — Product Documentation, Competitive Analysis & Feature Roadmap

> **Document Purpose:** This is a living, AI-agent-readable document. It covers the full feature inventory of the current codebase, a competitive analysis of the self-publishing formatting market, a feature comparison matrix, and a prioritized backlog of improvement opportunities. An agent reading this document should be able to understand the existing system deeply and implement features incrementally without additional context.

---

## Part 1: Project Overview

### What is LegacyRyta Studio?

**LegacyRyta Studio** is a self-hosted, Python-based book typesetting and publications engine targeting independent authors and small publishers. It converts manuscripts written in Markdown (`.md`) or Microsoft Word (`.docx`) into professionally formatted output files:

- **Print PDF** — industry-grade, crop-mark-ready, PDF/X-1a compatible print-on-demand files
- **eCopy PDF** — digital interactive PDF (clickable links, screen-optimized margins)
- **EPUB3** — validated, standards-compliant digital books for Kindle, Kobo, Apple Books, etc.

The compilation engine is powered by **[Typst](https://typst.app/)**, a modern, Rust-based typesetting language (not LaTeX), giving pixel-perfect, professional-grade output that is far superior to CSS-based exporters.

### Core Architecture

```
Manuscript Input (.md / .docx)
       │
       ▼
[Parser Layer]
  ├── md_parser.py        → Markdown → BookAST
  └── docx_parser.py      → DOCX → BookAST
       │
       ▼
[BookAST] ─────────────── Unified document model (Pydantic)
       │
       ▼
[Output Engines]
  ├── typst_builder.py    → BookAST → Typst markup → PDF (print/ecopy)
  │     └── pdfx_converter.py → PDF → PDF/X-1a (via Ghostscript)
  └── epub_builder.py     → BookAST → EPUB3 package
        └── epub_validator.py → EPUB validation
```

### Interfaces

| Interface | Technology | How to Run |
|---|---|---|
| Web GUI | Svelte 5 + Vite frontend, FastAPI backend | `python -m legacyryta.cli gui` |
| CLI | Python `argparse` | `python -m legacyryta.cli compile -i input.md -o out.pdf -t print` |
| Desktop App | PyWebView + PyInstaller bundle | `./LegacyRyta` binary |

---

## Part 2: Complete Current Feature Inventory

### 2.1 Input & Parsing

| Feature | Status | Implementation Details |
|---|---|---|
| Markdown `.md` import | ✅ Complete | `legacyryta/parser/md_parser.py` — full CommonMark + YAML front matter |
| DOCX `.docx` import | ✅ Complete | `legacyryta/parser/docx_parser.py` — `python-docx` library |
| YAML front matter parsing | ✅ Complete | Title, author, publisher, preset, paper size, fonts, colors, margins |
| DOCX Metadata Table import | ✅ Complete | Two-column Word table at document start |
| DOCX YAML block import | ✅ Complete | `---` delimited block in Word doc |
| DOCX Custom Properties import | ✅ Complete | Via Word's Advanced Properties |
| Word Comments → AST Comments | ✅ Complete | Native Word review comments imported as editable comment blocks |
| Bold / Italic / Underline / Strikethrough | ✅ Complete | Inline `TextRun` model with full HTML↔Typst conversion |
| Superscript / Subscript / Small-Caps | ✅ Complete | Inline `TextRun` model |
| Monospace / Code inline | ✅ Complete | Inline `TextRun` model |
| Hyperlinks | ✅ Complete | `link_url` on `TextRun` |
| Footnote markers | ✅ Complete | `footnote_id` on `TextRun` |
| Headings (H1–H6) | ✅ Complete | `Heading` model with `level`, TOC inclusion, page-break-before |
| Paragraphs | ✅ Complete | `Paragraph` model with alignment, line-height, dropcap, no-indent |
| Block Quotes | ✅ Complete | `Quote` model — classic, epigraph, pull_quote, poetry styles |
| Callout / Admonition Blocks | ✅ Complete | `Callout` — note, warning, tip, info, caution, danger, quote, sidebar, key_takeaway, definition |
| Ordered & Unordered Lists | ✅ Complete | `BookList` — 9 bullet styles (disc, circle, square, dash, arrow, checkmark, decimal, alpha, roman) |
| Tables | ✅ Complete | `Table` — headers, rows, caption, stripe_rows, bordered |
| Images | ✅ Complete | `Image` — inline, full_width, full_bleed, spread width modes |
| Scene Breaks | ✅ Complete | `SceneBreak` — blank, asterisks, ornament, line, image styles |
| Footnotes | ✅ Complete | `Footnote` block with marker (1, †, *) |
| Code Blocks | ✅ Complete | `CodeBlock` — language, line numbers, caption |
| Page Breaks | ✅ Complete | `PageBreak` — standard, even_page, odd_page, column |
| Block Containers | ✅ Complete | `BlockContainer` for nested layout blocks |
| HTML Comments | ✅ Complete | `<!-- comment -->` → `Comment` block, stripped from output |

### 2.2 BookAST Data Model

The `BookAST` is the unified internal document representation. All parsers produce it; all engines consume it. It is fully serializable to/from JSON via Pydantic.

```
BookAST
├── metadata: Metadata
│     ├── title, subtitle, author, publisher
│     ├── language, keywords
│     ├── isbn_print, isbn_ecopy
│     ├── edition, copyright_year, copyright_holder
│     ├── publisher_logo, series_name, series_number
│     ├── cover_image, back_cover_image
│     ├── description, rights
├── styling: StyleConfig
│     ├── preset (17 built-in presets)
│     ├── paper_size (6x9, 5.5x8.5, A5, A4, 7x10, 8x10, 5x8, etc.)
│     ├── margins (top, bottom, left, right, gutter)
│     ├── font_body, font_headings, font_dropcap
│     ├── font_size_* (11 distinct size controls)
│     ├── primary_color, secondary_color
│     ├── page_numbering_style (split, all_arabic, all_roman)
│     ├── page_numbering_front_matter / body / start / position
│     ├── heading_numbering_top / sub (none, arabic, roman, words, keep)
│     ├── use_dropcap_globally, first_paragraph_style
│     ├── line_height, paragraph_indent, paragraph_spacing
│     ├── text_alignment (justify, left, right, center)
│     ├── scene_break_style, scene_break_ornament
│     ├── chapter_opening_style (plain, decorated, rule-above, boxed)
│     └── header_content_verso / recto (title, author, chapter, none)
├── chapters: List[Chapter]
│     ├── section_type (20 types: chapter, foreword, preface, toc, dedication, etc.)
│     ├── title, subtitle, author, heading_image
│     ├── use_dropcap, small_caps_first_line, no_indent_first_paragraph
│     ├── template_id, align, line_height
│     └── blocks: List[BlockNode]
└── toc: List[TOCItem]
      ├── chapter_index, title, visible, level
```

### 2.3 Style Presets (17 Built-in)

| Preset | Target Genre | Body Font | Primary Color |
|---|---|---|---|
| `classic` | General fiction | EB Garamond | Black |
| `christian` | Christian/Religious | EB Garamond | Dark navy |
| `inspirational` | Self-help/Inspirational | Playfair Display | Deep purple |
| `modern` | Non-fiction/Modern | Inter | Steel blue |
| `academic` | Academic/Textbook | Liberation Serif | Black |
| `romance` | Romance | Georgia | Violet |
| `fantasy` | Fantasy/Epic | Cardo + Cinzel | Forest green |
| `scifi` | Science Fiction | Roboto + Orbitron | Deep blue |
| `thriller` | Thriller/Crime | Lora + Oswald | Crimson red |
| `mystery` | Mystery/Detective | Crimson Pro + Montserrat | Dark gray |
| `historical` | Historical Fiction | EB Garamond + Cinzel | Dark brown |
| `horror` | Horror | Garamond + Cinzel | Deep purple |
| `young_adult` | YA Fiction | Lato + Poppins | Magenta |
| `memoir` | Memoir | Merriweather + Montserrat | Slate gray |
| `poetry` | Poetry | EB Garamond | Deep purple |
| `business` | Business/Leadership | Inter + Montserrat | Deep blue |
| `cookbook` | Cookbook/Recipe | Open Sans + Playfair | Orange |
| `self_help` | Self-Help | Outfit + Montserrat | Teal |
| `children` | Children's Books | Lato + Poppins | Orange |
| `dramatic` | Drama/Stage | Cardo + Cinzel | Indigo |

*Note: Custom presets can be created and persisted via the API.*

### 2.4 Print & PDF Engine

| Feature | Status | Details |
|---|---|---|
| Typst-based PDF compilation | ✅ Complete | `typst_builder.py` — 1036-line rendering engine |
| Print-ready PDF (crop marks, bleed) | ✅ Complete | `target="print"` mode |
| Digital PDF (eCopy / screen PDF) | ✅ Complete | `target="ecopy"` mode — clickable links, no crop marks |
| PDF/X-1a commercial print export | ✅ Complete | `pdfx_converter.py` via Ghostscript |
| SVG page preview rendering | ✅ Complete | `compile_typst_svg()` — returns per-page SVG for in-browser preview |
| Async PDF compilation | ✅ Complete | `compile_pdf_async()` for non-blocking GUI export |
| TOC auto-generation | ✅ Complete | Chapter-level TOC with page numbers via Typst |
| Running headers (recto/verso) | ✅ Complete | Title, author, chapter text configurable per page side |
| Drop caps | ✅ Complete | Global or per-chapter, configurable font, 1+ characters |
| Small-caps first line | ✅ Complete | Per-chapter or per-paragraph |
| Page numbering | ✅ Complete | Front-matter roman, body arabic, position: bottom_center/outside/top |
| Heading numbering | ✅ Complete | Arabic, roman, words, or keep original, per heading level |
| Scene break rendering | ✅ Complete | Blank, asterisks, ornament character, ornamental line |
| Chapter opening styles | ✅ Complete | Plain, decorated, rule-above, boxed |
| Gutter support | ✅ Complete | Mirror-image inner margin for double-sided printing |
| Full list of paper sizes | ✅ Complete | 5x8, 5.25x8, 5.5x8.5, 6x9, 7x10, 8x10, 8.5x11, A4, A5 |
| Callout/admonition rendering | ✅ Complete | Styled accent-border boxes in PDF |
| Table rendering | ✅ Complete | Striped, bordered, with caption |
| Image rendering | ✅ Complete | Inline, full-width, full-bleed, spread modes |
| Footnote rendering | ✅ Complete | Bottom-of-page footnotes with markers |
| Code block rendering | ✅ Complete | Monospace with optional line numbers |

### 2.5 EPUB Engine

| Feature | Status | Details |
|---|---|---|
| EPUB3 output | ✅ Complete | `epub_builder.py` — standards-compliant package |
| EPUB validation | ✅ Complete | `epub_validator.py` — checks required EPUB3 files and structure |
| Metadata embedding | ✅ Complete | `content.opf` with all metadata fields |
| Chapter-per-file | ✅ Complete | One XHTML file per chapter |
| CSS styling | ✅ Complete | Per-preset CSS generated for EPUB |
| TOC (`nav.xhtml`, `toc.ncx`) | ✅ Complete | Proper EPUB3 navigation |
| Cover image embedding | ✅ Complete | Cover page with image in EPUB |
| Image embedding | ✅ Complete | Extracted and bundled in EPUB package |

### 2.6 GUI — Web Interface

| Feature | Status | Details |
|---|---|---|
| Svelte 5 + Vite frontend | ✅ Complete | `legacyryta/gui/frontend/` |
| FastAPI REST backend | ✅ Complete | `legacyryta/gui/server.py` — 17 API endpoints |
| Manuscript upload & parse | ✅ Complete | `POST /api/parse` — drag-drop `.md` / `.docx` |
| Live Typst SVG preview | ✅ Complete | `POST /api/preview/typst` — per-page vector preview |
| PDF compile & download | ✅ Complete | `POST /api/compile` — streaming download |
| EPUB compile & download | ✅ Complete | `POST /api/compile?target=epub` |
| Autosave (JSON) | ✅ Complete | `POST/GET/DELETE /api/project/autosave` — atomic write |
| Project export (`.lrproj`) | ✅ Complete | `POST /api/project/export` — zipped AST + fonts |
| Project import (`.lrproj`) | ✅ Complete | `POST /api/project/import` — Zip-Slip protected extraction |
| Block-based chapter editor | ✅ Complete | `ChapterEditor.svelte`, `BlockItem.svelte` |
| Floating format toolbar | ✅ Complete | `FloatingFormatToolbar.svelte` — selection-based formatting |
| Slash command menu | ✅ Complete | `SlashCommandMenu.svelte` — `/` to insert blocks |
| Chapter panel (TOC sidebar) | ✅ Complete | Chapter list, drag-to-reorder, section type selector |
| Writer Metrics Bar | ✅ Complete | Live word count (chapter + book), reading time, goal ring |
| Session word goal | ✅ Complete | Configurable target with circular progress ring |
| Typewriter mode | ✅ Complete | Keeps active editing line vertically centered |
| Focus Spotlight mode | ✅ Complete | Dims non-active paragraphs |
| Story Bible drawer | ✅ Complete | Characters/Roles tab, World/Lore tab, Scratchpad tab |
| Theme Designer | ✅ Complete | `ThemeDesignerModal.svelte` — live preset customization |
| Preferences modal | ✅ Complete | `PreferencesModal.svelte` |
| Welcome modal | ✅ Complete | `WelcomeModal.svelte` — onboarding |
| Guide / Manuscript Guide modal | ✅ Complete | `GuideModal.svelte` — inline documentation |
| Preflight checker modal | ✅ Complete | `PreflightModal.svelte` — POD compliance audit |
| Snapshots modal | ✅ Complete | `SnapshotsModal.svelte` — version history list |
| Image Cropper modal | ✅ Complete | `CropperModal.svelte` — crop/resize before embedding |
| Google Fonts downloader | ✅ Complete | `POST /api/fonts/add` — fetches & installs from Google Fonts CDN |
| Font manager | ✅ Complete | Lists, deletes custom fonts; auto-regenerates `fonts.css` |
| CORS middleware | ✅ Complete | Full CORS support for local dev proxy |

### 2.7 POD Pre-flight Validator

| Check | Status | Details |
|---|---|---|
| Metadata title check | ✅ Complete | Warns if title is default "Untitled Book" |
| Print ISBN check | ✅ Complete | Warns if ISBN is missing for KDP/IngramSpark |
| Paper/trim size check | ✅ Complete | Validates against standard POD trim sizes |
| Gutter margin check | ✅ Complete | Calculates minimum gutter by estimated page count |
| Outer margin check | ✅ Complete | 0.5" minimum safety margin enforcement |
| Page signature check | ✅ Complete | Warns if page count is not divisible by 4 |
| Image DPI warning | ✅ Complete | Warns if embedded images may be under 300 DPI |

### 2.8 Versioning & Snapshots

| Feature | Status | Details |
|---|---|---|
| Manual snapshot creation | ✅ Complete | `POST /api/versioning/snapshots` — stores full AST |
| Snapshot listing | ✅ Complete | `GET /api/versioning/snapshots` — with word count, chapter count |
| Snapshot deletion | ✅ Complete | `DELETE /api/versioning/snapshots/{id}` |
| Snapshot diff / compare | ✅ Complete | `POST /api/versioning/compare` — unified text diff between two snapshots |
| Rolling 30-snapshot limit | ✅ Complete | Auto-trims to 30 newest snapshots |

### 2.9 AI Assistant

| Feature | Status | Details |
|---|---|---|
| Prose polish | ✅ Complete | Removes filler words, cleans awkward phrasing |
| Chapter summarize/blurb | ✅ Complete | Generates 2-sentence chapter blurb |
| Tone shift | ✅ Complete | Adjusts prose tone (dramatic, serious, lighter, etc.) |
| Pacing analysis | ✅ Complete | Sentence-length based pacing evaluation |
| Gemini API integration | ✅ Complete | Uses `gemini-1.5-flash` when `GEMINI_API_KEY` is set |
| Local heuristic fallback | ✅ Complete | Works offline without API key |

---

## Part 3: Competitive Landscape

### 3.1 Key Competitors

#### Atticus ($147 one-time)
- **Platform:** Web-based (cross-platform: Windows, Mac, Linux, Chromebook)
- **Strengths:** All-in-one writing + formatting; 1,500+ fonts; custom theme builder; distraction-free writing mode; KDP/IngramSpark compliant exports; goal tracking; cross-device cloud sync
- **Weaknesses:** No true POD pre-flight checker; no AI writing assistance; typography slightly below Vellum quality; no DOCX import with styles; no Markdown support; no version history/snapshots; no local-first/offline operation (cloud required)
- **Export:** PDF (print), EPUB

#### Vellum (~$200–$250 one-time)
- **Platform:** macOS only
- **Strengths:** Best-in-class typography output; incredibly simple UX; professional guardrails; live device preview (Kindle, iPad, phone); massive style library
- **Weaknesses:** Mac only; no writing tools; no AI; no DOCX import; no Markdown; no version history; no POD pre-flight; expensive; no Linux/Windows support
- **Export:** PDF (print), EPUB, MOBI

#### Scrivener ($60 one-time)
- **Platform:** Windows, Mac, iOS
- **Strengths:** Excellent outlining and research management; corkboard view; deep project organization; serial/series management
- **Weaknesses:** Not a formatter — output quality is poor; complex "Compile" workflow; no typeset-quality PDF; no Typst/LaTeX; not a publishing engine
- **Export:** RTF, DOCX, PDF (basic), EPUB (basic)

#### Reedsy Studio (Free)
- **Platform:** Web-based
- **Strengths:** Completely free; professional templates; collaboration features; split into chapters; KDP-ready exports
- **Weaknesses:** Very limited design customization; no DOCX with custom styles; no AI; no POD pre-flight; no version history; no local operation; no advanced typography control; limited font choices
- **Export:** PDF, EPUB

#### Adobe InDesign ($55/month subscription)
- **Platform:** Windows, Mac
- **Strengths:** Pixel-perfect layout; full typographic control; industry standard; complex image/chart layouts; master pages; conditional text
- **Weaknesses:** Extremely steep learning curve; expensive subscription; no author-friendly UX; no Markdown/DOCX import workflow; no POD pre-flight; no AI; no EPUB from the tool
- **Export:** PDF (print/press), EPUB (with plugin)

#### Pressbooks (Subscription / SaaS)
- **Platform:** Web (SaaS)
- **Strengths:** Book-centric CMS; Webbook output; multi-format export; good for academic/OA publishing; collaboration
- **Weaknesses:** Subscription pricing; limited typography vs Typst; no local operation; UI dated; no AI; no offline use
- **Export:** PDF, EPUB, HTML Webbook, XML

#### Draft2Digital (Free/Commission)
- **Platform:** Web (SaaS)
- **Strengths:** Best-in-class distribution; free; universal DOCX → EPUB/PDF conversion
- **Weaknesses:** Almost no formatting control; automated/template only; not a design tool; no writing tools; no AI
- **Export:** EPUB, PDF (limited)

#### Storyloft / Chapter / Inkfluence AI (Emerging AI-first, SaaS)
- **Platform:** Web (SaaS)
- **Strengths:** AI-assisted writing, outlining, and formatting in one; "format-while-you-write"; real-time previews; subscription with ongoing model improvements
- **Weaknesses:** Output formatting quality often mediocre; AI hallucination risks; subscription lock-in; no local export control; no POD pre-flight; no Typst/professional typesetting engine
- **Export:** PDF, EPUB

---

## Part 4: Feature Comparison Matrix

| Feature | LegacyRyta | Atticus | Vellum | Scrivener | Reedsy | InDesign | Pressbooks |
|---|---|---|---|---|---|---|---|
| **Markdown Import** | ✅ | ❌ | ❌ | ✅ | ❌ | ❌ | ❌ |
| **DOCX Import** | ✅ | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ |
| **Print PDF (professional)** | ✅ Typst | ✅ | ✅ | ⚠️ Basic | ⚠️ Basic | ✅ | ⚠️ |
| **EPUB3 Output** | ✅ | ✅ | ✅ | ⚠️ | ✅ | ⚠️ | ✅ |
| **PDF/X-1a Output** | ✅ | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| **Cross-Platform** | ✅ | ✅ | ❌ Mac only | ✅ | ✅ Web | ✅ | ✅ Web |
| **Local/Offline** | ✅ | ❌ Cloud | ✅ | ✅ | ❌ Cloud | ✅ | ❌ Cloud |
| **Writing Editor** | ✅ Block | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ |
| **Slash Commands** | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| **Style Presets** | ✅ 20 | ✅ Many | ✅ Many | ❌ | ✅ Few | ❌ | ✅ |
| **Custom Presets** | ✅ | ✅ | ❌ | ❌ | ❌ | N/A | ❌ |
| **Google Fonts Integration** | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| **POD Pre-flight Checker** | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| **Manuscript Versioning** | ✅ | ❌ | ❌ | ✅ | ❌ | ❌ | ❌ |
| **Snapshot Diff / Compare** | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| **AI Prose Assistant** | ✅ (Gemini) | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| **Story Bible** | ✅ Basic | ❌ | ❌ | ✅ Advanced | ❌ | ❌ | ❌ |
| **Typewriter Mode** | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| **Focus/Spotlight Mode** | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| **Word Count / Goal Tracking** | ✅ | ✅ | ❌ | ✅ | ✅ | ❌ | ❌ |
| **Live Page Preview** | ✅ SVG | ✅ | ✅ Device | ❌ | ❌ | ✅ | ❌ |
| **Drop Caps** | ✅ | ✅ | ✅ | ❌ | ❌ | ✅ | ❌ |
| **Small Caps First Line** | ✅ | ✅ | ✅ | ❌ | ❌ | ✅ | ❌ |
| **Running Headers** | ✅ | ✅ | ✅ | ❌ | ⚠️ | ✅ | ⚠️ |
| **Scene Breaks** | ✅ | ✅ | ✅ | ❌ | ✅ | ✅ | ✅ |
| **Footnotes** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Tables** | ✅ | ⚠️ | ⚠️ | ✅ | ✅ | ✅ | ✅ |
| **Code Blocks** | ✅ | ❌ | ❌ | ✅ | ❌ | ❌ | ✅ |
| **Callout/Admonitions** | ✅ | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ |
| **Project File Format (.lrproj)** | ✅ | ❌ | ❌ | ✅ | ❌ | ✅ | ❌ |
| **Series/ISBN Management** | ✅ Meta | ✅ | ✅ | ⚠️ | ❌ | ❌ | ✅ |
| **Collaboration** | ❌ | ✅ | ❌ | ❌ | ✅ | ✅ | ✅ |
| **Cloud Sync** | ❌ | ✅ | ❌ | ❌ (iCloud) | ✅ | ✅ | ✅ |
| **Mobile Support** | ❌ | ❌ | ❌ | ✅ iOS | ❌ | ❌ | ⚠️ |
| **Open Source / Self-hosted** | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| **Free / No Subscription** | ✅ | ✅ (one-time) | ✅ (one-time) | ✅ (one-time) | ✅ | ❌ | ❌ |

### LegacyRyta Unique Strengths
1. **Typst-powered typesetting** — professional-grade output not achievable by CSS/HTML exporters
2. **Full Markdown import** — only formatter that natively accepts raw `.md` files
3. **PDF/X-1a commercial print export** — via Ghostscript; unique in this category
4. **POD Pre-flight checker** — built-in KDP/IngramSpark compliance audit
5. **Versioning + diff compare** — git-like snapshots with text diff
6. **AI manuscript assistant** — prose polish, pacing, tone, blurbs via Gemini
7. **20 genre-tuned presets** — most genre-specific preset library in the market
8. **Callout/admonition blocks** — unique for non-fiction and textbook authors
9. **Slash command block insertion** — unique UX pattern in book formatting tools
10. **Local-first & self-hostable** — no subscription, no data leaving the machine

### LegacyRyta Current Gaps (vs competitors)
1. No real-time collaboration
2. No cloud sync
3. No mobile support
4. Story Bible is shallow (not persisted to AST)
5. AI assistant limited to 4 actions; no in-line suggestion
6. No EPUB device preview (ebook reader simulation)
7. No cover design tool
8. No direct publishing distribution (KDP upload, IngramSpark, etc.)
9. No writing outline/corkboard view
10. No image DPI validation (only warns, doesn't measure actual DPI)
11. No widow/orphan line control
12. No automatic hyphenation control exposed in UI
13. No font pairing suggestions
14. No direct print-cost calculator

---

## Part 5: Feature Roadmap — Prioritized Improvement Opportunities

> The following features are ordered by their **competitive sweet-spot value**: features that would fill real gaps relative to competitors AND where LegacyRyta is uniquely positioned to do better, given its Typst engine and self-hosted architecture.

---

### 🔴 TIER 1 — High-Impact, Achievable Now

---

#### FEAT-001: Story Bible — Full AST Persistence
**Priority:** Critical | **Effort:** Medium

**Problem:** The Story Bible panel (characters, locations, scratchpad) is purely in-memory Svelte state. It is lost on every page refresh and is not saved to the `.lrproj` project file. This makes it a toy rather than a real feature.

**Competitive Context:** Scrivener's killer feature is persistent research and character management. LegacyRyta has the scaffolding but the data never saves.

**Proposed Solution:**
1. Add a `story_bible` field to `BookAST` in `models/ast.py`:
   ```python
   class CharacterEntry(BaseModel):
       id: str
       name: str
       role: str = ""
       notes: str = ""
       tags: List[str] = Field(default_factory=list)
       traits: List[str] = Field(default_factory=list)
       image: Optional[str] = None  # base64 or path
   
   class LocationEntry(BaseModel):
       id: str
       name: str
       desc: str = ""
       tags: List[str] = Field(default_factory=list)
   
   class PlotThreadEntry(BaseModel):
       id: str
       title: str
       notes: str = ""
       status: str = "active"  # active, resolved, abandoned
   
   class StoryBible(BaseModel):
       characters: List[CharacterEntry] = Field(default_factory=list)
       locations: List[LocationEntry] = Field(default_factory=list)
       plot_threads: List[PlotThreadEntry] = Field(default_factory=list)
       scratchpad: str = ""
   
   class BookAST(BaseModel):
       ...
       story_bible: StoryBible = Field(default_factory=StoryBible)
   ```
2. Update `StoryBibleDrawer.svelte` to read/write from `astStore.ast.story_bible`
3. Add a Plot Threads tab to the Story Bible drawer
4. Ensure autosave picks up story_bible changes
5. Ensure `.lrproj` export/import includes story_bible

**Files to Modify:**
- `legacyryta/models/ast.py` — add StoryBible model to BookAST
- `legacyryta/gui/frontend/src/lib/types.ts` — mirror StoryBible TypeScript types
- `legacyryta/gui/frontend/src/lib/components/editor/StoryBibleDrawer.svelte` — bind to astStore
- `legacyryta/gui/frontend/src/lib/stores/astStore.svelte.ts` — expose story_bible mutations

---

#### FEAT-002: In-Line AI Suggestions Panel
**Priority:** High | **Effort:** Medium

**Problem:** The current AI assistant (4 actions: polish, summarize, tone, pacing) requires the user to find and use a modal or toolbar button. There is no in-line or contextual suggestion experience — making it feel bolted-on rather than integrated.

**Competitive Context:** Storyloft's "Eddy AI" and Chapter's AI offer contextual, in-editor AI assistance. LegacyRyta's Gemini integration is more powerful but less accessible.

**Proposed Solution:**
1. Add a right-click / context menu in the block editor that surfaces AI actions for the selected text or block
2. Add a floating "AI Lens" panel triggered when text is selected, alongside the `FloatingFormatToolbar`
3. Expand AI actions:
   - `expand` — expand a short paragraph into a fuller scene
   - `condense` — reduce a paragraph to its essence
   - `rewrite` — full rewrite preserving meaning
   - `continue` — generate a suggested continuation of the paragraph
   - `chapter_hook` — suggest an opening hook for a chapter
   - `dialogue_check` — flag unnaturalistic dialogue
4. Add an `AIAssistResult` state overlay within the block card showing the suggestion with Accept/Reject/Regenerate buttons (never auto-applying)

**New AI Actions in `gemini_assistant.py`:**
```python
"expand": f"Expand the following passage into a fuller, more atmospheric scene paragraph, staying true to the author's voice:\n\n{text}",
"condense": f"Condense the following paragraph to its most essential sentences while preserving its core meaning:\n\n{text}",
"rewrite": f"Rewrite the following paragraph maintaining the same meaning but with improved prose clarity and literary quality:\n\n{text}",
"continue": f"Write a natural continuation of the following passage in the same voice and style:\n\n{text}",
"chapter_hook": f"Write 3 alternative opening hooks for a chapter that currently begins: '{text}'",
"dialogue_check": f"Analyze the following dialogue excerpt for naturalness, character voice distinctiveness, and pacing. Provide 3 specific suggestions:\n\n{text}"
```

**Files to Modify:**
- `legacyryta/ai/gemini_assistant.py` — expand prompt_map with new actions
- `legacyryta/gui/server.py` — update `AIActionRequest` docstring; no API changes needed
- `legacyryta/gui/frontend/src/lib/components/editor/BlockItem.svelte` — add context menu + AI lens
- `legacyryta/gui/frontend/src/lib/components/editor/FloatingFormatToolbar.svelte` — add AI trigger

---

#### FEAT-003: EPUB Device Preview (Reader Simulator)
**Priority:** High | **Effort:** Medium-Low

**Problem:** Vellum's most-loved feature is its live EPUB preview showing how the book will look on a Kindle, iPhone, iPad, or print page — side by side. LegacyRyta has SVG page preview for the print target but no EPUB device simulation.

**Competitive Context:** This is Vellum's #1 selling point. Authors choosing between tools cite this as a key decision factor.

**Proposed Solution:**
1. Create a `PreviewPanel.svelte` that renders the compiled EPUB content in an iframe using `epub.js` or a custom XHTML renderer
2. Add device frame overlays: Kindle Paperwhite, iPad, iPhone, and generic e-reader
3. Add a font-size slider to simulate reader preferences
4. Add dark/sepia/light reading mode simulation
5. The preview should be live: compile EPUB to a temporary blob URL and render it in the iframe

**Technical Approach:**
- Backend: Add `GET /api/preview/epub` endpoint that returns the EPUB as a binary response or a temp URL
- Frontend: Use `epub.js` (CDN or bundled) to render the EPUB inside a `<div>` with device frame styling
- Alternatively: Use the existing Typst SVG preview for print, and generate EPUB XHTML pages for the digital preview

**Files to Create/Modify:**
- `legacyryta/gui/frontend/src/lib/components/preview/EpubPreviewPanel.svelte` — NEW
- `legacyryta/gui/server.py` — add `/api/preview/epub` endpoint
- `legacyryta/gui/frontend/src/App.svelte` — add preview panel to layout

---

#### FEAT-004: Widow & Orphan Line Control
**Priority:** High | **Effort:** Low (Typst already supports this)

**Problem:** "Widows" (a single line left at the top of a page from the previous paragraph) and "orphans" (a single line left at the bottom of a page before the paragraph continues) are professional typography concerns. They are the most common complaint about automated formatters. Typst has built-in support for controlling this, but it is not exposed in LegacyRyta's `StyleConfig`.

**Competitive Context:** InDesign handles this automatically. Vellum handles it automatically. Atticus partially controls it. LegacyRyta currently has no control.

**Proposed Solution:**
1. Add to `StyleConfig` in `models/ast.py`:
   ```python
   widow_lines: int = Field(default=2)   # min lines at top of page
   orphan_lines: int = Field(default=2)  # min lines at bottom of page
   ```
2. Emit Typst `#set par(widows: N, orphans: N)` in `typst_builder.py`
3. Expose these controls in the Theme Designer modal

**Files to Modify:**
- `legacyryta/models/ast.py` — add `widow_lines`, `orphan_lines` to `StyleConfig`
- `legacyryta/gui/frontend/src/lib/types.ts` — mirror the new fields
- `legacyryta/print_engine/typst_builder.py` — emit `#set par(widows:, orphans:)` in the page setup section
- `legacyryta/gui/frontend/src/lib/components/modals/ThemeDesignerModal.svelte` — add controls

---

#### FEAT-005: Heading Image / Chapter Header Art
**Priority:** High | **Effort:** Medium

**Problem:** The `Chapter` model already has a `heading_image` field, but it is never rendered in the PDF or EPUB output — it is accepted in the AST but silently ignored by the print engine.

**Competitive Context:** Vellum has beautiful decorative chapter openers. LegacyRyta has the field but not the implementation.

**Proposed Solution:**
1. In `typst_builder.py`, detect `chapter.heading_image` and render it above the chapter title block
2. Support rendering modes: `inline` (centered, below chapter number), `full_bleed` (full-width background), `banner` (horizontal strip)
3. In the GUI, allow uploading chapter header images per chapter in the `ChapterEditor`
4. Ensure EPUB builder also embeds chapter header images

**Files to Modify:**
- `legacyryta/print_engine/typst_builder.py` — add heading_image rendering in chapter title generation
- `legacyryta/epub_engine/epub_builder.py` — add heading_image embedding
- `legacyryta/gui/frontend/src/lib/components/editor/ChapterEditor.svelte` — add image upload for chapter header

---

### 🟡 TIER 2 — High Strategic Value, Moderate Effort

---

#### FEAT-006: Chapter Outline / Corkboard View
**Priority:** High | **Effort:** High

**Problem:** LegacyRyta has no planning view. Authors cannot see all their chapters, move them around, or add synopsis/outline notes per chapter before writing. This is Scrivener's core competitive advantage.

**Competitive Context:** Scrivener's corkboard is beloved by authors. Atticus has a basic chapter list but no outline view.

**Proposed Solution:**
1. Add an `outline` field to the `Chapter` model:
   ```python
   synopsis: Optional[str] = None    # short chapter summary visible in outline
   outline_notes: Optional[str] = None  # planning notes, not rendered in output
   status: str = "draft"  # draft, in_progress, complete, needs_revision
   color_label: Optional[str] = None  # color coding for corkboard
   ```
2. Build an `OutlineView.svelte` component — a card-grid "corkboard" where each chapter is a card showing: title, synopsis, word count, status badge
3. Cards should be drag-to-reorder (with animation), same as existing chapter list
4. Clicking a card opens the chapter in the editor
5. Status indicators: color-coded labels, completion badges
6. Add a "structure view" toggle in the top toolbar to switch between Editor and Outline modes

**Files to Create/Modify:**
- `legacyryta/models/ast.py` — add `synopsis`, `outline_notes`, `status`, `color_label` to `Chapter`
- `legacyryta/gui/frontend/src/lib/types.ts` — mirror new fields
- `legacyryta/gui/frontend/src/lib/components/layout/OutlineView.svelte` — NEW corkboard component
- `legacyryta/gui/frontend/src/App.svelte` — add view mode toggle

---

#### FEAT-007: Real-Time Word-Level Autosave (Debounced)
**Priority:** High | **Effort:** Low

**Problem:** The current autosave is triggered manually or on major events. There is no continuous, keystroke-debounced autosave. If the browser crashes or the user forgets to save, edits since the last major event are lost.

**Competitive Context:** Atticus and Reedsy autosave on every keystroke (cloud). LegacyRyta is local-first, so this should be even easier to implement without network latency concerns.

**Proposed Solution:**
1. In `astStore.svelte.ts`, add a debounced autosave trigger (500ms after last change) using Svelte's reactive `$effect`
2. Track a `isDirty` flag — set to `true` on any AST mutation, `false` after autosave completes
3. Show a subtle "Saving..." / "Saved" indicator in the `WriterMetricsBar`
4. Show an unsaved-changes badge on the browser tab title when `isDirty = true`

**Files to Modify:**
- `legacyryta/gui/frontend/src/lib/stores/astStore.svelte.ts` — add debounced autosave effect
- `legacyryta/gui/frontend/src/lib/components/editor/WriterMetricsBar.svelte` — add save status indicator

---

#### FEAT-008: Automatic Typography Improvement — Smart Quotes & Ligatures
**Priority:** Medium-High | **Effort:** Low

**Problem:** Authors writing in Markdown or pasting from Word often use straight quotes (`"text"`), double hyphens (`--`), and three dots (`...`) instead of proper typographic equivalents: curly quotes (`"text"`), em-dashes (`—`), and ellipses (`…`). This gives books an "amateur" look.

**Competitive Context:** Vellum does this automatically. Atticus does this. LegacyRyta currently passes through whatever the author typed.

**Proposed Solution:**
1. Add a typography normalization pass in the parsers (`md_parser.py`, `docx_parser.py`)
2. Or apply it in the block editor as the user types (real-time substitution)
3. Transformations:
   - `"text"` → `"text"` (curly double quotes)
   - `'text'` → `'text'` (curly single quotes)
   - `--` → `—` (em-dash)
   - `---` → `—` (em-dash, alternative)
   - `...` → `…` (ellipsis)
   - `(c)` → `©`
   - `(r)` → `®`
   - `(tm)` → `™`
4. Add a `smart_typography: bool = True` field to `StyleConfig` to allow disabling this

**Files to Modify:**
- `legacyryta/parser/md_parser.py` — post-processing pass on text runs
- `legacyryta/parser/docx_parser.py` — post-processing pass on text runs  
- `legacyryta/models/ast.py` — add `smart_typography` to `StyleConfig`
- `legacyryta/gui/frontend/src/lib/components/editor/BlockItem.svelte` — optional real-time substitution

---

#### FEAT-009: Print Cost Estimator
**Priority:** Medium | **Effort:** Low-Medium

**Problem:** Authors need to know how much their book will cost to print at KDP or IngramSpark before finalizing their formatting choices. This is currently a completely manual lookup process.

**Competitive Context:** No major competitor has this built-in. This is a pure LegacyRyta opportunity.

**Proposed Solution:**
1. Add a `PrintCostEstimator` component accessible from the Preflight panel
2. Based on `estimated_pages` (already calculated in POD validator), paper size, and color/B&W, compute:
   - **KDP Print Cost Formula** (B&W): `$0.0085 × pages + $0.85` for US standard
   - **IngramSpark Print Cost Formula**: More complex; provide link to their calculator with pre-filled values
3. Show minimum list price, 60% royalty breakeven at $9.99, $12.99, $14.99 price points
4. Show estimated Amazon royalty at various price points

**Files to Create/Modify:**
- `legacyryta/preflight/pod_validator.py` — add print cost calculation helpers
- `legacyryta/gui/frontend/src/lib/components/modals/PreflightModal.svelte` — add cost estimator section

---

#### FEAT-010: Multi-Part / Book Series Support
**Priority:** Medium | **Effort:** Medium

**Problem:** Authors writing multi-book series need to manage shared world data (characters, locations) across books. The Story Bible is currently per-project and there is no linking between projects.

**Competitive Context:** Scrivener has partial support for this. No formatter has it fully.

**Proposed Solution:**
1. Add a `project_manager` endpoint and UI to list/switch between multiple `.lrproj` files
2. Allow "linking" a Story Bible to a series-level bible stored separately
3. Export/Import Story Bible independently from the manuscript
4. Add a `series_bible_path` metadata field

**Files to Create/Modify:**
- `legacyryta/gui/server.py` — add project list/switch endpoints
- `legacyryta/models/ast.py` — add `series_bible_path` to `Metadata`
- `legacyryta/gui/frontend/src/lib/components/layout/` — ProjectSwitcher component

---

### 🟢 TIER 3 — Long-Term Competitive Differentiators

---

#### FEAT-011: Collaboration — Shared Edit Sessions
**Priority:** Medium | **Effort:** Very High

**Problem:** Authors increasingly work with co-authors, editors, and proofreaders. No competitor (except Reedsy and Pressbooks) supports real collaboration, and even those are weak.

**Proposed Solution:**
1. WebSocket-based real-time sync using FastAPI WebSockets
2. Presence indicators (cursors, active section)
3. Comment/annotation layer for editor feedback (separate from document Comment blocks)
4. Invite via share link (password-protected session)

**Implementation Notes:**
- Start with async comment threads (not real-time cursor sync) — much lower complexity
- Use the existing `Comment` block type + a new `annotation_layer` overlay
- Persist annotations to a separate `annotations.json` alongside the project

**Files to Create/Modify:**
- `legacyryta/gui/server.py` — add WebSocket endpoint
- `legacyryta/models/ast.py` — add `Annotation` model separate from `Comment`
- Frontend — AnnotationLayer component

---

#### FEAT-012: Cover Design Studio (Basic)
**Priority:** Medium | **Effort:** High

**Problem:** Authors need a cover. Every competitor either integrates with a cover tool or requires authors to go to Canva/99designs. Having even a basic built-in cover designer would complete the end-to-end workflow.

**Competitive Context:** Draft2Digital and Reedsy have basic cover tools. Atticus does not.

**Proposed Solution:**
1. A canvas-based cover designer built on `konva.js` or `fabric.js`
2. Pre-built cover templates (Thriller, Romance, Fantasy, Business, etc.)
3. Generate spine width based on page count and paper stock
4. Export as high-resolution PNG/PDF (cover + spine + back) matching KDP bleed specs
5. Upload custom background images, position title/author text with typography controls

**New Files:**
- `legacyryta/gui/frontend/src/lib/components/cover/CoverDesigner.svelte`
- `legacyryta/gui/frontend/src/lib/components/cover/CoverCanvas.svelte`
- `legacyryta/gui/server.py` — `POST /api/cover/generate` endpoint

---

#### FEAT-013: AI-Powered Chapter Outliner
**Priority:** High | **Effort:** Medium (given Gemini integration already exists)

**Problem:** Authors struggle with outlining. The existing Gemini integration is underutilized. A chapter-level AI outline assistant would differentiate LegacyRyta from pure formatters.

**Proposed Solution:**
1. Add an `outline` action to `gemini_assistant.py`:
   - Input: Book title, genre, brief premise, desired chapter count
   - Output: Full chapter-by-chapter outline with titles and 2-sentence synopses
2. A new `OutlineGeneratorModal.svelte` that collects the prompt and populates the corkboard
3. The generated chapters are created as empty `Chapter` blocks in the AST with `synopsis` fields pre-populated
4. Authors can then write into each chapter

**New AI Prompts:**
```python
"outline": f"""
You are a professional book development editor. The author is writing a {option} genre book titled "{text}".
Generate a complete {option2}-chapter outline with chapter titles and 2-sentence synopses for each chapter.
Format your response as a numbered list: Chapter N: [Title] — [Synopsis]
""",
"beat_sheet": f"Create a 3-act beat sheet for the following book premise: {text}",
"subplot": f"Suggest 3 compelling subplot ideas that could enhance the following main plot: {text}"
```

**Files to Create/Modify:**
- `legacyryta/ai/gemini_assistant.py` — add outline/beat_sheet/subplot prompts
- `legacyryta/gui/frontend/src/lib/components/modals/OutlineGeneratorModal.svelte` — NEW
- `legacyryta/gui/server.py` — no changes needed (uses existing `/api/ai/assist`)

---

#### FEAT-014: Advanced Preflight — Widow/Orphan & Typography Audit
**Priority:** Medium | **Effort:** Medium

**Problem:** The current preflight only checks metadata and margin/size compliance. A truly professional preflight should also scan for: orphan/widow lines, rivers of whitespace, inconsistent heading styles, chapters with very few words, and chapters with no content.

**Proposed Solution:**
1. Add text-quality checks to `pod_validator.py`:
   - Chapters with fewer than 100 words → Warning
   - Chapters with no blocks → Error
   - Chapters with missing titles → Error
   - Straight quotes found in text → Warning (smart typography)
   - Excessive consecutive scene breaks → Warning
   - Footnotes without matching markers → Error
   - Images with relative paths that don't resolve → Error
2. Add a "Writing Quality" section to `PreflightModal.svelte`

---

#### FEAT-015: Direct KDP & IngramSpark Upload Integration
**Priority:** Medium-High | **Effort:** Very High

**Problem:** After compiling, authors must manually log in to KDP or IngramSpark, navigate to the title manager, and upload files. This is the final friction point in an otherwise complete workflow.

**Competitive Context:** Draft2Digital's entire value proposition is automated distribution. No formatter (Atticus, Vellum) currently does this.

**Proposed Solution:**
1. Use KDP's (unofficial) web automation or official Kindle Direct Publishing API if available
2. Add metadata fields for KDP-specific data: BISAC categories, age range, pricing, territories
3. A `PublishModal.svelte` that guides authors through setting up distribution settings
4. Auto-fill KDP's upload form with the book's metadata and compiled files

**Note:** This requires significant research into KDP's API availability. A simpler first step is a "KDP Submission Guide" that pre-fills a checklist with all the author's metadata and file paths.

---

#### FEAT-016: Hyphenation & Line-Break Control
**Priority:** Medium | **Effort:** Low

**Problem:** Typst supports advanced hyphenation control but LegacyRyta does not expose any hyphenation settings. This affects how justified text looks — especially in narrow columns or 5x8 trim sizes.

**Proposed Solution:**
1. Add to `StyleConfig`:
   ```python
   hyphenation: bool = Field(default=True)
   hyphenation_min_chars: int = Field(default=5)
   hyphenation_min_before: int = Field(default=2)
   hyphenation_min_after: int = Field(default=2)
   ```
2. Emit `#set text(hyphenate: true/false)` in Typst builder

---

#### FEAT-017: Reading Statistics & Analytics Dashboard
**Priority:** Low-Medium | **Effort:** Medium

**Problem:** Authors want insight into their manuscript: readability scores, vocabulary diversity, POV consistency, sentence variety. Currently, LegacyRyta shows only word count and reading time.

**Proposed Solution:**
1. Add a `ManuscriptAnalytics` panel/modal with:
   - Flesch-Kincaid readability score
   - Average sentence length per chapter
   - Vocabulary diversity (type-token ratio)
   - Chapter length balance chart (bar chart)
   - Most frequent words (word cloud or top 20 list)
   - Dialogue percentage per chapter
2. All calculations performed locally in Python (`POST /api/analytics`)

**New Files:**
- `legacyryta/analytics/manuscript_stats.py` — statistical analysis functions
- `legacyryta/gui/server.py` — `POST /api/analytics` endpoint
- `legacyryta/gui/frontend/src/lib/components/modals/AnalyticsModal.svelte` — NEW

---

#### FEAT-018: Localization & RTL Language Support
**Priority:** Medium | **Effort:** High

**Problem:** LegacyRyta currently only handles left-to-right languages effectively. The `language` field in `Metadata` is stored but not acted upon — Arabic, Hebrew, Persian, Urdu manuscripts would produce incorrect output.

**Competitive Context:** No competitor handles this well. This would open a massive underserved market.

**Proposed Solution:**
1. Add a `text_direction: str = "ltr"` field to `StyleConfig` (ltr, rtl)
2. In `typst_builder.py`, emit `#set text(dir: rtl)` when RTL is configured
3. Flip running header logic for RTL (recto becomes left-hand page)
4. In the GUI, flip the editor text direction when RTL is selected
5. Test with Arabic using a Google Fonts Arabic typeface (e.g., Noto Naskh Arabic)

---

#### FEAT-019: Template Export / Import for Preset Sharing
**Priority:** Low-Medium | **Effort:** Low

**Problem:** Custom presets are stored locally in `presets.json` and cannot be shared between machines or users. Authors who develop a beautiful house style cannot share it with co-authors or sell it.

**Proposed Solution:**
1. Add `GET /api/presets/{name}/export` — downloads a `.lrtheme` JSON file
2. Add `POST /api/presets/import` — accepts a `.lrtheme` file and installs it
3. A community theme gallery could be hosted as a static JSON index file on GitHub

**Files to Modify:**
- `legacyryta/gui/server.py` — add export/import preset endpoints
- Frontend — theme import button in Preferences or Theme Designer modal

---

#### FEAT-020: Automated "House Style" Consistency Checker
**Priority:** Medium | **Effort:** Medium

**Problem:** Authors often mix styles: some chapters use Oxford commas, others don't; some use em-dashes, others use en-dashes; some spell a character name one way in chapter 1 and another way in chapter 5. No tool currently catches these issues.

**Competitive Context:** No major competitor has this. It would be a unique differentiator.

**Proposed Solution:**
1. A `HouseStyleChecker` module that scans the full manuscript for:
   - Inconsistent character name spellings (fuzzy-match: "Jon" vs "John")
   - Mixed dash styles (em vs en)
   - Mixed quote styles
   - Inconsistent chapter heading capitalization
   - Inconsistent Oxford comma usage (heuristic)
2. Results surfaced in the Preflight modal or a dedicated "Consistency" tab
3. Each finding is clickable, navigating the user to the exact block

**New Files:**
- `legacyryta/analytics/house_style_checker.py` — pattern matching and fuzzy name matching
- `legacyryta/gui/server.py` — `POST /api/consistency-check`
- Frontend — Consistency tab in PreflightModal

---

## Part 6: Implementation Priority Summary

| ID | Feature | Tier | Effort | Competitive Impact |
|---|---|---|---|---|
| FEAT-001 | Story Bible AST Persistence | 🔴 1 | Medium | Scrivener parity |
| FEAT-002 | In-Line AI Suggestions | 🔴 1 | Medium | Unique AI differentiator |
| FEAT-003 | EPUB Device Preview | 🔴 1 | Medium | Vellum parity |
| FEAT-004 | Widow/Orphan Control | 🔴 1 | Low | Typography parity |
| FEAT-005 | Chapter Header Images | 🔴 1 | Medium | Vellum parity |
| FEAT-007 | Real-Time Autosave | 🟡 2 | Low | Atticus/Reedsy parity |
| FEAT-008 | Smart Quotes & Typography | 🟡 2 | Low | Vellum/Atticus parity |
| FEAT-009 | Print Cost Estimator | 🟡 2 | Low | Unique feature |
| FEAT-006 | Corkboard Outline View | 🟡 2 | High | Scrivener parity |
| FEAT-013 | AI Chapter Outliner | 🟢 3 | Medium | Unique AI differentiator |
| FEAT-014 | Advanced Preflight Audit | 🟢 3 | Medium | Extends existing strength |
| FEAT-017 | Reading Statistics Dashboard | 🟢 3 | Medium | Unique feature |
| FEAT-016 | Hyphenation Control | 🟢 3 | Low | Typography depth |
| FEAT-019 | Theme Export/Import | 🟢 3 | Low | Community building |
| FEAT-020 | House Style Checker | 🟢 3 | Medium | Unique differentiator |
| FEAT-010 | Multi-Book Series Support | 🟢 3 | Medium | Scrivener+ parity |
| FEAT-018 | RTL Language Support | 🟢 3 | High | New market |
| FEAT-012 | Cover Design Studio | 🟢 3 | Very High | End-to-end workflow |
| FEAT-011 | Collaboration | 🟢 3 | Very High | Reedsy parity |
| FEAT-015 | KDP/IngramSpark Upload | 🟢 3 | Very High | D2D parity |

---

## Appendix: Key Files Reference

| File | Purpose |
|---|---|
| `legacyryta/models/ast.py` | The unified BookAST data model (all features start here) |
| `legacyryta/parser/md_parser.py` | Markdown → BookAST parser |
| `legacyryta/parser/docx_parser.py` | DOCX → BookAST parser |
| `legacyryta/print_engine/typst_builder.py` | BookAST → Typst markup → PDF |
| `legacyryta/epub_engine/epub_builder.py` | BookAST → EPUB3 package |
| `legacyryta/styles/presets.py` | 20 genre-tuned style presets |
| `legacyryta/ai/gemini_assistant.py` | AI prose assistance (Gemini / local fallback) |
| `legacyryta/preflight/pod_validator.py` | POD compliance audit |
| `legacyryta/versioning/snapshot_manager.py` | Manuscript snapshot/diff system |
| `legacyryta/gui/server.py` | FastAPI REST API (17 endpoints) |
| `legacyryta/gui/frontend/src/lib/stores/astStore.svelte.ts` | Svelte 5 global state store |
| `legacyryta/gui/frontend/src/lib/types.ts` | TypeScript type definitions (mirror of Python models) |
| `legacyryta/gui/frontend/src/lib/components/editor/` | Core editor components |
| `legacyryta/gui/frontend/src/lib/components/modals/` | Modal components |
| `legacyryta/gui/frontend/src/lib/stores/api.ts` | API client functions |
