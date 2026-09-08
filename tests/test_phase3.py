"""Unit tests for Phase 3: Author Planning, Corkboard, Series Management, and House Style."""
import pytest
from legacyryta.models.ast import (
    BookAST, Chapter, Paragraph, StoryBible, CharacterEntry, Metadata, StyleConfig
)
from legacyryta.preflight.style_checker import (
    levenshtein_distance,
    audit_house_style,
    unify_house_style_term
)
from legacyryta.gui.server import (
    house_style_audit_endpoint,
    house_style_unify_endpoint,
    UnifyHouseStyleRequest,
    export_preset_endpoint,
    import_preset_endpoint,
    ImportPresetRequest,
    export_series_bible_endpoint,
    import_series_bible_endpoint,
    ImportSeriesBibleRequest
)

def test_levenshtein_distance():
    """Verify Levenshtein distance calculations for proper noun similarity."""
    assert levenshtein_distance("Elena", "Elena") == 0
    assert levenshtein_distance("Elena", "Elana") == 1
    assert levenshtein_distance("Cyrus", "Cyras") == 1
    assert levenshtein_distance("Jonathan", "Jonathon") == 1
    assert levenshtein_distance("Katherine", "Catherine") == 1
    assert levenshtein_distance("Alexander", "Alex") == 5

def test_audit_house_style_proper_noun_variations():
    """Verify house style checker detects proper noun spelling discrepancies."""
    ast = BookAST()
    ast.story_bible.characters.append(CharacterEntry(id="c1", name="Elena Vance", role="Protagonist"))
    
    ch1 = Chapter(title="Chapter 1")
    ch1.blocks.append(Paragraph(text="Elena walked toward the harbor where the ships docked."))
    ch1.blocks.append(Paragraph(text="Later, Elana checked her pocket watch to confirm the time."))
    ch1.blocks.append(Paragraph(text="Elena nodded in agreement."))
    
    ast.chapters.append(ch1)
    
    result = audit_house_style(ast)
    assert result["status"] == "success"
    assert result["has_discrepancies"] is True
    assert len(result["name_issues"]) >= 1
    
    issue = result["name_issues"][0]
    assert issue["type"] == "name_variation"
    assert set([issue["term_a"], issue["term_b"]]) == {"Elena", "Elana"}
    # Elena has 2 counts, Elana has 1, so Elena is preferred
    assert issue["preferred"] == "Elena"
    assert issue["variant"] == "Elana"

def test_audit_house_style_compound_inconsistencies():
    """Verify house style checker catches conflicting hyphenated compounds."""
    ast = BookAST()
    ch1 = Chapter(title="Chapter 1")
    ch1.blocks.append(Paragraph(text="He sent an email right before waving goodbye."))
    ch1.blocks.append(Paragraph(text="She replied to the e-mail with a sweet good-bye."))
    ast.chapters.append(ch1)
    
    result = audit_house_style(ast)
    assert result["status"] == "success"
    assert result["has_discrepancies"] is True
    assert len(result["compound_issues"]) >= 2
    
    compound_types = {issue["term_a"] for issue in result["compound_issues"]}
    assert "email" in compound_types or "e-mail" in compound_types
    assert "goodbye" in compound_types or "good-bye" in compound_types

def test_unify_house_style_term_batch_replacement():
    """Verify 1-click unification replaces variant spelling across the manuscript."""
    ast = BookAST()
    ch1 = Chapter(title="Meeting with Elana")
    ch1.blocks.append(Paragraph(text="She introduced herself: 'I am Elana.'"))
    ch1.blocks.append(Paragraph(text="Elena was already standing nearby."))
    ast.chapters.append(ch1)
    
    updated_ast, count = unify_house_style_term(ast, "Elana", "Elena")
    assert count == 2  # Once in title, once in paragraph
    assert updated_ast.chapters[0].title == "Meeting with Elena"
    assert "I am Elena." in updated_ast.chapters[0].blocks[0].text
    
    # Re-auditing should now find 0 discrepancies
    res = audit_house_style(updated_ast)
    assert len(res["name_issues"]) == 0

def test_corkboard_chapter_metadata_fields():
    """Verify synopsis, pov_character, color_label, and status persist in Chapter AST."""
    ast = BookAST()
    ch = Chapter(
        title="The Whispering Pines",
        synopsis="Cyrus enters the dark woods searching for the hidden waypoint.",
        pov_character="Cyrus",
        color_label="emerald",
        status="revised"
    )
    ch.blocks.append(Paragraph(text="The wind whistled through the ancient trees."))
    ast.chapters.append(ch)
    
    # Round-trip JSON serialization
    raw_json = ast.model_dump_json()
    loaded_ast = BookAST.model_validate_json(raw_json)
    
    loaded_ch = loaded_ast.chapters[0]
    assert loaded_ch.title == "The Whispering Pines"
    assert loaded_ch.synopsis == "Cyrus enters the dark woods searching for the hidden waypoint."
    assert loaded_ch.pov_character == "Cyrus"
    assert loaded_ch.color_label == "emerald"
    assert loaded_ch.status == "revised"

def test_series_metadata_and_bible_sync():
    """Verify multi-part series fields and Series Bible export/import synchronization."""
    ast1 = BookAST()
    ast1.metadata.title = "The Way of Light"
    ast1.metadata.series_name = "The Radiance Cycle"
    ast1.metadata.series_number = "1"
    ast1.metadata.series_total = "3"
    
    char = CharacterEntry(id="c1", name="Kaelen", role="Protagonist", description="Radiant knight.")
    ast1.story_bible.characters.append(char)
    ast1.story_bible.scratchpad = "Magic system notes for the trilogy."
    
    # Export Series Bible
    export_resp = export_series_bible_endpoint(ast1)
    assert export_resp["series_name"] == "The Radiance Cycle"
    assert len(export_resp["story_bible"]["characters"]) == 1
    assert export_resp["story_bible"]["characters"][0]["name"] == "Kaelen"
    
    # Import into Book 2
    ast2 = BookAST()
    ast2.metadata.title = "The Shadow Rising"
    ast2.metadata.series_name = "The Radiance Cycle"
    ast2.metadata.series_number = "2"
    ast2.metadata.series_total = "3"
    
    import_req = ImportSeriesBibleRequest(
        ast=ast2,
        story_bible_data=export_resp["story_bible"]
    )
    import_resp = import_series_bible_endpoint(import_req)
    assert import_resp["status"] == "success"
    
    updated_ast2 = BookAST.model_validate(import_resp["ast"])
    assert len(updated_ast2.story_bible.characters) == 1
    assert updated_ast2.story_bible.characters[0].name == "Kaelen"
    assert updated_ast2.story_bible.scratchpad == "Magic system notes for the trilogy."
    assert updated_ast2.metadata.series_total == "3"

def test_preset_export_and_import_endpoints():
    """Verify style preset export and import as .lrpreset style configurations."""
    # Export 'classic' preset
    exported = export_preset_endpoint("classic")
    assert exported["font_body"] == "EB Garamond"
    assert exported["preset"] == "classic"
    
    # Import custom preset
    custom_style = StyleConfig(
        preset="gothic",
        font_body="Cinzel",
        font_headings="Cinzel",
        font_size_body=11.5,
        margin_top=0.9
    )
    import_req = ImportPresetRequest(
        preset_name="gothic",
        style=custom_style
    )
    import_resp = import_preset_endpoint(import_req)
    assert import_resp["status"] == "success"
    assert import_resp["preset_name"] == "gothic"
    assert import_resp["style"]["font_body"] == "Cinzel"
    
    # Check that exported preset now retrieves newly imported gothic preset
    re_exported = export_preset_endpoint("gothic")
    assert re_exported["preset"] == "gothic"
    assert re_exported["font_body"] == "Cinzel"
