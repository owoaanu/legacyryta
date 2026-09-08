import os
import zipfile
import uuid
import datetime
import html
import xml.sax.saxutils
from legacyryta.models.ast import BookAST, Paragraph, Heading, Quote, Callout, BookList, Image, Comment, SceneBreak, Table, Footnote, CodeBlock, PageBreak, runs_to_html, TextRun
from legacyryta.parser.utils import int_to_roman, int_to_word

def escape_html(text: str) -> str:
    """Escapes HTML entities."""
    # Since the block text fields already contain HTML markup, we need to be careful —
    # the escape function should only be used on plain-text fields like titles, captions, alt text.
    return html.escape(text)

def block_to_xhtml(block) -> str:
    """Translates an AST BlockNode into well-formed XHTML."""
    if isinstance(block, Comment):
        return ""
    elif isinstance(block, Paragraph):
        content = runs_to_html(block.runs) if block.runs else block.text
        return f"<p>{content}</p>"
    elif isinstance(block, Heading):
        # Heading levels 1-3 map to h2-h4 in chapter documents
        level = min(6, block.level + 1)
        content = runs_to_html(block.runs) if block.runs else block.text
        return f"<h{level}>{content}</h{level}>"
    elif isinstance(block, Quote):
        content = runs_to_html(block.runs) if block.runs else block.text
        return f"<blockquote>{content}</blockquote>"
    elif isinstance(block, Callout):
        title_tag = f'<h3 class="callout-title">{escape_html(block.title)}</h3>' if block.title else ''
        return f"""<div class="callout callout-{block.callout_type}">
  {title_tag}
  <div class="callout-body">{block.body}</div>
</div>"""
    elif isinstance(block, BookList):
        tag = "ol" if block.ordered else "ul"
        items_str = "\n".join(f"  <li>{item}</li>" for item in block.items)
        return f"<{tag}>\n{items_str}\n</{tag}>"
    elif isinstance(block, Image):
        caption_tag = f"<figcaption>{escape_html(block.caption)}</figcaption>" if block.caption else ""
        return f"""<figure>
  <img src="{block.src}" alt="{escape_html(block.alt) if block.alt else ''}" />
  {caption_tag}
</figure>"""
    elif isinstance(block, SceneBreak):
        ornament = block.ornament or '⁂'
        return f'<div class="scene-break" aria-label="scene break">{escape_html(ornament)}</div>'
    elif isinstance(block, Table):
        # Render table to XHTML
        table_html = '<table>\n'
        if block.headers:
            table_html += '  <thead><tr>\n'
            for h in block.headers:
                table_html += f'    <th>{h}</th>\n'
            table_html += '  </tr></thead>\n'
        if block.rows:
            table_html += '  <tbody>\n'
            for row in block.rows:
                table_html += '  <tr>\n'
                for cell in row:
                    table_html += f'    <td>{cell}</td>\n'
                table_html += '  </tr>\n'
            table_html += '  </tbody>\n'
        table_html += '</table>'
        if block.caption:
            table_html = f'<figure>\n{table_html}\n<figcaption>{escape_html(block.caption)}</figcaption>\n</figure>'
        return table_html
    elif isinstance(block, Footnote):
        return f'<aside epub:type="footnote" id="fn-{escape_html(block.marker)}"><p><sup>{escape_html(block.marker)}</sup> {block.content}</p></aside>'
    elif isinstance(block, CodeBlock):
        lang_attr = f' class="language-{escape_html(block.language)}"' if block.language else ''
        code_content = escape_html(block.code)
        return f'<pre><code{lang_attr}>{code_content}</code></pre>'
    elif isinstance(block, PageBreak):
        return '<div style="page-break-after: always;"></div>'
    return ""

SECTION_LANDMARKS = {
    "title_page": ("titlepage", "doc-titlepage"),
    "copyright": ("copyright-page", "doc-copyright-page"),
    "dedication": ("dedication", "doc-dedication"),
    "epigraph": ("epigraph", "doc-epigraph"),
    "foreword": ("foreword", "doc-foreword"),
    "preface": ("preface", "doc-preface"),
    "acknowledgements": ("acknowledgments", "doc-acknowledgments"),
    "toc": ("toc", "doc-toc"),
    "introduction": ("introduction", "doc-introduction"),
    "part": ("part", "doc-part"),
    "chapter": ("chapter", "doc-chapter"),
    "appendix": ("appendix", "doc-appendix"),
    "bibliography": ("bibliography", "doc-bibliography"),
    "references": ("bibliography", "doc-bibliography"),
    "glossary": ("glossary", "doc-glossary"),
    "index": ("index", "doc-index"),
    "about_author": ("biography", "doc-biography"),
    "colophon": ("colophon", "doc-colophon"),
}

def compile_epub(ast: BookAST, output_epub_path: str) -> str:
    """Compiles BookAST into a fully compliant, hardened EPUB3 ebook package with EPUB2 NCX fallback."""
    import base64
    from legacyryta.paths import get_fonts_dir

    style = ast.styling
    book_uuid = str(uuid.uuid4())
    modified_time = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # 1. Container configuration
    container_xml = """<?xml version="1.0" encoding="utf-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>
"""

    manifest_items = []
    spine_items = []
    extra_zip_files = [] # tuples of (zip_path, bytes_content)
    is_rtl = getattr(ast.styling, "direction", "ltr") == "rtl"
    dir_attr = ' dir="rtl"' if is_rtl else ""
    spine_dir_attr = ' page-progression-direction="rtl"' if is_rtl else ""

    # 2. Cover image & cover page processing
    has_cover = False
    cover_mime = "image/jpeg"
    cover_filename = "images/cover.jpg"
    
    if ast.metadata.cover_image:
        try:
            cov_src = ast.metadata.cover_image
            if cov_src.startswith("data:"):
                header, base64_data = cov_src.split(",", 1)
                if "png" in header:
                    cover_mime = "image/png"
                    cover_filename = "images/cover.png"
                img_bytes = base64.b64decode(base64_data)
            elif os.path.exists(cov_src):
                if cov_src.lower().endswith(".png"):
                    cover_mime = "image/png"
                    cover_filename = "images/cover.png"
                with open(cov_src, "rb") as f:
                    img_bytes = f.read()
            else:
                img_bytes = None
                
            if img_bytes:
                has_cover = True
                extra_zip_files.append((f"OEBPS/{cover_filename}", img_bytes))
                manifest_items.append(f'<item id="cover-image" href="{cover_filename}" media-type="{cover_mime}" properties="cover-image"/>')
                
                # Build Cover XHTML page
                cover_xhtml = f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="{ast.metadata.language}" lang="{ast.metadata.language}"{dir_attr}>
<head>
  <meta charset="utf-8" />
  <title>Cover</title>
  <style type="text/css">
    body {{ margin: 0; padding: 0; text-align: center; background-color: #ffffff; }}
    div.cover-wrapper {{ height: 100vh; display: flex; justify-content: center; align-items: center; }}
    img {{ max-width: 100%; max-height: 100%; height: auto; width: auto; object-fit: contain; }}
  </style>
</head>
<body>
  <section epub:type="cover" role="doc-cover" class="cover">
    <div class="cover-wrapper">
      <img src="{cover_filename}" alt="{xml.sax.saxutils.escape(ast.metadata.title)} Cover" />
    </div>
  </section>
</body>
</html>
"""
                extra_zip_files.append(("OEBPS/cover.xhtml", cover_xhtml.encode("utf-8")))
                manifest_items.append('<item id="cover_page" href="cover.xhtml" media-type="application/xhtml+xml"/>')
                spine_items.append('<itemref idref="cover_page"/>')
        except Exception:
            has_cover = False

    # 3. Font embedding
    font_css_declarations = []
    fonts_dir = get_fonts_dir()
    if os.path.exists(fonts_dir):
        for font_file in os.listdir(fonts_dir):
            if font_file.lower().endswith((".ttf", ".otf", ".woff", ".woff2")):
                f_path = os.path.join(fonts_dir, font_file)
                ext = font_file.split(".")[-1].lower()
                mime = f"font/{ext}" if ext in ("ttf", "otf", "woff", "woff2") else "application/font-sfnt"
                if ext == "ttf":
                    mime = "font/ttf"
                elif ext == "otf":
                    mime = "font/otf"
                elif ext == "woff":
                    mime = "font/woff"
                elif ext == "woff2":
                    mime = "font/woff2"
                    
                font_id = f"font_{len(font_css_declarations)}"
                manifest_items.append(f'<item id="{font_id}" href="fonts/{font_file}" media-type="{mime}"/>')
                with open(f_path, "rb") as ff:
                    extra_zip_files.append((f"OEBPS/fonts/{font_file}", ff.read()))
                
                font_family = font_file.split("-")[0].replace("_", " ")
                font_css_declarations.append(f"""@font-face {{
  font-family: "{font_family}";
  src: url("fonts/{font_file}");
}}""")

    font_css = "\n\n".join(font_css_declarations)

    # 4. Build CSS Stylesheet
    style_css = f"""{font_css}

:root {{
  --primary-color: {style.primary_color};
  --secondary-color: {style.secondary_color};
}}

body {{
  font-family: "{style.font_body}", serif;
  line-height: 1.6;
  margin: 5% 5%;
  color: inherit;
  background-color: inherit;
  {"direction: rtl; text-align: right;" if is_rtl else ""}
}}

h1, h2, h3, h4, h5, h6 {{
  font-family: "{style.font_headings}", sans-serif;
  color: var(--primary-color);
  font-weight: bold;
  margin-top: 1.5em;
  margin-bottom: 0.5em;
}}

div.chapter-heading-image {{
  text-align: center;
  margin-top: 5%;
  margin-bottom: 1.5em;
}}

div.chapter-heading-image img {{
  max-width: 45%;
  max-height: 180px;
  height: auto;
  display: inline-block;
}}

div.chapter-heading-image + h1.chapter-title {{
  margin-top: 0.5em;
}}

h1.chapter-title {{
  font-size: 2.2em;
  text-align: center;
  margin-top: 15%;
  margin-bottom: 0.2em;
}}

p.chapter-subtitle {{
  font-family: "{style.font_headings}", sans-serif;
  font-style: italic;
  font-size: 1.2em;
  text-align: center;
  color: var(--secondary-color);
  margin-top: 0;
  margin-bottom: 2em;
  text-indent: 0;
}}

p {{
  text-indent: 1.5em;
  margin: 0;
  text-align: justify;
}}

/* Disable indent for first paragraph under block elements */
h1 + p, h2 + p, h3 + p, p.chapter-subtitle + p, blockquote + p, div + p, figure + p, ul + p, ol + p {{
  text-indent: 0;
}}

blockquote {{
  border-left: 3px solid var(--secondary-color);
  margin: 1.5em 2em;
  padding-left: 1em;
  font-style: italic;
  color: var(--secondary-color);
}}

.callout {{
  border-left: 4px solid var(--secondary-color);
  background-color: rgba(0, 0, 0, 0.05);
  padding: 1.2em;
  margin: 1.5em 0;
  border-radius: 4px;
}}

.callout-title {{
  margin-top: 0;
  color: var(--primary-color);
  font-size: 1.1em;
  font-family: "{style.font_headings}", sans-serif;
}}

.callout-body {{
  font-size: 0.95em;
}}

ul, ol {{
  margin: 1em 0 1em 2em;
  padding: 0;
}}

li {{
  margin-bottom: 0.5em;
}}

figure {{
  text-align: center;
  margin: 2em 0;
}}

img {{
  max-width: 100%;
  height: auto;
}}

figcaption {{
  font-size: 0.9em;
  font-style: italic;
  color: var(--secondary-color);
  margin-top: 0.5em;
}}

hr.scene-break, .scene-break {{
  border: none;
  text-align: center;
  margin: 1.8em auto;
  font-size: 1.3em;
  letter-spacing: 0.25em;
  color: var(--secondary-color);
}}

table {{
  width: 100%;
  border-collapse: collapse;
  margin: 1.5em 0;
  font-size: 0.9em;
}}

th, td {{
  padding: 0.5em 0.8em;
  text-align: left;
  border-bottom: 1px solid var(--secondary-color);
}}

th {{
  font-weight: bold;
  border-bottom: 2px solid var(--primary-color);
}}

pre {{
  background-color: rgba(0, 0, 0, 0.04);
  padding: 1em;
  border-radius: 4px;
  overflow-x: auto;
  margin: 1.5em 0;
  font-size: 0.85em;
  line-height: 1.5;
}}

code {{
  font-family: "Fira Code", "Source Code Pro", "Courier New", monospace;
}}

aside[epub|type="footnote"] {{
  font-size: 0.85em;
  color: var(--secondary-color);
  border-top: 1px solid var(--secondary-color);
  padding-top: 0.5em;
  margin-top: 2em;
}}
"""

    # 5. Build Navigation Document (OEBPS/nav.xhtml) & NCX Data
    toc_links = []
    level_stack = [toc_links]
    ncx_points = []
    ncx_play_order = 1

    for idx, chapter in enumerate(ast.chapters):
        ch_num = idx + 1
        filename = f"chapter_{ch_num}.xhtml"
        
        toc_item = ast.toc[idx] if ast.toc and idx < len(ast.toc) else None
        if toc_item:
            show_in_toc = toc_item.visible
            toc_level = toc_item.level
        else:
            show_in_toc = chapter.section_type not in ("title_page", "dedication", "epigraph", "half_title", "toc", "copyright", "colophon")
            toc_level = 1 if chapter.section_type == "part" else (2 if chapter.section_type == "chapter" else 3)
            
        if not show_in_toc:
            continue

        top_numbering = style.heading_numbering_top
        prefix_title = ""
        if chapter.section_type == "chapter":
            body_ch_num = sum(1 for c in ast.chapters[:idx] if c.section_type == "chapter") + 1
            if top_numbering == "arabic":
                prefix_title = f"Chapter {body_ch_num}: "
            elif top_numbering == "roman":
                prefix_title = f"Chapter {int_to_roman(body_ch_num)}: "
            elif top_numbering == "words":
                prefix_title = f"Chapter {int_to_word(body_ch_num)}: "
            
        full_title = f"{prefix_title}{chapter.title}"
        escaped_title = xml.sax.saxutils.escape(full_title)

        while len(level_stack) < toc_level:
            if not level_stack[-1]:
                level_stack[-1].append('<li>')
            else:
                last_item = level_stack[-1][-1]
                if isinstance(last_item, str) and last_item.endswith('</li>'):
                    level_stack[-1][-1] = last_item[:-5]
            
            new_sublist = []
            level_stack[-1].append('<ol>')
            level_stack[-1].append(new_sublist)
            level_stack[-1].append('</ol></li>')
            level_stack.append(new_sublist)
            
        while len(level_stack) > toc_level:
            level_stack.pop()
            
        level_stack[-1].append(f'<li><a href="{filename}">{escaped_title}</a></li>')

        # Build NCX navPoint
        ncx_points.append(f"""    <navPoint id="navPoint-{ncx_play_order}" playOrder="{ncx_play_order}">
      <navLabel>
        <text>{escaped_title}</text>
      </navLabel>
      <content src="{filename}"/>
    </navPoint>""")
        ncx_play_order += 1

    def flatten_list(lst):
        res = []
        for x in lst:
            if isinstance(x, list):
                res.extend(flatten_list(x))
            else:
                res.append(x)
        return res
    
    flat_toc = flatten_list(toc_links)
    toc_html = "\n        ".join(flat_toc)
    nav_xhtml = f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="{ast.metadata.language}" lang="{ast.metadata.language}"{dir_attr}>
<head>
  <meta charset="utf-8" />
  <title>Table of Contents</title>
  <link rel="stylesheet" type="text/css" href="style.css" />
</head>
<body>
  <nav epub:type="toc" id="toc" role="doc-toc">
    <h2>Table of Contents</h2>
    <ol>
      {toc_html}
    </ol>
  </nav>
</body>
</html>
"""

    # Build NCX File (OEBPS/toc.ncx)
    ncx_xml = f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE ncx PUBLIC "-//NISO//DTD ncx 2005-1//EN" "http://www.daisy.org/z3986/2005/ncx-2005-1.dtd">
<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">
  <head>
    <meta name="dtb:uid" content="urn:uuid:{book_uuid}"/>
    <meta name="dtb:depth" content="2"/>
    <meta name="dtb:totalPageCount" content="0"/>
    <meta name="dtb:maxPageNumber" content="0"/>
  </head>
  <docTitle>
    <text>{xml.sax.saxutils.escape(ast.metadata.title)}</text>
  </docTitle>
  <docAuthor>
    <text>{xml.sax.saxutils.escape(ast.metadata.author)}</text>
  </docAuthor>
  <navMap>
{"\n".join(ncx_points)}
  </navMap>
</ncx>
"""

    # 6. Build Chapters (OEBPS/chapter_X.xhtml)
    chapter_contents = []
    
    for idx, chapter in enumerate(ast.chapters):
        ch_num = idx + 1
        filename = f"chapter_{ch_num}.xhtml"
        
        subheading_counters = [0] * 6
        blocks_xhtml = []
        for block in chapter.blocks:
            if isinstance(block, Comment):
                continue
            elif isinstance(block, Heading) and style.heading_numbering_sub == "arabic":
                subheading_counters[block.level - 1] += 1
                subheading_counters[block.level:] = [0] * (6 - block.level)
                
                levels_to_include = subheading_counters[:block.level]
                prefix = f"{ch_num}." + ".".join(str(c) for c in levels_to_include)
                
                orig_text = block.text
                orig_runs = list(block.runs) if block.runs else []
                prefix_run = TextRun(text=f"{prefix} ")
                block.text = f"{prefix} {orig_text}"
                block.runs = [prefix_run] + orig_runs
                blocks_xhtml.append(block_to_xhtml(block))
                block.text = orig_text
                block.runs = orig_runs
            else:
                blocks_xhtml.append(block_to_xhtml(block))
            
        top_numbering = style.heading_numbering_top
        prefix_title = ""
        if top_numbering == "arabic":
            prefix_title = f"Chapter {ch_num}: "
        elif top_numbering == "roman":
            prefix_title = f"Chapter {int_to_roman(ch_num)}: "
        elif top_numbering == "words":
            prefix_title = f"Chapter {int_to_word(ch_num)}: "
            
        heading_img_tag = ""
        if getattr(chapter, "heading_image", None):
            try:
                h_src = chapter.heading_image
                h_mime = "image/png"
                h_ext = "png"
                if h_src.startswith("data:"):
                    header, base64_data = h_src.split(",", 1)
                    if "jpeg" in header or "jpg" in header:
                        h_mime = "image/jpeg"
                        h_ext = "jpg"
                    elif "webp" in header:
                        h_mime = "image/webp"
                        h_ext = "webp"
                    h_bytes = base64.b64decode(base64_data)
                elif os.path.exists(h_src):
                    lower_src = h_src.lower()
                    if lower_src.endswith(".jpg") or lower_src.endswith(".jpeg"):
                        h_mime = "image/jpeg"
                        h_ext = "jpg"
                    elif lower_src.endswith(".webp"):
                        h_mime = "image/webp"
                        h_ext = "webp"
                    with open(h_src, "rb") as hf:
                        h_bytes = hf.read()
                else:
                    h_bytes = None

                if h_bytes:
                    h_filename = f"images/heading_{ch_num}.{h_ext}"
                    extra_zip_files.append((f"OEBPS/{h_filename}", h_bytes))
                    manifest_items.append(f'<item id="heading_img_{ch_num}" href="{h_filename}" media-type="{h_mime}"/>')
                    heading_img_tag = f'<div class="chapter-heading-image"><img src="{h_filename}" alt="Chapter Art" /></div>\n    '
            except Exception:
                pass

        full_chapter_title = f"{prefix_title}{chapter.title}"
        subtitle_tag = f'<p class="chapter-subtitle">{escape_html(chapter.subtitle)}</p>' if chapter.subtitle else ''
        
        epub_type, doc_role = SECTION_LANDMARKS.get(chapter.section_type, ("chapter", "doc-chapter"))
        
        content = f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="{ast.metadata.language}" lang="{ast.metadata.language}"{dir_attr}>
<head>
  <meta charset="utf-8" />
  <title>{xml.sax.saxutils.escape(full_chapter_title)}</title>
  <link rel="stylesheet" type="text/css" href="style.css" />
</head>
<body>
  <section epub:type="{epub_type}" role="{doc_role}" class="chapter">
    {heading_img_tag}<h1 class="chapter-title">{xml.sax.saxutils.escape(full_chapter_title)}</h1>
    {subtitle_tag}
    {"".join(blocks_xhtml)}
  </section>
</body>
</html>
"""
        chapter_contents.append((filename, content))
        manifest_items.append(f'<item id="chapter_{ch_num}" href="{filename}" media-type="application/xhtml+xml"/>')
        spine_items.append(f'<itemref idref="chapter_{ch_num}"/>')

    # Add NCX manifest item
    manifest_items.append('<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>')

    # 7. Build Full Package Document (OEBPS/content.opf)
    dc_items = []
    dc_items.append(f'<dc:identifier id="bookid">urn:uuid:{book_uuid}</dc:identifier>')
    if ast.metadata.isbn_ecopy:
        dc_items.append(f'<dc:identifier id="isbn">urn:isbn:{xml.sax.saxutils.escape(ast.metadata.isbn_ecopy)}</dc:identifier>')
    elif ast.metadata.isbn_print:
        dc_items.append(f'<dc:identifier id="isbn">urn:isbn:{xml.sax.saxutils.escape(ast.metadata.isbn_print)}</dc:identifier>')

    dc_items.append(f'<dc:title>{xml.sax.saxutils.escape(ast.metadata.title)}</dc:title>')
    dc_items.append(f'<dc:creator id="creator">{xml.sax.saxutils.escape(ast.metadata.author)}</dc:creator>')

    if ast.metadata.publisher:
        dc_items.append(f'<dc:publisher>{xml.sax.saxutils.escape(ast.metadata.publisher)}</dc:publisher>')
    if ast.metadata.rights:
        dc_items.append(f'<dc:rights>{xml.sax.saxutils.escape(ast.metadata.rights)}</dc:rights>')
    elif ast.metadata.copyright_holder or ast.metadata.copyright_year:
        c_yr = ast.metadata.copyright_year or ""
        c_hl = ast.metadata.copyright_holder or ""
        dc_items.append(f'<dc:rights>Copyright © {c_yr} {c_hl}. All rights reserved.</dc:rights>')

    if ast.metadata.description:
        dc_items.append(f'<dc:description>{xml.sax.saxutils.escape(ast.metadata.description)}</dc:description>')

    dc_items.append(f'<dc:language>{ast.metadata.language}</dc:language>')

    if ast.metadata.keywords:
        for kw in ast.metadata.keywords:
            dc_items.append(f'<dc:subject>{xml.sax.saxutils.escape(kw)}</dc:subject>')

    dc_items.append(f'<meta property="dcterms:modified">{modified_time}</meta>')
    if has_cover:
        dc_items.append('<meta name="cover" content="cover-image"/>')

    dc_str = "\n    ".join(dc_items)
    manifest_str = "\n    ".join(manifest_items)
    spine_str = "\n    ".join(spine_items)

    content_opf = f"""<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" unique-identifier="bookid" version="3.0">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    {dc_str}
  </metadata>
  <manifest>
    <item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>
    <item id="stylesheet" href="style.css" media-type="text/css"/>
    {manifest_str}
  </manifest>
  <spine toc="ncx"{spine_dir_attr}>
    <itemref idref="nav"/>
    {spine_str}
  </spine>
</package>
"""

    # 8. Compress and pack into ZIP archive (EPUB container)
    with zipfile.ZipFile(output_epub_path, "w", zipfile.ZIP_DEFLATED) as z:
        # mimetype file MUST be first and written UNCOMPRESSED
        z.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        
        z.writestr("META-INF/container.xml", container_xml)
        z.writestr("OEBPS/content.opf", content_opf)
        z.writestr("OEBPS/toc.ncx", ncx_xml)
        z.writestr("OEBPS/nav.xhtml", nav_xhtml)
        z.writestr("OEBPS/style.css", style_css)
        
        for zip_path, content in extra_zip_files:
            z.writestr(zip_path, content)
            
        for filename, content in chapter_contents:
            z.writestr(f"OEBPS/{filename}", content)
            
    return output_epub_path

