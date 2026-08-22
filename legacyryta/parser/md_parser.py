import markdown
import lxml.html
import re
from legacyryta.models.ast import BookAST, Chapter, Metadata, StyleConfig, TOCItem
from legacyryta.models.ast import Paragraph, Heading, Quote, Callout, BookList, Image, Comment, SceneBreak, Table, Footnote, CodeBlock, PageBreak
from legacyryta.styles.presets import get_preset
from legacyryta.parser.utils import clean_heading_text

def preprocess_callouts(md_text: str) -> str:
    """Preprocesses triple-colon callout blocks (e.g., ::: callout-note) into standard

    indented python-markdown admonitions (!!! note).
    """
    lines = md_text.splitlines()
    new_lines = []
    in_callout = False
    callout_type = ""
    callout_title = ""
    callout_lines = []
    
    for line in lines:
        stripped = line.strip()
        if stripped.startswith(":::") and not in_callout:
            parts = stripped[3:].strip().split(None, 1)
            if parts:
                identifier = parts[0]
                title = parts[1] if len(parts) > 1 else ""
                if identifier.startswith("callout-"):
                    callout_type = identifier[8:]
                    in_callout = True
                    callout_title = title
                    callout_lines = []
                    continue
                elif identifier in ('note', 'warning', 'tip', 'info', 'caution', 'danger', 'quote'):
                    callout_type = identifier
                    in_callout = True
                    callout_title = title
                    callout_lines = []
                    continue
            new_lines.append(line)
        elif stripped == ":::" and in_callout:
            title_part = f' "{callout_title}"' if callout_title else ""
            new_lines.append(f"!!! {callout_type}{title_part}")
            for c_line in callout_lines:
                new_lines.append("    " + c_line)
            in_callout = False
        else:
            if in_callout:
                callout_lines.append(line)
            else:
                new_lines.append(line)
                
    return "\n".join(new_lines)

def preprocess_comments(md_text: str) -> str:
    """Preprocesses HTML comments into a special block tag so they can be parsed into the AST."""
    return re.sub(r'<!--\s*(.*?)\s*-->', r'<div class="lr-comment">\1</div>', md_text, flags=re.DOTALL)

def parse_markdown_to_ast(md_content: str) -> BookAST:
    # Preprocess callout block tags
    preprocessed_content = preprocess_callouts(md_content)
    # Preprocess comment tags
    preprocessed_content = preprocess_comments(preprocessed_content)
    
    # Set up Markdown parser with common extensions
    md = markdown.Markdown(extensions=[
        'meta',
        'admonition',
        'fenced_code',
        'tables',
        'toc',
        'sane_lists',
        'footnotes'
    ])
    
    html_content = md.convert(preprocessed_content)
    
    # Extract Metadata
    metadata = Metadata()
    if hasattr(md, 'Meta') and md.Meta:
        meta = md.Meta
        metadata.title = meta.get('title', [metadata.title])[0]
        metadata.subtitle = meta.get('subtitle', [None])[0]
        metadata.author = meta.get('author', [metadata.author])[0]
        metadata.publisher = meta.get('publisher', [None])[0]
        metadata.language = meta.get('language', [metadata.language])[0]
        metadata.keywords = meta.get('keywords', meta.get('tags', []))
        
    # Extract Styling
    styling = StyleConfig()
    if hasattr(md, 'Meta') and md.Meta:
        meta = md.Meta
        if 'preset' in meta:
            styling = get_preset(meta['preset'][0].lower())
        if 'paper_size' in meta:
            styling.paper_size = meta['paper_size'][0]
        if 'margin_top' in meta:
            styling.margin_top = float(meta['margin_top'][0])
        if 'margin_bottom' in meta:
            styling.margin_bottom = float(meta['margin_bottom'][0])
        if 'margin_left' in meta:
            styling.margin_left = float(meta['margin_left'][0])
        if 'margin_right' in meta:
            styling.margin_right = float(meta['margin_right'][0])
        if 'gutter' in meta:
            styling.gutter = float(meta['gutter'][0])
        if 'font_body' in meta:
            styling.font_body = meta['font_body'][0]
        if 'font_headings' in meta:
            styling.font_headings = meta['font_headings'][0]
        if 'primary_color' in meta:
            styling.primary_color = meta['primary_color'][0]
        if 'secondary_color' in meta:
            styling.secondary_color = meta['secondary_color'][0]
        if 'heading_numbering_top' in meta:
            styling.heading_numbering_top = meta['heading_numbering_top'][0].lower()
        if 'heading_numbering_sub' in meta:
            styling.heading_numbering_sub = meta['heading_numbering_sub'][0].lower()

    # If the MD is empty or has no content, return empty AST
    if not html_content.strip():
        return BookAST(metadata=metadata, styling=styling)

    # Wrap in a div tag to parse as a single element
    try:
        doc = lxml.html.fromstring(f"<div>{html_content}</div>")
    except Exception:
        # Fallback to plain paragraphs if HTML parsing fails
        fallback_chapter = Chapter(title="Main", blocks=[Paragraph(text=md_content)])
        return BookAST(metadata=metadata, styling=styling, chapters=[fallback_chapter])
    
    chapters = []
    current_chapter = None
    
    def get_inner_html(el):
        raw_html = (el.text or "") + "".join(lxml.html.tostring(child, encoding='unicode') for child in el)
        return raw_html.strip()
        
    def start_new_chapter(title, subtitle=None):
        nonlocal current_chapter
        current_chapter = Chapter(title=title, subtitle=subtitle, blocks=[])
        chapters.append(current_chapter)
        
    for el in doc:
        tag = el.tag
        if tag == 'h1':
            title_text = el.text_content().strip()
            if styling.heading_numbering_top != 'keep':
                title_text = clean_heading_text(title_text, is_chapter=True)
            start_new_chapter(title_text)
        else:
            if current_chapter is None:
                start_new_chapter("Introduction")
                
            if tag in ('h2', 'h3', 'h4', 'h5', 'h6'):
                level = int(tag[1])
                heading_text = get_inner_html(el)
                if styling.heading_numbering_sub != 'keep':
                    heading_text = clean_heading_text(heading_text, is_chapter=False)
                current_chapter.blocks.append(Heading(level=max(1, level - 1), text=heading_text))
            elif tag == 'p':
                img_el = el.find('img')
                # If the paragraph is only an image
                if img_el is not None and len(el) == 1 and not el.text:
                    src = img_el.get('src')
                    alt = img_el.get('alt')
                    current_chapter.blocks.append(Image(src=src, caption=alt, alt=alt))
                else:
                    current_chapter.blocks.append(Paragraph(text=get_inner_html(el)))
            elif tag == 'blockquote':
                current_chapter.blocks.append(Quote(text=get_inner_html(el)))
            elif tag == 'div' and 'lr-comment' in el.get('class', ''):
                comment_text = el.text_content().strip()
                current_chapter.blocks.append(Comment(text=comment_text))
            elif tag == 'div' and 'admonition' in el.get('class', ''):
                classes = el.get('class', '').split()
                callout_type = [c for c in classes if c != 'admonition'][0] if len(classes) > 1 else 'note'
                
                title = None
                title_el = el.find('.//p[@class="admonition-title"]')
                if title_el is not None:
                    t_text = title_el.text_content().strip()
                    if t_text and t_text.lower() != callout_type.lower():
                        title = t_text
                    el.remove(title_el)
                    
                body = "".join(lxml.html.tostring(child, encoding='unicode') for child in el).strip()
                current_chapter.blocks.append(Callout(callout_type=callout_type, title=title, body=body))
            elif tag in ('ul', 'ol'):
                ordered = (tag == 'ol')
                items = [li.text_content().strip() for li in el.findall('li')]
                current_chapter.blocks.append(BookList(ordered=ordered, items=items))
            elif tag == 'figure':
                img_el = el.find('img')
                src = img_el.get('src') if img_el is not None else ''
                alt = img_el.get('alt') if img_el is not None else ''
                figcaption = el.find('figcaption')
                caption = figcaption.text_content() if figcaption is not None else alt
                current_chapter.blocks.append(Image(src=src, caption=caption, alt=alt))
            elif tag == 'table':
                headers = []
                thead = el.find('thead')
                if thead is not None:
                    header_cells = thead.findall('.//th')
                    headers = [c.text_content().strip() for c in header_cells]
                else:
                    first_tr = el.find('.//tr')
                    if first_tr is not None:
                        th_cells = first_tr.findall('th')
                        if th_cells:
                            headers = [c.text_content().strip() for c in th_cells]
                
                rows = []
                tbody = el.find('tbody')
                search_root = tbody if tbody is not None else el
                for tr in search_root.findall('.//tr'):
                    td_cells = tr.findall('td')
                    if td_cells:
                        rows.append([c.text_content().strip() for c in td_cells])
                    elif not headers:
                        th_cells = tr.findall('th')
                        if th_cells:
                            headers = [c.text_content().strip() for c in th_cells]
                            
                caption_el = el.find('caption')
                caption = caption_el.text_content().strip() if caption_el is not None else None
                current_chapter.blocks.append(Table(headers=headers, rows=rows, caption=caption))
            elif tag == 'hr':
                current_chapter.blocks.append(SceneBreak())
            elif tag == 'div' and 'footnote' in el.get('class', ''):
                # Python-Markdown footnotes extension output
                fn_list = el.find('.//ol')
                if fn_list is not None:
                    for fn_idx, fn_li in enumerate(fn_list.findall('li'), start=1):
                        # Get the footnote ID from the li's id attribute
                        fn_id = fn_li.get('id', '')
                        marker = str(fn_idx)
                        # Get content, removing the back-reference link
                        for backref in fn_li.findall('.//a[@class="footnote-backref"]'):
                            backref.getparent().remove(backref)
                        fn_content = get_inner_html(fn_li).strip()
                        if fn_content and current_chapter:
                            current_chapter.blocks.append(Footnote(marker=marker, content=fn_content))
            elif tag == 'pre':
                code_el = el.find('code')
                if code_el is not None:
                    code_text = code_el.text_content()
                    # Extract language from class attribute (e.g., class="language-python")
                    lang = None
                    code_class = code_el.get('class', '')
                    if code_class:
                        for cls in code_class.split():
                            if cls.startswith('language-'):
                                lang = cls[9:]
                                break
                    current_chapter.blocks.append(CodeBlock(language=lang, code=code_text))
                else:
                    current_chapter.blocks.append(CodeBlock(code=el.text_content()))
            else:
                # Log warning fallback
                txt = get_inner_html(el)
                if txt:
                    current_chapter.blocks.append(Paragraph(text=txt))
                    
    # Generate Table of Contents
    toc = []
    for i, ch in enumerate(chapters):
        toc.append(TOCItem(chapter_index=i, title=ch.title, visible=True, level=1))
        
    return BookAST(metadata=metadata, styling=styling, chapters=chapters, toc=toc)
