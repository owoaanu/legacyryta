"""Unit tests for Phase 4: Reader Simulation, Reading Analytics & RTL Global Typesetting."""
import os
import tempfile
import zipfile
import pytest
from legacyryta.models.ast import BookAST, Chapter, Paragraph, StyleConfig
from legacyryta.analytics.reading_stats import (
    count_syllables,
    compute_flesch_reading_ease,
    compute_flesch_kincaid_grade,
    extract_dialogue_and_narrative,
    analyze_manuscript_reading_stats
)
from legacyryta.gui.server import reading_stats_endpoint
from legacyryta.print_engine.typst_builder import build_typst_markup
from legacyryta.epub_engine.epub_builder import compile_epub

def test_count_syllables():
    """Verify phonetic syllable counting heuristic."""
    assert count_syllables("the") == 1
    assert count_syllables("game") == 1  # silent e
    assert count_syllables("wanted") == 2
    assert count_syllables("walked") == 1
    assert count_syllables("publishing") == 3
    assert count_syllables("typography") == 4
    assert count_syllables("realism") == 3

def test_flesch_formulas():
    """Verify Flesch Reading Ease and Grade Level calculations."""
    # 100 words, 5 sentences (20 words/sentence), 150 syllables (1.5 syl/word)
    # Ease = 206.835 - (1.015 * 20) - (84.6 * 1.5) = 206.835 - 20.3 - 126.9 = 59.6
    # Grade = (0.39 * 20) + (11.8 * 1.5) - 15.59 = 7.8 + 17.7 - 15.59 = 9.9
    ease = compute_flesch_reading_ease(100, 5, 150)
    grade = compute_flesch_kincaid_grade(100, 5, 150)
    assert 59.0 <= ease <= 60.0
    assert 9.5 <= grade <= 10.2

def test_dialogue_narrative_extraction():
    """Verify accurate extraction and word tally of dialogue vs narrative prose."""
    prose = 'Cyrus paused by the fountain. "We need to leave now," he whispered urgently. "The courier has arrived."'
    dialogue_words, narrative_words = extract_dialogue_and_narrative(prose)
    # Dialogue: "We need to leave now" (5) + "The courier has arrived" (4) = 9 words
    assert dialogue_words == 9
    assert narrative_words > 0

def test_analyze_manuscript_reading_stats():
    """Verify complete reading analytics pipeline across a multi-chapter BookAST."""
    ast = BookAST()
    ast.metadata.title = "The Amber Monolith"
    
    ch1 = Chapter(title="The Arrival")
    ch1.blocks.append(Paragraph(text="The dust settled over the forgotten valley. Cyrus shielded his eyes against the midday sun."))
    ch1.blocks.append(Paragraph(text='"There is nothing left here," Talia muttered. Cyrus shook his head in disagreement.'))
    
    ch2 = Chapter(title="The Vault")
    ch2.blocks.append(Paragraph(text="Deep beneath the stone foundation, the ancient runes glowed with an eerie blue radiance."))
    ch2.blocks.append(Paragraph(text='"Look at the carvings," he whispered. "They tell a story of lost stars."'))
    
    ast.chapters.extend([ch1, ch2])
    
    stats = analyze_manuscript_reading_stats(ast)
    assert stats["status"] == "success"
    assert stats["total_words"] > 0
    assert stats["reading_time"]["minutes"] > 0
    assert len(stats["reading_time"]["formatted"]) > 0
    assert 0.0 <= stats["readability"]["flesch_reading_ease"] <= 100.0
    assert stats["readability"]["flesch_kincaid_grade"] >= 0.0
    assert stats["dialogue_narrative"]["dialogue_words"] > 0
    assert stats["dialogue_narrative"]["narrative_words"] > 0
    assert stats["dialogue_narrative"]["dialogue_percent"] + stats["dialogue_narrative"]["narrative_percent"] == 100.0
    assert len(stats["chapters"]) == 2
    assert stats["chapters"][0]["title"] == "The Arrival"
    assert stats["chapters"][1]["title"] == "The Vault"

def test_reading_stats_server_endpoint():
    """Verify FastAPI reading stats endpoint handles AST payload."""
    ast = BookAST()
    ch1 = Chapter(title="Chapter 1")
    ch1.blocks.append(Paragraph(text="Simple text for fast verification."))
    ast.chapters.append(ch1)
    
    resp = reading_stats_endpoint(ast)
    assert resp["status"] == "success"
    assert resp["total_words"] == 5

def test_typst_rtl_direction_compilation():
    """Verify Typst builder emits RTL configuration and Arabic/Hebrew fonts when direction='rtl'."""
    ast = BookAST()
    ast.metadata.title = "كتاب التجربة"
    ast.metadata.author = "المؤلف"
    ast.styling.direction = "rtl"
    
    ch1 = Chapter(title="الفصل الأول")
    ch1.blocks.append(Paragraph(text="هذا نص تجريبي لاختبار التوجيه من اليمين إلى اليسار."))
    ast.chapters.append(ch1)
    
    markup = build_typst_markup(ast)
    assert "dir: rtl" in markup
    assert "Amiri" in markup or "Noto Sans Arabic" in markup

def test_epub_rtl_direction_packaging():
    """Verify EPUB builder emits spine progression direction and dir='rtl' attributes for RTL manuscripts."""
    ast = BookAST()
    ast.metadata.title = "Hebrew and Arabic Test"
    ast.styling.direction = "rtl"
    
    ch1 = Chapter(title="פרק ראשון")
    ch1.blocks.append(Paragraph(text="זהו טקסט לבדיקת כיוון כתיבה מימין לשמאל."))
    ast.chapters.append(ch1)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        epub_path = os.path.join(tmpdir, "test_rtl.epub")
        compile_epub(ast, epub_path)
        assert os.path.exists(epub_path)
        
        with zipfile.ZipFile(epub_path, "r") as z:
            # Check content.opf has page-progression-direction="rtl"
            content_opf = z.read("OEBPS/content.opf").decode("utf-8")
            assert 'page-progression-direction="rtl"' in content_opf
            
            # Check chapter xhtml has dir="rtl"
            chapter_xhtml = z.read("OEBPS/chapter_1.xhtml").decode("utf-8")
            assert 'dir="rtl"' in chapter_xhtml
            
            # Check style.css has direction: rtl
            style_css = z.read("OEBPS/style.css").decode("utf-8")
            assert 'direction: rtl' in style_css
