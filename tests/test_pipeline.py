import os
import tempfile
import pytest
from legacyryta.parser.md_parser import parse_markdown_to_ast
from legacyryta.print_engine.typst_builder import compile_pdf
from legacyryta.epub_engine.epub_builder import compile_epub
from legacyryta.epub_engine.epub_validator import validate_epub
from legacyryta.models.ast import Paragraph, Heading, Quote, Callout, BookList, Comment, Table, Footnote, CodeBlock, PageBreak, SceneBreak

SAMPLE_MANUSCRIPT = """---
title: The Way of Light
subtitle: A Journey Through Faith
author: John Doe
preset: christian
paper_size: 6x9
---

# Chapter 1: The Awakening

This is the first paragraph with *italic* text, **bold** text, and a `code snippet`.

## Subsection: The Path Forward

Here is a subheading within the topic. Let's add a quote:

> "The only true wisdom is in knowing you know nothing."
> -- Socrates

::: callout-note
This is a standard callout box. It should prevent page breaks and look beautiful.
:::

And here is an ordered list:

1. First item
2. Second item
3. Third item
"""

def test_ast_parsing():
    ast = parse_markdown_to_ast(SAMPLE_MANUSCRIPT)
    
    # Metadata assertion
    assert ast.metadata.title == "The Way of Light"
    assert ast.metadata.subtitle == "A Journey Through Faith"
    assert ast.metadata.author == "John Doe"
    
    # Styling assertion
    assert ast.styling.preset == "christian"
    assert ast.styling.paper_size == "6x9"
    
    # Chapters assertions
    assert len(ast.chapters) == 1
    chapter = ast.chapters[0]
    assert chapter.title == "The Awakening"
    
    # Blocks assertions
    blocks = chapter.blocks
    assert len(blocks) >= 7
    
    # Verify types of nodes
    assert isinstance(blocks[0], Paragraph)
    assert "italic" in blocks[0].text
    
    assert isinstance(blocks[1], Heading)
    assert blocks[1].level == 1
    assert blocks[1].text == "Subsection: The Path Forward"
    
    assert isinstance(blocks[2], Paragraph)
    assert "add a quote" in blocks[2].text

    assert isinstance(blocks[3], Quote)
    assert "Socrates" in blocks[3].text
    
    assert isinstance(blocks[4], Callout)
    assert blocks[4].callout_type == "note"
    
    assert isinstance(blocks[5], Paragraph)
    assert "ordered list" in blocks[5].text

    assert isinstance(blocks[6], BookList)
    assert blocks[6].ordered is True
    assert len(blocks[6].items) == 3

def test_typst_pdf_compilation():
    ast = parse_markdown_to_ast(SAMPLE_MANUSCRIPT)
    
    # Create temp files for PDF
    with tempfile.TemporaryDirectory() as tmpdir:
        pdf_path_print = os.path.join(tmpdir, "test_output_print.pdf")
        pdf_path_ecopy = os.path.join(tmpdir, "test_output_ecopy.pdf")
        
        # Compile print target (PDF/X-1a)
        compile_pdf(ast, pdf_path_print, target="print")
        assert os.path.exists(pdf_path_print)
        assert os.path.getsize(pdf_path_print) > 0
        
        # Compile ecopy target
        compile_pdf(ast, pdf_path_ecopy, target="ecopy")
        assert os.path.exists(pdf_path_ecopy)
        assert os.path.getsize(pdf_path_ecopy) > 0

def test_epub_compilation():
    ast = parse_markdown_to_ast(SAMPLE_MANUSCRIPT)
    
    # Create temp file for EPUB
    with tempfile.TemporaryDirectory() as tmpdir:
        epub_path = os.path.join(tmpdir, "test_output.epub")
        
        # Compile
        compile_epub(ast, epub_path)
        
        # Verify output exists and is not empty
        assert os.path.exists(epub_path)
        assert os.path.getsize(epub_path) > 0
        
        # Validate EPUB package
        is_valid, errors = validate_epub(epub_path)
        assert is_valid is True, f"EPUB validation failed with errors: {errors}"

def test_docx_parsing():
    from docx import Document
    from legacyryta.parser.docx_parser import parse_docx_to_ast
    
    with tempfile.TemporaryDirectory() as tmpdir:
        docx_path = os.path.join(tmpdir, "test_manuscript.docx")
        
        # Build DOCX document
        doc = Document()
        doc.core_properties.title = "A Confidence Journey"
        doc.core_properties.author = "Samuel"
        
        # Add Chapter heading
        doc.add_paragraph("Chapter 1: The Beginning", style="Heading 1")
        doc.add_paragraph("A Subtitle text", style="Subtitle")
        
        # Add normal paragraph
        p3 = doc.add_paragraph()
        p3.add_run("This is a normal paragraph with ")
        r_bold = p3.add_run("bold")
        r_bold.bold = True
        p3.add_run(" and ")
        r_italic = p3.add_run("italic")
        r_italic.italic = True
        p3.add_run(" words.")
        
        # Add list items
        doc.add_paragraph("First item", style="List Bullet")
        doc.add_paragraph("Second item", style="List Bullet")
        
        # Add quote
        doc.add_paragraph("To be or not to be", style="Quote")
        
        # Save
        doc.save(docx_path)
        
        # Parse
        ast = parse_docx_to_ast(docx_path)
        
        # Assertions
        assert ast.metadata.title == "A Confidence Journey"
        assert ast.metadata.author == "Samuel"
        assert len(ast.chapters) == 1
        
        ch = ast.chapters[0]
        assert ch.title == "The Beginning"
        assert ch.subtitle == "A Subtitle text"
        
        blocks = ch.blocks
        assert len(blocks) == 3  # Paragraph, BookList, Quote
        assert isinstance(blocks[0], Paragraph)
        assert "<strong>bold</strong>" in blocks[0].text
        assert "<em>italic</em>" in blocks[0].text
        
        assert isinstance(blocks[1], BookList)
        assert blocks[1].ordered is False
        assert len(blocks[1].items) == 2
        assert blocks[1].items[0] == "First item"
        
        assert isinstance(blocks[2], Quote)
        assert "To be or not to be" in blocks[2].text

def test_markdown_comments():
    ms_with_comments = SAMPLE_MANUSCRIPT + "\n\n<!-- secret comment here -->\n"
    ast = parse_markdown_to_ast(ms_with_comments)
    
    # Assert comment is in AST
    ch = ast.chapters[0]
    comments = [b for b in ch.blocks if isinstance(b, Comment)]
    assert len(comments) == 1
    assert comments[0].text == "secret comment here"
    
    # Assert comment is NOT rendered in Typst markup
    from legacyryta.print_engine.typst_builder import build_typst_markup
    typst_code = build_typst_markup(ast, target="print")
    assert "secret comment here" not in typst_code
    
    # Assert comment is NOT rendered in EPUB compilation
    with tempfile.TemporaryDirectory() as tmpdir:
        epub_path = os.path.join(tmpdir, "test_comments.epub")
        compile_epub(ast, epub_path)
        assert os.path.exists(epub_path)
        import zipfile
        with zipfile.ZipFile(epub_path, 'r') as z:
            for name in z.namelist():
                if name.endswith(".xhtml"):
                    xhtml = z.read(name).decode("utf-8")
                    assert "secret comment here" not in xhtml

def test_docx_inline_metadata():
    from docx import Document
    from legacyryta.parser.docx_parser import parse_docx_to_ast
    
    with tempfile.TemporaryDirectory() as tmpdir:
        docx_path = os.path.join(tmpdir, "test_metadata.docx")
        doc = Document()
        
        # Add metadata table (Option A)
        table = doc.add_table(rows=2, cols=2)
        table.rows[0].cells[0].text = "preset"
        table.rows[0].cells[1].text = "modern"
        table.rows[1].cells[0].text = "paper size"
        table.rows[1].cells[1].text = "A5"
        
        # Add content
        doc.add_paragraph("Chapter 1: Setup", style="Heading 1")
        doc.add_paragraph("This is setup text.")
        
        doc.save(docx_path)
        
        # Parse
        ast = parse_docx_to_ast(docx_path)
        
        # Assertions
        assert ast.styling.preset == "modern"
        assert ast.styling.paper_size == "A5"
        assert len(ast.chapters) == 1
        ch = ast.chapters[0]
        # Assert metadata table is removed from content body
        assert len(ch.blocks) == 1
        assert isinstance(ch.blocks[0], Paragraph)
        assert ch.blocks[0].text == "This is setup text."

def test_heading_numbering_stripping_and_formatting():
    ms = """---
title: Numbering Test
author: Tester
heading_numbering_top: words
heading_numbering_sub: arabic
---

# Chapter 1: The Beginning

## 1.1 First Section

### 1.1.1 First Subsection
"""
    ast = parse_markdown_to_ast(ms)
    
    # Assert stripping in AST
    assert len(ast.chapters) == 1
    ch = ast.chapters[0]
    assert ch.title == "The Beginning"
    
    headings = [b for b in ch.blocks if isinstance(b, Heading)]
    assert len(headings) == 2
    assert headings[0].text == "First Section"
    assert headings[1].text == "First Subsection"
    
    # Assert Formatting in EPUB Navigation / Output
    with tempfile.TemporaryDirectory() as tmpdir:
        epub_path = os.path.join(tmpdir, "test_numbering.epub")
        compile_epub(ast, epub_path)
        
        import zipfile
        with zipfile.ZipFile(epub_path, 'r') as z:
            # Check nav
            nav_xhtml = z.read("OEBPS/nav.xhtml").decode("utf-8")
            assert "Chapter One: The Beginning" in nav_xhtml
            
            # Check chapter xhtml for subheadings
            ch_xhtml = z.read("OEBPS/chapter_1.xhtml").decode("utf-8")
            assert "Chapter One: The Beginning" in ch_xhtml
            assert "1.1 First Section" in ch_xhtml
            assert "1.1.1 First Subsection" in ch_xhtml

def test_gui_endpoints():
    import asyncio
    import io
    from fastapi import UploadFile
    from legacyryta.gui.server import get_presets_endpoint as get_presets, export_project, import_project
    from legacyryta.models.ast import BookAST
    
    # 1. Test Presets
    presets = get_presets()
    assert "classic" in presets
    assert presets["classic"]["preset"] == "classic"
    
    # 2. Test Export / Import Round-trip
    ast_dict = {
        "metadata": { "title": "Test Book", "author": "Author", "subtitle": None, "publisher": None, "language": "en", "keywords": [] },
        "styling": { "preset": "classic", "paper_size": "6x9", "margin_top": 0.75, "margin_bottom": 0.75, "margin_left": 0.75, "margin_right": 0.75, "gutter": 0.125, "font_body": "EB Garamond", "font_headings": "EB Garamond", "primary_color": "#000000", "secondary_color": "#555555", "heading_numbering_top": "arabic", "heading_numbering_sub": "none" },
        "chapters": [
            {
                "title": "Chapter 1",
                "subtitle": "",
                "blocks": [
                    { "type": "paragraph", "text": "Hello world" }
                ]
            }
        ],
        "toc": []
    }
    ast_data = BookAST.model_validate(ast_dict)
    
    # Run export
    response = asyncio.run(export_project(ast_data))
    
    # Read bytes from the streaming response iterator
    async def read_streaming_response(resp):
        chunks = []
        async for chunk in resp.body_iterator:
            chunks.append(chunk)
        return b"".join(chunks)
        
    zip_bytes = asyncio.run(read_streaming_response(response))
    assert len(zip_bytes) > 0
    
    # Run import
    mock_file = UploadFile(
        file=io.BytesIO(zip_bytes),
        filename="project.lrproj"
    )
    imported_ast = asyncio.run(import_project(mock_file))
    assert imported_ast["metadata"]["title"] == "Test Book"
    assert imported_ast["chapters"][0]["title"] == "Chapter 1"

def test_markdown_table_parsing():
    ms_table = """---
title: Table Test
---

# Chapter 1: Results

| Header A | Header B |
|---|---|
| Val A1 | Val B1 |
| Val A2 | Val B2 |

"""
    ast = parse_markdown_to_ast(ms_table)
    assert len(ast.chapters) == 1
    blocks = ast.chapters[0].blocks
    assert len(blocks) == 1
    assert isinstance(blocks[0], Table)
    assert blocks[0].headers == ["Header A", "Header B"]
    assert blocks[0].rows == [["Val A1", "Val B1"], ["Val A2", "Val B2"]]

def test_docx_table_parsing():
    from docx import Document
    from legacyryta.parser.docx_parser import parse_docx_to_ast
    
    with tempfile.TemporaryDirectory() as tmpdir:
        docx_path = os.path.join(tmpdir, "test_table_docx.docx")
        doc = Document()
        doc.add_paragraph("Chapter 1: The Table", style="Heading 1")
        
        table = doc.add_table(rows=3, cols=2)
        table.rows[0].cells[0].text = "H1"
        table.rows[0].cells[1].text = "H2"
        table.rows[1].cells[0].text = "R1C1"
        table.rows[1].cells[1].text = "R1C2"
        table.rows[2].cells[0].text = "R2C1"
        table.rows[2].cells[1].text = "R2C2"
        
        doc.save(docx_path)
        
        ast = parse_docx_to_ast(docx_path)
        assert len(ast.chapters) == 1
        blocks = ast.chapters[0].blocks
        assert len(blocks) == 1
        assert isinstance(blocks[0], Table)
        assert blocks[0].headers == ["H1", "H2"]
        assert blocks[0].rows == [["R1C1", "R1C2"], ["R2C1", "R2C2"]]

def test_typst_table_compilation():
    from legacyryta.print_engine.typst_builder import build_typst_markup
    
    table_block = Table(
        headers=["Col A", "Col B"],
        rows=[["Val A", "Val B"]],
        caption="My Table Caption"
    )
    ast = parse_markdown_to_ast("# Chapter 1\n")
    ast.chapters[0].blocks = [table_block]
    
    typst_markup = build_typst_markup(ast, target="print")
    assert "#table" in typst_markup
    assert "columns: 2" in typst_markup
    assert "Col A" in typst_markup
    assert "Val B" in typst_markup
    assert "caption: [My Table Caption]" in typst_markup

def test_toc_and_sections_compilation():
    from legacyryta.models.ast import BookAST, Chapter, Metadata, StyleConfig
    from legacyryta.print_engine.typst_builder import build_typst_markup
    
    ast = BookAST(
        metadata=Metadata(title="Multi Section Book", author="Test Author"),
        styling=StyleConfig(preset="classic"),
        chapters=[
            Chapter(title="Title Page", section_type="title_page", blocks=[]),
            Chapter(title="Table of Contents", section_type="toc", blocks=[]),
            Chapter(title="My Preface", section_type="preface", blocks=[]),
            Chapter(title="First Chapter", section_type="chapter", blocks=[]),
            Chapter(title="Last Appendix", section_type="appendix", blocks=[])
        ],
        toc=[]
    )
    
    typst_markup = build_typst_markup(ast, target="print")
    
    # Verify outline command generated
    assert "#outline" in typst_markup
    assert "Table of Contents" in typst_markup
    
    # Verify numbering switch structure
    assert "#set page(numbering: \"i\")" in typst_markup
    assert "#set page(numbering: \"1\")" in typst_markup
    assert "First Chapter" in typst_markup

def test_html_title_cleaning_in_compilation():
    from legacyryta.models.ast import BookAST, Chapter, Metadata, StyleConfig
    from legacyryta.print_engine.typst_builder import build_typst_markup
    
    ast = BookAST(
        metadata=Metadata(title="HTML Book", author="Test Author"),
        styling=StyleConfig(preset="classic"),
        chapters=[
            Chapter(title="Understanding&nbsp;<div>Self Confidence</div>", section_type="chapter", blocks=[])
        ],
        toc=[]
    )
    
    typst_markup = build_typst_markup(ast, target="print")
    assert "Understanding \\ Self Confidence" in typst_markup
    assert "Understanding Self Confidence" in typst_markup # outline heading has text-only format

def test_custom_toc_levels_and_visibility():
    from legacyryta.models.ast import BookAST, Chapter, Metadata, StyleConfig, TOCItem
    from legacyryta.print_engine.typst_builder import build_typst_markup
    
    ast = BookAST(
        metadata=Metadata(title="Custom TOC Book", author="Test Author"),
        styling=StyleConfig(preset="classic"),
        chapters=[
            Chapter(title="Title Page", section_type="title_page", blocks=[]),
            Chapter(title="First Part", section_type="part", blocks=[]),
            Chapter(title="Second Chapter", section_type="chapter", blocks=[]),
            Chapter(title="Third Section", section_type="chapter", blocks=[]),
        ],
        toc=[
            TOCItem(chapter_index=0, title="Title Page", visible=False, level=1),
            TOCItem(chapter_index=1, title="First Part", visible=True, level=1),
            TOCItem(chapter_index=2, title="Second Chapter", visible=True, level=2),
            TOCItem(chapter_index=3, title="Third Section", visible=False, level=3),
        ]
    )
    
    typst_markup = build_typst_markup(ast, target="print")
    
    # First part: outlined: true, level: 1
    assert "#heading(level: 1, outlined: true)[First Part]" in typst_markup
    # Second chapter: outlined: true, level: 2
    assert "#heading(level: 2, outlined: true)[Second Chapter]" in typst_markup
    # Third section: outlined: false, level: 3
    assert "#heading(level: 3, outlined: false)[Third Section]" in typst_markup


def test_parse_footnotes():
    """Test that Markdown footnotes are parsed into Footnote AST nodes."""
    from legacyryta.parser.md_parser import parse_markdown_to_ast
    md_text = """# Chapter One

This has a footnote[^1].

[^1]: This is the footnote content.
"""
    ast = parse_markdown_to_ast(md_text)
    assert len(ast.chapters) >= 1
    chapter = ast.chapters[0]
    has_footnote = any(
        hasattr(b, 'type') and b.type == 'footnote'
        for b in chapter.blocks
    )
    assert has_footnote, f"Expected a Footnote block, got types: {[b.type for b in chapter.blocks]}"


def test_parse_code_blocks():
    """Test that fenced code blocks are parsed into CodeBlock AST nodes."""
    from legacyryta.parser.md_parser import parse_markdown_to_ast
    md_text = """# Chapter One

Some text.

```python
def hello():
    print("world")
```
"""
    ast = parse_markdown_to_ast(md_text)
    assert len(ast.chapters) >= 1
    chapter = ast.chapters[0]
    code_blocks = [
        b for b in chapter.blocks
        if hasattr(b, 'type') and b.type == 'code_block'
    ]
    assert len(code_blocks) >= 1, f"Expected a CodeBlock, got types: {[b.type for b in chapter.blocks]}"
    assert 'def hello' in code_blocks[0].code
    assert code_blocks[0].language == 'python'


def test_parse_scene_break():
    """Test that horizontal rules are parsed into SceneBreak AST nodes."""
    from legacyryta.parser.md_parser import parse_markdown_to_ast
    md_text = """# Chapter One

Before the break.

---

After the break.
"""
    ast = parse_markdown_to_ast(md_text)
    chapter = ast.chapters[0]
    has_scene_break = any(
        hasattr(b, 'type') and b.type == 'scene_break'
        for b in chapter.blocks
    )
    assert has_scene_break, f"Expected a SceneBreak, got types: {[b.type for b in chapter.blocks]}"


def test_page_break_model():
    """Test that PageBreak can be created and serialized."""
    from legacyryta.models.ast import BookAST, Chapter, PageBreak, Paragraph
    pb = PageBreak()
    assert pb.type == 'page_break'
    ch = Chapter(title='Test', blocks=[Paragraph(text='Hello'), pb, Paragraph(text='World')])
    assert len(ch.blocks) == 3
    assert ch.blocks[1].type == 'page_break'


def test_new_style_config_defaults():
    """Test that new StyleConfig properties have correct defaults."""
    from legacyryta.models.ast import StyleConfig
    s = StyleConfig()
    assert s.line_height == 0.65
    assert s.paragraph_indent == 1.5
    assert s.paragraph_spacing == 0.0
    assert s.text_alignment == 'justify'
    assert s.scene_break_style == 'ornament'
    assert s.scene_break_ornament == '\u2042'
    assert s.chapter_opening_style == 'plain'
    assert s.first_paragraph_style == 'normal'
    assert s.header_content_verso == 'title'
    assert s.header_content_recto == 'chapter'


def test_text_run_model_and_helpers():
    """Test TextRun model creation and html_to_runs, runs_to_html, runs_to_typst helper functions."""
    from legacyryta.models.ast import TextRun, html_to_runs, runs_to_html, runs_to_typst
    
    html_input = "Hello <b>bold</b> and <i>italic</i> and <code>code</code> and <a href=\"https://example.com\">link</a>"
    runs = html_to_runs(html_input)
    
    assert len(runs) >= 7
    bold_runs = [r for r in runs if r.bold]
    assert len(bold_runs) == 1
    assert bold_runs[0].text == "bold"
    
    italic_runs = [r for r in runs if r.italic]
    assert len(italic_runs) == 1
    assert italic_runs[0].text == "italic"
    
    code_runs = [r for r in runs if r.code]
    assert len(code_runs) == 1
    assert code_runs[0].text == "code"
    
    link_runs = [r for r in runs if r.link_url]
    assert len(link_runs) == 1
    assert link_runs[0].link_url == "https://example.com"
    
    html_out = runs_to_html(runs)
    assert "<strong>bold</strong>" in html_out
    assert "<em>italic</em>" in html_out
    assert "<code>code</code>" in html_out
    assert '<a href="https://example.com">link</a>' in html_out
    
    typst_out = runs_to_typst(runs)
    assert "#strong[bold]" in typst_out
    assert "#emph[italic]" in typst_out
    assert "`code`" in typst_out
    assert '#link("https://example.com")[link]' in typst_out


def test_text_run_backward_compatibility():
    """Test automatic model synchronization between text and runs on Paragraph nodes."""
    from legacyryta.models.ast import Paragraph, TextRun
    
    # 1. Initiated with text -> runs auto-populated
    p1 = Paragraph(text="<b>Bold Text</b>")
    assert len(p1.runs) == 1
    assert p1.runs[0].bold is True
    assert p1.runs[0].text == "Bold Text"
    
    # 2. Initiated with runs -> text auto-populated
    p2 = Paragraph(runs=[TextRun(text="Italic Text", italic=True)])
    assert p2.text == "<em>Italic Text</em>"


def test_block_container_model():
    """Test BlockContainer recursive child node capability."""
    from legacyryta.models.ast import BlockContainer, Paragraph, Quote, TextRun
    
    p = Paragraph(text="Nested paragraph", runs=[TextRun(text="Nested paragraph")])
    container = BlockContainer(children=[p])
    q = Quote(text="Quote with children", children=[container])
    
    assert len(q.children) == 1
    assert q.children[0].type == "container"
    assert q.children[0].children[0].text == "Nested paragraph"


def test_runs_to_typst_rendering():
    """Test rendering BookAST with TextRuns in Typst builder."""
    from legacyryta.models.ast import BookAST, Chapter, Paragraph, TextRun
    from legacyryta.print_engine.typst_builder import build_typst_markup
    
    p = Paragraph(runs=[
        TextRun(text="Welcome to "),
        TextRun(text="LegacyRyta", bold=True),
        TextRun(text=" engine!", italic=True)
    ])
    ast = BookAST(chapters=[Chapter(title="Chapter One", blocks=[p])])
    
    markup = build_typst_markup(ast, target="print")
    assert "#strong[LegacyRyta]" in markup
    assert "#emph[ engine!]" in markup


def test_epub_ncx_fallback():
    """Test that toc.ncx fallback is created and linked in content.opf for legacy e-readers."""
    from legacyryta.models.ast import BookAST, Chapter, Metadata, StyleConfig
    from legacyryta.epub_engine.epub_builder import compile_epub
    import zipfile
    
    ast = BookAST(
        metadata=Metadata(title="NCX Test Book", author="Author Name"),
        chapters=[Chapter(title="Chapter 1", section_type="chapter", blocks=[])]
    )
    
    with tempfile.TemporaryDirectory() as tmpdir:
        epub_path = os.path.join(tmpdir, "test_ncx.epub")
        compile_epub(ast, epub_path)
        
        with zipfile.ZipFile(epub_path, "r") as z:
            namelist = z.namelist()
            assert "OEBPS/toc.ncx" in namelist
            
            ncx_content = z.read("OEBPS/toc.ncx").decode("utf-8")
            assert "<ncx" in ncx_content
            assert "NCX Test Book" in ncx_content
            
            opf_content = z.read("OEBPS/content.opf").decode("utf-8")
            assert 'href="toc.ncx"' in opf_content
            assert 'spine toc="ncx"' in opf_content


def test_epub_cover_page_and_image():
    """Test that cover page (cover.xhtml) and OPF cover properties are generated."""
    from legacyryta.models.ast import BookAST, Chapter, Metadata
    from legacyryta.epub_engine.epub_builder import compile_epub
    import zipfile
    
    # Base64 1x1 PNG data URL
    data_url = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    ast = BookAST(
        metadata=Metadata(title="Cover Book", author="Cover Author", cover_image=data_url),
        chapters=[Chapter(title="Chapter 1", section_type="chapter", blocks=[])]
    )
    
    with tempfile.TemporaryDirectory() as tmpdir:
        epub_path = os.path.join(tmpdir, "test_cover.epub")
        compile_epub(ast, epub_path)
        
        with zipfile.ZipFile(epub_path, "r") as z:
            namelist = z.namelist()
            assert "OEBPS/images/cover.png" in namelist
            assert "OEBPS/cover.xhtml" in namelist
            
            cover_xhtml = z.read("OEBPS/cover.xhtml").decode("utf-8")
            assert 'epub:type="cover"' in cover_xhtml
            assert 'role="doc-cover"' in cover_xhtml
            
            opf_content = z.read("OEBPS/content.opf").decode("utf-8")
            assert 'properties="cover-image"' in opf_content
            assert '<meta name="cover" content="cover-image"/>' in opf_content


def test_epub_full_metadata():
    """Test that full Dublin Core metadata tags are emitted in content.opf."""
    from legacyryta.models.ast import BookAST, Chapter, Metadata
    from legacyryta.epub_engine.epub_builder import compile_epub
    import zipfile
    
    ast = BookAST(
        metadata=Metadata(
            title="Metadata Book",
            author="Jane Doe",
            publisher="Acme Publishing",
            rights="All Rights Reserved 2026",
            description="A test description.",
            isbn_ecopy="978-1-23456-789-0",
            keywords=["fiction", "thriller"]
        ),
        chapters=[Chapter(title="Chapter 1", section_type="chapter", blocks=[])]
    )
    
    with tempfile.TemporaryDirectory() as tmpdir:
        epub_path = os.path.join(tmpdir, "test_meta.epub")
        compile_epub(ast, epub_path)
        
        with zipfile.ZipFile(epub_path, "r") as z:
            opf_content = z.read("OEBPS/content.opf").decode("utf-8")
            assert "<dc:publisher>Acme Publishing</dc:publisher>" in opf_content
            assert "<dc:rights>All Rights Reserved 2026</dc:rights>" in opf_content
            assert "<dc:description>A test description.</dc:description>" in opf_content
            assert "<dc:identifier id=\"isbn\">urn:isbn:978-1-23456-789-0</dc:identifier>" in opf_content
            assert "<dc:subject>fiction</dc:subject>" in opf_content
            assert "<dc:subject>thriller</dc:subject>" in opf_content


def test_epub_accessibility_landmarks():
    """Test that epub:type and ARIA doc-* role landmarks are generated correctly."""
    from legacyryta.models.ast import BookAST, Chapter, Metadata
    from legacyryta.epub_engine.epub_builder import compile_epub
    import zipfile
    
    ast = BookAST(
        metadata=Metadata(title="Accessible Book"),
        chapters=[
            Chapter(title="Preface", section_type="preface", blocks=[]),
            Chapter(title="Chapter One", section_type="chapter", blocks=[]),
            Chapter(title="Appendix A", section_type="appendix", blocks=[])
        ]
    )
    
    with tempfile.TemporaryDirectory() as tmpdir:
        epub_path = os.path.join(tmpdir, "test_access.epub")
        compile_epub(ast, epub_path)
        
        with zipfile.ZipFile(epub_path, "r") as z:
            ch1_xhtml = z.read("OEBPS/chapter_1.xhtml").decode("utf-8")
            assert 'epub:type="preface"' in ch1_xhtml
            assert 'role="doc-preface"' in ch1_xhtml
            
            ch2_xhtml = z.read("OEBPS/chapter_2.xhtml").decode("utf-8")
            assert 'epub:type="chapter"' in ch2_xhtml
            assert 'role="doc-chapter"' in ch2_xhtml
            
            ch3_xhtml = z.read("OEBPS/chapter_3.xhtml").decode("utf-8")
            assert 'epub:type="appendix"' in ch3_xhtml
            assert 'role="doc-appendix"' in ch3_xhtml


def test_epub_validator_hardened():
    """Test that validate_epub passes on generated hardened EPUBs."""
    from legacyryta.models.ast import BookAST, Chapter, Metadata
    from legacyryta.epub_engine.epub_builder import compile_epub
    from legacyryta.epub_engine.epub_validator import validate_epub
    
    ast = BookAST(
        metadata=Metadata(title="Valid Book", author="Author"),
        chapters=[Chapter(title="Chapter 1", section_type="chapter", blocks=[])]
    )
    
    with tempfile.TemporaryDirectory() as tmpdir:
        epub_path = os.path.join(tmpdir, "test_valid.epub")
        compile_epub(ast, epub_path)
        
        is_valid, errors = validate_epub(epub_path)
        assert is_valid is True, f"Validation errors: {errors}"


def test_zip_slip_security_prevention():
    """Test that project import rejects malicious archives containing Zip Slip path traversal."""
    pytest = __import__("pytest")
    pytest.importorskip("fastapi")
    
    import asyncio
    import io
    import zipfile
    from fastapi import UploadFile, HTTPException
    from legacyryta.gui.server import import_project
    from legacyryta.paths import get_fonts_dir
    
    # Create malicious ZIP in memory
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("ast.json", '{"metadata":{"title":"Malicious"},"chapters":[]}')
        # Malicious path traversal entry
        zf.writestr("fonts/../../malicious.txt", "exploit")
        
    zip_buffer.seek(0)
    mock_file = UploadFile(file=zip_buffer, filename="malicious.lrproj")
    
    fonts_dir = get_fonts_dir()
    malicious_path = os.path.abspath(os.path.join(fonts_dir, "../../malicious.txt"))
    if os.path.exists(malicious_path):
        os.remove(malicious_path)
        
    try:
        asyncio.run(import_project(mock_file))
    except HTTPException as e:
        assert e.status_code == 400
    finally:
        assert not os.path.exists(malicious_path)


def test_all_20_presets_compilation():
    """Test that all 20 presets in PRESETS build valid EPUB and Typst output without errors."""
    from legacyryta.models.ast import BookAST, Chapter, Paragraph, Metadata, SceneBreak
    from legacyryta.styles.presets import PRESETS
    from legacyryta.epub_engine.epub_builder import compile_epub
    from legacyryta.epub_engine.epub_validator import validate_epub
    from legacyryta.print_engine.typst_builder import build_typst_markup
    
    assert len(PRESETS) >= 20, f"Expected at least 20 presets, found {len(PRESETS)}"
    
    for preset_name, preset_config in PRESETS.items():
        ast = BookAST(
            metadata=Metadata(title=f"Test Book {preset_name}", author="Test Author"),
            styling=preset_config,
            chapters=[
                Chapter(title="Chapter 1", section_type="chapter", blocks=[
                    Paragraph(text="Sample paragraph for preset testing."),
                    SceneBreak()
                ])
            ]
        )
        
        # 1. Test Typst markup generation
        typst_code = build_typst_markup(ast, target="print")
        assert len(typst_code) > 0
        
        # 2. Test EPUB compilation & validation
        with tempfile.TemporaryDirectory() as tmpdir:
            epub_path = os.path.join(tmpdir, f"test_{preset_name}.epub")
            compile_epub(ast, epub_path)
            assert os.path.exists(epub_path)
            
            is_valid, errors = validate_epub(epub_path)
            assert is_valid is True, f"Validation errors for preset '{preset_name}': {errors}"


def test_preflight_validator():
    """Test POD pre-flight compliance validator."""
    from legacyryta.models.ast import BookAST, Chapter, Paragraph, Metadata, StyleConfig
    from legacyryta.preflight.pod_validator import validate_ast_preflight, calculate_min_gutter
    
    assert calculate_min_gutter(100) == 0.125
    assert calculate_min_gutter(450) == 0.375
    
    ast = BookAST(
        metadata=Metadata(title="POD Test", author="Author", isbn_print="978-1-23456-789-0"),
        styling=StyleConfig(paper_size="6x9", gutter=0.125, margin_top=0.75, margin_bottom=0.75),
        chapters=[Chapter(title="Ch 1", blocks=[Paragraph(text="A test paragraph.")])]
    )
    
    report = validate_ast_preflight(ast)
    assert report["is_compliant"] is True
    assert len(report["passed"]) > 0


def test_snapshot_manager():
    """Test manuscript versioning snapshot creation, listing, restore, and diffing."""
    from legacyryta.models.ast import BookAST, Chapter, Paragraph, Metadata
    from legacyryta.versioning.snapshot_manager import SnapshotManager
    
    with tempfile.TemporaryDirectory() as tmpdir:
        storage_file = os.path.join(tmpdir, "test_snaps.json")
        mgr = SnapshotManager(storage_file=storage_file)
        
        ast_v1 = BookAST(metadata=Metadata(title="V1"), chapters=[Chapter(title="C1", blocks=[Paragraph(text="Version 1 text")])])
        snap1 = mgr.create_snapshot(ast_v1, "Version 1")
        
        ast_v2 = BookAST(metadata=Metadata(title="V2"), chapters=[Chapter(title="C1", blocks=[Paragraph(text="Version 2 edited text")])])
        snap2 = mgr.create_snapshot(ast_v2, "Version 2")
        
        snaps = mgr.list_snapshots()
        assert len(snaps) == 2
        
        diff_res = mgr.compare_snapshots(snap1["id"], snap2["id"])
        assert "diff" in diff_res
        
        mgr.delete_snapshot(snap1["id"])
        assert len(mgr.list_snapshots()) == 1


def test_ai_assistant_heuristic_fallback():
    """Test AI assistant heuristic fallback actions."""
    from legacyryta.ai.gemini_assistant import process_ai_assistance
    
    p_res = process_ai_assistance("polish", "This is a very good book.")
    assert "Polished" in p_res["result"] or "good" in p_res["result"]
    
    s_res = process_ai_assistance("summarize", "Chapter one starts on a stormy night in London.")
    assert "Chapter Overview" in s_res["result"] or "stormy" in s_res["result"]
    
    pac_res = process_ai_assistance("pacing", "Short sentence. Another sentence. Quick action.")
    assert "Pacing Evaluation" in pac_res["result"]





