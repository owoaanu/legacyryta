import re

# Matches "Chapter 1:", "Chapter One -", "Part II:", "Ch. 3.", or simple numbers like "1: ", "IV - ", or "1 "
CHAPTER_PREFIX_RX = re.compile(
    r'^(?:(?:Chapter|Part|Ch\.|Section|Book)\s+(?:[0-9]+|[ivxldcm]+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty)(?:\s*[:\-\.])?\s*|(?:[0-9]+|[ivxldcm]+)(?:\s*[:\-\.]|\s+)\s*)',
    re.IGNORECASE
)

# Matches section prefixes like "1.1 ", "1.1.2. ", "A. ", "1.1.1 "
SUBHEADING_PREFIX_RX = re.compile(
    r'^(?:[0-9]+\.[0-9]+(?:\.[0-9]+)*|[a-z0-9])(?:\s*[:\-\.]|\s+)\s*',
    re.IGNORECASE
)

def clean_heading_text(text: str, is_chapter: bool) -> str:
    """Strips common numbering prefix patterns from heading titles."""
    if not text:
        return text
    if is_chapter:
        match = CHAPTER_PREFIX_RX.match(text)
        if match:
            return text[match.end():].strip()
    else:
        match = SUBHEADING_PREFIX_RX.match(text)
        if match:
            return text[match.end():].strip()
    return text

def int_to_roman(num: int) -> str:
    """Converts an integer to a Roman numeral."""
    val = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1]
    syb = ["M", "CM", "D", "CD", "C", "XC", "L", "XL", "X", "IX", "V", "IV", "I"]
    roman_num = ''
    i = 0
    while num > 0:
        for _ in range(num // val[i]):
            roman_num += syb[i]
            num -= val[i]
        i += 1
    return roman_num

def int_to_word(num: int) -> str:
    """Converts a small integer to its English word representation."""
    words = {
        1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven", 8: "Eight", 9: "Nine", 10: "Ten",
        11: "Eleven", 12: "Twelve", 13: "Thirteen", 14: "Fourteen", 15: "Fifteen", 16: "Sixteen", 17: "Seventeen",
        18: "Eighteen", 19: "Nineteen", 20: "Twenty", 21: "Twenty-One", 22: "Twenty-Two", 23: "Twenty-Three",
        24: "Twenty-Four", 25: "Twenty-Five", 26: "Twenty-Six", 27: "Twenty-Seven", 28: "Twenty-Eight",
        29: "Twenty-Nine", 30: "Thirty"
    }
    return words.get(num, str(num))
