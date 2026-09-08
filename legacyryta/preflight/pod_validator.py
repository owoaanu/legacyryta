"""Print-on-Demand (POD) Pre-Flight Validator Module.

Provides automated compliance auditing for Amazon KDP and IngramSpark POD specifications.
"""
from typing import Dict, Any, List
from legacyryta.models.ast import BookAST

STANDARD_TRIM_SIZES = {
    "5x8": {"width": 5.0, "height": 8.0},
    "5.25x8": {"width": 5.25, "height": 8.0},
    "5.5x8.5": {"width": 5.5, "height": 8.5},
    "6x9": {"width": 6.0, "height": 9.0},
    "7x10": {"width": 7.0, "height": 10.0},
    "8x10": {"width": 8.0, "height": 10.0},
    "8.5x11": {"width": 8.5, "height": 11.0},
    "a5": {"width": 5.83, "height": 8.27},
    "a4": {"width": 8.27, "height": 11.69}
}

def calculate_min_gutter(estimated_pages: int) -> float:
    """Calculates minimum required gutter margin (in inches) based on page count for POD binding."""
    if estimated_pages < 150:
        return 0.125
    elif estimated_pages < 300:
        return 0.25
    elif estimated_pages < 500:
        return 0.375
    elif estimated_pages < 700:
        return 0.50
    else:
        return 0.625

def validate_ast_preflight(ast: BookAST) -> Dict[str, Any]:
    """Audits a BookAST for POD printing compliance and returns structured pre-flight report."""
    issues: List[Dict[str, str]] = []
    warnings: List[Dict[str, str]] = []
    passed: List[str] = []

    style = ast.styling
    meta = ast.metadata

    # 1. Metadata check
    if not meta.title or meta.title.strip() == "Untitled Book":
        warnings.append({
            "code": "META_TITLE_DEFAULT",
            "message": "Manuscript title is set to default 'Untitled Book'. Enter a commercial title before submission."
        })
    else:
        passed.append("Metadata title defined")

    if not meta.isbn_print:
        warnings.append({
            "code": "META_ISBN_MISSING",
            "message": "No print ISBN specified. KDP/IngramSpark requires a 13-digit ISBN for distribution."
        })
    else:
        passed.append(f"Print ISBN defined ({meta.isbn_print})")

    # 2. Trim size check
    paper = style.paper_size.lower().strip()
    if paper in STANDARD_TRIM_SIZES:
        passed.append(f"Standard POD trim size selected ({paper.upper()})")
    else:
        warnings.append({
            "code": "TRIM_CUSTOM",
            "message": f"Custom trim size '{style.paper_size}' selected. Ensure your POD printer supports custom dimensions."
        })

    # 3. Gutter & Margin check
    total_words = sum(len(b.text.split()) for ch in ast.chapters for b in ch.blocks if hasattr(b, 'text'))
    estimated_pages = max(24, int(total_words / 300) + len(ast.chapters) * 2)

    min_gutter = calculate_min_gutter(estimated_pages)
    if style.gutter < min_gutter:
        issues.append({
            "code": "GUTTER_TOO_SMALL",
            "message": f"Gutter margin ({style.gutter}\") is too small for estimated {estimated_pages} pages. Minimum recommended gutter is {min_gutter}\"."
        })
    else:
        passed.append(f"Gutter margin ({style.gutter}\") satisfies page count requirement ({estimated_pages} est. pages)")

    if style.margin_top < 0.5 or style.margin_bottom < 0.5 or style.margin_left < 0.5 or style.margin_right < 0.5:
        issues.append({
            "code": "MARGIN_TOO_SMALL",
            "message": "One or more outer margins are below the 0.5\" minimum safety requirement for POD printing."
        })
    else:
        passed.append("Outer margins satisfy 0.5\" safety threshold")

    # 4. Signature page count check (POD 4-page signature block)
    mod4 = estimated_pages % 4
    if mod4 != 0:
        padding_needed = 4 - mod4
        warnings.append({
            "code": "POD_SIGNATURE_PADDING",
            "message": f"Estimated total pages ({estimated_pages}) is not divisible by 4. The POD printer will automatically add {padding_needed} blank page(s) at the end."
        })
    else:
        passed.append("Page count aligns with 4-page POD printing signature blocks")

    # 5. Image & Asset check
    image_count = sum(1 for ch in ast.chapters for b in ch.blocks if getattr(b, 'type', '') == "image")
    if image_count > 0:
        warnings.append({
            "code": "IMAGE_DPI_CHECK",
            "title": "Embedded Image DPI Verification",
            "message": f"Manuscript contains {image_count} embedded image(s). Ensure all raster images are at least 300 DPI for crisp print quality.",
            "level": "warning",
            "recommendation": "Export high-resolution assets before final print production."
        })

    # 6. Typography & Formatting Audit (FEAT-014)
    straight_double_quotes = 0
    straight_single_quotes = 0
    double_hyphens = 0
    triple_dots = 0
    empty_chapters = []
    excessive_blanks = 0

    for idx, ch in enumerate(ast.chapters):
        ch_title = ch.title or f"Chapter {idx + 1}"
        ch_word_count = 0
        consecutive_blanks = 0
        
        if not ch.blocks:
            empty_chapters.append(ch_title)
            continue

        for block in ch.blocks:
            texts = []
            if hasattr(block, "text") and isinstance(block.text, str):
                texts.append(block.text)
            if hasattr(block, "body") and isinstance(block.body, str):
                texts.append(block.body)
            if hasattr(block, "title") and isinstance(block.title, str):
                texts.append(block.title)

            full_block_text = " ".join(texts).strip()
            if not full_block_text:
                consecutive_blanks += 1
                if consecutive_blanks > 1:
                    excessive_blanks += 1
            else:
                consecutive_blanks = 0
                ch_word_count += len(full_block_text.split())

            for t in texts:
                straight_double_quotes += t.count('"')
                straight_single_quotes += t.count("'")
                double_hyphens += t.count("--")
                triple_dots += t.count("...")

        if ch_word_count == 0:
            empty_chapters.append(ch_title)

    total_straight_quotes = straight_double_quotes + straight_single_quotes
    has_typography_issues = (total_straight_quotes > 0 or double_hyphens > 0 or triple_dots > 0)

    if has_typography_issues:
        warnings.append({
            "code": "TYPOGRAPHY_UNPOLISHED",
            "title": "Unpolished Typography",
            "message": f"Detected {total_straight_quotes} straight quote(s), {double_hyphens} double hyphen(s), and {triple_dots} unencoded ellipsis sequence(s).",
            "level": "warning",
            "recommendation": "Use 1-click 'Fix All Typography' below to automatically normalize quotes, dashes, and ellipses to publishing standards."
        })
    else:
        passed.append("Typography audit: all quotes, dashes, and ellipses follow publishing standards")

    if empty_chapters:
        warnings.append({
            "code": "EMPTY_CHAPTERS",
            "title": "Empty Chapters / Sections",
            "message": f"Found {len(empty_chapters)} section(s) with no body text: {', '.join(empty_chapters[:3])}{'...' if len(empty_chapters) > 3 else ''}.",
            "level": "warning",
            "recommendation": "Write content for empty sections or remove unused sections before publication."
        })

    if excessive_blanks > 0:
        warnings.append({
            "code": "EXCESSIVE_BLANK_PARAGRAPHS",
            "title": "Excessive Empty Paragraphs",
            "message": f"Detected {excessive_blanks} consecutive blank paragraph(s) which may cause uneven vertical gaps in print.",
            "level": "warning",
            "recommendation": "Use scene breaks or paragraph spacing styles rather than blank Enter keys."
        })

    is_compliant = len(issues) == 0

    return {
        "is_compliant": is_compliant,
        "compliant": is_compliant,
        "paper_size": style.paper_size,
        "estimated_pages": estimated_pages,
        "total_words": total_words,
        "min_recommended_gutter": min_gutter,
        "has_typography_issues": has_typography_issues,
        "typography": {
            "straight_quotes": total_straight_quotes,
            "straight_double_quotes": straight_double_quotes,
            "straight_single_quotes": straight_single_quotes,
            "double_hyphens": double_hyphens,
            "triple_dots": triple_dots,
            "empty_chapters": len(empty_chapters),
            "excessive_blanks": excessive_blanks,
            "has_issues": has_typography_issues
        },
        "issues": issues,
        "warnings": warnings,
        "passed": passed
    }
