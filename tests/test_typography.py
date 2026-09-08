import pytest
from legacyryta.parser.typography import polish_typography_text, polish_ast_typography
from legacyryta.models.ast import BookAST, Chapter, Metadata, StyleConfig, Paragraph, Heading, Quote

def test_smart_double_quotes():
    raw = '"This is a quote," said John. "Indeed!"'
    expected = '“This is a quote,” said John. “Indeed!”'
    assert polish_typography_text(raw) == expected

def test_smart_single_quotes_and_contractions():
    raw = "Don't tell me it's 'impossible' in the '80s."
    expected = "Don’t tell me it’s ‘impossible’ in the ’80s."
    assert polish_typography_text(raw) == expected

def test_em_dashes_and_en_dashes():
    raw = "Wait---what happened? She said--with hesitation--that pages 10-25 were missing."
    expected = "Wait—what happened? She said—with hesitation—that pages 10–25 were missing."
    assert polish_typography_text(raw) == expected

def test_ellipses():
    raw = "Thinking... or maybe not. . ."
    expected = "Thinking… or maybe not…"
    assert polish_typography_text(raw) == expected

def test_ast_typography_cleanup():
    ast = BookAST(
        metadata=Metadata(title='"The Great Adventure"', author="John Doe"),
        styling=StyleConfig(),
        chapters=[
            Chapter(
                title='Chapter 1: "The Beginning"',
                section_type="chapter",
                blocks=[
                    Paragraph(text="It's true... we didn't know."),
                    Quote(text='"Live free or die."', author="A wise person")
                ]
            )
        ]
    )
    cleaned = polish_ast_typography(ast)
    assert cleaned.metadata.title == "“The Great Adventure”"
    assert cleaned.chapters[0].title == "Chapter 1: “The Beginning”"
    assert cleaned.chapters[0].blocks[0].text == "It’s true… we didn’t know."
    assert cleaned.chapters[0].blocks[1].text == "“Live free or die.”"

def test_polish_typography_endpoint():
    from legacyryta.gui.server import polish_typography_endpoint

    ast_payload = BookAST(
        metadata=Metadata(title='"My Book"', author="Alice"),
        styling=StyleConfig(preset="classic", paper_size="6x9"),
        chapters=[
            Chapter(
                title="Intro",
                section_type="chapter",
                blocks=[Paragraph(text="It's a start---right?")]
            )
        ],
        toc=[]
    )
    res = polish_typography_endpoint(ast_payload)
    assert res["status"] == "success"
    assert res["ast"].metadata.title == "“My Book”"
    assert res["ast"].chapters[0].blocks[0].text == "It’s a start—right?"

def test_typst_orphan_widow_hyphenation_compilation():
    import tempfile
    import os
    from legacyryta.print_engine.typst_builder import compile_pdf

    ast = BookAST(
        metadata=Metadata(title="Typography Test", author="Tester"),
        styling=StyleConfig(
            preset="classic",
            paper_size="6x9",
            widow_prevention=True,
            orphan_prevention=True,
            widows_cost=80,
            orphans_cost=80,
            hyphenate=True,
            hyphenate_lang="en"
        ),
        chapters=[
            Chapter(
                title="Chapter 1",
                section_type="chapter",
                blocks=[Paragraph(text="A test paragraph ensuring compilation succeeds with custom costs.")]
            )
        ],
        toc=[]
    )
    with tempfile.TemporaryDirectory() as tmp_dir:
        pdf_path = os.path.join(tmp_dir, "test.pdf")
        compile_pdf(ast, pdf_path, target="ecopy")
        assert os.path.exists(pdf_path)
        assert os.path.getsize(pdf_path) > 1000


