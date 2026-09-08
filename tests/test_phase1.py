import os
import tempfile
import zipfile
from legacyryta.models.ast import (
    BookAST, Chapter, Paragraph, StoryBible, CharacterEntry, LocationEntry, PlotThreadEntry
)
from legacyryta.print_engine.typst_builder import build_typst_markup
from legacyryta.epub_engine.epub_builder import compile_epub
from legacyryta.preflight.pod_validator import validate_ast_preflight

def test_story_bible_ast_persistence():
    """Verify Story Bible structures persist cleanly in BookAST JSON serialization."""
    ast = BookAST()
    ast.metadata.title = "The Chronicles of Ryta"
    
    char = CharacterEntry(
        id="char-1",
        name="Aria Vance",
        role="Protagonist",
        description="A skilled typographer turned detective.",
        notes="Carries an antique pica ruler."
    )
    loc = LocationEntry(
        id="loc-1",
        name="The Old Archive",
        description="Musty library containing forgotten manuscripts."
    )
    plot = PlotThreadEntry(
        id="plot-1",
        title="The Mystery of the Missing Ligature",
        description="Find who stole the Golden Ampersand.",
        status="active"
    )
    
    ast.story_bible.characters.append(char)
    ast.story_bible.locations.append(loc)
    ast.story_bible.plot_threads.append(plot)
    ast.story_bible.scratchpad = "# World Notes\nMagic is tied to punctuation."
    
    # Test JSON round-trip
    dumped = ast.model_dump_json()
    loaded = BookAST.model_validate_json(dumped)
    
    assert len(loaded.story_bible.characters) == 1
    assert loaded.story_bible.characters[0].name == "Aria Vance"
    assert loaded.story_bible.characters[0].role == "Protagonist"
    assert len(loaded.story_bible.locations) == 1
    assert loaded.story_bible.locations[0].name == "The Old Archive"
    assert len(loaded.story_bible.plot_threads) == 1
    assert loaded.story_bible.plot_threads[0].status == "active"
    assert "Magic is tied" in loaded.story_bible.scratchpad

def test_chapter_heading_image_typst_rendering():
    """Verify chapter heading art compiles into Typst document with image inclusion."""
    ast = BookAST()
    ast.metadata.title = "Artful Chapter Test"
    
    # Fake PNG header in base64
    fake_png_b64 = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    ch = Chapter(
        title="Prologue",
        heading_image=fake_png_b64,
        blocks=[Paragraph(text="Once upon a time in a printed universe.")]
    )
    ast.chapters.append(ch)
    
    typst_code = build_typst_markup(ast)
    assert "#let chapter-header(title, subtitle, num, style-name, header-img: none)" in typst_code
    assert 'header-img: image(' in typst_code
    assert 'Prologue' in typst_code

def test_chapter_heading_image_epub_packaging():
    """Verify chapter heading art is embedded into EPUB zip archive and manifest."""
    ast = BookAST()
    ast.metadata.title = "Artful EPUB Test"
    
    fake_png_b64 = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    ch = Chapter(
        title="Arrival",
        heading_image=fake_png_b64,
        blocks=[Paragraph(text="They arrived at dawn.")]
    )
    ast.chapters.append(ch)
    
    with tempfile.NamedTemporaryFile(suffix=".epub", delete=False) as f:
        temp_path = f.name
        
    try:
        compile_epub(ast, temp_path)
        with zipfile.ZipFile(temp_path, 'r') as zf:
            namelist = zf.namelist()
            assert "OEBPS/images/heading_1.png" in namelist
            
            # Verify chapter_1.xhtml references the heading image
            ch1_xhtml = zf.read("OEBPS/chapter_1.xhtml").decode("utf-8")
            assert '<div class="chapter-heading-image"><img src="images/heading_1.png" alt="Chapter Art" /></div>' in ch1_xhtml
            
            # Verify content.opf manifest
            opf = zf.read("OEBPS/content.opf").decode("utf-8")
            assert 'id="heading_img_1"' in opf
            assert 'href="images/heading_1.png"' in opf
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

def test_pod_validator_advanced_typography_audit():
    """Verify preflight audit flags straight quotes, double hyphens, ellipses, and empty chapters."""
    ast = BookAST()
    ast.metadata.title = "The Unpolished Manuscript"
    ast.metadata.isbn_print = "9781234567890"
    
    # Chapter 1 with unpolished typography
    ch1 = Chapter(
        title="Chapter 1",
        blocks=[
            Paragraph(text='He said, "It\'s a trap!" and ran--fast...'),
            Paragraph(text="") # Blank paragraph
        ]
    )
    # Chapter 2 empty
    ch2 = Chapter(
        title="Chapter 2",
        blocks=[]
    )
    ast.chapters = [ch1, ch2]
    
    report = validate_ast_preflight(ast)
    
    assert report["has_typography_issues"] is True
    assert report["typography"]["has_issues"] is True
    assert report["typography"]["straight_quotes"] >= 3 # " ' "
    assert report["typography"]["double_hyphens"] >= 1 # --
    assert report["typography"]["triple_dots"] >= 1 # ...
    assert report["typography"]["empty_chapters"] == 1
    
    # Check warning presence
    warning_codes = [w["code"] for w in report["warnings"]]
    assert "TYPOGRAPHY_UNPOLISHED" in warning_codes
    assert "EMPTY_CHAPTERS" in warning_codes
