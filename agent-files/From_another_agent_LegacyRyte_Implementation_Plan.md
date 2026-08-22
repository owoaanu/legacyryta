# LegacyRyta Studio — Implementation Plan for AI Development Agents

**Derived from:** PART II — Core Product Architecture (Normative)
**Purpose of this document:** PART II tells an agent *what must always be true*. This document tells an agent *what to build, in what order, and how to know each piece is done*. Read PART II for the "why" and the exact "Must Never" wording; use this document to sequence and scope actual implementation work.

**How an agent should use this file:**
1. Work phases in order. Do not start a phase whose dependencies aren't complete.
2. Before writing code for any phase, re-read that phase's "Hard Constraints" section — these are direct quotes/paraphrases of PART II laws and are non-negotiable without a recorded ADR.
3. Do not close out a phase until every item in its "Definition of Done" is true.
4. If a task seems to require violating a Hard Constraint, stop and flag it — don't silently reinterpret the constraint.

---

## 0. Assumption Check (confirm before Phase 1)

PART II names FastAPI, Typst, Ghostscript, and EPUB libraries as *infrastructure examples*, but never formally commits to a stack. This plan assumes, unless told otherwise:

- **Backend / engines:** Python (implied by the FastAPI reference)
- **Rendering backend:** Typst (explicitly named, explicitly required to stay isolated behind the Rendering Engine per Law 007)
- **Project persistence format:** a directory- or archive-based `.lrproj` (human-inspectable where practical, per Chapter 7)

If any of this is wrong, correct it before Phase 1 — the Domain Model in Phase 1 is written in Python-flavored pseudocode and would need re-expressing otherwise.

---

## 1. Build Order (dependency-respecting)

PART II's own dependency rule (§4.8: dependencies flow downward only, UI → Services → Domain → Core Engines → Infrastructure) plus the canonical pipeline (§4.10) fixes the build order for us. Building top-down (UI first) or rendering-first would violate Law 008 and Law 001. Build **bottom-up through the domain, then forward through the pipeline**:

```
Phase 1   Domain Model + AST                (Ch. 5, 6, 9)     — no dependencies
Phase 2   Project Model (.lrproj)           (Ch. 7)           — depends on: AST
Phase 3   Document Service                  (Ch. 10)          — depends on: AST, Project Model
Phase 4   Import Engine                     (Ch. 8 / Eng.1)   — depends on: AST
Phase 5   Validation Engine                 (Ch. 8 / Eng.2)   — depends on: AST
Phase 6   Theme Engine + Style Resolution   (Ch. 11 / Eng.3-4)— depends on: AST
Phase 7   Layout Engine                     (Ch. 12 / Eng.5)  — depends on: Computed Styles
Phase 8   Pagination Engine                 (Ch. 12 / Eng.6)  — depends on: Layout output
Phase 9   Rendering Engine                  (Eng.8)           — depends on: Paginated layout
Phase 10  Export Engine                     (Eng.9)           — depends on: Rendered output
Phase 11  Preview Engine                    (Eng.7)           — depends on: Layout + Rendering (partial)
Phase 12  Project Engine (lifecycle)        (Eng.10)          — depends on: Project Model, Document Service
Phase 13  User Interface                    (Layer 1)         — depends on: Document Service (commands/events only)
```

Cross-cutting, active throughout (not a phase — a standing requirement from Phase 1 onward):
- **Determinism harness** — every engine needs a "same input twice → byte-identical output" test (Law: §4.3 Principle 5)
- **ADR log** — any deviation from a rule in PART II gets recorded, not silently made (§4.1)

---

## Phase 1 — Domain Model + AST

**Goal:** Establish the single canonical representation everything else reads from. Nothing downstream can start until this is stable, so keep the surface area minimal but correct — extend later rather than redesign.

### Deliverables
- The 9 domain objects as data classes: `Project`, `Book`, `Manuscript`, `Theme`, `Style`, `AssetLibrary`, `Layout`, `Export`, `Validation` (Ch. 5)
- AST node types covering: Front Matter / Body / Back Matter containers, and the Version-1 block set — `Paragraph, Heading, Quote, List, Image, Table, CodeBlock, Callout, Poetry, Scripture, Footnote, HorizontalDivider` (Ch. 6, "Content Blocks")
- Inline element types: `Bold, Italic, Underline, SmallCaps, InlineCode, Hyperlink, CrossReference, FootnoteReference, Citation, IndexMarker`
- A stable node identity scheme (e.g., ULID/UUID per node) — required because "references target nodes, not pages" (Ch. 9)
- A lossless serializer/deserializer for the AST
- A `NodeVisitor` or equivalent traversal interface, since every later engine (Import, Validation, Theme, Layout, Render) will walk this tree without mutating it

### Interface sketch (illustrative, not binding)
```python
class ASTNode(Protocol):
    id: NodeId              # stable, never reused
    node_type: str          # one semantic concept per Ch.9 rule 2
    children: list[ASTNode]
    # NOTE: no page_number, no coordinates, no font, no color — ever.

class Manuscript:
    front_matter: list[ASTNode]
    body: list[ASTNode]
    back_matter: list[ASTNode]
```

### Hard Constraints (from PART II — do not violate)
- AST nodes never store layout, page numbers, margins, or renderer-specific data (Ch. 9 Core Principle; Document Invariants #2-5)
- AST is the *only* canonical manuscript representation — no renderer, exporter, preview, or editor may keep its own copy (Principle 7, Law 001)
- New node types extend the model; they never replace or repurpose existing ones (Ch. 9 rule 8)
- Node identity must be stable across edits (Ch. 9 rule 5)

### Definition of Done
- [ ] All 9 domain objects exist with the ownership relationships in Ch. 5 "Relationships" diagram
- [ ] All V1 block types + inline types implemented and unit-tested for round-trip serialization (serialize → deserialize → identical tree)
- [ ] A test proves an AST node cannot hold a page number, margin, or font — e.g., no such fields exist on any node class
- [ ] A second implementer (or agent) can construct a valid Manuscript purely from semantic vocabulary, with zero visual attributes

---

## Phase 2 — Project Model (`.lrproj`)

**Goal:** Make the *project*, not the manuscript, the unit users create/save/share (Law 009).

### Deliverables
- `.lrproj` container holding: Manuscript, Assets, Themes, Export Profiles, Metadata, Settings, Cache, Generated Files, History (Ch. 7 "Project Structure")
- Versioning fields: format version, application version, compatibility version
- A cache layer explicitly documented as **fully rebuildable from project data alone** — write a test that deletes cache and confirms the project still opens correctly
- Asset referencing (not embedding) — assets live in the project, manuscript nodes point to them by reference

### Hard Constraints
- Generated files (PDF/EPUB) are never canonical and are safe to delete (Ch. 7 rule 3)
- Cache is disposable and must be fully reconstructable (Ch. 7 rule 4)
- No cloud/server dependency for open, edit, save (Principle 4, "Local First")

### Definition of Done
- [ ] A project round-trips through save → close → reopen with zero data loss
- [ ] Deleting the cache directory and reopening produces an identical working project
- [ ] Deleting all generated exports does not affect project validity
- [ ] Works fully offline (no network calls in the open/save/edit path)

---

## Phase 3 — Document Service

**Goal:** This is PART II's own recommended addition (Ch. 10) — build it now, before any importer or UI exists, so nothing downstream is ever tempted to mutate the AST directly.

### Deliverables
- A command bus: every mutation (`InsertParagraph`, `DeleteBlock`, `RenameChapter`, `MoveSection`, `ReplaceImage`, `UpdateMetadata`, `ApplyTheme`, …) is an explicit, named, reversible object
- Undo/redo stack built from command history
- An event bus emitting post-mutation events (`ChapterAdded`, `BlockUpdated`, `MetadataChanged`, `ThemeApplied`, `AssetRemoved`, …) that other subsystems subscribe to instead of polling
- Autosave triggered off the command stream
- Validation hook that runs *after* a command commits (not before) — matches Ch. 10 rule 6

### Interface sketch
```python
class Command(Protocol):
    def apply(self, doc: DocumentState) -> DocumentState: ...
    def invert(self) -> Command: ...   # for undo

class DocumentService:
    def execute(self, cmd: Command) -> list[Event]: ...
    def undo(self) -> list[Event]: ...
    def redo(self) -> list[Event]: ...
```

### Hard Constraints
- This is the *sole* gateway for AST mutation — no importer, exporter, or future plugin bypasses it (Ch. 10 "Purpose")
- Commands and events are the only inter-service communication; no shared mutable state (Ch. 10 rule 7)

### Definition of Done
- [ ] Attempting to mutate the AST without going through a `Command` is structurally impossible (not just discouraged) — e.g., AST setters are private/internal to the service module
- [ ] Every command has a working inverse and passes an undo→redo round-trip test
- [ ] An external subscriber can react to a `ChapterAdded` event without importing the command that produced it

---

## Phase 4 — Import Engine

**Goal:** Turn Markdown/DOCX into a validated semantic Manuscript, via the Document Service (not by writing to the AST directly).

### Deliverables
- Markdown importer, DOCX importer (V1 scope per Ch. 8 Engine 1)
- Structure-recovery/normalization logic: importer should infer semantic types (e.g., a DOCX "Heading 2" style → `Heading` node) rather than preserving raw formatting
- Import warning/report output

### Hard Constraints
- Import engine never paginates, renders, or exports (Ch. 8 "Must Never")
- Normalization prefers reliable semantic inference over preserving poor source structure (Law 002)

### Definition of Done
- [ ] A representative DOCX and Markdown fixture each import to a correct, semantically-typed AST with no visual-only artifacts leaking through
- [ ] Import warnings surface for ambiguous structure (e.g., inconsistent heading levels) rather than silently guessing without a report

---

## Phase 5 — Validation Engine

**Goal:** Advisory diagnostics only — this engine reports, it never fixes.

### Deliverables
- Rule checks: missing metadata, invalid heading hierarchy, missing images, broken references, empty chapters, duplicate identifiers, unsupported constructs
- Three-tier severity: Error / Warning / Information (Ch. 8 Engine 2)

### Hard Constraints
- Never modifies the manuscript, reorders content, or applies formatting (Ch. 8 "Must Never")

### Definition of Done
- [ ] Each rule has a positive and negative test fixture
- [ ] Running validation on any manuscript is provably a no-op on the AST (hash the AST before/after)

---

## Phase 6 — Theme Engine + Style Resolution Engine

**Goal:** Appearance only, resolved into `Computed Style` objects the Layout Engine can consume without further interpretation.

### Deliverables
- Theme schema covering: typography, page geometry, chapter design, heading hierarchy, decorative elements, running headers/footers, paragraph/list/quote/poetry/scripture/table/figure/caption/footnote/TOC/front-matter/back-matter styling (Ch. 11 "Theme Responsibilities")
- Style inheritance chain: `Theme → Element Style → Computed Style` (Ch. 11 "Theme Hierarchy")
- At least 2-3 built-in themes to prove the model generalizes (Ch. 11 "Custom Themes")
- Renderer-agnostic theme representation — must not assume Typst-specific concepts (Law 007)

### Hard Constraints
- Themes never modify semantics or paginate (Ch. 11 rule 2; Ch. 8 Engine 3 "Must Never")
- Computed styles are immutable once resolved — Layout Engine only reads them (Ch. 11 rule 4)
- A theme swap must preserve every word and semantic structure while changing the book's visual identity (Ch. 11 "Theme Philosophy")

### Definition of Done
- [ ] Applying two different built-in themes to the same manuscript produces visually distinct output with byte-identical underlying AST
- [ ] Every V1 block type has a resolvable style in every built-in theme (no "falls through to nothing")

---

## Phase 7 — Layout Engine

**Goal:** Decide relationships and flow — "how does content flow," not pixel placement (Ch. 12).

### Deliverables
- Declarative layout rules: start chapters on right-hand page, keep heading with next paragraph, keep captions with figures, avoid widows/orphans, keep lists together, avoid unnecessary table splits (Ch. 12 "Layout Rules")
- Image/table/footnote placement logic operating on Computed Styles, not raw semantics

### Hard Constraints
- Never changes manuscript content or semantic meaning (Ch. 12 rule 2; §4.7)
- Output must be deterministic: same manuscript + theme + assets + export profile → same layout every time (Ch. 12 "Deterministic Layout")

### Definition of Done
- [ ] Compiling the same project twice produces identical layout output (automate this as a CI check, not a one-time manual test)
- [ ] Each layout rule has an isolated test (e.g., a fixture that would orphan a heading, verified fixed)

---

## Phase 8 — Pagination Engine

**Goal:** Answer "where do pages begin and end," strictly downstream of Layout.

### Deliverables
- Page break computation, blank page insertion, recto/verso handling, widow/orphan resolution, chapter-start placement, running page sequence (Ch. 8 Engine 6)

### Hard Constraints
- Never modifies manuscript, styles, or themes (Ch. 8 Engine 6 "Must Never")

### Definition of Done
- [ ] Pagination output references AST node IDs for placement, never mutates them
- [ ] Recto/verso and blank-page rules verified against a project with an odd number of chapters (forces a blank-page case)

---

## Phase 9 — Rendering Engine

**Goal:** Translate paginated layout into Typst (or chosen backend) instructions, with zero Typst leakage upstream.

### Deliverables
- A translation layer from internal layout/pagination representation → Typst source/instructions
- Deterministic-output guarantee at this stage too

### Hard Constraints
- No subsystem outside this engine may depend on Typst-specific data structures (Law 007) — this is the architectural chokepoint that makes future renderer swaps possible
- Never performs semantic analysis (Ch. 8 Engine "Must Never")

### Definition of Done
- [ ] Grep-level check: no Typst import/reference exists outside this engine's module
- [ ] Same paginated input compiled twice via Typst yields byte-identical PDF bytes (or documented, justified exceptions e.g. embedded timestamps)

---

## Phase 10 — Export Engine

**Goal:** Produce distributable artifacts without touching project state.

### Deliverables
- Print PDF, Digital PDF, EPUB exporters (V1 scope, Ch. 8 Engine 9)
- Export profile handling, metadata embedding, asset packaging

### Hard Constraints
- Exporters are pure functions of project state — exporting never mutates the project (Law 006)

### Definition of Done
- [ ] Exporting to all three V1 formats does not change the project's saved hash
- [ ] A generated PDF/EPUB can be deleted and regenerated identically from the project alone

---

## Phase 11 — Preview Engine

**Goal:** Fast, close-enough visualization during editing — explicitly *not* the authoritative output.

### Deliverables
- Incremental/live preview hooked to Document Service events (not polling)
- Zoom, page navigation, render caching

### Hard Constraints
- Never treated as, or substituted for, final rendering; never modifies project data (Ch. 8 Engine 7 "Must Never")

### Definition of Done
- [ ] Preview updates incrementally from a single-block edit without a full re-layout/re-render pass
- [ ] Preview output and final Export output are visually consistent for a fixed test project (spot-check, not byte-identical — different performance/fidelity tradeoffs are expected)

---

## Phase 12 — Project Engine (lifecycle)

**Goal:** Own everything outside the manuscript itself — open/save/autosave/backups/recovery — so the editor doesn't accumulate this complexity.

### Deliverables
- Open/save/autosave, version-compatibility migration, asset management, history, backups, recovery (Ch. 8 Engine 10)

### Definition of Done
- [ ] Simulated crash mid-edit → recovery restores to last autosave with no corruption
- [ ] Opening a project saved by an older format version triggers a documented migration path, not a silent failure

---

## Phase 13 — User Interface

**Goal:** Build last, and build thin. The UI issues commands and renders state; it owns no business logic.

### Deliverables
- Editing surface that only ever calls `DocumentService.execute(command)` for mutations
- Subscribes to Document Service events for updates rather than holding independent state
- Theme/layout/preview panels wired to their respective engines' read-only outputs

### Hard Constraints
- UI SHALL NOT contain business logic, manipulate rendering, or modify layout directly (§4.6 Layer 1)

### Definition of Done
- [ ] Code-level audit: no direct AST mutation call sites exist inside UI code — every mutation traces to a `Command`
- [ ] UI can be deleted and re-implemented (e.g., swap desktop shell for a different one) without touching any engine or the Document Service

---

## Standing Cross-Cutting Rules (apply to every phase)

Pulled directly from §4.11 "Architectural Laws" — treat this as a pre-merge checklist for *any* PR touching this system, regardless of phase:

| # | Rule | Check before merging |
|---|------|----------------------|
| 1 | AST is the only canonical manuscript representation | No new subsystem keeps its own document copy |
| 2 | Importers normalize, don't preserve poor structure | New importer paths infer semantics, don't dump raw formatting |
| 3 | Themes never alter meaning | Theme changes leave AST hash unchanged |
| 4 | Layout never alters semantics | Layout changes leave AST hash unchanged |
| 5 | Renderers never alter the project | Render step is read-only on project state |
| 6 | Exporters are pure | Export step is read-only on project state |
| 7 | Infrastructure stays replaceable | No Typst-specific (or other infra-specific) types leak past their owning engine |
| 8 | Every feature integrates through the AST | No direct feature-to-feature calls bypassing AST/Document Service |
| 9 | The project is the unit of work | New features attach to Project, not floating outside it |
| 10 | Automation over manual page design, unless there's a compelling publishing need | New manual-override features require documented justification |

Any violation of the above requires an Architecture Decision Record before merging (§4.1) — an agent should treat "I need to break rule X" as a stop-and-flag condition, not a judgment call to make silently.

---

Good addition — the original doc just lists the element names without defining what each actually *is*, which leaves an agent guessing at node semantics. Here's the explicit breakdown, then I'll fold it into the plan.

## Front Matter

Everything that precedes the body; establishes the book's identity and context before the reader gets to content.

| Element               | Definition                                                   |
| --------------------- | ------------------------------------------------------------ |
| **Half Title**        | A page showing only the book's main title (no subtitle, author, or publisher). Traditionally the very first printed page. |
| **Title Page**        | Full bibliographic identification: title, subtitle, author(s), publisher. The formal "this book is..." statement. |
| **Copyright**         | Legal notice: copyright holder, year, ISBN, edition, printing history, rights statement. Usually the reverse of the title page. |
| **Dedication**        | A short personal note ("For my mother..."). Not a semantic list — freeform text, but its own distinct type. |
| **Epigraph**          | A quotation (from another work) placed before the text begins, setting tone or theme. Distinct from a `Quote` block used in the Body — this one has no argumentative role, it's atmospheric. |
| **Foreword**          | Written by someone *other than the author* (an endorser/authority), commenting on the book. |
| **Preface**           | Written *by the author*, about the book's origin, purpose, or process. |
| **Acknowledgements**  | Thanks to people/institutions who supported the work.        |
| **Table of Contents** | A generated navigational structure — this is the one Front Matter element that isn't authored, it's *derived* from the Body's chapter/section hierarchy at compile time. |
| **Introduction**      | Substantive lead-in content, written by the author, that orients the reader to the subject matter itself (as opposed to Preface, which is about the book as an object). |

## Body

The primary content — this is where the manuscript's actual argument, story, or instruction lives.

| Element               | Definition                                                   |
| --------------------- | ------------------------------------------------------------ |
| **Part** *(optional)* | A top-level grouping of multiple chapters under a shared theme (e.g., "Part I: Foundations"). Optional because short books skip this level entirely. |
| **Chapter**           | The primary content-division unit. Has a title and an ordered sequence of Sections and/or Content Blocks. |
| **Section**           | A sub-division within a Chapter (may itself nest further, depending on how deep the doc wants heading hierarchy to go). |
| **Content Block**     | The leaf-level semantic unit doing the actual "writing" — this is where `Paragraph`, `Quote`, `List`, `Image`, `Table`, `CodeBlock`, `Callout`, `Poetry`, `Scripture`, `Footnote`, `HorizontalDivider` (the Ch. 6 block types) actually live. |

Nesting: `Body → Part(optional) → Chapter → Section(optional) → Content Block`

## Back Matter

Supplementary material that supports or extends the Body but isn't part of the core argument/narrative.

| Element              | Definition                                                   |
| -------------------- | ------------------------------------------------------------ |
| **Appendix**         | Supplementary material too detailed or tangential for the Body but useful as reference (raw data, extended proofs, source documents). |
| **Bibliography**     | A list of *works consulted* by the author, generally, not necessarily all cited inline. |
| **References**       | A list of works *specifically cited* in the text (narrower than Bibliography — distinguishing these two matters for academic output, per Samuel's note that his own thesis work already needs to track this distinction carefully). |
| **Endnotes**         | Numbered notes collected at the end of the book/chapter rather than as footnotes on the page — same semantic role as a `Footnote` block, different placement strategy (this is a **rendering/layout decision**, so the AST should probably store these as `Footnote` nodes with a placement *preference*, not a separate node type — worth flagging as a design question). |
| **Glossary**         | Term-definition pairs for specialized vocabulary used in the book. |
| **Index**            | A generated (not authored) alphabetical list of terms/topics mapped to their locations — like the Table of Contents, this is *derived*, not written, and depends on `IndexMarker` inline elements placed in the Body. |
| **About the Author** | Short biographical note.                                     |
| **Other Books**      | Promotional listing of the author's/publisher's other titles. |
| **Colophon**         | Production notes — typefaces used, printer, paper stock, sometimes printing date/run. A publishing-tradition artifact, largely cosmetic but semantically distinct from Copyright. |

Two things worth flagging back to you as open design questions (not just definitions):

1. **Endnotes vs. Footnotes** — these are the same semantic content with different placement, which argues for one `Footnote` node type with a placement preference rather than two node types, per the Layout Engine "relationships not pixels" principle.
2. **TOC and Index are \*generated\*, not authored** — worth stating explicitly in the AST section, since everything else in Front/Back Matter is author-written but these two are compile-time derived from the Body.

Want me to insert this as an expanded subsection under Phase 1 in the plan document, including the nesting rule and the two open questions as flagged decisions?
