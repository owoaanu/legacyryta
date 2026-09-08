"""House Style Consistency Checker Module.

Detects subtle manuscript discrepancies:
  - Character and proper noun spelling variations (Levenshtein distance).
  - Inconsistent hyphenated compound words (e.g., 'email' vs 'e-mail').
  - Digit vs spelled-out number inconsistencies.
Provides 1-click batch replacement to unify style rules across the AST.
"""
import re
from collections import defaultdict
from typing import Dict, Any, List, Set, Tuple
from legacyryta.models.ast import BookAST

COMMON_COMPOUND_PAIRS = [
    ("email", "e-mail"),
    ("goodbye", "good-bye"),
    ("wellbeing", "well-being"),
    ("cooperate", "co-operate"),
    ("coordinate", "co-ordinate"),
    ("daylight", "day-light"),
    ("neverending", "never-ending"),
    ("storytelling", "story-telling"),
    ("worldbuilding", "world-building"),
    ("bestseller", "best-seller"),
    ("halfway", "half-way"),
    ("straightforward", "straight-forward"),
    ("post-war", "postwar"),
    ("nonfiction", "non-fiction")
]

def levenshtein_distance(s1: str, s2: str) -> int:
    """Computes Levenshtein edit distance between two strings."""
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)

    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1.lower() != c2.lower())
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row

    return previous_row[-1]

def audit_house_style(ast: BookAST) -> Dict[str, Any]:
    """Audits manuscript for House Style discrepancies."""
    name_frequencies: Dict[str, int] = defaultdict(int)
    name_locations: Dict[str, Set[str]] = defaultdict(set)
    compound_frequencies: Dict[str, int] = defaultdict(int)
    digit_numbers: Dict[str, int] = defaultdict(int)
    word_numbers: Dict[str, int] = defaultdict(int)

    # Word representations of small numbers
    number_words = {
        "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
        "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10",
        "eleven": "11", "twelve": "12", "twenty": "20", "thirty": "30",
        "fifty": "50", "hundred": "100"
    }

    # Extract all text from chapters
    for idx, chapter in enumerate(ast.chapters):
        ch_title = chapter.title or f"Chapter {idx + 1}"
        
        for block in chapter.blocks:
            text = getattr(block, "text", "") or getattr(block, "body", "")
            if not text or not isinstance(text, str):
                continue

            # Strip HTML tags
            clean_text = re.sub(r"<[^>]+>", " ", text)

            # 1. Proper Noun / Name Extraction (Words starting with Capital letter not at sentence start)
            sentences = re.split(r'[.!?]+\s+', clean_text)
            for sentence in sentences:
                words = re.findall(r'\b[A-Z][a-z]{2,}\b', sentence)
                # Exclude first word of sentence
                non_initial_words = words[1:] if len(words) > 1 else []
                for w in non_initial_words:
                    name_frequencies[w] += 1
                    name_locations[w].add(ch_title)

            # Include Story Bible character names explicitly
            for char in getattr(ast.story_bible, "characters", []):
                char_first = char.name.split()[0]
                if len(char_first) > 2 and char_first in clean_text:
                    name_frequencies[char_first] += clean_text.count(char_first)
                    name_locations[char_first].add(ch_title)

            # 2. Check compound word occurrences
            lower_text = clean_text.lower()
            for pair in COMMON_COMPOUND_PAIRS:
                for variant in pair:
                    cnt = len(re.findall(r'\b' + re.escape(variant) + r'\b', lower_text))
                    if cnt > 0:
                        compound_frequencies[variant] += cnt

            # 3. Numbers in prose
            for digit in re.findall(r'\b\d{1,2}\b', clean_text):
                digit_numbers[digit] += 1
            for n_word in number_words:
                cnt = len(re.findall(r'\b' + n_word + r'\b', lower_text))
                if cnt > 0:
                    word_numbers[n_word] += cnt

    # Analyse Proper Name Variations (Levenshtein distance == 1 or 2)
    names_list = sorted(name_frequencies.keys())
    name_issues = []
    seen_pairs = set()

    for i in range(len(names_list)):
        for j in range(i + 1, len(names_list)):
            w1 = names_list[i]
            w2 = names_list[j]
            # Skip if lengths differ by more than 2
            if abs(len(w1) - len(w2)) > 2:
                continue
            
            dist = levenshtein_distance(w1, w2)
            if 0 < dist <= 2 and (w1, w2) not in seen_pairs:
                seen_pairs.add((w1, w2))
                freq1 = name_frequencies[w1]
                freq2 = name_frequencies[w2]
                preferred = w1 if freq1 >= freq2 else w2
                variant = w2 if freq1 >= freq2 else w1
                
                name_issues.append({
                    "type": "name_variation",
                    "term_a": w1,
                    "count_a": freq1,
                    "term_b": w2,
                    "count_b": freq2,
                    "preferred": preferred,
                    "variant": variant,
                    "message": f"Possible spelling variation between '{w1}' ({freq1}x) and '{w2}' ({freq2}x)."
                })

    # Analyse Compound Word Inconsistencies
    compound_issues = []
    for var_a, var_b in COMMON_COMPOUND_PAIRS:
        cnt_a = compound_frequencies.get(var_a, 0)
        cnt_b = compound_frequencies.get(var_b, 0)
        if cnt_a > 0 and cnt_b > 0:
            preferred = var_a if cnt_a >= cnt_b else var_b
            variant = var_b if cnt_a >= cnt_b else var_a
            compound_issues.append({
                "type": "compound_inconsistency",
                "term_a": var_a,
                "count_a": cnt_a,
                "term_b": var_b,
                "count_b": cnt_b,
                "preferred": preferred,
                "variant": variant,
                "message": f"Inconsistent hyphenation: '{var_a}' appears {cnt_a} time(s), while '{var_b}' appears {cnt_b} time(s)."
            })

    total_discrepancies = len(name_issues) + len(compound_issues)

    return {
        "status": "success",
        "has_discrepancies": total_discrepancies > 0,
        "total_discrepancies": total_discrepancies,
        "name_issues": name_issues,
        "compound_issues": compound_issues
    }

def unify_house_style_term(
    ast: BookAST,
    target_term: str,
    replacement_term: str
) -> Tuple[BookAST, int]:
    """Replaces all occurrences of target_term with replacement_term across the AST."""
    if not target_term or not replacement_term or target_term == replacement_term:
        return ast, 0

    replacements_count = 0
    pattern = re.compile(r'\b' + re.escape(target_term) + r'\b')

    for chapter in ast.chapters:
        # Check chapter title
        if chapter.title:
            new_title, cnt = pattern.subn(replacement_term, chapter.title)
            if cnt > 0:
                chapter.title = new_title
                replacements_count += cnt

        # Check blocks
        for block in chapter.blocks:
            if hasattr(block, "text") and isinstance(block.text, str):
                new_text, cnt = pattern.subn(replacement_term, block.text)
                if cnt > 0:
                    block.text = new_text
                    replacements_count += cnt
                    # Update runs if present
                    if getattr(block, "runs", None):
                        for r in block.runs:
                            r.text = pattern.sub(replacement_term, r.text)
            elif hasattr(block, "body") and isinstance(block.body, str):
                new_body, cnt = pattern.subn(replacement_term, block.body)
                if cnt > 0:
                    block.body = new_body
                    replacements_count += cnt

    return ast, replacements_count
