import html
from html.parser import HTMLParser
from typing import Any, List, Literal, Optional, Union
from pydantic import BaseModel, Field, model_validator

class TextRun(BaseModel):
    text: str
    bold: bool = False
    italic: bool = False
    code: bool = False
    underline: bool = False
    strikethrough: bool = False
    superscript: bool = False
    subscript: bool = False
    small_caps: bool = False
    link_url: Optional[str] = None
    footnote_id: Optional[str] = None

class _HTMLToRunsParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.runs: List[TextRun] = []
        self.bold_depth = 0
        self.italic_depth = 0
        self.code_depth = 0
        self.underline_depth = 0
        self.strikethrough_depth = 0
        self.superscript_depth = 0
        self.subscript_depth = 0
        self.small_caps_depth = 0
        self.link_url_stack: List[str] = []
        self.footnote_id_stack: List[str] = []

    def handle_starttag(self, tag: str, attrs: list):
        tag_lower = tag.lower()
        attr_dict = dict(attrs)
        
        if tag_lower in ("b", "strong"):
            self.bold_depth += 1
        elif tag_lower in ("i", "em"):
            self.italic_depth += 1
        elif tag_lower in ("code", "kbd", "tt"):
            self.code_depth += 1
        elif tag_lower in ("u", "ins"):
            self.underline_depth += 1
        elif tag_lower in ("s", "strike", "del"):
            self.strikethrough_depth += 1
        elif tag_lower == "sup":
            self.superscript_depth += 1
            if attr_dict.get("class") == "footnote" or "footnote" in attr_dict.get("class", ""):
                self.footnote_id_stack.append(attr_dict.get("id", ""))
        elif tag_lower == "sub":
            self.subscript_depth += 1
        elif tag_lower in ("smallcap", "sc"):
            self.small_caps_depth += 1
        elif tag_lower == "span":
            style = attr_dict.get("style", "").lower()
            cls = attr_dict.get("class", "").lower()
            if "small-caps" in style or "smallcaps" in cls:
                self.small_caps_depth += 1
        elif tag_lower == "a":
            href = attr_dict.get("href", "")
            self.link_url_stack.append(href)

    def handle_endtag(self, tag: str):
        tag_lower = tag.lower()
        if tag_lower in ("b", "strong") and self.bold_depth > 0:
            self.bold_depth -= 1
        elif tag_lower in ("i", "em") and self.italic_depth > 0:
            self.italic_depth -= 1
        elif tag_lower in ("code", "kbd", "tt") and self.code_depth > 0:
            self.code_depth -= 1
        elif tag_lower in ("u", "ins") and self.underline_depth > 0:
            self.underline_depth -= 1
        elif tag_lower in ("s", "strike", "del") and self.strikethrough_depth > 0:
            self.strikethrough_depth -= 1
        elif tag_lower == "sup" and self.superscript_depth > 0:
            self.superscript_depth -= 1
            if self.footnote_id_stack:
                self.footnote_id_stack.pop()
        elif tag_lower == "sub" and self.subscript_depth > 0:
            self.subscript_depth -= 1
        elif tag_lower in ("smallcap", "sc") and self.small_caps_depth > 0:
            self.small_caps_depth -= 1
        elif tag_lower == "span" and self.small_caps_depth > 0:
            self.small_caps_depth -= 1
        elif tag_lower == "a" and self.link_url_stack:
            self.link_url_stack.pop()

    def handle_data(self, data: str):
        if not data:
            return
        run = TextRun(
            text=data,
            bold=self.bold_depth > 0,
            italic=self.italic_depth > 0,
            code=self.code_depth > 0,
            underline=self.underline_depth > 0,
            strikethrough=self.strikethrough_depth > 0,
            superscript=self.superscript_depth > 0,
            subscript=self.subscript_depth > 0,
            small_caps=self.small_caps_depth > 0,
            link_url=self.link_url_stack[-1] if self.link_url_stack else None,
            footnote_id=self.footnote_id_stack[-1] if self.footnote_id_stack else None,
        )
        self.runs.append(run)

def html_to_runs(html_str: str) -> List[TextRun]:
    if not html_str:
        return []
    if '<' not in html_str and '&' not in html_str:
        return [TextRun(text=html_str)]
    parser = _HTMLToRunsParser()
    parser.feed(html_str)
    return parser.runs

def runs_to_html(runs: List[TextRun]) -> str:
    if not runs:
        return ""
    if len(runs) == 1:
        run = runs[0]
        if not (run.code or run.bold or run.italic or run.underline or run.strikethrough or run.superscript or run.subscript or run.small_caps or run.link_url or run.footnote_id):
            return html.escape(run.text)
    parts = []
    for run in runs:
        res = html.escape(run.text)
        if run.code:
            res = f"<code>{res}</code>"
        if run.bold:
            res = f"<strong>{res}</strong>"
        if run.italic:
            res = f"<em>{res}</em>"
        if run.underline:
            res = f"<u>{res}</u>"
        if run.strikethrough:
            res = f"<del>{res}</del>"
        if run.superscript:
            res = f"<sup>{res}</sup>"
        if run.subscript:
            res = f"<sub>{res}</sub>"
        if run.small_caps:
            res = f'<span style="font-variant: small-caps;">{res}</span>'
        if run.link_url:
            res = f'<a href="{html.escape(run.link_url)}">{res}</a>'
        parts.append(res)
    return "".join(parts)

def escape_typst_text(text: str) -> str:
    specials = ["\\", "#", "*", "_", "`", "<", ">", "@", "$"]
    for ch in specials:
        text = text.replace(ch, "\\" + ch)
    return text

def runs_to_typst(runs: List[TextRun]) -> str:
    if not runs:
        return ""
    if len(runs) == 1:
        run = runs[0]
        if run.code:
            return f"`{run.text}`"
        if not (run.bold or run.italic or run.underline or run.strikethrough or run.superscript or run.subscript or run.small_caps or run.link_url):
            return escape_typst_text(run.text)
    parts = []
    for run in runs:
        if run.code:
            res = f"`{run.text}`"
        else:
            res = escape_typst_text(run.text)
            if run.bold:
                res = f"#strong[{res}]"
            if run.italic:
                res = f"#emph[{res}]"
            if run.underline:
                res = f"#underline[{res}]"
            if run.strikethrough:
                res = f"#strike[{res}]"
            if run.superscript:
                res = f"#super[{res}]"
            if run.subscript:
                res = f"#sub[{res}]"
            if run.small_caps:
                res = f"#smallcaps[{res}]"
            if run.link_url:
                res = f'#link("{run.link_url}")[{res}]'
        parts.append(res)
    return "".join(parts)

def _dict_run_to_html(run_dict: dict) -> str:
    res = html.escape(str(run_dict.get("text", "")))
    if run_dict.get("code"):
        res = f"<code>{res}</code>"
    if run_dict.get("bold"):
        res = f"<strong>{res}</strong>"
    if run_dict.get("italic"):
        res = f"<em>{res}</em>"
    if run_dict.get("underline"):
        res = f"<u>{res}</u>"
    if run_dict.get("strikethrough"):
        res = f"<del>{res}</del>"
    if run_dict.get("superscript"):
        res = f"<sup>{res}</sup>"
    if run_dict.get("subscript"):
        res = f"<sub>{res}</sub>"
    if run_dict.get("small_caps"):
        res = f'<span style="font-variant: small-caps;">{res}</span>'
    if run_dict.get("link_url"):
        res = f'<a href="{html.escape(str(run_dict.get("link_url")))}">{res}</a>'
    return res

def sync_text_and_runs(data: Any) -> Any:
    if isinstance(data, dict):
        text = data.get("text")
        runs = data.get("runs")
        if text is not None:
            data["runs"] = [r.model_dump() for r in html_to_runs(text)]
        elif runs and text is None:
            html_parts = []
            for r in runs:
                if isinstance(r, TextRun):
                    html_parts.append(runs_to_html([r]))
                elif isinstance(r, dict):
                    html_parts.append(_dict_run_to_html(r))
            data["text"] = "".join(html_parts)
    return data

class Metadata(BaseModel):
    title: str = Field(default="Untitled Book")
    subtitle: Optional[str] = None
    author: str = Field(default="Anonymous")
    publisher: Optional[str] = None
    language: str = Field(default="en")
    keywords: List[str] = Field(default_factory=list)
    isbn_print: Optional[str] = None
    isbn_ecopy: Optional[str] = None
    edition: Optional[str] = None
    copyright_year: Optional[str] = None
    copyright_holder: Optional[str] = None
    publisher_logo: Optional[str] = None
    series_name: Optional[str] = None
    series_number: Optional[str] = None
    series_total: Optional[str] = None
    cover_image: Optional[str] = None
    back_cover_image: Optional[str] = None
    description: Optional[str] = None
    rights: Optional[str] = None

class StyleConfig(BaseModel):
    preset: str = Field(default="classic")  # classic, christian, inspirational, modern, academic
    paper_size: str = Field(default="6x9")   # 6x9, 5.5x8.5, A5, A4, etc.
    margin_top: float = Field(default=0.75)  # in inches
    margin_bottom: float = Field(default=0.75)
    margin_left: float = Field(default=0.75)
    margin_right: float = Field(default=0.75)
    gutter: float = Field(default=0.125)     # in inches
    font_body: str = Field(default="EB Garamond")
    font_headings: str = Field(default="EB Garamond")
    font_size_body: float = Field(default=11.0)
    font_size_headings: float = Field(default=20.0)
    font_size_header: float = Field(default=9.0)
    font_size_footer: float = Field(default=10.0)
    font_size_title: float = Field(default=28.0)
    font_size_subtitle: float = Field(default=16.0)
    font_size_author: float = Field(default=16.0)
    font_size_publisher: float = Field(default=12.0)
    font_size_chapter_title: float = Field(default=18.0)
    font_size_chapter_number: float = Field(default=10.0)
    font_size_chapter_subtitle: float = Field(default=11.0)
    primary_color: str = Field(default="#000000")
    secondary_color: str = Field(default="#555555")
    page_numbering_style: str = Field(default="split") # split, all_arabic, all_roman
    page_numbering_front_matter: str = Field(default="roman") # roman, arabic
    page_numbering_body: str = Field(default="arabic") # arabic, roman
    page_numbering_start: int = Field(default=1) # starting number for body
    page_number_position: str = Field(default="bottom_center") # bottom_center, bottom_outside, top_center, top_outside
    heading_numbering_top: str = Field(default="arabic") # none, arabic, roman, words, keep
    heading_numbering_sub: str = Field(default="none")   # none, arabic, keep
    use_dropcap_globally: bool = Field(default=False)
    font_dropcap: str = Field(default="EB Garamond")
    # Typography
    line_height: float = Field(default=0.65)           # em units, Typst leading
    paragraph_indent: float = Field(default=1.5)       # em units, first-line indent
    paragraph_spacing: float = Field(default=0.0)      # pt, block-paragraph spacing mode
    text_alignment: str = Field(default="justify")     # justify, left, right, center
    # Widow & Orphan prevention (FEAT-004)
    widow_prevention: bool = Field(default=True)
    orphan_prevention: bool = Field(default=True)
    widows_cost: int = Field(default=100)              # 0 to 100% penalty
    orphans_cost: int = Field(default=100)             # 0 to 100% penalty
    # Hyphenation & Language (FEAT-016)
    hyphenate: bool = Field(default=True)
    hyphenate_lang: str = Field(default="en")
    # Localization & RTL Global Typesetting (FEAT-018)
    direction: str = Field(default="ltr")  # ltr, rtl
    # Scene breaks
    scene_break_style: str = Field(default="ornament") # blank, asterisks, ornament, line, image
    scene_break_ornament: str = Field(default="\u2042")  # default: ⁂ (asterism)
    # Chapter openings
    chapter_opening_style: str = Field(default="plain") # plain, decorated, rule-above, boxed
    first_paragraph_style: str = Field(default="normal") # normal, dropcap, small-caps-first-line
    # Running headers
    header_content_verso: str = Field(default="title")   # title, author, chapter, none
    header_content_recto: str = Field(default="chapter") # title, author, chapter, none

class Paragraph(BaseModel):
    type: Literal["paragraph"] = "paragraph"
    text: str = ""
    runs: List[TextRun] = Field(default_factory=list)
    align: Optional[str] = None  # left, center, right, justify
    line_height: Optional[float] = None
    use_dropcap: bool = False
    dropcap_chars: int = 1
    small_caps_first_line: bool = False
    no_indent: bool = False

    @model_validator(mode="before")
    @classmethod
    def _sync(cls, data: Any) -> Any:
        return sync_text_and_runs(data)

class Heading(BaseModel):
    type: Literal["heading"] = "heading"
    level: int = Field(ge=1, le=6)
    text: str = ""
    runs: List[TextRun] = Field(default_factory=list)
    align: Optional[str] = None  # left, center, right, justify
    line_height: Optional[float] = None
    include_in_toc: bool = True
    page_break_before: bool = False

    @model_validator(mode="before")
    @classmethod
    def _sync(cls, data: Any) -> Any:
        return sync_text_and_runs(data)

class Quote(BaseModel):
    type: Literal["quote"] = "quote"
    text: str = ""
    runs: List[TextRun] = Field(default_factory=list)
    author: Optional[str] = None
    source_work: Optional[str] = None
    quote_style: str = "classic"  # classic, epigraph, pull_quote, poetry
    children: List["BlockNode"] = Field(default_factory=list)

    @model_validator(mode="before")
    @classmethod
    def _sync(cls, data: Any) -> Any:
        return sync_text_and_runs(data)

class Callout(BaseModel):
    type: Literal["callout"] = "callout"
    callout_type: str = "inherit"  # inherit, note, warning, tip, info, quote, important, caution, sidebar, key_takeaway, definition
    title: Optional[str] = None
    body: str = ""
    accent_color: Optional[str] = None
    icon: Optional[str] = None
    children: List["BlockNode"] = Field(default_factory=list)

class ListItem(BaseModel):
    text: str

class BookList(BaseModel):
    type: Literal["list"] = "list"
    ordered: bool = False
    bullet_style: str = "disc"  # disc, circle, square, dash, arrow, checkmark, decimal, lower_alpha, lower_roman
    tight: bool = True
    items: List[str] = Field(default_factory=list)

class Image(BaseModel):
    type: Literal["image"] = "image"
    src: str = ""
    caption: Optional[str] = None
    alt: Optional[str] = None
    width_mode: str = "inline"  # inline, full_width, full_bleed, spread

class Comment(BaseModel):
    type: Literal["comment"] = "comment"
    text: str = ""
    author: Optional[str] = None
    resolved: bool = False
    timestamp: Optional[str] = None

class SceneBreak(BaseModel):
    type: Literal["scene_break"] = "scene_break"
    ornament: Optional[str] = None  # None = default, or "⁂", "***", "• • •", "⚜", "❦", "❖", "───"
    spacing_top: float = 1.0
    spacing_bottom: float = 1.0

class Table(BaseModel):
    type: Literal["table"] = "table"
    headers: List[str] = Field(default_factory=list)
    rows: List[List[str]] = Field(default_factory=list)
    caption: Optional[str] = None
    stripe_rows: bool = False
    bordered: bool = False

class Footnote(BaseModel):
    type: Literal["footnote"] = "footnote"
    marker: str = "1"                 # "1", "†", "*", etc.
    content: str = ""                 # footnote body text
    runs: List[TextRun] = Field(default_factory=list)

class CodeBlock(BaseModel):
    type: Literal["code_block"] = "code_block"
    language: Optional[str] = None     # "python", "javascript", etc.
    code: str = ""
    caption: Optional[str] = None
    show_line_numbers: bool = False

class PageBreak(BaseModel):
    type: Literal["page_break"] = "page_break"
    break_type: str = "standard"  # standard, even_page, odd_page, column

class BlockContainer(BaseModel):
    type: Literal["container"] = "container"
    children: List["BlockNode"] = Field(default_factory=list)

# A BlockNode represents any top-level block-level element in a chapter
BlockNode = Union[Paragraph, Heading, Quote, Callout, BookList, Image, Comment, SceneBreak, Table, Footnote, CodeBlock, PageBreak, BlockContainer]

Quote.model_rebuild()
Callout.model_rebuild()
BlockContainer.model_rebuild()

class Chapter(BaseModel):
    title: str
    subtitle: Optional[str] = None
    section_type: Literal[
        "half_title", "title_page", "copyright", "dedication", "epigraph", "foreword", "preface", 
        "acknowledgements", "toc", "introduction", "part", "chapter", "appendix", "bibliography", 
        "references", "glossary", "index", "about_author", "other_books", "colophon"
    ] = "chapter"
    author: Optional[str] = None
    heading_image: Optional[str] = None
    use_dropcap: bool = False
    small_caps_first_line: bool = False
    no_indent_first_paragraph: bool = False
    template_id: str = "default"  # references chapter header style
    blocks: List[BlockNode] = Field(default_factory=list)
    align: Optional[str] = None  # left, center, right, justify
    line_height: Optional[float] = None
    synopsis: Optional[str] = ""
    pov_character: Optional[str] = ""
    color_label: Optional[str] = "amber"
    status: Optional[str] = "draft"  # idea, draft, revised, final

class TOCItem(BaseModel):
    chapter_index: int
    title: str
    visible: bool = True
    level: int = 1

class CharacterEntry(BaseModel):
    id: str
    name: str
    role: str = ""
    notes: str = ""
    tags: List[str] = Field(default_factory=list)
    traits: List[str] = Field(default_factory=list)
    image: Optional[str] = None  # base64 or path

class LocationEntry(BaseModel):
    id: str
    name: str
    desc: str = ""
    tags: List[str] = Field(default_factory=list)

class PlotThreadEntry(BaseModel):
    id: str
    title: str
    notes: str = ""
    status: str = "active"  # active, resolved, abandoned

class StoryBible(BaseModel):
    characters: List[CharacterEntry] = Field(default_factory=list)
    locations: List[LocationEntry] = Field(default_factory=list)
    plot_threads: List[PlotThreadEntry] = Field(default_factory=list)
    scratchpad: str = ""

class BookAST(BaseModel):
    metadata: Metadata = Field(default_factory=Metadata)
    styling: StyleConfig = Field(default_factory=StyleConfig)
    chapters: List[Chapter] = Field(default_factory=list)
    toc: List[TOCItem] = Field(default_factory=list)
    story_bible: StoryBible = Field(default_factory=StoryBible)


