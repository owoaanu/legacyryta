# PART II — CORE PRODUCT ARCHITECTURE

**Document Status:** Normative

**Priority:** Critical

**Audience:**

- Software Architects
- AI Development Agents
- Backend Engineers
- Frontend Engineers
- Contributors

------

# 4. Overall System Architecture

## 4.1 Purpose

This chapter defines the fundamental architecture of LegacyRyte Studio.

It establishes the permanent architectural principles that govern the organization, interaction, and responsibilities of every subsystem within the application.

Every implementation decision SHALL conform to this architecture unless superseded by an approved Architecture Decision Record (ADR).

------

# 4.2 Architectural Vision

LegacyRyte Studio is **not** a word processor.

LegacyRyte Studio is **not** a desktop publishing system similar to Adobe InDesign.

LegacyRyte Studio is a **semantic book production system**.

Its purpose is to transform structured manuscripts into professionally typeset publications through intelligent automation.

The system prioritizes:

- semantic correctness
- deterministic rendering
- beautiful typography
- repeatability
- automation
- simplicity

over unrestricted manual page manipulation.

The application exists to remove unnecessary complexity from professional book production while preserving the flexibility required by experienced publishers.

------

# 4.3 Architectural Philosophy

The architecture SHALL always prioritize the following principles.

## Principle 1

### Semantics Before Appearance

The manuscript SHALL describe meaning rather than visual formatting.

Example:

Correct

```text
Chapter Title

Paragraph

Quotation

Scripture

Poem
```

Incorrect

```text
18pt Bold

Blue Text

Centered

Extra Spacing
```

Formatting SHALL be derived from semantic intent.

------

## Principle 2

### Automation Before Configuration

LegacyRyte SHALL prefer automatic decision making whenever sufficient semantic information exists.

Users should not manually perform tasks the engine can infer reliably.

Examples

- page numbering
- table of contents
- chapter openings
- widow control
- orphan control
- running headers

------

## Principle 3

### Beautiful Defaults

Every new project SHALL produce professionally acceptable output without requiring configuration.

Advanced customization SHALL enhance output rather than compensate for poor defaults.

------

## Principle 4

### Local First

Projects SHALL remain fully functional without internet connectivity.

No cloud service SHALL be required for importing, editing, previewing, compiling, or exporting books.

------

## Principle 5

### Deterministic Rendering

The same project compiled twice under identical conditions SHALL produce identical output.

Rendering SHALL be deterministic.

------

## Principle 6

### Non-Destructive Processing

Every transformation SHALL preserve the original semantic content.

Rendering engines SHALL never modify manuscript meaning.

------

## Principle 7

### Single Source of Truth

Only one canonical representation of the manuscript SHALL exist.

That representation is the Book AST.

No renderer, exporter, preview engine, or editor SHALL maintain an independent document representation.

------

# 4.4 Product Scope

LegacyRyte Studio is designed exclusively for book production.

Supported publication categories include:

- novels
- non-fiction
- devotionals
- academic books
- manuals
- workbooks
- journals
- study guides

The following are explicitly outside the scope of Version 1:

- magazines
- newspapers
- brochures
- flyers
- presentation slides
- desktop publishing for arbitrary page layouts

Future versions MAY extend the domain model to support these publication types.

------

# 4.5 High-Level Architecture

The system SHALL be organized around a layered architecture.

```text
                 User Interface
                       │
                       ▼
               Document Services
                       │
                       ▼
              Domain (Book AST)
                       │
      ┌────────────────┼────────────────┐
      ▼                ▼                ▼
 Theme Engine    Layout Engine    Validation Engine
      │                │                │
      └────────────────┼────────────────┘
                       ▼
               Rendering Engine
                       │
      ┌──────────────┬───────────────┬──────────────┐
      ▼              ▼               ▼
     PDF          PDF/X            EPUB
```

The Domain Layer SHALL remain independent of every rendering technology.

------

# 4.6 Architectural Layers

## Layer 1

### User Interface

Responsibilities

- editing
- navigation
- visualization
- configuration

The UI SHALL NOT contain business logic.

The UI SHALL NOT manipulate rendering.

The UI SHALL NOT modify layout.

The UI SHALL issue commands.

------

## Layer 2

### Document Services

Responsibilities

- command execution
- undo
- redo
- autosave
- project loading
- project persistence
- validation requests

This layer SHALL coordinate interactions between the UI and the domain.

------

## Layer 3

### Domain Layer

The Domain Layer represents the heart of LegacyRyte.

It contains

- Book
- Chapters
- Blocks
- Metadata
- References
- Assets
- Styles

This layer SHALL remain independent of rendering technologies.

------

## Layer 4

### Core Engines

Contains

- Import Engine
- Theme Engine
- Style Engine
- Layout Engine
- Pagination Engine
- Preview Engine
- Rendering Engine
- Export Engine

Each engine SHALL operate on the AST.

------

## Layer 5

### Infrastructure

Contains

- filesystem
- Typst
- Ghostscript
- EPUB libraries

Infrastructure SHALL remain replaceable.

------

# 4.7 Architectural Contracts

Every subsystem SHALL own one responsibility.

Responsibilities SHALL NOT overlap.

------

## Import Engine

Responsible for

- ingesting external documents
- semantic normalization
- AST creation

Must Never

- paginate
- render
- export

------

## AST

Responsible for

- semantic representation

Must Never

- know page numbers
- know PDF concepts
- know margins
- know typography

------

## Theme Engine

Responsible for

- appearance

Must Never

- modify semantics
- paginate

------

## Layout Engine

Responsible for

- spatial arrangement

Must Never

- change semantic meaning

------

## Rendering Engine

Responsible for

- translating layout into renderer instructions

Must Never

- perform semantic analysis

------

## Export Engine

Responsible for

- producing final artifacts

Must Never

- modify project contents

------

# 4.8 Dependency Rules

Dependencies SHALL flow downward only.

```text
UI

↓

Services

↓

Domain

↓

Core Engines

↓

Infrastructure
```

Reverse dependencies SHALL be prohibited.

Example

Correct

```text
GUI

↓

Document Service

↓

AST
```

Incorrect

```text
AST

↓

GUI
```

------

# 4.9 Communication Model

Communication SHALL occur through explicit commands and events.

Examples

Commands

- ImportBook
- InsertChapter
- RenameChapter
- ApplyTheme
- CompileProject

Events

- ChapterAdded
- ThemeChanged
- ASTUpdated
- ExportCompleted

Components SHALL NOT directly invoke unrelated subsystems.

------

# 4.10 Data Flow

The canonical processing pipeline SHALL be

```text
Import

↓

Normalize

↓

AST

↓

Validate

↓

Resolve Styles

↓

Compute Layout

↓

Render

↓

Export
```

No subsystem SHALL bypass the AST.

------

# 4.11 Architectural Laws

The following laws are immutable unless superseded by an ADR.

### LAW 001

The AST is the only canonical representation of a manuscript.

------

### LAW 002

Importers SHALL normalize.

They SHALL NOT preserve poor document structure if reliable semantic inference is possible.

------

### LAW 003

Themes define appearance.

Themes SHALL never alter meaning.

------

### LAW 004

Layout computes presentation.

Layout SHALL never alter document semantics.

------

### LAW 005

Renderers produce visual output.

Renderers SHALL never alter the project.

------

### LAW 006

Exporters SHALL be pure.

Exporting SHALL NOT modify the project state.

------

### LAW 007

Infrastructure SHALL remain replaceable.

No subsystem SHALL depend on Typst-specific data structures.

------

### LAW 008

Every feature SHALL integrate through the AST.

Direct feature-to-feature integration is prohibited.

------

### LAW 009

The project (`.lrproj`) is the unit of work, not the manuscript.

A manuscript is only one asset within a project.

------

### LAW 010

LegacyRyte optimizes for publishing speed and quality—not unrestricted page design.

Whenever simplicity and manual flexibility conflict, the architecture SHALL favor semantic automation unless there is a compelling publishing requirement to do otherwise.

------

## 4.12 Architecture Decision Summary

This chapter establishes the foundational decisions for the remainder of the specification:

- **LegacyRyte is a semantic publishing system**, not a general-purpose word processor or desktop publishing application.
- **The AST is the single source of truth** for every manuscript and is the only model shared across subsystems.
- **The `.lrproj` project** is the primary unit of work; manuscripts, assets, themes, caches, and exports belong to the project.
- **The architecture is layered**, with strict dependency rules and well-defined subsystem contracts.
- **Automation is the default**, while customization is additive rather than mandatory.
- **Rendering technologies such as Typst are infrastructure**, not part of the domain model, allowing the core architecture to remain renderer-agnostic.
- **Every future feature**—whether themes, scripting, plugins, or AI—must integrate through the architectural contracts and laws defined in this chapter.

# Chapter 5 — Domain Model

## Purpose

The Domain Model defines the core concepts that exist inside LegacyRyte.

It describes **what the application knows**, independent of how those concepts are stored, displayed, or rendered.

The Domain Model is the foundation from which the AST, editor, rendering pipeline, and export system are derived.

------

## Design Principles

The domain SHALL represent **publishing concepts**, not implementation details.

The domain SHALL remain independent of:

- Typst
- HTML
- PDF
- EPUB
- FastAPI
- GUI implementation

------

## Core Domain Objects

LegacyRyte consists of nine primary domain objects.

### 1. Project

Represents the entire publishing project.

Owns:

- Manuscript
- Assets
- Themes
- Presets
- Metadata
- Export Settings
- History
- Configuration

Everything belongs to a Project.

The Project is the unit of work.

------

### 2. Book

Represents the publication being produced.

Owns:

- Front Matter
- Body
- Back Matter
- Book Metadata

A Project contains one Book in Version 1.

Future versions may support multiple books per project.

------

### 3. Manuscript

Represents the semantic content of the book.

Contains:

- Chapters
- Sections
- Paragraphs
- Images
- Lists
- Quotes
- Tables
- Notes

The Manuscript never contains layout information.

------

### 4. Theme

Defines the visual identity of a publication.

Owns:

- Typography
- Colors
- Decorations
- Chapter Design
- Running Heads
- Page Style

Themes define appearance only.

------

### 5. Style

Defines reusable formatting rules.

Styles inherit from Themes and apply to semantic elements.

Styles are resolved before layout.

------

### 6. Asset Library

Stores reusable project resources.

Examples:

- Images
- Fonts
- Logos
- Icons
- Illustrations

Assets are referenced rather than embedded into the manuscript.

------

### 7. Layout

Represents the spatial arrangement of content.

Responsible for:

- Page Flow
- Margins
- Columns
- Image Placement
- Page Breaks

Layout is generated.

It is never manually authored.

------

### 8. Export

Defines the desired output.

Examples:

- Print PDF
- E-Copy PDF
- EPUB

Export never changes the project.

------

### 9. Validation

Represents publishing diagnostics.

Examples:

- Missing Metadata
- Low Resolution Images
- Invalid Heading Hierarchy
- Missing Assets

Validation produces recommendations.

It never modifies the project.

------

# Relationships

```
Project

├── Book

│     ├── Manuscript

│     ├── Theme

│     ├── Styles

│     ├── Assets

│     ├── Layout

│     └── Export Profiles

└── Configuration
```

------

# Architectural Rules

1. Everything exists inside a Project.
2. A Book owns content but not rendering.
3. A Manuscript contains semantics only.
4. Themes control appearance only.
5. Styles never modify semantics.
6. Layout is computed, never authored.
7. Exporters never modify projects.
8. Validation reports issues but never fixes them automatically.

------

# Future Compatibility

The Domain Model shall support future expansion without breaking existing projects.

Potential additions include:

- Multiple books per project.
- Shared asset libraries.
- Plugin-defined document elements.
- Additional publication types (e.g., magazines).

These additions must extend the existing model rather than replace it.



# Chapter 6 — Document Model (Semantic Model)

## Purpose

The Document Model defines **how LegacyRyte understands a book**.

LegacyRyte does not understand fonts, page numbers, or margins. It understands publishing concepts such as chapters, quotations, poems, figures, and footnotes.

This semantic understanding allows the same manuscript to be rendered into multiple output formats without changing its meaning.

------

## Guiding Principle

> **Every piece of content must describe what it is, never how it looks.**

Examples:

✓ Chapter Title

✓ Scripture

✓ Epigraph

✓ Poetry

✓ Figure

✗ 18pt Bold

✗ Blue Text

✗ Centered

✗ Large Font

------

## Hierarchy

Every document follows a fixed semantic hierarchy.

```
Project
    └── Book
            ├── Front Matter
            ├── Body
            └── Back Matter
```

Each section contains semantic elements appropriate to that section.

------

## Front Matter

Front Matter contains information that appears before the main content.

Examples include:

- Half Title
- Title Page
- Copyright
- Dedication
- Epigraph
- Foreword
- Preface
- Acknowledgements
- Table of Contents
- Introduction

The rendering engine determines their placement and styling.

------

## Body

The Body represents the primary content of the publication.

It consists of:

- Parts (optional)
- Chapters
- Sections
- Content Blocks

The Body SHALL never contain page-specific information.

------

## Back Matter

Back Matter contains supplementary content.

Examples include:

- Appendix
- Bibliography
- References
- Endnotes
- Glossary
- Index
- About the Author
- Other Books
- Colophon

------

# Content Blocks

LegacyRyte recognizes content through semantic block types.

Each block represents a publishing concept.

Initial Version SHALL support:

- Paragraph
- Heading
- Quote
- List
- Image
- Table
- Code Block
- Callout
- Poetry
- Scripture
- Footnote
- Horizontal Divider

Future versions may introduce additional block types without altering existing ones.

------

# Inline Elements

Inline elements describe content within a block.

Supported concepts include:

- Bold
- Italic
- Underline
- Small Caps
- Inline Code
- Hyperlink
- Cross Reference
- Footnote Reference
- Citation
- Index Marker

Inline elements shall never affect page layout directly.

------

# Metadata

Metadata describes the publication, not its content.

Metadata includes:

- Title
- Subtitle
- Author(s)
- Contributors
- Language
- ISBN
- Copyright
- Keywords
- Categories
- Edition
- Publisher
- Publication Date

Metadata shall remain independent of rendering.

------

# Comments

Comments are editorial artifacts.

They exist only during production.

Comments:

- are visible inside the editor
- are stored inside the project
- never appear in exported publications

This aligns with your existing import support for Word and Markdown comments. 

------

# References

The document model supports semantic references.

Examples:

- Chapter references
- Figure references
- Table references
- Footnotes
- Bibliographic references

References identify logical targets rather than page numbers.

Page numbers are resolved during rendering.

------

# Images

Images are external assets.

The manuscript references images.

The manuscript never stores image data directly.

Images include optional metadata such as:

- Caption
- Alt Text
- Attribution
- Scale Preference

Actual placement is determined by the Layout Engine.

------

# Tables

Tables represent structured information.

The manuscript defines:

- rows
- columns
- headers
- cell content

The Layout Engine determines:

- splitting
- width
- pagination
- overflow

------

# Document Invariants

The following rules are always true.

1. A document is semantic.
2. A document contains no page numbers.
3. A document contains no margins.
4. A document contains no coordinates.
5. A document contains no renderer-specific instructions.
6. A document is renderer independent.
7. Every content element has a semantic type.
8. Every document can be rendered by multiple output engines.

------

# Architectural Boundary

The Document Model SHALL NOT know:

- Typst
- HTML
- CSS
- PDF
- EPUB
- Page Numbers
- Running Headers
- Bleed
- Trim

These concepts belong to later stages of the publishing pipeline.

------

# Chapter 7 — Project Model (.lrproj)

## Purpose

The Project Model defines the persistent unit of work within LegacyRyte.

A project represents everything required to produce one or more editions of a book.

The project—not the manuscript—is the primary artifact users create, edit, save, and share.

------

## Design Philosophy

A manuscript is only one component of a publishing project.

A publishing project also includes:

- assets
- themes
- export settings
- editor state
- validation results
- history
- generated outputs

Keeping these together ensures projects are portable, reproducible, and easy to archive.

------

## Project Structure

Every project SHALL contain:

```
Project
│
├── Manuscript
├── Assets
├── Themes
├── Export Profiles
├── Metadata
├── Settings
├── Cache
├── Generated Files
└── History
```

This extends the direction you've already established with `.lrproj` while remaining implementation-agnostic. 

------

## Persistence

Projects SHALL be saved as `.lrproj`.

The storage format shall be:

- deterministic
- versioned
- portable
- human-inspectable where practical

Future internal storage formats may change, provided backward compatibility is maintained.

------

## Versioning

Every project includes:

- format version
- application version
- compatibility version

This allows future versions of LegacyRyte to migrate older projects safely.

------

## Assets

Assets belong to the project.

Examples:

- Images
- Fonts
- Logos
- Illustrations

Assets shall be referenced by the manuscript rather than embedded directly within content blocks.

------

## Generated Content

Compiled outputs are generated artifacts.

Examples:

- Print PDF
- E-Copy PDF
- EPUB

Generated files are disposable.

Deleting them shall never damage the project.

------

## Cache

Cache exists solely to improve performance.

Cache may include:

- preview data
- pagination results
- thumbnails
- temporary render files

The application must be able to rebuild the cache entirely from project data.

------

## History

History records project evolution.

It supports features such as:

- Undo
- Redo
- Recovery
- Future version history

History is a project concern rather than an editor concern, allowing future expansion without changing the editor architecture.

------

## Sharing

Projects are designed for file-based collaboration.

A project can be:

- copied
- archived
- emailed
- stored in version control
- synchronized through cloud storage

LegacyRyte does not require a centralized server for collaboration.

This aligns with your local-first collaboration model. 

------

# Architectural Rules

1. The project is the unit of work.
2. The manuscript is one component of a project.
3. Generated files are never canonical.
4. Cache is disposable.
5. Assets belong to the project.
6. Projects are portable.
7. Projects are versioned.
8. Projects are self-contained whenever practical.

------

# Chapter 8 — Core Engine Architecture

## Purpose

The Core Engines are the processing units responsible for transforming a manuscript from imported content into a professionally published book.

Each engine owns a single responsibility.

Each engine communicates only through well-defined interfaces.

Collectively, the engines form a deterministic publishing pipeline.

------

# Architectural Philosophy

LegacyRyte SHALL be composed of independent engines.

Each engine:

- owns one responsibility
- consumes structured input
- produces structured output
- never duplicates another engine's work

An engine may depend on another engine's output, but it shall never assume how that output was produced.

This architecture ensures maintainability, testability, and future extensibility.

------

# Publishing Pipeline

Every publication follows the same logical pipeline.

```
Import
    │
    ▼
Normalize
    │
    ▼
Validate
    │
    ▼
Resolve Theme
    │
    ▼
Resolve Styles
    │
    ▼
Compute Layout
    │
    ▼
Paginate
    │
    ▼
Render
    │
    ▼
Export
```

No stage may be skipped unless explicitly designed to do so.

------

# Engine 1 — Import Engine

## Purpose

Transforms external documents into LegacyRyte's semantic document model.

------

## Responsibilities

- Read external formats
- Recover document structure
- Normalize inconsistent formatting
- Preserve semantic meaning
- Report import warnings

------

## Supported Inputs

Version 1:

- Markdown
- DOCX

Future:

- HTML
- EPUB
- ODT
- LaTeX
- Plain Text

------

## Must Never

- Apply themes
- Compute layout
- Render pages
- Generate exports

------

## Output

A validated semantic manuscript.

------

# Engine 2 — Validation Engine

## Purpose

Ensure the manuscript is structurally sound before publishing.

Validation is advisory.

It identifies issues but does not silently alter user content.

------

## Responsibilities

Examples include:

- Missing metadata
- Invalid heading hierarchy
- Missing images
- Broken references
- Empty chapters
- Duplicate identifiers
- Unsupported constructs

------

## Validation Levels

Three categories are sufficient:

**Error**

Publication cannot proceed.

**Warning**

Publication can proceed but quality may be affected.

**Information**

Suggestions for improvement.

------

## Must Never

- Modify the manuscript automatically
- Reorder content
- Apply formatting

------

# Engine 3 — Theme Engine

## Purpose

Translate the selected publishing theme into visual rules.

The Theme Engine defines **what the publication should look like**, not where content appears.

------

## Responsibilities

- Typography
- Color palette
- Chapter appearance
- Decorative elements
- Running headers
- Page style
- Visual identity

------

## Must Never

- Change manuscript content
- Paginate
- Position images
- Split pages

------

## Output

A resolved visual theme.

------

# Engine 4 — Style Resolution Engine

## Purpose

Convert semantic elements into fully resolved visual styles.

Think of this as the equivalent of CSS computation for books.

------

## Responsibilities

Resolve:

- font family
- font size
- spacing
- indentation
- alignment
- decorations
- inherited properties

------

## Must Never

- Modify semantics
- Compute layout
- Generate pages

------

## Output

Computed styles for every document element.

------

# Engine 5 — Layout Engine

## Purpose

Determine how content should flow through the publication.

The Layout Engine converts semantic content into spatial relationships.

------

## Responsibilities

Examples:

- image placement
- paragraph flow
- table positioning
- figure placement
- footnote positioning
- keep-with-next rules
- section spacing

------

## Must Never

- Draw pages
- Render fonts
- Export files

------

## Important Principle

The Layout Engine decides **relationships**, not pixels.

------

# Engine 6 — Pagination Engine

## Purpose

Divide the layout into pages.

------

## Responsibilities

- Page breaks
- Blank pages
- Recto/Verso
- Widow control
- Orphan control
- Chapter starts
- Running page sequence

------

## Must Never

- Modify manuscript
- Change styles
- Change themes

------

# Why Separate Layout from Pagination?

Although they are closely related, they solve different problems.

Layout answers:

> "Where should this figure be positioned relative to its caption?"

Pagination answers:

> "On which page does this figure finally appear?"

Keeping these responsibilities separate makes the system easier to evolve.

------

# Engine 7 — Preview Engine

## Purpose

Provide users with an accurate representation of the publication during editing.

The preview is a working visualization, not the authoritative output.

------

## Responsibilities

- Live preview
- Incremental updates
- Zoom
- Page navigation
- Rendering cache

------

## Design Goal

The preview should feel instantaneous while remaining close enough to the final output for confident editing.

------

## Must Never

- Replace final rendering
- Modify project data

------

# Engine 8 — Rendering Engine

## Purpose

Translate the fully processed publication into renderer-specific instructions.

The Rendering Engine bridges LegacyRyte's internal model and external rendering technologies.

------

## Responsibilities

- Convert layout into renderer instructions
- Manage renderer-specific capabilities
- Ensure deterministic output

------

## Renderer Independence

The Rendering Engine must not expose Typst-specific concepts to the rest of the application.

This keeps the architecture adaptable if additional rendering backends are introduced in the future.

------

# Engine 9 — Export Engine

## Purpose

Produce distributable publishing artifacts.

------

## Supported Outputs

Version 1:

- Print PDF
- Digital PDF
- EPUB

Future:

- HTML
- DOCX
- MOBI
- Accessible PDF

------

## Responsibilities

- File generation
- Metadata embedding
- Asset packaging
- Export profiles

------

## Must Never

- Modify project contents
- Change themes
- Change layout

------

# Engine 10 — Project Engine

## Purpose

Manage the lifecycle of a publishing project.

This engine is responsible for everything outside the manuscript itself.

------

## Responsibilities

- Opening projects
- Saving projects
- Autosave
- Version compatibility
- Asset management
- Project history
- Recovery
- Backups

------

## Why It Exists

The editor should edit.

The Project Engine should manage persistence.

Keeping these concerns separate prevents editor complexity from growing over time.

------

# Engine Communication Rules

All engines SHALL communicate through structured data.

Engines SHALL NOT directly manipulate another engine's internal state.

Communication is sequential and deterministic.

```
Engine A
     │
 Structured Output
     │
     ▼
Engine B
```

No engine should "reach inside" another engine.

------

# Failure Philosophy

Failure in one engine should not corrupt the project.

Examples:

- A failed export must not alter the manuscript.
- A failed preview must not affect the layout.
- A failed render must not modify project data.
- A failed import must leave the current project unchanged.

This principle makes the system resilient and predictable.

------

# Architectural Rules

1. Every engine owns one responsibility.
2. Engines communicate through structured outputs.
3. Engines never duplicate responsibilities.
4. Engines are renderer-independent wherever possible.
5. Engines never modify responsibilities owned by another engine.
6. The manuscript remains immutable throughout the publishing pipeline; transformations produce derived representations rather than altering the source semantics.
7. Every engine should be independently testable.
8. Every engine should be replaceable with minimal impact on the rest of the system.



# Chapter 9 — Abstract Syntax Tree (AST)

## Purpose

The Abstract Syntax Tree (AST) is the canonical, structured representation of a manuscript within LegacyRyte.

It provides a renderer-independent, editor-independent, and importer-independent representation of the publication.

Every subsystem that operates on manuscript content SHALL use the AST.

------

# Design Goals

The AST is designed to be:

- Semantic
- Deterministic
- Renderer Independent
- Extensible
- Serializable
- Versioned
- Easy to Validate

The AST is **not** designed to optimize rendering speed, file size, or UI behavior.

------

# Core Principle

The AST represents **meaning**.

It never represents **presentation**.

Examples

✓ Chapter

✓ Quote

✓ Poetry

✓ Figure

✓ Footnote

✗ Page 17

✗ Margin = 20mm

✗ Font Size = 18pt

✗ Bold Blue Heading

------

# Canonical Representation

There is exactly one AST for a manuscript.

Every subsystem reads from it.

No subsystem creates its own alternative document model.

```
Markdown
DOCX
Future HTML
        │
        ▼
     Importers
        │
        ▼
        AST
   ┌────┼─────┐
   ▼    ▼     ▼
Editor Preview Export
```

------

# Hierarchical Structure

The AST follows the natural hierarchy of a book.

```
Book
│
├── Front Matter
├── Body
│     ├── Chapter
│     │      ├── Section
│     │      │      ├── Block
│     │      │      └── Block
│     │      └── Section
│     └── Chapter
└── Back Matter
```

The hierarchy reflects publishing concepts rather than file structure.

------

# Node Philosophy

Every node represents one semantic concept.

Examples

- Paragraph
- Quote
- Image
- List
- Scripture
- Poetry
- Table

Nodes never represent implementation concepts.

Invalid examples

- PDFNode
- HTMLNode
- TypstNode
- PreviewNode

------

# Node Identity

Every node SHALL have a stable unique identifier.

The identifier exists to support:

- Editing
- Undo/Redo
- References
- Comments
- Future Collaboration
- Incremental Rendering

Node identity must survive edits whenever the semantic element itself still exists.

------

# Node Immutability

The AST should be treated as immutable during processing.

User edits produce updated versions of affected nodes rather than allowing arbitrary in-place mutation.

This approach:

- simplifies undo/redo
- improves change tracking
- supports incremental rendering
- makes future collaboration easier

The implementation may optimize this internally, but the architectural model remains immutable.

------

# Node Responsibilities

Each node owns only its semantic content.

Example

An Image node owns:

- image reference
- caption
- alt text
- attribution

It does **not** own:

- page number
- coordinates
- rendered width
- pixel position

Those belong to later stages.

------

# Relationships

Relationships are semantic.

Examples

A footnote belongs to a paragraph.

A caption belongs to an image.

A section belongs to a chapter.

Relationships are never spatial.

Example

Wrong

> Image is 50 pixels below paragraph.

------

# References

Nodes may reference other nodes.

Examples

- Cross references
- Footnotes
- Figures
- Tables
- Bibliography

References should target node identifiers rather than page numbers.

Page numbers are determined later.

------

# Validation

Every AST must be structurally valid.

Validation checks include:

- hierarchy correctness
- missing references
- duplicate identifiers
- invalid nesting
- unsupported constructs

Validation ensures the manuscript is internally consistent before rendering.

------

# Serialization

The AST must be serializable.

The serialization format is an implementation detail and may evolve over time.

The architecture only requires that serialization be:

- deterministic
- versioned
- lossless
- reversible

------

# Versioning

The AST includes its own schema version.

This allows future versions of LegacyRyte to migrate older projects without ambiguity.

------

# Extensibility

New node types must be additive.

Introducing a new semantic element must not invalidate existing manuscripts.

Future versions should be able to introduce concepts such as:

- Timelines
- Exercises
- Interactive Notes
- Margin Notes
- Sidebars

without redesigning the core hierarchy.

------

# Architectural Rules

1. The AST is the canonical manuscript representation.
2. Every node represents one semantic concept.
3. Nodes never store layout information.
4. Nodes never store renderer-specific information.
5. Node identity must remain stable.
6. References target nodes, not pages.
7. Serialization must be lossless.
8. New node types must extend, never replace, the model.

------

# One Important Recommendation

I recommend **not exposing the AST directly to the editor**.

Instead:

```
Editor
      │
Commands
      │
Document Service
      │
AST
```

This gives you:

- Undo
- Redo
- Validation
- Autosave
- Event notifications
- History
- Future scripting

without polluting the AST with editor concerns.

------

# Chapter 10 — Document Service

> **This chapter does not exist in your current architecture, but I believe it should.**

In my opinion, this is the single most important architectural addition I can recommend.

------

## Purpose

The Document Service is the sole gateway through which the manuscript is modified.

No UI component, importer, exporter, or plugin may modify the AST directly.

------

## Why It Exists

Without a central service:

- multiple components change the document differently
- undo becomes fragmented
- validation becomes inconsistent
- autosave becomes unreliable

The Document Service centralizes all document mutations.

------

## Responsibilities

The Document Service is responsible for:

- Executing document commands
- Maintaining document consistency
- Triggering validation
- Managing undo/redo
- Publishing document events
- Coordinating autosave
- Recording history

It owns **how** changes are applied, not **who** requested them.

------

## Command-Based Editing

Every document change is represented as a command.

Examples:

- Insert Paragraph
- Delete Block
- Rename Chapter
- Move Section
- Replace Image
- Update Metadata
- Apply Theme

Commands are explicit, reversible, and auditable.

------

## Benefits

A command-based architecture naturally enables:

- Unlimited undo/redo
- Reliable autosave
- Change history
- Macro recording
- Future scripting
- Batch editing
- Plugin integration
- Collaborative editing (if ever needed)

These capabilities emerge from the architecture rather than being bolted on later.

------

## Event Model

After a successful command, the Document Service emits events describing what changed.

Examples:

- Chapter Added
- Block Updated
- Metadata Changed
- Theme Applied
- Asset Removed

Other subsystems listen for these events instead of polling for changes.

------

## Architectural Rules

1. All document modifications pass through the Document Service.
2. The AST is never modified directly by UI components.
3. Commands are the unit of change.
4. Every successful command emits events.
5. Commands should be reversible whenever practical.
6. Validation occurs after mutations, not before them.
7. Services communicate through commands and events, not shared mutable state.



# Chapter 11 — Theme & Style Architecture

## Purpose

The Theme & Style Architecture defines the visual identity of a publication.

Its responsibility is to determine **how semantic elements should appear**, while remaining completely independent of the manuscript's meaning and physical layout.

Themes are responsible for appearance.

Layouts are responsible for placement.

Renderers are responsible for drawing.

This separation is fundamental to the LegacyRyte architecture.

------

# Core Principle

> **Meaning, appearance, and placement are three separate concerns.**

They shall never be combined into a single subsystem.

| Concern    | Owned By                   |
| ---------- | -------------------------- |
| Meaning    | Manuscript / AST           |
| Appearance | Theme & Style Engine       |
| Placement  | Layout & Pagination Engine |
| Drawing    | Rendering Engine           |

This separation is one of the defining architectural principles of LegacyRyte.

------

# Theme Philosophy

A theme is **not** a collection of fonts.

A theme is a complete publishing design language.

It defines the visual identity of an entire book.

Changing a theme should make a book feel like it belongs to a completely different publisher while preserving every word and every semantic structure.

------

# Theme Responsibilities

A theme defines:

- Typography
- Page geometry
- Chapter design
- Heading hierarchy
- Decorative elements
- Running headers
- Running footers
- Paragraph spacing
- List styling
- Quote styling
- Poetry styling
- Scripture styling
- Table styling
- Figure styling
- Caption styling
- Footnote styling
- TOC styling
- Front matter styling
- Back matter styling

A theme does **not** define page numbers or physical positions.

------

# Style Philosophy

A style is a reusable visual rule.

Unlike themes, styles apply to individual semantic elements.

For example:

- Chapter Title
- Body Paragraph
- Quote
- Scripture
- Figure Caption
- Footnote

Styles inherit from the active theme.

------

# Theme Hierarchy

The style system follows a hierarchical inheritance model.

```
Theme
    │
    ▼
Element Style
    │
    ▼
Computed Style
```

- **Theme** provides global defaults.
- **Element Style** refines those defaults for specific semantic elements.
- **Computed Style** is the fully resolved style passed to the Layout Engine.

The editor never modifies computed styles directly.

------

# Style Resolution

Before layout begins, every semantic element receives a computed style.

This process resolves:

- inheritance
- overrides
- default values
- project-specific customizations

Once resolved, the Layout Engine works only with computed styles.

------

# Custom Themes

Version 1 SHALL support:

- Built-in themes
- User-modified themes
- User-created themes

Themes remain project assets and may be reused across multiple projects.

------

# Theme Independence

Themes must never assume a specific renderer.

A theme should produce equivalent visual intent whether the output is:

- Print PDF
- Digital PDF
- EPUB
- Future HTML

Renderer-specific adaptations occur later.

------

# Theme Compatibility

Future versions of LegacyRyte must support theme versioning.

Projects should remain compatible even as themes evolve.

Where possible, migration should preserve visual intent rather than exact implementation.

------

# Architectural Rules

1. Themes define appearance only.
2. Themes never modify semantics.
3. Styles inherit from themes.
4. Computed styles are immutable inputs to layout.
5. Themes are renderer-independent.
6. Themes are reusable project assets.

------

# Chapter 12 — Layout & Pagination Architecture

## Purpose

The Layout & Pagination Architecture transforms styled semantic content into a publishable page structure.

This is where LegacyRyte becomes more than a document editor.

It becomes a publishing system.

------

# Core Philosophy

The user should define **intent**, not **coordinates**.

LegacyRyte determines the final placement.

This philosophy is central to the product vision:

> "That was fast, my book is ready?"

------

# Responsibilities

The Layout Engine determines relationships between content.

Examples:

- Keep headings with the following paragraph.
- Keep images close to their captions.
- Prevent poetry from splitting unnecessarily.
- Position footnotes appropriately.
- Respect page margins and content flow.

The Pagination Engine then determines where page boundaries occur.

------

# Separation of Responsibilities

The two engines have distinct roles.

### Layout

Answers:

> "How should this content flow?"

### Pagination

Answers:

> "Where do pages begin and end?"

This separation keeps the architecture modular and easier to evolve.

------

# Layout Rules

LegacyRyte uses declarative layout rules rather than manual page editing.

Typical rules include:

- Start chapters on a right-hand page.
- Keep headings with the next paragraph.
- Keep captions with their figures.
- Avoid widows and orphans.
- Keep lists together when practical.
- Avoid splitting tables unnecessarily.

These rules express publishing intent, leaving the engine to determine the exact page layout.

------

# Automation Philosophy

Whenever possible, the engine should resolve layout decisions automatically.

Manual page adjustments are considered exceptional rather than routine.

This aligns with LegacyRyte's focus on automation over manual formatting.

------

# Deterministic Layout

Given:

- the same manuscript,
- the same theme,
- the same assets,
- the same export profile,

LegacyRyte shall always produce the same layout.

Deterministic output is essential for repeatability and quality assurance.

------

# Future Flexibility

Although Version 1 focuses on books, the Layout Engine should be designed to accommodate future publication types through new layout rules rather than architectural redesign.

------

# Architectural Rules

1. Layout operates on semantic content and computed styles.
2. Layout never changes manuscript content.
3. Pagination never changes layout intent.
4. Manual page editing is not part of the architecture.
5. Layout decisions must be deterministic.
6. New layout rules extend the engine without altering existing behavior.



