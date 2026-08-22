# LegacyRyta Studio: Unified Implementation Plan

This implementation plan details the steps required to address the feedback in `observations.txt` and align the codebase with the core product architecture.

---

## 1. Objectives & Architectural Context
LegacyRyta is a **semantic book production system** built around a single source of truth: the `BookAST`. The web GUI serves to manipulate AST properties and content blocks, while core compilation engines produce print-ready PDFs (via Typst) and EPUB ebooks.

This plan details the modernization tasks divided into four key target areas:
1.  **AST Schema Extensions**: Incorporating front matter, back matter, covers, and metadata.
2.  **Typst Print Engine Refinements**: Fixing header bleed-over, page number formats (Roman vs. Arabic), title page compilation, and dropcaps.
3.  **GUI Live Preview & Editor Upgrades**: Sidebar layout categorization, continuous pagination, removing placeholders, and adding a cover cropper.
4.  **Ingestion Improvements**: Custom pages and comment handling in DOCX/Markdown parsers.

---

## 2. Step-by-Step Execution Plan

### Step 1: Extend AST Schema (`legacyryta/models/ast.py`)
To keep AST edits backward-compatible and minimal:
*   **Metadata Fields**: Add optional fields:
    *   `isbn_print: Optional[str]`
    *   `isbn_ecopy: Optional[str]`
    *   `edition: Optional[str]`
    *   `copyright_year: Optional[str]`
    *   `copyright_holder: Optional[str]`
    *   `publisher_logo: Optional[str]` (file path/base64)
    *   `series_name: Optional[str]`
    *   `series_number: Optional[str]`
    *   `cover_image: Optional[str]` (file path/base64)
    *   `back_cover_image: Optional[str]` (file path/base64)
*   **Section-Type Identifier**: Add a `section_type` field to the `Chapter` model (defaulting to `"chapter"`). Valid values:
    *   `"title_page"`, `"dedication"`, `"preface"`, `"introduction"`, `"foreword"`, `"note"` (Front Matter)
    *   `"chapter"` (Body)
    *   `"appendix"`, `"bibliography"` (Back Matter)
*   **Chapter Customization**: Add fields to the `Chapter` model:
    *   `author: Optional[str]`
    *   `heading_image: Optional[str]`
    *   `use_dropcap: bool = False` (or use a global `StyleConfig.dropcaps` setting)

### Step 2: Upgrade Typst Exporter (`legacyryta/print_engine/typst_builder.py`)
*   **Cover Page Rendering**:
    *   If `cover_image` is defined in metadata, compile a full-page cover image using Typst `#image(..., width: 100%, height: 100%)` and insert a `#pagebreak()`.
*   **Title Page & Front Matter Compilation**:
    *   If a `"title_page"` section exists, render its metadata dynamically (Title, Subtitle, Author name, Series, ISBNs, Copyright info) with large centered typography.
*   **Mixed Page Numbering**:
    *   Apply Roman numerals by default: `#set page(numbering: "i")`.
    *   Iterate through book sections. When encountering the first `"chapter"` (body) section, insert:
        ```typst
        #counter(page).update(1)
        #set page(numbering: "1")
        ```
    *   Adapt TOC compilation to match.
*   **Unique Chapter Openings & Header Suppression**:
    *   Rewrite the running header context logic to check for a level-1 heading on the current page:
        ```typst
        header: context {
          let cur-page = here().page()
          let is-chapter-start = query(heading.where(level: 1)).any(h => h.location().page() == cur-page)
          let has-headings = query(heading.where(level: 1).before(here())).len() > 0
          
          if not is-chapter-start and has-headings and cur-page > 1 {
            // Render active running header
          }
        }
        ```
*   **Dropcap Formatting**:
    *   If a chapter has dropcaps enabled, extract the first letter of its first paragraph and wrap it in a custom Typst layout function (e.g. grid-based dropcap).

### Step 3: Modernize Web GUI (`legacyryta/gui/static/index.html`)
*   **Sidebar Refactoring**:
    *   Divide the left-hand sidebar list into three collapsible groups: **Front Matter**, **Manuscript Body**, and **Back Matter**.
    *   Provide simple arrow buttons (Up/Down) or draggable controls to reorder sections.
    *   Add an "+ Add Page" button to let users insert custom sections (Dedication, Preface, Appendix, etc.).
*   **Chapter Settings Dropdown**:
    *   Add a gear or dropdown icon on each chapter header to open a settings pane.
    *   Settings include: toggle dropcaps, add subtitle, add author, upload chapter heading image.
*   **Visual Preview Parity**:
    *   **Margins**: Update the simulated page margins (`.preview-page`) so text does not overlap the footer or headers.
    *   **Continuous Pagination**: Refactor `renderLivePreview` to track the page count globally instead of resetting per chapter. Format the page number text as Roman numerals (`i, ii, iii...`) for front matter sections, and Arabic (`1, 2, 3...`) for body sections.
    *   **No Placeholders**: Remove `[Add Subtitle]` placeholder spans in the previewer.
*   **Book Cover Cropper**:
    *   Add a covers panel in the project properties sidebar.
    *   Allow image uploads for Front/Back covers. Show an interactive cropper (aspect ratio locked to the book's width-to-height ratio) to enforce size parity.

### Step 4: Revamp Ingestion Parsers (`legacyryta/parser/`)
*   **Comment Segregation**:
    *   Preserve native docx/html comments in the AST so they remain editable in the editor pane.
    *   Explicitly filter out `Comment` nodes in both the Typst builder and EPUB builder.
*   **Front/Back Matter Ingestion**:
    *   Map Markdown/DOCX headers like `# Preface`, `# Introduction`, `# Dedication`, `# Appendix` directly to sections with corresponding `section_type` keys.

---

## 3. Verification & Validation Metrics
*   **Visual Parity Checks**: Compile print PDFs and compare page layout boundaries directly with the simulated preview layout.
*   **TOC Alignment**: Ensure TOC page numbers match the custom Roman/Arabic page progression.
*   **Regression Tests**: Verify that existing manuscripts compile without error.
