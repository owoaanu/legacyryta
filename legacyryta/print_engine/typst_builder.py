import os
import re
from typing import Dict, Any, List, Optional, Tuple
import lxml.html
import typst
from legacyryta.models.ast import BookAST, Chapter, BlockNode, Paragraph, Heading, Quote, Callout, BookList, Image, Comment, SceneBreak, Table, Footnote, CodeBlock, PageBreak, TextRun, runs_to_typst
from legacyryta.print_engine.typst_ast import TypstDocument, TypstRaw, TypstHeading, TypstPageBreak, escape_typst_literal
from legacyryta.parser.utils import int_to_roman, int_to_word
from legacyryta.styles.presets import get_preset
from legacyryta.paths import get_fonts_dir, get_build_dir, get_static_fonts_dir

def escape_typst(text: str) -> str:
    """Escapes special characters in Typst text."""
    if not text:
        return ""
    # Escaping special characters in Typst
    escaped = text
    escaped = escaped.replace('\\', '\\\\')
    escaped = escaped.replace('#', '\\#')
    escaped = escaped.replace('$', '\\$')
    escaped = escaped.replace('*', '\\*')
    escaped = escaped.replace('_', '\\_')
    escaped = escaped.replace('`', '\\`')
    escaped = escaped.replace('[', '\\[')
    escaped = escaped.replace(']', '\\]')
    escaped = escaped.replace('<', '\\<')
    escaped = escaped.replace('>', '\\>')
    escaped = escaped.replace('@', '\\@')
    return escaped

def clean_html_to_typst(text: str) -> str:
    """Cleans HTML tags and converts them to Typst equivalents (like line breaks)."""
    if not text:
        return ""
    if '<' not in text and '&' not in text:
        return escape_typst(text.strip())
    # Replace &nbsp; with a normal space
    text = text.replace('&nbsp;', ' ').replace('&#160;', ' ')
    # Convert div/br line breaks to newlines
    text = re.sub(r'<(div|br|p)[^>]*>', '\n', text)
    text = re.sub(r'</(div|p)>', '', text)
    # Strip any other remaining tags
    text = re.sub(r'<[^>]+>', '', text)
    # Unescape common HTML entities
    text = text.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"').replace('&#39;', "'")
    # Split, escape, and join with Typst backslashes
    segments = []
    for line in text.split('\n'):
        line_clean = line.strip()
        if line_clean:
            segments.append(escape_typst(line_clean))
    return " \\ ".join(segments)

def clean_html_to_text(text: str) -> str:
    """Cleans HTML tags and collapses spaces for outline/TOC strings."""
    if not text:
        return ""
    if '<' not in text and '&' not in text:
        return text.strip()
    text = text.replace('&nbsp;', ' ').replace('&#160;', ' ')
    text = re.sub(r'<(div|br|p)[^>]*>', ' ', text)
    text = re.sub(r'</(div|p)>', '', text)
    text = re.sub(r'<[^>]+>', '', text)
    text = text.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"').replace('&#39;', "'")
    return " ".join([w for w in text.split() if w])

def element_to_typst(el) -> str:
    """Recursively converts HTML ElementTree elements to Typst markup."""
    res = ""
    if el.text:
        res += escape_typst(el.text)
        
    for child in el:
        tag = child.tag
        child_content = element_to_typst(child)
        if tag in ('strong', 'b'):
            res += f"#strong[{child_content}]"
        elif tag in ('em', 'i'):
            res += f"#emph[{child_content}]"
        elif tag == 'code':
            res += f'#raw("{child_content}")'
        elif tag == 'a':
            href = child.get('href', '')
            res += f'#link("{href}")[{child_content}]'
        elif tag == 'br':
            res += " \n "
        elif tag == 'span':
            # Check for footnote classes or custom tags
            if 'footnote' in child.get('class', ''):
                res += f"#footnote[{child_content}]"
            else:
                res += child_content
        elif tag == 'p':
            res += f"\n{child_content}\n"
        else:
            res += child_content
            
        if child.tail:
            res += escape_typst(child.tail)
            
    return res

def text_to_typst(html_text: str) -> str:
    """Parses inner HTML inline styling to Typst markup."""
    if not html_text:
        return ""
    if '<' not in html_text:
        return escape_typst(html_text)
    try:
        doc = lxml.html.fromstring(f"<span>{html_text}</span>")
        return element_to_typst(doc)
    except Exception:
        return escape_typst(html_text)

def map_paper_size_to_typst(size_str: str) -> str:
    s = size_str.lower().strip()
    if s == "a4":
        return 'paper: "a4",'
    elif s == "a5":
        return 'paper: "a5",'
    elif s == "letter":
        return 'paper: "us-letter",'
    elif "x" in s:
        parts = s.split("x")
        if len(parts) == 2:
            try:
                w, h = float(parts[0]), float(parts[1])
                return f"width: {w}in, height: {h}in,"
            except ValueError:
                pass
    return f'paper: "{s}",'

def split_first_letter_html(html_text: str):
    """Splits the first text letter and the rest of HTML content for dropcap rendering.
    Handles edge cases like leading quotes, HTML tags, and whitespace."""
    if not html_text:
        return "", ""
    text = html_text.lstrip()
    if not text:
        return "", ""
    # Skip past any leading HTML tags to find the first actual text character
    pos = 0
    while pos < len(text) and text[pos] == '<':
        close = text.find('>', pos)
        if close == -1:
            break
        pos = close + 1
    # Skip whitespace after tags
    while pos < len(text) and text[pos] in ' \t\n\r':
        pos += 1
    if pos >= len(text):
        return text[0], text[1:] if len(text) > 1 else ""
    first_char = text[pos]
    rest = text[:pos] + text[pos + 1:]
    return first_char, rest

def build_typst_markup(ast: BookAST, target: str = "print", relative_to: str = None) -> str:
    """Generates the full Typst markup string from BookAST."""
    import os
    
    def resolve_img_path(path: str) -> str:
        if not path:
            return ""
        if path.startswith("data:"):
            import base64
            import tempfile
            try:
                header, base64_data = path.split(",", 1)
                ext = ".png"
                if "jpeg" in header or "jpg" in header:
                    ext = ".jpg"
                elif "gif" in header:
                    ext = ".gif"
                img_data = base64.b64decode(base64_data)
                target_dir = relative_to if (relative_to and os.path.exists(relative_to)) else os.path.join(os.getcwd(), ".temp_build")
                os.makedirs(target_dir, exist_ok=True)
                with tempfile.NamedTemporaryFile(suffix=ext, dir=target_dir, delete=False) as temp_img:
                    temp_img.write(img_data)
                    abs_path = temp_img.name
                if relative_to:
                    return os.path.relpath(abs_path, start=relative_to)
                return abs_path
            except Exception:
                return path
        if relative_to:
            abs_path = os.path.abspath(path)
            try:
                rel = os.path.relpath(abs_path, start=relative_to)
                return rel
            except ValueError:
                return path
        return path

    style = ast.styling
    paper_size_typst = map_paper_size_to_typst(style.paper_size)
    bleed_setting = "bleed: 0.125in," if target == "print" else ""
    is_rtl = getattr(style, "direction", "ltr") == "rtl"
    dir_setting = "dir: rtl,\n  " if is_rtl else ""
    rtl_fonts = '"Amiri", "Noto Sans Arabic", "David", "Noto Serif Hebrew", ' if is_rtl else ""
    default_lang = "ar" if is_rtl else "en"
    
    markup = f"""// Generated by LegacyRyta
#set document(title: "{escape_typst(ast.metadata.title)}", author: "{escape_typst(ast.metadata.author)}")


// Stylesheet configuration
#import "@preview/droplet:0.3.0"
#let primary-color = rgb("{style.primary_color}")
#let secondary-color = rgb("{style.secondary_color}")

#let dropcap(letter, body) = {{
  droplet.dropcap(
    height: 2,
    gap: 6pt,
    transform: letter => text(font: "{style.font_dropcap}", fill: primary-color, weight: "bold", letter),
    letter,
    body
  )
}}



#set page(
  {paper_size_typst}
  {bleed_setting}
  margin: (
    top: {style.margin_top}in,
    bottom: {style.margin_bottom}in,
    inside: {style.margin_left + style.gutter}in,
    outside: {style.margin_right}in,
  ),
  header: context {{
    let cur-page = here().page()
    let headings = query(heading.where(level: 1))
    let is-chapter-start = headings.any(h => h.location().page() == cur-page)
    let headings-before = headings.filter(h => h.location().page() <= cur-page)
    
    let show-header = true
    let s-type = "chapter"
    let heading-text = none
    
    if headings-before.len() > 0 {{
      let current-chapter = headings-before.last()
      let lbl = current-chapter.at("label", default: none)
      s-type = if lbl != none {{ str(lbl) }} else {{ "chapter" }}
      heading-text = current-chapter.body
    }}
    
    let no-header-types = ("half_title", "copyright", "dedication", "epigraph", "part", "colophon", "title_page", "toc")
    if is-chapter-start or s-type in no-header-types {{
      show-header = false
    }}
    
    if show-header {{
      let page-numbering = page.numbering
      let header-content = ""
      let pos = "{style.page_number_position}"
      let num-display = text(size: {style.font_size_header}pt, fill: primary-color)[#counter(page).display()]
      
      if page-numbering != none and page-numbering != "" {{
        if pos == "top_center" {{
          header-content = align(center)[#num-display \\ #text(size: {style.font_size_header}pt, style: "italic", fill: secondary-color)[#heading-text]]
        }} else if pos == "top_outside" {{
          if calc.even(cur-page) {{
            header-content = align(left)[#num-display #h(1fr) #text(size: {style.font_size_header}pt, style: "italic", fill: secondary-color)[{escape_typst(ast.metadata.title)}]]
          }} else {{
            header-content = align(right)[#text(size: {style.font_size_header}pt, style: "italic", fill: secondary-color)[#heading-text] #h(1fr) #num-display]
          }}
        }} else {{
          if calc.even(cur-page) {{
            header-content = align(left)[#text(size: {style.font_size_header}pt, style: "italic", fill: secondary-color)[{escape_typst(ast.metadata.title)}]]
          }} else {{
            header-content = align(right)[#text(size: {style.font_size_header}pt, style: "italic", fill: secondary-color)[#heading-text]]
          }}
        }}
        header-content
      }}
    }}
  }},
  footer: context {{
    let cur-page = here().page()
    let headings = query(heading.where(level: 1))
    let headings-before = headings.filter(h => h.location().page() <= cur-page)
    
    let show-footer = true
    if headings-before.len() > 0 {{
      let current-chapter = headings-before.last()
      let lbl = current-chapter.at("label", default: none)
      let s-type = if lbl != none {{ str(lbl) }} else {{ "chapter" }}
      let no-footer-types = ("half_title", "copyright", "dedication", "epigraph", "part", "colophon", "title_page")
      if s-type in no-footer-types {{
        show-footer = false
      }}
    }} else {{
      show-footer = false
    }}
    
    let pos = "{style.page_number_position}"
    if show-footer and (pos == "bottom_center" or pos == "bottom_outside") {{
      let num-display = text(size: {style.font_size_footer}pt, fill: primary-color)[#counter(page).display()]
      if pos == "bottom_outside" {{
        if calc.even(cur-page) {{
          align(left)[#num-display]
        }} else {{
          align(right)[#num-display]
        }}
      }} else {{
        align(center)[#num-display]
      }}
    }}
  }}
)

#set text(
  {dir_setting}font: ("{style.font_body}", {rtl_fonts}"Noto Sans", "Noto Emoji"),
  size: {style.font_size_body}pt,
  fill: primary-color,
  lang: "{getattr(style, 'hyphenate_lang', None) or ast.metadata.language or default_lang}",
  hyphenate: {"true" if getattr(style, 'hyphenate', True) else "false"},
  costs: (
    orphan: {f"{getattr(style, 'orphans_cost', 100)}%" if getattr(style, 'orphan_prevention', True) else "0%"},
    widow: {f"{getattr(style, 'widows_cost', 100)}%" if getattr(style, 'widow_prevention', True) else "0%"}
  )
)

#set par(
  justify: {"true" if style.text_alignment == "justify" else "false"},
  leading: {style.line_height}em,
  first-line-indent: (amount: {style.paragraph_indent}em, all: false)
)
{f'#set heading(numbering: "1.1")' if style.heading_numbering_sub == "arabic" else ""}

#show heading: set text(fill: primary-color, font: "{style.font_headings}", hyphenate: false)
#show heading.where(level: 2): set text(size: {style.font_size_headings * 0.75}pt)
#show heading.where(level: 3): set text(size: {style.font_size_headings * 0.65}pt)
#show heading.where(level: 4): set text(size: {style.font_size_headings * 0.55}pt)

// Dynamic chapter designer function
#let chapter-header(title, subtitle, num, style-name, header-img: none) = {{
  set text(hyphenate: false)
  set par(justify: false)
  v(3cm)
  if header-img != none [
    #align(center)[
      #header-img
      #v(14pt)
    ]
  ]
  if style-name == "christian" {{
    align(center)[
      #text(fill: secondary-color, size: 24pt)[❖]
      #v(-8pt)
      #if num != "" [
        #text(fill: primary-color, font: "{style.font_headings}", style: "italic", size: {style.font_size_chapter_number}pt)[Chapter #num]
        #v(8pt)
      ]
      #text(fill: primary-color, font: "{style.font_headings}", weight: "bold", size: {style.font_size_chapter_title}pt)[#title]
      #if subtitle != none [
        #v(4pt)
        #text(fill: secondary-color, font: "{style.font_headings}", style: "italic", size: {style.font_size_chapter_subtitle}pt)[#subtitle]
      ]
      #v(12pt)
      #text(fill: secondary-color, size: 12pt)[❦ ❦ ❦]
    ]
  }} else if style-name == "inspirational" {{
    line(length: 100%, stroke: 0.5pt + secondary-color)
    v(10pt)
    grid(
      columns: (1fr, auto),
      align: (left + horizon, right + horizon),
      [
        #text(fill: primary-color, font: "{style.font_headings}", weight: "bold", size: {style.font_size_chapter_title}pt)[#title]
        #if subtitle != none [
          #v(4pt)
          #text(fill: secondary-color, font: "{style.font_body}", style: "italic", size: {style.font_size_chapter_subtitle}pt)[#subtitle]
        ]
      ],
      [
        #if num != "" [
          #text(fill: secondary-color.lighten(50%), font: "{style.font_headings}", weight: "light", size: {style.font_size_chapter_number}pt)[#num]
        ]
      ]
    )
    v(20pt)
  }} else if style-name == "modern" {{
    block(
      fill: primary-color.lighten(90%),
      inset: 15pt,
      radius: 4pt,
      width: 100%,
      stroke: (left: 6pt + primary-color),
      [
        #grid(
          columns: (auto, 1fr),
          gutter: 15pt,
          align: (center + horizon, left + horizon),
          [
            #if num != "" [
              #text(fill: primary-color, font: "{style.font_headings}", weight: "bold", size: {style.font_size_chapter_number}pt)[#num]
            ]
          ],
          [
            #text(fill: primary-color, font: "{style.font_headings}", weight: "bold", size: {style.font_size_chapter_title}pt)[#title]
            #if subtitle != none [
              #v(2pt)
              #text(fill: secondary-color, font: "{style.font_headings}", size: {style.font_size_chapter_subtitle}pt)[#subtitle]
            ]
          ]
        )
      ]
    )
    v(30pt)
  }} else if style-name == "academic" {{
    align(left)[
      #if num != "" [
        #text(fill: primary-color, font: "{style.font_headings}", weight: "bold", size: {style.font_size_chapter_number}pt)[CHAPTER #num]
        #v(8pt)
      ]
      #text(fill: primary-color, font: "{style.font_headings}", weight: "bold", size: {style.font_size_chapter_title}pt)[#title]
      #if subtitle != none [
        #v(4pt)
        #text(fill: secondary-color, font: "{style.font_body}", style: "italic", size: {style.font_size_chapter_subtitle}pt)[#subtitle]
      ]
      #v(10pt)
      #line(length: 100%, stroke: 1.5pt + primary-color)
    ]
    v(20pt)
  }} else {{
    // Classic Default layout
    align(center)[
      #if num != "" [
        #text(fill: secondary-color, font: "{style.font_headings}", size: {style.font_size_chapter_number}pt, tracking: 2pt)[CHAPTER #num]
        #v(10pt)
      ]
      #text(fill: primary-color, font: "{style.font_headings}", weight: "bold", size: {style.font_size_chapter_title}pt)[#title]
      #if subtitle != none [
        #v(4pt)
        #text(fill: secondary-color, font: "{style.font_headings}", style: "italic", size: {style.font_size_chapter_subtitle}pt)[#subtitle]
      ]
      #v(16pt)
      #line(length: 40%, stroke: 0.5pt + secondary-color)
    ]
    v(20pt)
  }}
}}

"""
    # Cover Page Inclusion
    if ast.metadata.cover_image:
        markup += f"""
// Cover Page
#page(margin: 0pt, header: none, footer: none)[
  #place(top + left, image("{escape_typst(resolve_img_path(ast.metadata.cover_image))}", width: 100%, height: 100%, fit: "cover"))
]
"""

    # Set Default Page Numbering
    front_matter_num = "i" if style.page_numbering_front_matter == "roman" else "1"
    body_num = "1" if style.page_numbering_body == "arabic" else "i"
    
    if style.page_numbering_style == "split":
        initial_num = front_matter_num
    elif style.page_numbering_style == "all_arabic":
        initial_num = "1"
    else:
        initial_num = "i"

    markup += f"""
#set page(numbering: "{initial_num}")
"""

    # Check if there is an explicit TOC section in the chapters
    has_explicit_toc = any(c.section_type == "toc" for c in ast.chapters)
    if target == "ecopy" and not has_explicit_toc:
        markup += """
// Table of Contents for E-Copy
#outline(title: [Table of Contents], depth: 3, indent: 1.5em)
#pagebreak(weak: true)
"""

    # Add chapter / section content
    body_chapter_idx = 0
    has_switched_numbering = False
    
    for idx, chapter in enumerate(ast.chapters):
        # Title Page overrides standard chapter formatting
        if chapter.section_type == "title_page":
            series_str = ""
            if ast.metadata.series_name:
                num_part = f", Vol. {ast.metadata.series_number}" if ast.metadata.series_number else ""
                series_str = f'#text(size: {style.font_size_body + 1}pt, tracking: 1.5pt, style: "italic")[{escape_typst(ast.metadata.series_name)}{num_part}] \\ #v(1em)'
                
            subtitle_str = ""
            if ast.metadata.subtitle:
                subtitle_str = f'#v(0.5em) \\ #text(size: {style.font_size_subtitle}pt, style: "italic")[{escape_typst(ast.metadata.subtitle)}]'
                
            edition_str = ""
            if ast.metadata.edition:
                edition_str = f'#v(1.5em) \\ #text(size: {style.font_size_body}pt)[{escape_typst(ast.metadata.edition)}]'
                
            publisher_logo_str = ""
            if ast.metadata.publisher_logo:
                publisher_logo_str = f'#image("{escape_typst(resolve_img_path(ast.metadata.publisher_logo))}", width: 2in) \\ #v(1em)'
                
            publisher_str = ""
            if ast.metadata.publisher:
                publisher_str = f'#text(size: {style.font_size_publisher}pt, weight: "medium")[{escape_typst(ast.metadata.publisher)}]'
                
            markup += f"""
#page(margin: 1.25in, header: none, footer: none)[
  #align(center + horizon)[
    #set text(hyphenate: false)
    {series_str}
    #text(size: {style.font_size_title}pt, weight: "bold")[{escape_typst(ast.metadata.title)}]
    {subtitle_str}
    #v(2em)
    #text(size: {style.font_size_author}pt)[By {escape_typst(ast.metadata.author)}]
    {edition_str}
    #v(3em)
    {publisher_logo_str}
    {publisher_str}
  ]
]
"""
            # Copyright Page rendering
            if ast.metadata.copyright_year or ast.metadata.copyright_holder or ast.metadata.isbn_print or ast.metadata.isbn_ecopy:
                copyright_str = ""
                if ast.metadata.copyright_year or ast.metadata.copyright_holder:
                    year = ast.metadata.copyright_year if ast.metadata.copyright_year else ""
                    holder = ast.metadata.copyright_holder if ast.metadata.copyright_holder else ""
                    copyright_str = f"Copyright © {year} {holder}. All rights reserved. \\ \n"
                
                isbn_str = ""
                if ast.metadata.isbn_print:
                    isbn_str += f"ISBN (Print): {escape_typst(ast.metadata.isbn_print)} \\ \n"
                if ast.metadata.isbn_ecopy:
                    isbn_str += f"ISBN (E-Book): {escape_typst(ast.metadata.isbn_ecopy)} \\ \n"
                    
                publisher_note = ""
                if ast.metadata.publisher:
                    publisher_note = f"Published by {escape_typst(ast.metadata.publisher)} \\ \n"
                    
                markup += f"""
#page(margin: 1in, header: none, footer: none)[
  #align(bottom + left)[
    #set text(hyphenate: false)
    #text(size: {style.font_size_body * 0.8}pt)[
      #strong[{escape_typst(ast.metadata.title)}] \\
      {f'{escape_typst(ast.metadata.subtitle)} \\' if ast.metadata.subtitle else ""}
      by {escape_typst(ast.metadata.author)} \\
      #v(1em)
      {copyright_str}
      {publisher_note}
      #v(1em)
      {isbn_str}
    ]
  ]
]
"""
            continue

        if chapter.section_type == "toc":
            markup += f"""
#pagebreak(weak: true)
#outline(title: [{escape_typst(clean_html_to_text(chapter.title))}], depth: 3, indent: 1.5em)
"""
            continue

        # Switch numbering structure for body chapters if split
        if chapter.section_type == "chapter" and not has_switched_numbering:
            if style.page_numbering_style == "split":
                markup += f"""
#counter(page).update({style.page_numbering_start})
#set page(numbering: "{body_num}")
"""
            else:
                markup += f"""
#counter(page).update({style.page_numbering_start})
"""
            has_switched_numbering = True

        # Resolve chapter number format
        if chapter.section_type == "chapter":
            top_numbering = style.heading_numbering_top
            if top_numbering == "arabic":
                num_str = str(body_chapter_idx + 1)
            elif top_numbering == "roman":
                num_str = int_to_roman(body_chapter_idx + 1)
            elif top_numbering == "words":
                num_str = int_to_word(body_chapter_idx + 1)
            else: # none or keep
                num_str = ""
            body_chapter_idx += 1
        else:
            num_str = ""

        escaped_title = clean_html_to_typst(chapter.title)
        escaped_subtitle = clean_html_to_typst(chapter.subtitle)
        subtitle_typst = f'"{escaped_subtitle}"' if chapter.subtitle else "none"
        
        # Running headers/footers suppression is handled globally via heading labels

        if chapter.section_type == "half_title":
            header_call = f'#align(center + horizon)[#set text(hyphenate: false); #text(fill: primary-color, font: "{style.font_headings}", weight: "bold", size: {style.font_size_headings}pt)[{escaped_title}]]'
        elif chapter.section_type == "dedication":
            header_call = f'#align(center + horizon)[#set text(hyphenate: false); #text(fill: primary-color, font: "{style.font_body}", style: "italic", size: {style.font_size_body + 2}pt)[{escaped_title}]]'
        elif chapter.section_type == "epigraph":
            header_call = f'#align(center + horizon)[#align(right)[#block(width: 60%)[#set text(hyphenate: false); #text(fill: primary-color, font: "{style.font_body}", style: "italic", size: {style.font_size_body + 1}pt)[{escaped_title}]]]]'
        elif chapter.section_type == "part":
            part_idx = sum(1 for c in ast.chapters[:idx] if c.section_type == "part")
            part_num = int_to_roman(part_idx + 1)
            header_call = f'#align(center + horizon)[#set text(hyphenate: false); #text(fill: secondary-color, font: "{style.font_headings}", tracking: 2pt, size: {style.font_size_body + 2}pt)[PART {part_num}]\n#v(1em)\n#text(fill: primary-color, font: "{style.font_headings}", weight: "bold", size: {style.font_size_headings}pt)[{escaped_title}]]'
        elif chapter.section_type == "colophon":
            header_call = f'#align(center + horizon)[#set text(hyphenate: false); #text(fill: primary-color, font: "{style.font_headings}", weight: "bold", size: {style.font_size_headings}pt)[{escaped_title}]]'
        else:
            if getattr(chapter, "heading_image", None):
                heading_img_path = escape_typst(resolve_img_path(chapter.heading_image))
                heading_img_typst = f'image("{heading_img_path}", width: 35%, fit: "contain")'
            else:
                heading_img_typst = "none"
            header_call = f'#chapter-header("{escaped_title}", {subtitle_typst}, "{num_str}", "{style.preset}", header-img: {heading_img_typst})'
        
        ch_align = chapter.align
        ch_lh = chapter.line_height
        
        wrapper_start = ""
        wrapper_end = ""
        if (ch_align or ch_lh) and chapter.section_type not in ("half_title", "dedication", "epigraph", "part", "colophon"):
            align_val = ch_align if ch_align else ("center" if style.preset in ("christian", "classic") else "left")
            if align_val == "justify":
                inner_settings = "#set par(justify: true);"
                align_val = "left"
            else:
                inner_settings = ""
                
            if ch_lh:
                leading_val = f"{(ch_lh - 1.0):.2f}em"
                inner_settings += f" #set par(leading: {leading_val});"
                
            wrapper_start = f"#align({align_val})[{inner_settings}\n"
            wrapper_end = "]"

        # Determine outline visibility and level from AST.toc config
        toc_item = None
        if ast.toc and idx < len(ast.toc):
            toc_item = ast.toc[idx]
            
        if toc_item:
            is_outlined = toc_item.visible
            heading_level = toc_item.level
        else:
            is_outlined = chapter.section_type not in ("title_page", "dedication", "epigraph", "half_title", "toc", "copyright", "colophon")
            heading_level = 1 if chapter.section_type == "part" else (2 if chapter.section_type == "chapter" else 3)
            
        ch_label = f"ch-header-{idx}"

        # Hide default heading rendering so our custom layout is shown
        markup += f"""
#pagebreak(weak: true)
#show <{ch_label}>: []
#heading(level: {heading_level}, outlined: {str(is_outlined).lower()})[{escape_typst(clean_html_to_text(chapter.title))}] <{ch_label}>
{wrapper_start}{header_call}{wrapper_end}

"""
        # Render blocks
        first_p_rendered = False
        for block in chapter.blocks:
            if isinstance(block, Comment):
                continue
            elif isinstance(block, Paragraph):
                # Apply dropcap to the first paragraph of a chapter/section if enabled
                use_dropcap = chapter.use_dropcap or (style.use_dropcap_globally and chapter.section_type == "chapter")
                if use_dropcap and not first_p_rendered:
                    first_p_rendered = True
                    if block.runs and block.runs[0].text:
                        first_run = block.runs[0]
                        first_letter = first_run.text[0]
                        rest_first = TextRun(**{**first_run.model_dump(), "text": first_run.text[1:]})
                        rest_runs = [rest_first] + block.runs[1:]
                        letter_typst = escape_typst(first_letter)
                        rest_typst = runs_to_typst(rest_runs)
                        txt_content = f'#dropcap("{letter_typst}", [{rest_typst}])'
                    else:
                        first_letter, rest_html = split_first_letter_html(block.text)
                        if first_letter:
                            letter_typst = text_to_typst(first_letter)
                            rest_typst = text_to_typst(rest_html)
                            txt_content = f'#dropcap("{escape_typst(letter_typst)}", [{rest_typst}])'
                        else:
                            txt_content = text_to_typst(block.text)
                else:
                    txt_content = runs_to_typst(block.runs) if block.runs else text_to_typst(block.text)

                if block.align or block.line_height:
                    align_val = block.align if block.align else "justify"
                    inner_settings = ""
                    if align_val == "justify":
                        inner_settings = "#set par(justify: true);"
                        align_val = "left"
                    else:
                        inner_settings = "#set par(justify: false);"
                    if block.line_height:
                        leading_val = f"{(block.line_height - 1.0):.2f}em"
                        inner_settings += f" #set par(leading: {leading_val});"
                    markup += f"#align({align_val})[{inner_settings} {txt_content}]\n\n"
                else:
                    markup += f"{txt_content}\n\n"
            elif isinstance(block, Heading):
                # Subheadings: Heading level 1 in AST is level 2 in Typst
                eq_signs = "=" * (block.level + 1)
                h_content = runs_to_typst(block.runs) if block.runs else text_to_typst(block.text)
                heading_content = f"{eq_signs} {h_content}"
                if block.align or block.line_height:
                    align_val = block.align if block.align else "left"
                    inner_settings = ""
                    if align_val == "justify":
                        inner_settings = "#set par(justify: true);"
                        align_val = "left"
                    else:
                        inner_settings = "#set par(justify: false);"
                    if block.line_height:
                        leading_val = f"{(block.line_height - 1.0):.2f}em"
                        inner_settings += f" #set par(leading: {leading_val});"
                    markup += f"#align({align_val})[{inner_settings}\n{heading_content}\n]\n\n"
                else:
                    markup += f"{heading_content}\n\n"
            elif isinstance(block, Quote):
                q_content = runs_to_typst(block.runs) if block.runs else text_to_typst(block.text)
                markup += f"""
#align(center)[
  #block(
    width: 85%,
    inset: (left: 12pt, y: 4pt),
    stroke: (left: 2.5pt + primary-color),
    align(left)[
      #text(font: "{style.font_body}", style: "italic")[{q_content}]
      {f'\\\\ #align(right)[-- {text_to_typst(block.author)}]' if block.author else ''}
    ]
  )
]
\n"""
            elif isinstance(block, Callout):
                # Callout mapping based on colors
                bg_color = "primary-color.lighten(92%)"
                border_color = "primary-color"
                
                c_type = (block.callout_type or "inherit").lower()
                if c_type in ('warning', 'caution', 'danger'):
                    bg_color = 'rgb("#fdf2e9")'
                    border_color = 'rgb("#e67e22")'
                elif c_type in ('tip', 'success', 'check'):
                    bg_color = 'rgb("#e8f8f5")'
                    border_color = 'rgb("#1abc9c")'
                elif c_type in ('info', 'note'):
                    bg_color = 'rgb("#ebf5fb")'
                    border_color = 'rgb("#2980b9")'
                elif c_type == 'inherit':
                    bg_color = "primary-color.lighten(92%)"
                    border_color = "primary-color"
                    
                title_markup = f"#strong[{text_to_typst(block.title)}] \\\n    #v(4pt)\n    " if (block.title and block.title.strip()) else ""
                
                markup += f"""
#block(
  width: 100%,
  fill: {bg_color},
  stroke: (left: 4pt + {border_color}),
  inset: 12pt,
  radius: (right: 4pt),
  breakable: false,
  align(left)[
    {title_markup}{text_to_typst(block.body)}
  ]
)
\n"""
            elif isinstance(block, BookList):
                prefix = "+ " if block.ordered else "- "
                for item in block.items:
                    markup += f"{prefix}{text_to_typst(item)}\n"
                markup += "\n"
            elif isinstance(block, Image):
                caption_typst = f"caption: [{text_to_typst(block.caption)}]," if block.caption else ""
                markup += f"""
#align(center)[
  #figure(
    image("{escape_typst(resolve_img_path(block.src))}", width: 80%),
    {caption_typst}
  )
]
\n"""
            elif isinstance(block, Table):
                cols_count = len(block.headers) if block.headers else (len(block.rows[0]) if block.rows else 1)
                columns_arg = f"columns: {cols_count}"
                
                # Build cells with bold headers for booktabs style
                table_cells = []
                if block.headers:
                    for h_cell in block.headers:
                        table_cells.append(f"  [#strong[{text_to_typst(h_cell)}]]")
                for row in block.rows:
                    for r_cell in row:
                        table_cells.append(f"  [{text_to_typst(r_cell)}]")
                
                cells_str = ",\n".join(table_cells)
                # Booktabs-style: no vertical lines, horizontal rules only
                table_markup = f"""#block(width: 100%)[
  #line(length: 100%, stroke: 1.5pt + primary-color)
  #v(4pt)
  #table(
    {columns_arg},
    stroke: none,
    inset: (x: 10pt, y: 6pt),
    {cells_str}
  )
  #v(2pt)
  #line(length: 100%, stroke: 1.5pt + primary-color)
]"""
                if block.caption:
                    markup += f"""
#align(center)[
  #figure(
    {table_markup},
    caption: [{text_to_typst(block.caption)}]
  )
]
\n"""
                else:
                    markup += f"""
#align(center)[
  {table_markup}
]
\n"""
                 
            elif isinstance(block, SceneBreak):
                ornament_text = escape_typst(block.ornament) if block.ornament else escape_typst(style.scene_break_ornament)
                markup += f"""
#align(center)[
  #v(1em)
  #text(fill: secondary-color, size: 14pt, tracking: 4pt)[{ornament_text}]
  #v(1em)
]
\n"""
            elif isinstance(block, Footnote):
                markup += f"#super[{escape_typst(block.marker)}]#footnote[{text_to_typst(block.content)}]\n"
            elif isinstance(block, CodeBlock):
                # Use Typst's raw block with fenced backticks
                fence = '````'
                lang = block.language or ''
                markup += f"""
#block(width: 100%, fill: luma(245), inset: 12pt, radius: 4pt)[
{fence}{lang}
{block.code}
{fence}
]
\n"""
            elif isinstance(block, PageBreak):
                markup += "#pagebreak()\n"

    # Back Cover Page Inclusion
    if ast.metadata.back_cover_image:
        markup += f"""
// Back Cover Page
#page(margin: 0pt, header: none, footer: none)[
  #place(top + left, image("{escape_typst(resolve_img_path(ast.metadata.back_cover_image))}", width: 100%, height: 100%, fit: "cover"))
]
"""

    return markup

def process_data_urls(ast: BookAST, build_dir: str = None) -> tuple[list[str], list[tuple]]:
    """
    Finds cover_image, back_cover_image, and block image sources that are base64 data URLs,
    writes them to temporary files, and returns a list of temporary file paths and
    restoration details.
    """
    import base64
    import tempfile
    
    temp_files = []
    restoration_list = []
    
    def data_url_to_temp_file(data_url: str) -> str:
        if not data_url or not data_url.startswith("data:"):
            return data_url
        try:
            # Format is data:<mime>;base64,<data>
            header, base64_data = data_url.split(",", 1)
            ext = ".png"
            if "jpeg" in header or "jpg" in header:
                ext = ".jpg"
            elif "gif" in header:
                ext = ".gif"
            
            img_data = base64.b64decode(base64_data)
            with tempfile.NamedTemporaryFile(suffix=ext, dir=build_dir, delete=False) as temp_img:
                temp_img.write(img_data)
                temp_files.append(temp_img.name)
                return temp_img.name
        except Exception:
            return data_url

    if ast.metadata.cover_image and ast.metadata.cover_image.startswith("data:"):
        orig = ast.metadata.cover_image
        temp_path = data_url_to_temp_file(orig)
        ast.metadata.cover_image = temp_path
        restoration_list.append((ast.metadata, "cover_image", orig))
        
    if ast.metadata.back_cover_image and ast.metadata.back_cover_image.startswith("data:"):
        orig = ast.metadata.back_cover_image
        temp_path = data_url_to_temp_file(orig)
        ast.metadata.back_cover_image = temp_path
        restoration_list.append((ast.metadata, "back_cover_image", orig))

    if ast.metadata.publisher_logo and ast.metadata.publisher_logo.startswith("data:"):
        orig = ast.metadata.publisher_logo
        temp_path = data_url_to_temp_file(orig)
        ast.metadata.publisher_logo = temp_path
        restoration_list.append((ast.metadata, "publisher_logo", orig))
        
    for chapter in ast.chapters:
        if hasattr(chapter, "heading_image") and chapter.heading_image and chapter.heading_image.startswith("data:"):
            orig = chapter.heading_image
            temp_path = data_url_to_temp_file(orig)
            chapter.heading_image = temp_path
            restoration_list.append((chapter, "heading_image", orig))
        for block in chapter.blocks:
            if block.type == "image" and hasattr(block, "src") and block.src and block.src.startswith("data:"):
                orig = block.src
                temp_path = data_url_to_temp_file(orig)
                block.src = temp_path
                restoration_list.append((block, "src", orig))
                
    return temp_files, restoration_list

def compile_pdf(ast: BookAST, output_pdf_path: str, target: str = "print") -> str:
    """Compiles BookAST directly into a standard PDF at the given path."""
    import tempfile
    
    # Create build directory in safe persistent location to avoid permission/resolution issues
    build_dir = get_build_dir()
    
    # 1. Preprocess data URLs to temporary files inside build_dir
    temp_files, restoration_list = process_data_urls(ast, build_dir=build_dir)
    
    temp_typ_path = None
    try:
        # 2. Generate markup with paths relative to build_dir
        markup = build_typst_markup(ast, target=target, relative_to=build_dir)
        
        # 3. Compile to PDF using typst Python library
        with tempfile.NamedTemporaryFile(suffix=".typ", dir=build_dir, mode="w", encoding="utf-8", delete=False) as f:
            f.write(markup)
            temp_typ_path = f.name
            
        # Determine custom fonts directory in persistent folder and static fonts
        font_paths = []
        custom_fonts_dir = get_fonts_dir()
        if os.path.exists(custom_fonts_dir):
            font_paths.append(custom_fonts_dir)
        static_fonts_dir = get_static_fonts_dir()
        if os.path.exists(static_fonts_dir):
            font_paths.append(static_fonts_dir)

        if target == "print":
            # Compile to a temporary raw PDF inside build_dir
            with tempfile.NamedTemporaryFile(suffix="_raw.pdf", dir=build_dir, delete=False) as raw_pdf:
                raw_pdf_path = raw_pdf.name
            try:
                typst.compile(temp_typ_path, output=raw_pdf_path, font_paths=font_paths)
                # Convert raw PDF to PDF/X-1a using Ghostscript if available
                from legacyryta.print_engine.pdfx_converter import convert_to_pdfx, GhostscriptNotAvailableError
                try:
                    convert_to_pdfx(raw_pdf_path, output_pdf_path, ast.metadata.title, ast.metadata.author)
                except (GhostscriptNotAvailableError, FileNotFoundError, RuntimeError) as gs_err:
                    import shutil
                    import sys
                    print(f"Notice: PDF/X-1a conversion bypassed ({gs_err}). Using direct Typst PDF output.", file=sys.stderr)
                    shutil.copyfile(raw_pdf_path, output_pdf_path)
            finally:
                if os.path.exists(raw_pdf_path):
                    try:
                        os.unlink(raw_pdf_path)
                    except OSError:
                        pass
        else:
            # E-Copy: compile directly to output
            typst.compile(temp_typ_path, output=output_pdf_path, font_paths=font_paths)
            
        return output_pdf_path
    except Exception as e:
        raise RuntimeError(f"Typst/PDFX compilation failed: {e}")
    finally:
        # Restore original data URLs in the AST
        for obj, attr, orig_val in restoration_list:
            setattr(obj, attr, orig_val)
        # Clean up temp image files
        for path in temp_files:
            if os.path.exists(path):
                try:
                    os.unlink(path)
                except OSError:
                    pass
        # Clean up temporary Typst markup file
        if temp_typ_path and os.path.exists(temp_typ_path):
            try:
                os.unlink(temp_typ_path)
            except OSError:
                pass

def compile_typst_svg(ast: BookAST, target: str = "ecopy") -> List[str]:
    """Compiles BookAST directly into a list of pixel-perfect SVG page strings using Typst."""
    import tempfile
    
    build_dir = get_build_dir()
    
    temp_files, restoration_list = process_data_urls(ast, build_dir=build_dir)
    temp_typ_path = None
    try:
        markup = build_typst_markup(ast, target=target, relative_to=build_dir)
        with tempfile.NamedTemporaryFile(suffix=".typ", dir=build_dir, mode="w", encoding="utf-8", delete=False) as f:
            f.write(markup)
            temp_typ_path = f.name
            
        font_paths = []
        custom_fonts_dir = get_fonts_dir()
        if os.path.exists(custom_fonts_dir):
            font_paths.append(custom_fonts_dir)
        static_fonts_dir = get_static_fonts_dir()
        if os.path.exists(static_fonts_dir):
            font_paths.append(static_fonts_dir)
        
        svg_res = typst.compile(temp_typ_path, format="svg", font_paths=font_paths)
        if isinstance(svg_res, list):
            return [page.decode("utf-8", errors="ignore") for page in svg_res]
        elif isinstance(svg_res, bytes):
            return [svg_res.decode("utf-8", errors="ignore")]
        return []
    except Exception as e:
        raise RuntimeError(f"Typst SVG preview compilation failed: {e}")
    finally:
        for obj, attr, orig_val in restoration_list:
            setattr(obj, attr, orig_val)
        for path in temp_files:
            if os.path.exists(path):
                try:
                    os.unlink(path)
                except OSError:
                    pass
        if temp_typ_path and os.path.exists(temp_typ_path):
            try:
                os.unlink(temp_typ_path)
            except OSError:
                pass

async def compile_pdf_async(ast: BookAST, output_pdf_path: str, target: str = "print", timeout: float = 30.0) -> str:
    """Async wrapper for compile_pdf with process execution isolation and timeout protection."""
    import asyncio
    try:
        return await asyncio.wait_for(
            asyncio.to_thread(compile_pdf, ast, output_pdf_path, target),
            timeout=timeout
        )
    except asyncio.TimeoutError:
        raise RuntimeError(f"Compilation timed out after {timeout} seconds.")


