"""
Visual Regression & AST Verification Test Suite
"""

import os
import pytest
from legacyryta.models.ast import BookAST, Chapter, Metadata, StyleConfig
from legacyryta.print_engine.typst_ast import TypstDocument, TypstHeading, TypstParagraph, escape_typst_literal
from legacyryta.print_engine.typst_builder import build_typst_markup
from legacyryta.paths import get_user_data_dir

def test_typst_literal_escaping():
    raw_input = 'Special characters: #hashtag [bracket] $100 "quoted" \\ backslash'
    escaped = escape_typst_literal(raw_input)
    assert "\\#" in escaped
    assert "\\[" in escaped
    assert "\\]" in escaped
    assert "\\$" in escaped
    assert '\\"' in escaped
    assert "\\\\" in escaped

def test_typst_node_tree():
    doc = TypstDocument()
    doc.add_heading(1, "Chapter 1: The Beginning", label="ch-1")
    doc.add_raw("#v(10pt)")
    doc.add_pagebreak(weak=True)
    rendered = doc.render()
    assert "= Chapter 1: The Beginning <ch-1>" in rendered
    assert "#pagebreak(weak: true)" in rendered

def test_ast_to_typst_markup():
    ast = BookAST(
        metadata=Metadata(title="Test Book", author="Test Author"),
        styling=StyleConfig(preset="classic", paper_size="6x9"),
        chapters=[
            Chapter(title="Introduction", section_type="chapter", content="Hello World")
        ]
    )
    markup = build_typst_markup(ast)
    assert 'title: "Test Book"' in markup
    assert 'author: "Test Author"' in markup

def test_user_data_paths():
    data_dir = get_user_data_dir()
    assert data_dir.exists()
