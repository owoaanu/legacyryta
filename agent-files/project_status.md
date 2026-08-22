# LegacyRyta Studio — Project Status & Progress Report

LegacyRyta is a **semantic book production system** designed to transform structured manuscripts (Markdown or DOCX) into professionally typeset publications (print-ready PDF, interactive E-copy PDF, and validated EPUB3) through intelligent automation.

---

## 1. Core Architectural Principles (Normative)

Derived from the product specifications, every component in LegacyRyta conforms to the following laws:

1. **Semantics Before Appearance**: Manuscripts describe meaning (e.g., headings, blockquotes, scripture, poems, paragraphs) rather than visual formatting (e.g., margins, font sizes, colors).
2. **Automation Before Configuration**: The engine automatically makes decisions for page numbering, TOC, running headers/footers, and widow/orphan control based on semantic markup.
3. **Beautiful Defaults**: Every book compiles to a professional layout out-of-the-box without requiring custom CSS or manual layout adjustments.
4. **Local-First & Deterministic**: Compiles entirely offline. Compiling a project twice under identical conditions produces byte-identical outputs.
5. **Single Source of Truth (Book AST)**: The entire workspace, parsers, Web GUI, and exporters read from and sync to a unified `BookAST` representation. No component manages an independent copy.

---

## 2. Component Implementation Progress

The project features a highly complete, modular layout divided into five layers:

```
          +--------------------------------------------+
          |         User Interface (Web GUI SPA)       |
          +--------------------------------------------+
                                | (FastAPI HTTP / JSON)
                                v
          +--------------------------------------------+
          |         Document / API Services            |
          +--------------------------------------------+
                                |
                                v
          +--------------------------------------------+
          |         Domain Model & AST Schema          |
          +--------------------------------------------+
                                |
                                v
          +--------------------------------------------+
          |     Ingestion, Styling, & Exporters        |
          +--------------------------------------------+
                                |
                                v
          +--------------------------------------------+
          |   Infrastructure (Typst, EPUB, pytest)    |
          +--------------------------------------------+
```

### Layer 1: Domain Model & AST Schema (`legacyryta/models/ast.py`)
* **Pydantic Models**: Formally models the AST structures representing the entire book state (`BookAST`).
* **Metadata & Styling**: Incorporates fields for publisher, authors, print/digital ISBNs, series names/volumes, copyright information, custom image paths for cover pages, and styling rules (preset themes, paper sizes, margin dimensions, custom fonts, colors, and heading numbering formats).
* **Chapter & Content Blocks**: Chapters support distinct `section_type` properties (`half_title`, `title_page`, `copyright`, `dedication`, `epigraph`, `toc`, `foreword`, `preface`, `introduction`, `chapter`, `appendix`, `bibliography`, `references`, `colophon`, etc.) and host block nodes (`Paragraph`, `Heading`, `Quote`, `Callout`, `BookList`, `Image`, `Comment`, and `Table`).

### Layer 2: Ingestion & Parsers (`legacyryta/parser/`)
* **Markdown Parser (`md_parser.py`)**: Uses Python-Markdown extensions (`meta`, `admonition`, `fenced_code`, `tables`, `toc`, `sane_lists`) to turn markdown files into the AST. Preprocesses custom triple-colon callout blocks (`::: callout-note`) and comment strings.
* **DOCX Parser (`docx_parser.py`)**: Uses `python-docx` and raw XML reading to parse Microsoft Word files. It recognizes standard styles (Heading 1-4, Subtitle, Bullet Lists, Blockquotes), parses tables, extracts inline images (deduplicating them using SHA-256 hashes), reads native Word comment balloons, and extracts custom property tables or YAML blocks.
* **Utility Scripts (`utils.py`)**: Sanitizes headings, strips numbering to let the layout engine control pagination headers, and provides conversion helpers (e.g. Arabic to Roman numerals, numbers to word formats).

### Layer 3: Exporters & Core Engines (`legacyryta/print_engine/` & `legacyryta/epub_engine/`)
* **Typst Print Engine (`typst_builder.py`)**:
  * Compiles `BookAST` into Typst markup, then executes the `typst` compiler library to generate standard PDFs.
  * Handles **running headers/footers suppression** contextually on special pages (TOC, title pages, dedication, copyright).
  * Automatically switches page numbering systems (Roman numerals for front matter, resets page counter to 1 in Arabic numerals starting at Chapter 1).
  * Implements layout presets (Classic, Christian, Inspirational, Modern, Academic) with distinct typography, borders, dividers, chapter header patterns, and dropcaps.
* **PDF/X Converter (`pdfx_converter.py`)**: Uses Ghostscript to convert raw compiled PDFs into standard `PDF/X-1a` format for commercial printing.
* **EPUB Builder (`epub_builder.py`)**: Compiles `BookAST` into standard `EPUB3` files. Generates CSS stylesheets mapping custom font choices/colors, creates navigational XML files (`nav.xhtml`), and writes XHTML chapter pages.
* **EPUB Validator (`epub_validator.py`)**: Automatically verifies compiled EPUB packages for XML well-formedness, mimetype storage alignment, and package conformity.

### Layer 4: Web GUI Server & SPA (`legacyryta/gui/`)
* **FastAPI Server (`server.py`)**: Serves the single-page editor app, exposes REST APIs for AST parsing, and performs on-the-fly compilation. Saves/deletes presets, handles auto-saving, and exports/imports projects as `.lrproj` zipped files.
* **Web UI Dashboard (`static/index.html`)**:
  * A full-featured, responsive editor and preview interface.
  * Divided into three columns: Collapsible sidebar structure tree (Front Matter, Manuscript, Back Matter), Editor panel (JSON block editor or rich content fields), and Live preview.
  * Simulates physical pages with correct margin indicators, page numbers, and running headings.
  * Includes interactive settings (dropdown menus for adding chapter subtitles, authors, images, or enabling dropcaps) and a covers panel.

---

## 3. Status of Observations & Features (`observations.txt`)

Below is the status of the developer features and issues listed in `observations.txt`:

| Observation / Feature Request | Resolution / Status | Implementation Detail |
| :--- | :--- | :--- |
| **Scroll Issue** | **Resolved** | Fixed in the GUI scroll container configuration. |
| **Header Bleed-over in Print PDF** | **Resolved** | Typst context logic queries Level 1 headings on the current page to dynamically suppress headers on first pages of chapters. |
| **Remove `[Add Subtitle]` Placeholder** | **Resolved** | Added a cleanup routine in `index.html` (line 3173) to filter placeholder texts in the preview renderer. |
| **Respect Margins/Page Numbers in Preview** | **Resolved** | Simulated page heights, bottom padding, and absolute-positioned page number footers are set in the preview page templates. |
| **Continuous Preview Pagination** | **Resolved** | Refactored `renderLivePreview` to track page count across all chapters continuously, matching the target publication format. |
| **Custom Front/Back Matter Pages** | **Resolved** | Added GUI support ("+ Add Page") mapping to AST `section_type` lists (dedications, forewords, indexes, etc.). |
| **Roman & Arabic Mixed Numbering** | **Resolved** | The compiler and GUI preview automatically apply Roman numerals `i, ii...` to front matter sections, and switch to Arabic `1, 2...` from Chapter 1 onward. |
| **Table Support** | **Resolved** | Built full markdown and DOCX table parsers in the backend, compiling them to `#table` in Typst. |
| **Covers & Back Covers (Aspect Ratio Lock)** | **Resolved** | Added custom panels in metadata for uploading covers, compiled as full-bleed pages in the PDF compiler. |
| **Chapter Settings (Dropcap, Author, Header Image)** | **Resolved** | Added toggle checkboxes and text fields in both the editor forms and the live preview formatting toolbar. |
| **Bibliographic Title Page Details** | **Resolved** | Implemented optional title page metadata fields (ISBN, copyright, series name, publisher logo) and formatted them in the title-page template. |

---

## 4. Verification & Testing Baseline

The codebase includes a comprehensive integration test suite verifying end-to-end functionality:

* **File Location**: `tests/test_pipeline.py`
* **Coverage**:
  1. `test_ast_parsing`: Asserts markdown ingestion and YAML metadata extraction.
  2. `test_typst_pdf_compilation`: Verifies compiler output generation for print and interactive PDFs.
  3. `test_epub_compilation`: Compiles EPUB format and tests package validation.
  4. `test_docx_parsing`: Parses sample DOCX files, checking bold/italic inline text, blockquotes, and lists.
  5. `test_markdown_comments`: Confirms comments are kept in the AST but stripped from output documents.
  6. `test_docx_ref_metadata`: Verifies parser extracts metadata tables and strips them from the main content.
  7. `test_heading_numbering_stripping_and_formatting`: Validates that headings are cleaned of manual numbering.
  8. `test_gui_endpoints`: Checks presets, project exports, and project imports via FastAPI endpoints.
  9. `test_markdown_table_parsing` & `test_docx_table_parsing`: Confirms tabular formats parse correctly.
  10. `test_typst_table_compilation`: Tests generating tables in the Typst markup structure.
  11. `test_toc_and_sections_compilation`: Tests table of contents generation and page numbering rules.
  12. `test_html_title_cleaning_in_compilation`: Verifies that HTML entities in chapter titles are cleaned.

### Running Tests
To run the verification suite locally, activate the virtual environment and execute `pytest`:

```bash
# Activate virtual environment
source .venv/bin/activate

# Execute tests
pytest
```
