"""Print Economics and Cost Estimation Module.

Provides exact Print-on-Demand (POD) unit manufacturing cost calculations
and spine width metrics for Amazon KDP and IngramSpark.
"""
from typing import Dict, Any, Optional
from dataclasses import dataclass

# PPI (Pages Per Inch) standard specs for POD paper stocks
PAPER_THICKNESS_INCHES = {
    "white": 0.002252,  # ~444 PPI (50# / 74 gsm white paper)
    "cream": 0.002500,  # ~400 PPI (55# / 80 gsm cream paper)
    "color": 0.002100   # ~476 PPI (60# / 90 gsm coated color paper)
}

def calculate_spine_width(
    page_count: int,
    paper_type: str = "white",
    binding: str = "paperback"
) -> Dict[str, float]:
    """Calculates exact spine thickness in inches and millimeters.
    
    Hardcover includes additional board wrap thickness (+0.0625").
    """
    paper = paper_type.lower().strip()
    multiplier = PAPER_THICKNESS_INCHES.get(paper, PAPER_THICKNESS_INCHES["white"])
    
    spine_inches = page_count * multiplier
    if binding.lower().strip() == "hardcover":
        spine_inches += 0.0625 # 1/16" allowance for binder board
        
    spine_mm = spine_inches * 25.4
    return {
        "spine_inches": round(spine_inches, 4),
        "spine_mm": round(spine_mm, 2)
    }

def calculate_kdp_cost(
    page_count: int,
    interior_type: str = "black_white",
    paper_type: str = "white",
    binding: str = "paperback",
    currency: str = "USD"
) -> Dict[str, Any]:
    """Calculates Amazon KDP unit manufacturing printing cost.
    
    Interior Types:
      - black_white
      - standard_color
      - premium_color
    """
    currency = currency.upper().strip()
    interior = interior_type.lower().strip()
    binding = binding.lower().strip()
    
    pages = max(24, page_count)
    
    # KDP Pricing Tables (US, UK, EUR)
    if binding == "hardcover":
        # KDP Hardcover available for 75 to 550 pages
        if currency == "GBP":
            fixed_cost = 4.80
            per_page = 0.009 if interior == "black_white" else 0.045
        elif currency == "EUR":
            fixed_cost = 5.60
            per_page = 0.012 if interior == "black_white" else 0.055
        else: # USD
            fixed_cost = 6.80
            per_page = 0.012 if interior == "black_white" else 0.065
    else:
        # Paperback
        if interior == "standard_color":
            if currency == "GBP":
                fixed_cost = 0.70
                per_page = 0.020
            elif currency == "EUR":
                fixed_cost = 0.75
                per_page = 0.025
            else: # USD
                fixed_cost = 1.00
                per_page = 0.027
        elif interior == "premium_color":
            if currency == "GBP":
                fixed_cost = 0.70
                per_page = 0.045
            elif currency == "EUR":
                fixed_cost = 0.75
                per_page = 0.055
            else: # USD
                fixed_cost = 1.00
                per_page = 0.065
        else:
            # Black & White
            if pages < 110:
                # Under 110 pages KDP US charges flat fee
                if currency == "GBP":
                    fixed_cost = 1.70
                    per_page = 0.0
                elif currency == "EUR":
                    fixed_cost = 1.90
                    per_page = 0.0
                else: # USD
                    fixed_cost = 2.30
                    per_page = 0.0
            else:
                if currency == "GBP":
                    fixed_cost = 0.70
                    per_page = 0.009
                elif currency == "EUR":
                    fixed_cost = 0.75
                    per_page = 0.012
                else: # USD
                    fixed_cost = 1.00
                    per_page = 0.012

    unit_cost = fixed_cost + (pages * per_page)
    min_list_price = round(unit_cost / 0.60, 2) # KDP 60% standard royalty threshold
    
    spine = calculate_spine_width(pages, paper_type, binding)

    return {
        "platform": "Amazon KDP",
        "currency": currency,
        "page_count": pages,
        "binding": binding,
        "interior_type": interior,
        "fixed_cost": round(fixed_cost, 2),
        "per_page_cost": round(per_page, 4),
        "unit_printing_cost": round(unit_cost, 2),
        "min_list_price_for_profit": min_list_price,
        "spine": spine
    }

def calculate_ingramspark_cost(
    page_count: int,
    interior_type: str = "black_white",
    paper_type: str = "white",
    binding: str = "paperback",
    currency: str = "USD"
) -> Dict[str, Any]:
    """Calculates IngramSpark unit manufacturing cost estimate."""
    currency = currency.upper().strip()
    interior = interior_type.lower().strip()
    binding = binding.lower().strip()
    pages = max(18, page_count)
    
    if binding == "hardcover":
        base_fee = 7.50
        per_page = 0.013 if interior == "black_white" else 0.048
    else:
        base_fee = 1.50
        per_page = 0.013 if interior == "black_white" else 0.035
        
    if currency == "GBP":
        base_fee *= 0.80
        per_page *= 0.80
    elif currency == "EUR":
        base_fee *= 0.92
        per_page *= 0.92
        
    unit_cost = base_fee + (pages * per_page)
    spine = calculate_spine_width(pages, paper_type, binding)
    
    return {
        "platform": "IngramSpark",
        "currency": currency,
        "page_count": pages,
        "binding": binding,
        "interior_type": interior,
        "fixed_cost": round(base_fee, 2),
        "per_page_cost": round(per_page, 4),
        "unit_printing_cost": round(unit_cost, 2),
        "spine": spine
    }

def estimate_book_print_economics(
    page_count: int,
    retail_price: Optional[float] = None,
    paper_type: str = "white",
    binding: str = "paperback",
    interior_type: str = "black_white",
    currency: str = "USD"
) -> Dict[str, Any]:
    """Full print economics report comparing KDP and IngramSpark with royalty projections."""
    kdp = calculate_kdp_cost(page_count, interior_type, paper_type, binding, currency)
    ingram = calculate_ingramspark_cost(page_count, interior_type, paper_type, binding, currency)
    spine = calculate_spine_width(page_count, paper_type, binding)
    
    kdp_royalty = None
    ingram_royalty = None
    if retail_price is not None and retail_price > 0:
        # KDP standard royalty: (60% * Retail Price) - Print Cost
        kdp_royalty = round(max(0.0, (0.60 * retail_price) - kdp["unit_printing_cost"]), 2)
        # Ingram wholesale distribution (assuming standard 55% wholesale discount: 45% publisher share - print cost)
        ingram_royalty = round(max(0.0, (0.45 * retail_price) - ingram["unit_printing_cost"]), 2)

    return {
        "page_count": page_count,
        "paper_type": paper_type,
        "binding": binding,
        "interior_type": interior_type,
        "currency": currency,
        "retail_price": retail_price,
        "spine": spine,
        "kdp": kdp,
        "ingramspark": ingram,
        "kdp_estimated_royalty": kdp_royalty,
        "ingram_estimated_royalty": ingram_royalty
    }
