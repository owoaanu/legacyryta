import os
from docx import Document
from docx.shared import Inches

def create_sample_docx():
    doc = Document()

    # 1. Metadata Table (Option A)
    # The parser consumes this table as styling config if keys match
    table = doc.add_table(rows=0, cols=2)
    table.autofit = False
    
    metadata_fields = [
        ("title", "The Chronicles of LegacyRyta"),
        ("subtitle", "A Word Manuscript Guide"),
        ("author", "Jane Doe"),
        ("publisher", "Antigravity Publishing"),
        ("language", "en"),
        ("preset", "modern"),
        ("paper_size", "a5"),
        ("margin_top", "2.0"),
        ("margin_bottom", "2.0"),
        ("margin_left", "2.5"),
        ("margin_right", "2.5"),
        ("gutter", "0.0"),
        ("font_body", "Lora"),
        ("font_headings", "Montserrat"),
        ("primary_color", "#1a5fb4"),
        ("secondary_color", "#26a269"),
    ]
    
    for key, val in metadata_fields:
        row_cells = table.add_row().cells
        row_cells[0].text = key
        row_cells[1].text = val

    # 2. Chapter 1
    doc.add_paragraph("Chapter 1: The Awakening", style="Heading 1")
    doc.add_paragraph("A Journey into Modern Book Design", style="Subtitle")

    p1 = doc.add_paragraph(
        "This is the first paragraph of your chapter. Because you have enabled drop caps, "
        "the first letter of this chapter (the 'T' in 'This') will be rendered as a beautiful drop cap "
        "using the font style specified in your metadata settings."
    )
    
    p2 = doc.add_paragraph(
        "You can write normal body text here. Word formatting like "
    )
    p2.add_run("bold text").bold = True
    p2.add_run(", ")
    p2.add_run("italic emphasis").italic = True
    p2.add_run(", or ")
    run_code = p2.add_run("monospace code snippets")
    run_code.font.name = "Courier New"
    p2.add_run(" will be preserved during import.")

    # 3. Section 1.1
    doc.add_paragraph("Section 1.1: Building Blocks", style="Heading 2")
    doc.add_paragraph(
        "LegacyRyta breaks your chapters down into separate, editable blocks such as paragraphs, "
        "headings, blockquotes, lists, tables, and callouts."
    )

    # 4. Blockquote
    doc.add_paragraph(
        "The art of book design is not to draw attention to the layout, "
        "but to make the reading experience as natural and elegant as possible.",
        style="Quote"
    )

    # 5. Lists
    doc.add_paragraph("Subsection 1.1.1: Lists and Details", style="Heading 3")
    doc.add_paragraph("Focus on typography and readable margins.", style="List Bullet")
    doc.add_paragraph("Leverage structural AST parsing.", style="List Bullet")
    doc.add_paragraph("Generate high-parity Typst and EPUB output.", style="List Bullet")

    doc.add_paragraph("Draft your manuscript in Markdown or Word.", style="List Number")
    doc.add_paragraph("Import it into the LegacyRyta Studio.", style="List Number")
    doc.add_paragraph("Polish typography and customize layout options.", style="List Number")
    doc.add_paragraph("Export as a publication-ready PDF.", style="List Number")

    # 6. Chapter 2
    doc.add_paragraph("Chapter 2: Advanced Elements", style="Heading 1")
    doc.add_paragraph("Section 2.1: Data Presentation", style="Heading 2")

    # Table
    tbl = doc.add_table(rows=3, cols=3)
    tbl.autofit = True
    
    # Headers
    hdr_cells = tbl.rows[0].cells
    hdr_cells[0].text = "Format"
    hdr_cells[1].text = "Pros"
    hdr_cells[2].text = "Cons"
    
    # Row 1
    r1_cells = tbl.rows[1].cells
    r1_cells[0].text = "Markdown"
    r1_cells[1].text = "Pure plain-text, version-control friendly, very fast"
    r1_cells[2].text = "Lacks visual styling in raw form"
    
    # Row 2
    r2_cells = tbl.rows[2].cells
    r2_cells[0].text = "Word (DOCX)"
    r2_cells[1].text = "WYSIWYG, popular, supports comments & tracking"
    r2_cells[2].text = "Heavy file format, binary structure"

    # Space
    doc.add_paragraph("")

    # 7. Callouts
    doc.add_paragraph("Section 2.2: Styled Information Box", style="Heading 2")
    doc.add_paragraph("::: callout-note Editorial Notice")
    doc.add_paragraph("This manuscript serves as a template to demonstrate formatting capabilities. Feel free to copy and paste this structure to start your own book!")
    doc.add_paragraph(":::")

    doc.add_paragraph("::: callout-warning Critical Guidelines")
    doc.add_paragraph("Make sure your chapter titles always begin with Heading 1 style. Subheadings should use Heading 2 or Heading 3.")
    doc.add_paragraph(":::")

    # Save to the static templates directory
    output_dir = "legacyryta/gui/static/templates"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "sample_template.docx")
    doc.save(output_path)
    print(f"Created template at: {output_path}")

if __name__ == "__main__":
    create_sample_docx()
