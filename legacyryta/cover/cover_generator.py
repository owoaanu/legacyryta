"""Full Wrap-Around Cover Generation Engine for LegacyRyta Studio (FEAT-012).

Calculates exact print-on-demand wrap cover dimensions for Amazon KDP & IngramSpark:
- Spine width based on exact page count, paper caliper, and binding type.
- Bleed, trim, spine fold, and barcode safety guides.
- Vector EAN-13 / ISBN-13 barcode generator producing publication-standard SVG barcodes.
- Typst-based vector PDF wrap cover compiler with front artwork, spine text, and back blurb.
"""
import os
import re
import math
import tempfile
from typing import Dict, Any, Optional, Tuple
from pydantic import BaseModel, Field

# Caliper specifications (inches per page)
PAPER_CALIPERS = {
    "white": 0.002252,   # 50# White paper (444 PPI)
    "cream": 0.0025,     # 55# Cream paper (400 PPI)
    "color": 0.002347,   # 60# Color interior (426 PPI)
}

PAPER_TRIM_SIZES: Dict[str, Tuple[float, float]] = {
    "6x9": (6.0, 9.0),
    "5.5x8.5": (5.5, 8.5),
    "5x8": (5.0, 8.0),
    "7x10": (7.0, 10.0),
    "8x10": (8.0, 10.0),
    "8.5x11": (8.5, 11.0),
    "a5": (5.83, 8.27),
    "a4": (8.27, 11.69),
}

# GS1 EAN-13 binary patterns
L_CODE = [
    "0001101", "0011001", "0010011", "0111101", "0100011",
    "0110001", "0101111", "0111011", "0110111", "0001011"
]
G_CODE = [
    "0100111", "0110011", "0011011", "0100001", "0011101",
    "0111001", "0000101", "0010001", "0001001", "0010111"
]
R_CODE = [
    "1110010", "1100110", "1101100", "1000010", "1011100",
    "1001110", "1010000", "1000100", "1001000", "1110100"
]
FIRST_DIGIT_PARITY = [
    "LLLLLL", "LLGLGG", "LLGGLG", "LLGGGL", "LGLLGG",
    "LGGLLG", "LGGGLL", "LGLGLG", "LGLGGL", "LGGLGL"
]

def calculate_isbn13_check_digit(digits12: str) -> int:
    """Calculates the 13th check digit for a 12-digit prefix using Modulo 10."""
    total = 0
    for idx, char in enumerate(digits12[:12]):
        weight = 1 if idx % 2 == 0 else 3
        total += int(char) * weight
    remainder = total % 10
    return 0 if remainder == 0 else 10 - remainder

def validate_isbn(isbn_str: str) -> bool:
    """Validates ISBN-10 or ISBN-13 format and check digit."""
    clean = re.sub(r'[^0-9X]', '', isbn_str.upper())
    if len(clean) == 13 and clean.isdigit():
        check = calculate_isbn13_check_digit(clean[:12])
        return check == int(clean[12])
    elif len(clean) == 10:
        total = 0
        for i in range(9):
            if not clean[i].isdigit():
                return False
            total += int(clean[i]) * (10 - i)
        last = 10 if clean[9] == 'X' else int(clean[9]) if clean[9].isdigit() else -1
        total += last
        return total % 11 == 0
    return False

def generate_isbn13_barcode_svg(
    isbn_str: Optional[str] = None,
    width: float = 2.0,
    height: float = 1.2,
    isbn: Optional[str] = None,
    width_in: Optional[float] = None,
    height_in: Optional[float] = None,
    price_code: Optional[str] = None,
) -> str:
    """Generates publication-standard EAN-13 vector SVG barcode for an ISBN."""
    raw = isbn if isbn is not None else (isbn_str or "9781234567897")
    w = width_in if width_in is not None else width
    h = height_in if height_in is not None else height
    clean = re.sub(r'[^0-9]', '', raw)
    if len(clean) < 12:
        clean = clean.ljust(12, '0')
    if len(clean) == 12:
        clean += str(calculate_isbn13_check_digit(clean))
    else:
        clean = clean[:12] + str(calculate_isbn13_check_digit(clean[:12]))

    # Construct the binary pattern (95 modules total)
    first_digit = int(clean[0])
    parity_pattern = FIRST_DIGIT_PARITY[first_digit]

    modules = ["101"]  # Left guard bar

    # Left group (6 digits)
    for i in range(6):
        digit = int(clean[i + 1])
        encoding = parity_pattern[i]
        pattern = L_CODE[digit] if encoding == 'L' else G_CODE[digit]
        modules.append(pattern)

    modules.append("01010")  # Center guard bar

    # Right group (6 digits)
    for i in range(6):
        digit = int(clean[i + 7])
        modules.append(R_CODE[digit])

    modules.append("101")  # Right guard bar

    full_binary = "".join(modules)

    # Render SVG
    svg_w = w * 96  # 96 DPI CSS pixels
    svg_h = h * 96
    quiet_margin = 12
    bar_area_width = svg_w - (2 * quiet_margin)
    module_width = bar_area_width / len(full_binary)
    bar_height = svg_h * 0.72

    rects = []
    x_cursor = quiet_margin
    for idx, bit in enumerate(full_binary):
        if bit == '1':
            # Guard bars extend slightly lower
            is_guard = (idx < 3) or (45 <= idx < 50) or (idx >= len(full_binary) - 3)
            h_bar = bar_height + (8 if is_guard else 0)
            rects.append(f'<rect x="{x_cursor:.2f}" y="8" width="{module_width + 0.1:.2f}" height="{h_bar:.2f}" fill="#000000" />')
        x_cursor += module_width

    # Formatted ISBN text at top and barcode numbers at bottom
    formatted_isbn = f"ISBN {clean[:3]}-{clean[3]}-{clean[4:8]}-{clean[8:12]}-{clean[12]}"

    svg_content = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {svg_w} {svg_h}" width="{w}in" height="{h}in">
  <rect width="100%" height="100%" fill="#ffffff" />
  <text x="{svg_w / 2}" y="7" font-family="'Courier New', monospace" font-size="7" text-anchor="middle" font-weight="bold" fill="#000000">{formatted_isbn}</text>
  {"".join(rects)}
  <text x="{svg_w * 0.28}" y="{svg_h - 4}" font-family="'Courier New', monospace" font-size="9" text-anchor="middle" font-weight="bold" fill="#000000">{clean[1:7]}</text>
  <text x="{svg_w * 0.72}" y="{svg_h - 4}" font-family="'Courier New', monospace" font-size="9" text-anchor="middle" font-weight="bold" fill="#000000">{clean[7:13]}</text>
</svg>"""
    return svg_content

def calculate_cover_dimensions(
    trim_size: str = "6x9",
    page_count: int = 200,
    paper_type: str = "white",
    binding: str = "paperback",
    bleed: Optional[float] = None
) -> Dict[str, Any]:
    """Computes exact POD wrap-around cover specifications in inches and millimeters."""
    trim_w, trim_h = PAPER_TRIM_SIZES.get(trim_size.lower(), (6.0, 9.0))
    caliper = PAPER_CALIPERS.get(paper_type.lower(), 0.002252)

    # Spine width
    if binding == "hardcover":
        # Case Laminate adds board thickness and hinge gutters
        spine_width = round(max(0.25, (page_count * caliper) + 0.06), 3)
        actual_bleed = bleed if bleed is not None else 0.625  # 0.625" wrap allowance for hardcover turn-in
        hinge_gutter = 0.375
        wrap_margin = 0.625
    else:
        spine_width = round(max(0.06, page_count * caliper), 3)
        actual_bleed = bleed if bleed is not None else 0.125  # Standard 0.125" bleed
        hinge_gutter = 0.0
        wrap_margin = 0.0

    total_width = round(actual_bleed + trim_w + spine_width + trim_w + actual_bleed, 3)
    total_height = round(actual_bleed + trim_h + actual_bleed, 3)

    # Coordinates (inches from top-left)
    back_cover_x = round(actual_bleed, 3)
    spine_x = round(actual_bleed + trim_w, 3)
    front_cover_x = round(actual_bleed + trim_w + spine_width, 3)

    # Barcode safety zone (lower right of back cover: 0.25" from trim and spine)
    barcode_w = 2.0
    barcode_h = 1.2
    barcode_x = round(back_cover_x + trim_w - 0.25 - barcode_w, 3)
    barcode_y = round(actual_bleed + trim_h - 0.25 - barcode_h, 3)

    # Text safety allowance
    text_safety_margin = 0.25

    return {
        "trim_size": trim_size,
        "trim_width": trim_w,
        "trim_height": trim_h,
        "page_count": page_count,
        "paper_type": paper_type,
        "binding": binding,
        "caliper": caliper,
        "spine_width": spine_width,
        "spine_width_mm": round(spine_width * 25.4, 2),
        "bleed": actual_bleed,
        "wrap_margin": wrap_margin,
        "hinge_margin": hinge_gutter,
        "total_width": total_width,
        "total_height": total_height,
        "total_width_mm": round(total_width * 25.4, 2),
        "total_height_mm": round(total_height * 25.4, 2),
        "back_cover_x": back_cover_x,
        "spine_x": spine_x,
        "front_cover_x": front_cover_x,
        "barcode_box": {
            "x": barcode_x,
            "y": barcode_y,
            "width": barcode_w,
            "height": barcode_h
        },
        "text_safety_margin": text_safety_margin,
        "can_have_spine_text": page_count >= (79 if binding == "paperback" else 48)
    }

def build_typst_cover_markup(
    cover_data: Dict[str, Any],
    dims: Dict[str, Any],
    show_guides: bool = False
) -> str:
    """Builds a complete, print-ready Typst wrap cover document."""
    tw = dims["total_width"]
    th = dims["total_height"]
    bleed = dims["bleed"]
    trim_w = dims["trim_width"]
    trim_h = dims["trim_height"]
    sw = dims["spine_width"]
    back_x = dims["back_cover_x"]
    spine_x = dims["spine_x"]
    front_x = dims["front_cover_x"]

    bg_color = cover_data.get("background_color", "#111827")
    spine_color = cover_data.get("spine_color", bg_color)
    title = cover_data.get("title", "Untitled Book")
    subtitle = cover_data.get("subtitle", "")
    author = cover_data.get("author", "Author Name")
    blurb = cover_data.get("blurb", "An unforgettable story of discovery, courage, and triumph.")
    author_bio = cover_data.get("author_bio", "")
    publisher = cover_data.get("publisher", "")
    isbn = cover_data.get("isbn", "9781234567897")
    front_img = cover_data.get("front_image", "")

    # Guides overlay snippet if enabled
    guides_markup = ""
    if show_guides:
        guides_markup = f"""
  // Preflight Guide Overlays
  #place(top + left, dx: {bleed}in, dy: {bleed}in, rect(width: {tw - 2*bleed}in, height: {th - 2*bleed}in, stroke: (paint: red, thickness: 0.75pt, dash: "dashed")))
  #place(top + left, dx: {spine_x}in, dy: 0in, line(start: (0pt, 0pt), end: (0pt, {th}in), stroke: (paint: blue, thickness: 0.75pt, dash: "dashed")))
  #place(top + left, dx: {front_x}in, dy: 0in, line(start: (0pt, 0pt), end: (0pt, {th}in), stroke: (paint: blue, thickness: 0.75pt, dash: "dashed")))
  #place(top + left, dx: {dims['barcode_box']['x']}in, dy: {dims['barcode_box']['y']}in, rect(width: {dims['barcode_box']['width']}in, height: {dims['barcode_box']['height']}in, stroke: (paint: green, thickness: 0.75pt, dash: "dotted")))
"""

    # Spine text logic
    spine_content = ""
    if dims["can_have_spine_text"]:
        spine_content = f"""
  #place(top + left, dx: {spine_x}in, dy: {bleed + 0.5}in,
    block(width: {sw}in, height: {trim_h - 1.0}in)[
      #align(center + horizon)[
        #rotate(-90deg)[
          #text(fill: white, size: 9pt, weight: "bold", tracking: 1.5pt)[{title.upper()}]
          #h(1.5em)
          #text(fill: luma(200), size: 8pt)[{author}]
        ]
      ]
    ]
  )
"""

    markup = f"""// Typst Wrap Cover Generated by LegacyRyta Studio
#set page(
  width: {tw}in,
  height: {th}in,
  margin: 0pt,
  fill: rgb("{bg_color}")
)
#set text(font: ("EB Garamond", "Cinzel", "Liberation Serif"), fill: white)

// Base Background Layers
#place(top + left, dx: {spine_x}in, dy: 0in, rect(width: {sw}in, height: {th}in, fill: rgb("{spine_color}")))

// BACK COVER PANEL
#place(top + left, dx: {back_x + 0.5}in, dy: {bleed + 0.8}in,
  block(width: {trim_w - 1.0}in, height: {trim_h - 1.6}in)[
    #text(size: 13pt, weight: "bold", fill: rgb("#fbbf24"))[ABOUT THE BOOK]
    #v(0.8em)
    #set par(justify: true, leading: 0.7em)
    #text(size: 10pt, fill: luma(230))[{blurb}]
    #v(1.5em)
    #if "{author_bio}" != "" [
      #text(size: 11pt, weight: "bold", fill: rgb("#fbbf24"))[ABOUT THE AUTHOR]
      #v(0.5em)
      #text(size: 9pt, fill: luma(200))[{author_bio}]
    ]
  ]
)

// SPINE PANEL
{spine_content}

// FRONT COVER PANEL
#place(top + left, dx: {front_x + 0.4}in, dy: {bleed + 1.2}in,
  block(width: {trim_w - 0.8}in, height: {trim_h - 2.0}in)[
    #align(center)[
      #text(size: 26pt, weight: "bold", font: "Cinzel", fill: white)[{title}]
      #v(0.6em)
      #if "{subtitle}" != "" [
        #text(size: 13pt, style: "italic", fill: rgb("#fbbf24"))[{subtitle}]
        #v(1.2em)
      ]
      #v(1fr)
      #text(size: 14pt, font: "Cinzel", tracking: 2pt, fill: white)[{author.upper()}]
      #if "{publisher}" != "" [
        #v(1em)
        #text(size: 8pt, fill: luma(180), tracking: 1pt)[{publisher.upper()}]
      ]
    ]
  ]
)

{guides_markup}
"""
    return markup

def compile_wrap_cover_pdf(
    cover_data: Dict[str, Any],
    dims: Dict[str, Any],
    output_pdf_path: str,
    show_guides: bool = False
) -> str:
    """Compiles a full wrap-around cover PDF using the Typst compiler."""
    import typst
    markup = build_typst_cover_markup(cover_data, dims, show_guides)
    with tempfile.NamedTemporaryFile(suffix=".typ", mode="w", encoding="utf-8", delete=False) as f:
        f.write(markup)
        temp_typ = f.name

    try:
        typst.compile(temp_typ, output=output_pdf_path)
    finally:
        if os.path.exists(temp_typ):
            try:
                os.remove(temp_typ)
            except Exception:
                pass

    return output_pdf_path
