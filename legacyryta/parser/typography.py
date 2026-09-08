"""LegacyRyta Typography Normalization Engine.

Automates conversion of straight quotes, unformatted hyphens, and ellipses into
professional, print-grade typographical characters (smart quotes, em-dashes,
en-dashes, and unicode ellipses).
"""

import re
from typing import Any
from legacyryta.models.ast import (
    BookAST,
    Paragraph,
    Heading,
    Quote,
    Callout,
    BookList,
    Footnote,
    TextRun,
)

# Regex patterns for typography normalization
RE_EM_DASH_TRIPLE = re.compile(r"---")
RE_EM_DASH_DOUBLE = re.compile(r"(?<=\S)\s*--\s*(?=\S)|(?<=\w)--(?!>)(?=\w)")
RE_SPACED_EN_DASH = re.compile(r"(\s+)–(\s+)")
RE_NUMBER_RANGE_DASH = re.compile(r"(\b\d+)\s*(?:--|-)\s*(\d+\b)")
RE_ELLIPSIS_DOTS = re.compile(r"\.{3}")
RE_ELLIPSIS_SPACED = re.compile(r"\.\s\.\s\.")

# Common contractions / apostrophes at word boundary or interior
RE_APOSTROPHE_CONTRACTION = re.compile(r"(\b\w+)'(\w+\b)")
# Leading apostrophes for years (e.g. '80s) or contractions ('tis, 'cause, 'em)
RE_DECADE_APOSTROPHE = re.compile(r"(^|\s)'(?=\d{2}s?\b)")
RE_COLLOQUIAL_APOSTROPHE = re.compile(r"(^|\s)'(?=(?:tis|cause|em|bout|round|twould|twere)\b)", re.IGNORECASE)

# Closing single quote following punctuation or word
RE_CLOSING_SINGLE_QUOTE = re.compile(r"([a-zA-Z0-9\.\,\!\?])'(?=\s|[,\.!\?;:\)\]\}]|$)")
# Opening single quote following space, bracket, or line start
RE_OPENING_SINGLE_QUOTE = re.compile(r"(^|[\s\(\[\{])'(?=\S)")

# Double quotes
RE_OPENING_DOUBLE_QUOTE = re.compile(r'(^|[\s\(\[\{])"(?=\S)')
RE_CLOSING_DOUBLE_QUOTE = re.compile(r'(\S)"(?=[\s,\.!\?;:\)\]\}]|$)')


def polish_typography_text(text: str) -> str:
    """Transforms straight quotes, hyphens, and dots into smart typographical punctuation.

    Safe for already-curled text (idempotent).
    """
    if not text:
        return text

    # 1. Ellipses
    text = RE_ELLIPSIS_SPACED.sub("…", text)
    text = RE_ELLIPSIS_DOTS.sub("…", text)

    # 2. Number ranges: 1980–1990, 10–25
    text = RE_NUMBER_RANGE_DASH.sub(r"\1–\2", text)

    # 3. Em-dashes: --- or --
    text = RE_EM_DASH_TRIPLE.sub("—", text)
    text = RE_EM_DASH_DOUBLE.sub("—", text)

    # 4. Word-internal apostrophes: don't -> don’t, author's -> author’s
    text = RE_APOSTROPHE_CONTRACTION.sub(r"\1’\2", text)

    # 5. Colloquial / decade leading apostrophes: '80s -> ’80s, 'tis -> ’tis
    text = RE_DECADE_APOSTROPHE.sub(r"\g<1>’", text)
    text = RE_COLLOQUIAL_APOSTROPHE.sub(r"\g<1>’", text)

    # 6. Double quotes: "quote" -> “quote”
    text = RE_OPENING_DOUBLE_QUOTE.sub(r"\g<1>“", text)
    text = RE_CLOSING_DOUBLE_QUOTE.sub(r"\g<1>”", text)
    # Catch any remaining unmatched straight double quotes as closing
    text = text.replace('"', "”")

    # 7. Single quotes
    text = RE_OPENING_SINGLE_QUOTE.sub(r"\g<1>‘", text)
    text = RE_CLOSING_SINGLE_QUOTE.sub(r"\g<1>’", text)
    # Catch remaining straight single quotes as apostrophe / closing
    text = text.replace("'", "’")

    return text


def polish_ast_typography(ast: BookAST) -> BookAST:
    """Recursively walks a BookAST manuscript and polishes typography across all

    textual blocks and metadata fields.
    """
    # 1. Metadata
    if ast.metadata.title:
        ast.metadata.title = polish_typography_text(ast.metadata.title)
    if ast.metadata.subtitle:
        ast.metadata.subtitle = polish_typography_text(ast.metadata.subtitle)
    if ast.metadata.description:
        ast.metadata.description = polish_typography_text(ast.metadata.description)

    # 2. Chapters & Blocks
    for chapter in ast.chapters:
        if chapter.title:
            chapter.title = polish_typography_text(chapter.title)
        if chapter.subtitle:
            chapter.subtitle = polish_typography_text(chapter.subtitle)

        for block in chapter.blocks:
            if isinstance(block, Paragraph):
                block.text = polish_typography_text(block.text)
                if block.runs:
                    for run in block.runs:
                        run.text = polish_typography_text(run.text)
            elif isinstance(block, Heading):
                block.text = polish_typography_text(block.text)
                if block.runs:
                    for run in block.runs:
                        run.text = polish_typography_text(run.text)
            elif isinstance(block, Quote):
                block.text = polish_typography_text(block.text)
                if getattr(block, 'author', None):
                    block.author = polish_typography_text(block.author)
                if getattr(block, 'source_work', None):
                    block.source_work = polish_typography_text(block.source_work)
                if block.runs:
                    for run in block.runs:
                        run.text = polish_typography_text(run.text)
            elif isinstance(block, Callout):
                if block.title:
                    block.title = polish_typography_text(block.title)
                block.text = polish_typography_text(block.text)
                if block.runs:
                    for run in block.runs:
                        run.text = polish_typography_text(run.text)
            elif isinstance(block, BookList):
                block.items = [polish_typography_text(item) for item in block.items]
            elif isinstance(block, Footnote):
                block.content = polish_typography_text(block.content)
                if block.runs:
                    for run in block.runs:
                        run.text = polish_typography_text(run.text)

    # 3. Update TOC titles if present
    for toc_item in ast.toc:
        if toc_item.title:
            toc_item.title = polish_typography_text(toc_item.title)

    return ast
