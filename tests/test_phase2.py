import pytest
from legacyryta.calculator.print_cost import (
    calculate_spine_width,
    calculate_kdp_cost,
    calculate_ingramspark_cost,
    estimate_book_print_economics
)
from legacyryta.ai.gemini_assistant import (
    process_ai_assistance,
    generate_chapter_outline
)

def test_print_cost_kdp_and_spine_calculations():
    """Verify KDP manufacturing cost and spine width match POD formulas."""
    # 250 pages 6x9 B&W on white paper
    kdp = calculate_kdp_cost(250, interior_type="black_white", paper_type="white", binding="paperback")
    assert kdp["fixed_cost"] == 1.00
    assert kdp["per_page_cost"] == 0.012
    assert kdp["unit_printing_cost"] == 4.00 # 1.00 + 250 * 0.012
    assert kdp["min_list_price_for_profit"] == round(4.00 / 0.60, 2)
    
    # Spine width: 250 * 0.002252 = 0.5630 inches
    spine = calculate_spine_width(250, paper_type="white", binding="paperback")
    assert spine["spine_inches"] == 0.563
    assert spine["spine_mm"] > 14.0

def test_print_cost_cream_paper_and_hardcover():
    """Verify spine width increases for cream paper and hardcover binding."""
    spine_white = calculate_spine_width(300, paper_type="white", binding="paperback")
    spine_cream = calculate_spine_width(300, paper_type="cream", binding="paperback")
    spine_hard = calculate_spine_width(300, paper_type="cream", binding="hardcover")
    
    # Cream is thicker (0.0025 vs 0.002252)
    assert spine_cream["spine_inches"] > spine_white["spine_inches"]
    # Hardcover adds board wrap allowance
    assert spine_hard["spine_inches"] > spine_cream["spine_inches"]

def test_print_economics_royalties():
    """Verify royalty calculations against retail price."""
    econ = estimate_book_print_economics(
        page_count=200,
        retail_price=14.99,
        paper_type="white",
        binding="paperback",
        interior_type="black_white",
        currency="USD"
    )
    # Unit cost = 1.00 + 200 * 0.012 = 3.40
    # KDP Royalty = (0.60 * 14.99) - 3.40 = 8.994 - 3.40 = 5.59
    assert econ["kdp"]["unit_printing_cost"] == 3.40
    assert econ["kdp_estimated_royalty"] == 5.59
    assert econ["ingram_estimated_royalty"] is not None

def test_ai_ten_context_actions():
    """Verify all 10 contextual AI actions operate and return structured payload."""
    story_bible = {
        "characters": [{"name": "Cyrus", "role": "Investigator", "description": "Observant and cynical"}],
        "locations": [{"name": "The Clocktower", "description": "Overlooking the harbor"}],
        "plot_threads": [{"title": "The Cipher", "status": "active"}]
    }
    sample_prose = 'Cyrus walked down the very dark alley. "We don\'t have much time," he said.'
    
    actions = [
        "polish", "summarize", "tone", "pacing", "expand",
        "condense", "rewrite", "continue", "chapter_hook", "dialogue_check"
    ]
    
    for act in actions:
        res = process_ai_assistance(action=act, text=sample_prose, option="Lyrical", story_bible=story_bible)
        assert res["status"] == "success"
        assert res["action"] == act
        assert len(res["result"]) > 0
        assert res["original_text"] == sample_prose

def test_ai_chapter_outline_generation():
    """Verify structured chapter outline generation with premise, genre, and Story Bible."""
    story_bible = {
        "characters": [{"name": "Kaelen", "role": "Cartographer"}]
    }
    outline = generate_chapter_outline(
        premise="A rogue cartographer discovers a hidden island that shifts coordinates with the moon.",
        genre="Fantasy Adventure",
        chapter_count=5,
        story_bible=story_bible
    )
    assert outline["status"] == "success"
    assert len(outline["chapters"]) == 5
    for ch in outline["chapters"]:
        assert "chapter_number" in ch
        assert "title" in ch
        assert "synopsis" in ch
        assert "pov" in ch
        assert "dramatic_question" in ch
