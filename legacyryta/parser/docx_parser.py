import os
import hashlib
import xml.sax.saxutils
import xml.etree.ElementTree as ET
from docx import Document
from docx.document import Document as DocType
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table
from docx.text.paragraph import Paragraph as DocxParagraph
from docx.text.run import Run

from legacyryta.models.ast import BookAST, Chapter, Metadata, StyleConfig, TOCItem, TextRun
from legacyryta.models.ast import Paragraph, Heading, Quote, Callout, BookList, Image, Comment, SceneBreak, Table as ASTTable, Footnote, CodeBlock, PageBreak
from legacyryta.styles.presets import get_preset

def qn(tag):
    """Create a qualified name for Word XML namespace."""
    nsmap = {
        'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main',
    }
    prefix, local = tag.split(':')
    return f'{{{nsmap[prefix]}}}{local}'

def read_docx_custom_properties(docx_path: str) -> dict[str, str]:
    """Reads custom document properties from a DOCX file without external dependencies."""
    import zipfile
    
    props = {}
    if not zipfile.is_zipfile(docx_path):
        return props
        
    try:
        with zipfile.ZipFile(docx_path, 'r') as z:
            if 'docProps/custom.xml' in z.namelist():
                xml_data = z.read('docProps/custom.xml')
                root = ET.fromstring(xml_data)
                
                # Namespace
                ns = {
                    'cp': 'http://schemas.openxmlformats.org/officeDocument/2006/custom-properties',
                    'vt': 'http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes'
                }
                
                for prop in root.findall('cp:property', ns):
                    name = prop.get('name')
                    # Find value element
                    val_el = prop.find('vt:lpwstr', ns)
                    if val_el is not None and val_el.text:
                        props[name.lower().strip()] = val_el.text.strip()
    except Exception:
        pass
    return props

def get_document_comments(docx_path: str) -> dict[str, str]:
    """Reads native comment balloons from a DOCX file without external dependencies."""
    import zipfile
    
    comments = {}
    if not zipfile.is_zipfile(docx_path):
        return comments
        
    try:
        with zipfile.ZipFile(docx_path, 'r') as z:
            if 'word/comments.xml' in z.namelist():
                xml_data = z.read('word/comments.xml')
                root = ET.fromstring(xml_data)
                
                # Namespace
                ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
                
                for c in root.findall('.//w:comment', ns):
                    c_id = c.get(f"{{{ns['w']}}}id")
                    # Extract comment text from all nested text nodes
                    text_parts = []
                    for t in c.findall('.//w:t', ns):
                        if t.text:
                            text_parts.append(t.text)
                    if c_id:
                        comments[c_id] = "".join(text_parts).strip()
    except Exception:
        pass
    return comments

def extract_image_from_paragraph(p, output_dir="images") -> str:
    """Extracts the first inline image from a paragraph and saves it to disk.

    Returns:
        The relative path to the saved image file, or None.
    """
    namespaces = {
        'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
        'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
        'wp': 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'
    }
    
    try:
        inlines = p._element.findall('.//wp:inline', namespaces)
        
        for inline in inlines:
            blips = inline.findall('.//a:blip', namespaces)
            for blip in blips:
                r_id = blip.attrib.get(f"{{{namespaces['r']}}}embed")
                if r_id:
                    image_part = p.part.related_parts[r_id]
                    blob = image_part._blob
                    
                    # Hash to deduplicate
                    img_hash = hashlib.sha256(blob).hexdigest()[:12]
                    ext = ".png"
                    content_type = image_part.content_type
                    if "jpeg" in content_type or "jpg" in content_type:
                        ext = ".jpg"
                    elif "gif" in content_type:
                        ext = ".gif"
                        
                    os.makedirs(output_dir, exist_ok=True)
                    filename = f"extracted_img_{img_hash}{ext}"
                    filepath = os.path.join(output_dir, filename)
                    
                    with open(filepath, "wb") as f:
                        f.write(blob)
                        
                    return filepath
    except Exception:
        pass
    return None

def get_formatted_runs(p) -> list[TextRun]:
    """Extracts formatted TextRun objects directly from a python-docx paragraph."""
    runs = []
    try:
        for child in p._element.iterchildren():
            if child.tag.endswith('r'):
                run = Run(child, p)
                text = run.text
                if not text:
                    continue
                runs.append(TextRun(
                    text=text,
                    bold=bool(run.bold),
                    italic=bool(run.italic),
                    code=(run.font.name in ('Consolas', 'Courier New', 'Courier', 'Monospace')),
                    underline=bool(run.underline),
                ))
            elif child.tag.endswith('hyperlink'):
                rel_id = child.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')
                url = ""
                if rel_id and p.part.rels and rel_id in p.part.rels:
                    url = p.part.rels[rel_id].target_ref
                for subchild in child.iterchildren():
                    if subchild.tag.endswith('r'):
                        run = Run(subchild, p)
                        text = run.text
                        if text:
                            runs.append(TextRun(
                                text=text,
                                bold=bool(run.bold),
                                italic=bool(run.italic),
                                code=(run.font.name in ('Consolas', 'Courier New', 'Courier', 'Monospace')),
                                underline=bool(run.underline),
                                link_url=url if url else None,
                            ))
    except Exception:
        if p.text:
            runs.append(TextRun(text=p.text))
    return runs

def get_formatted_text(p) -> str:
    """Extracts formatted text from a python-docx paragraph.

    Preserves bold, italic, monospace, and links as HTML tags.
    """
    parts = []
    try:
        for child in p._element.iterchildren():
            if child.tag.endswith('r'):
                run = Run(child, p)
                text = run.text
                if not text:
                    continue
                # Escape HTML special chars
                text = xml.sax.saxutils.escape(text)
                if run.bold:
                    text = f"<strong>{text}</strong>"
                if run.italic:
                    text = f"<em>{text}</em>"
                if run.font.name in ('Consolas', 'Courier New', 'Courier', 'Monospace'):
                    text = f"<code>{text}</code>"
                parts.append(text)
            elif child.tag.endswith('hyperlink'):
                h_parts = []
                for subchild in child.iterchildren():
                    if subchild.tag.endswith('r'):
                        run = Run(subchild, p)
                        text = run.text
                        if text:
                            text = xml.sax.saxutils.escape(text)
                            if run.bold:
                                text = f"<strong>{text}</strong>"
                            if run.italic:
                                text = f"<em>{text}</em>"
                            h_parts.append(text)
                
                # Retrieve link target URL
                rel_id = child.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')
                url = ""
                if rel_id and p.part.rels and rel_id in p.part.rels:
                    url = p.part.rels[rel_id].target_ref
                if url:
                    parts.append(f'<a href="{url}">{"".join(h_parts)}</a>')
                else:
                    parts.append("".join(h_parts))
    except Exception:
        # Fallback to plain text if XML traversal fails
        return xml.sax.saxutils.escape(p.text)
        
    return "".join(parts).strip()

def iter_blocks(parent):
    """Yields each paragraph or table element in parent in document reading order."""
    if isinstance(parent, DocType):
        parent_elm = parent.element.body
    else:
        parent_elm = parent._element
    for child in parent_elm.iterchildren():
        if isinstance(child, CT_P):
            yield DocxParagraph(child, parent)
        elif isinstance(child, CT_Tbl):
            yield Table(child, parent)

def parse_docx_to_ast(docx_path: str) -> BookAST:
    """Parses a DOCX file into the unified BookAST schema."""
    doc = Document(docx_path)
    
    # 1. Option B: Extract metadata from custom document properties
    custom_props = read_docx_custom_properties(docx_path)
    
    # Extract metadata from Word properties
    metadata = Metadata()
    try:
        metadata.title = doc.core_properties.title or custom_props.get('title') or "Book Title"
        metadata.author = doc.core_properties.author or custom_props.get('author') or "Author"
        metadata.subtitle = custom_props.get('subtitle')
        metadata.publisher = custom_props.get('publisher')
        metadata.language = custom_props.get('language') or "en"
    except Exception:
        pass
        
    styling = StyleConfig() # default styling
    
    # Apply custom properties (Option B) to styling config
    for k, v in custom_props.items():
        if k == 'preset':
            styling = get_preset(v.lower())
            
    for k, v in custom_props.items():
        if k == 'paper_size':
            styling.paper_size = v
        elif k == 'margin_top':
            styling.margin_top = float(v)
        elif k == 'margin_bottom':
            styling.margin_bottom = float(v)
        elif k == 'margin_left':
            styling.margin_left = float(v)
        elif k == 'margin_right':
            styling.margin_right = float(v)
        elif k == 'gutter':
            styling.gutter = float(v)
        elif k == 'font_body':
            styling.font_body = v
        elif k == 'font_headings':
            styling.font_headings = v
        elif k == 'primary_color':
            styling.primary_color = v
        elif k == 'secondary_color':
            styling.secondary_color = v

    # Read native comments (word/comments.xml)
    doc_comments = get_document_comments(docx_path)
    
    chapters = []
    current_chapter = None
    
    def start_new_chapter(title, subtitle=None):
        nonlocal current_chapter
        current_chapter = Chapter(title=title, subtitle=subtitle, blocks=[])
        chapters.append(current_chapter)
        
    blocks = list(iter_blocks(doc))
    
    # 2. Option A: Check first blocks for metadata table or YAML paragraph block
    inline_props = {}
    
    # A. Check for Metadata Table
    if blocks and isinstance(blocks[0], Table):
        tbl = blocks[0]
        possible_keys = {
            "preset", "paper_size", "font_body", "font_headings", 
            "primary_color", "secondary_color", "margin_top", 
            "margin_bottom", "margin_left", "margin_right", "gutter",
            "title", "subtitle", "author", "publisher", "language"
        }
        match_count = 0
        temp_props = {}
        for row in tbl.rows:
            if len(row.cells) == 2:
                k = row.cells[0].text.strip().lower().replace(" ", "_")
                v = row.cells[1].text.strip()
                if k in possible_keys:
                    match_count += 1
                    temp_props[k] = v
        # If it looks like a metadata table, consume it
        if match_count > 0:
            inline_props = temp_props
            blocks.pop(0)
            
    # B. Check for YAML paragraph block (delimited by '---')
    elif blocks and isinstance(blocks[0], DocxParagraph) and blocks[0].text.strip() == "---":
        yaml_lines = []
        blocks.pop(0) # pop first '---'
        while blocks:
            current_block = blocks[0]
            if isinstance(current_block, DocxParagraph):
                txt = current_block.text.strip()
                blocks.pop(0)
                if txt == "---":
                    break
                yaml_lines.append(txt)
            else:
                break
        for line in yaml_lines:
            if ":" in line:
                k, v = line.split(":", 1)
                inline_props[k.strip().lower().replace(" ", "_")] = v.strip()

    # Apply Option A Overrides (overrides Option B properties)
    if inline_props:
        for k, v in inline_props.items():
            if k == 'title':
                metadata.title = v
            elif k == 'subtitle':
                metadata.subtitle = v
            elif k == 'author':
                metadata.author = v
            elif k == 'publisher':
                metadata.publisher = v
            elif k == 'language':
                metadata.language = v
            elif k == 'preset':
                styling = get_preset(v.lower())
                
        for k, v in inline_props.items():
            if k == 'paper_size':
                styling.paper_size = v
            elif k == 'margin_top':
                styling.margin_top = float(v)
            elif k == 'margin_bottom':
                styling.margin_bottom = float(v)
            elif k == 'margin_left':
                styling.margin_left = float(v)
            elif k == 'margin_right':
                styling.margin_right = float(v)
            elif k == 'gutter':
                styling.gutter = float(v)
            elif k == 'font_body':
                styling.font_body = v
            elif k == 'font_headings':
                styling.font_headings = v
            elif k == 'primary_color':
                styling.primary_color = v
            elif k == 'secondary_color':
                styling.secondary_color = v

    # 3. Parse remaining document body elements
    i = 0
    while i < len(blocks):
        block = blocks[i]
        
        if isinstance(block, Table):
            if current_chapter is None:
                start_new_chapter("Introduction")
            
            headers = []
            rows = []
            docx_rows = list(block.rows)
            if docx_rows:
                # Treat first row as headers
                headers = [cell.text.strip() for cell in docx_rows[0].cells]
                # Treat rest of the rows as table rows
                for row in docx_rows[1:]:
                    rows.append([cell.text.strip() for cell in row.cells])
            
            current_chapter.blocks.append(ASTTable(headers=headers, rows=rows))
            i += 1
            continue
            
        p = block
        
        # Check for page breaks
        br_el = p._element.find('.//' + qn('w:br'))
        if br_el is not None and br_el.get(qn('w:type')) == 'page':
            if current_chapter:
                current_chapter.blocks.append(PageBreak())
            i += 1
            continue

        # Check for horizontal rule (paragraph with bottom border only)
        pBdr = p._element.find('.//' + qn('w:pBdr'))
        if pBdr is not None:
            bottom = pBdr.find(qn('w:bottom'))
            if bottom is not None and not p.text.strip():
                if current_chapter:
                    current_chapter.blocks.append(SceneBreak())
                i += 1
                continue

        text = p.text.strip()
        style_name = p.style.name if p.style else ""
        
        # Check if starts a new chapter (Heading 1 or custom Markdown style heading)
        if style_name == "Heading 1" or (style_name == "Normal" and text.startswith("# ") and not text.startswith("##")):
            title = text
            if title.startswith("# "):
                title = title[2:]
            if styling.heading_numbering_top != 'keep':
                from legacyryta.parser.utils import clean_heading_text
                title = clean_heading_text(title, is_chapter=True)
            # Look ahead for subtitle
            subtitle = None
            if i + 1 < len(blocks):
                next_block = blocks[i + 1]
                if isinstance(next_block, DocxParagraph) and next_block.style and next_block.style.name == "Subtitle":
                    subtitle = next_block.text.strip()
                    i += 1
            start_new_chapter(title, subtitle)
            
            # Check for comments attached to the heading paragraph XML
            try:
                for ref in p._element.findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}commentReference'):
                    c_id = ref.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}id')
                    if c_id and c_id in doc_comments:
                        current_chapter.blocks.append(Comment(text=doc_comments[c_id]))
            except Exception:
                pass
                
            i += 1
            continue
            
        if current_chapter is None:
            start_new_chapter("Introduction")
            
        # Check for drawing/image content
        img_path = extract_image_from_paragraph(p)
        if img_path:
            current_chapter.blocks.append(Image(src=img_path, caption=text, alt=text))
            
            # Check for comments attached to image paragraph
            try:
                for ref in p._element.findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}commentReference'):
                    c_id = ref.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}id')
                    if c_id and c_id in doc_comments:
                        current_chapter.blocks.append(Comment(text=doc_comments[c_id]))
            except Exception:
                pass
                
            i += 1
            continue

        # Check for callout start (::: callout-xxx)
        if text.startswith(":::") and "callout-" in text:
            parts = text[3:].strip().split(None, 1)
            callout_type = parts[0][8:] if parts else "note"
            callout_title = parts[1] if len(parts) > 1 else None
            
            # Consume blocks until closing :::
            callout_body_parts = []
            i += 1
            while i < len(blocks):
                sub_block = blocks[i]
                if isinstance(sub_block, DocxParagraph) and sub_block.text.strip() == ":::":
                    i += 1
                    break
                elif isinstance(sub_block, DocxParagraph):
                    callout_body_parts.append(get_formatted_text(sub_block))
                i += 1
            
            callout_body = "<br/>".join(callout_body_parts)
            current_chapter.blocks.append(Callout(callout_type=callout_type, title=callout_title, body=callout_body))
            continue
            
        # Check for subheadings (Heading 2-4)
        if style_name in ("Heading 2", "Heading 3", "Heading 4") or (style_name == "Normal" and text.startswith("##")):
            level = 1
            clean_text = text
            if style_name == "Heading 3":
                level = 2
            elif style_name == "Heading 4":
                level = 3
            elif text.startswith("### "):
                level = 2
                clean_text = text[4:]
            elif text.startswith("## "):
                level = 1
                clean_text = text[3:]
                
            if styling.heading_numbering_sub != 'keep':
                from legacyryta.parser.utils import clean_heading_text
                clean_text = clean_heading_text(clean_text, is_chapter=False)
                
            current_chapter.blocks.append(Heading(level=level, text=xml.sax.saxutils.escape(clean_text)))
            
            # Check for comments
            try:
                for ref in p._element.findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}commentReference'):
                    c_id = ref.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}id')
                    if c_id and c_id in doc_comments:
                        current_chapter.blocks.append(Comment(text=doc_comments[c_id]))
            except Exception:
                pass
                
            i += 1
            continue
            
        # Check for quote blocks
        if "quote" in style_name.lower() or text.startswith(">"):
            clean_text = text
            if clean_text.startswith(">"):
                clean_text = clean_text[1:].strip()
            quote_lines = [clean_text]
            i += 1
            while i < len(blocks):
                sub_block = blocks[i]
                if isinstance(sub_block, DocxParagraph) and ("quote" in (sub_block.style.name or "").lower() or sub_block.text.strip().startswith(">")):
                    sub_text = sub_block.text.strip()
                    if sub_text.startswith(">"):
                        sub_text = sub_text[1:].strip()
                    quote_lines.append(sub_text)
                    i += 1
                else:
                    break
            
            current_chapter.blocks.append(Quote(text="<br/>".join(quote_lines)))
            continue
            
        # Check for list blocks
        is_bullet = "bullet" in style_name.lower() or text.startswith(("•", "-", "* "))
        is_num = "number" in style_name.lower() or "enum" in style_name.lower() or any(text.startswith(f"{num}.") for num in range(1, 100))
        
        if is_bullet or is_num:
            ordered = is_num
            items = []
            
            while i < len(blocks):
                sub_block = blocks[i]
                if not isinstance(sub_block, DocxParagraph):
                    break
                sub_text = sub_block.text.strip()
                sub_style = sub_block.style.name or ""
                
                sub_is_bullet = "bullet" in sub_style.lower() or sub_text.startswith(("•", "-", "* "))
                sub_is_num = "number" in sub_style.lower() or "enum" in sub_style.lower() or any(sub_text.startswith(f"{num}.") for num in range(1, 100))
                
                if ordered and not sub_is_num:
                    break
                if not ordered and not sub_is_bullet:
                    break
                    
                clean_item = sub_text
                if clean_item.startswith(("•", "-", "*")):
                    clean_item = clean_item[1:].strip()
                else:
                    parts = clean_item.split(".", 1)
                    if len(parts) == 2 and parts[0].isdigit():
                        clean_item = parts[1].strip()
                        
                items.append(get_formatted_text(sub_block))
                i += 1
                
            current_chapter.blocks.append(BookList(ordered=ordered, items=items))
            continue
            
        # Standard paragraph fallback
        if text:
            runs = get_formatted_runs(p)
            from legacyryta.models.ast import runs_to_html
            formatted_text = runs_to_html(runs) if runs else xml.sax.saxutils.escape(p.text)
            current_chapter.blocks.append(Paragraph(text=formatted_text, runs=runs))
            
            # Check for comments attached to the paragraph XML
            try:
                for ref in p._element.findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}commentReference'):
                    c_id = ref.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}id')
                    if c_id and c_id in doc_comments:
                        current_chapter.blocks.append(Comment(text=doc_comments[c_id]))
            except Exception:
                pass
                
        i += 1
        
    # Extract footnotes
    try:
        from docx.opc.constants import RELATIONSHIP_TYPE as RT
        footnote_part = doc.part.rels.get(RT.FOOTNOTES, None) if hasattr(doc.part, 'rels') else None
        # Alternative: check document element for footnotes
        footnotes_el = doc.element.findall('.//' + qn('w:footnote'))
        fn_counter = 1
        for fn_el in footnotes_el:
            fn_type = fn_el.get(qn('w:type'), '')
            if fn_type in ('separator', 'continuationSeparator'):
                continue
            fn_text = ''.join(p.text for p in fn_el.findall('.//' + qn('w:t')))
            if fn_text.strip():
                target_chapter = chapters[-1] if chapters else None
                if target_chapter:
                    target_chapter.blocks.append(Footnote(marker=str(fn_counter), content=fn_text.strip()))
                fn_counter += 1
    except Exception:
        pass  # Gracefully handle if footnotes aren't available

    # Generate Table of Contents
    toc = []
    for idx, ch in enumerate(chapters):
        toc.append(TOCItem(chapter_index=idx, title=ch.title, visible=True, level=1))
        
    return BookAST(metadata=metadata, styling=styling, chapters=chapters, toc=toc)
