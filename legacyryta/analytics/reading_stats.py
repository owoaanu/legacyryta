"""Reading Statistics & Analytics Engine for LegacyRyta Studio (FEAT-017).

Provides comprehensive manuscript metrics:
- Flesch Reading Ease & Flesch-Kincaid Grade Level
- Estimated silent reading, fast reading, and audiobook narration durations
- Dialogue vs. Narrative prose ratio analysis
- Vocabulary richness and lexical diversity (Type-Token Ratio)
- Per-chapter word count and pacing progression breakdown
"""
import re
from typing import Dict, Any, List, Tuple
from legacyryta.models.ast import BookAST

def count_syllables(word: str) -> int:
    """Estimates the number of syllables in an English word using phonetic heuristics."""
    word = re.sub(r'[^a-zA-Z]', '', word).lower()
    if not word:
        return 0
    if len(word) <= 3:
        return 1

    # Remove silent 'e' at the end (unless ending in -le preceded by a consonant)
    if word.endswith('e') and not (word.endswith('le') and len(word) > 2 and word[-3] not in 'aeiouy'):
        word = word[:-1]

    # Handle past tense -ed (e.g., walked = 1, wanted = 2)
    if word.endswith('ed') and len(word) > 3 and word[-3] not in 'dt':
        word = word[:-2]

    # Count vowel sequences
    vowel_groups = re.findall(r'[aeiouy]+', word)
    count = len(vowel_groups)

    # Specific common diphthong adjustments
    if word.endswith('sm'):  # e.g., realism, rhythm
        count += 1

    return max(1, count)

def compute_flesch_reading_ease(total_words: int, total_sentences: int, total_syllables: int) -> float:
    """Computes Flesch Reading Ease score (0 to 100+)."""
    if total_words == 0 or total_sentences == 0:
        return 0.0
    asl = total_words / total_sentences  # Average Sentence Length
    asw = total_syllables / total_words  # Average Syllables per Word
    score = 206.835 - (1.015 * asl) - (84.6 * asw)
    return round(max(0.0, min(100.0, score)), 1)

def compute_flesch_kincaid_grade(total_words: int, total_sentences: int, total_syllables: int) -> float:
    """Computes Flesch-Kincaid Grade Level corresponding to US school grades."""
    if total_words == 0 or total_sentences == 0:
        return 0.0
    asl = total_words / total_sentences
    asw = total_syllables / total_words
    grade = (0.39 * asl) + (11.8 * asw) - 15.59
    return round(max(0.0, grade), 1)

def get_reading_level_label(reading_ease: float) -> Tuple[str, str]:
    """Returns qualitative grade label and audience description."""
    if reading_ease >= 90.0:
        return "Very Easy", "5th Grade (Elementary / Comic books)"
    elif reading_ease >= 80.0:
        return "Easy", "6th Grade (Conversational / Middle Grade Fiction)"
    elif reading_ease >= 70.0:
        return "Fairly Easy", "7th Grade (Young Adult / Accessible Prose)"
    elif reading_ease >= 60.0:
        return "Standard", "8th–9th Grade (Commercial Bestsellers & Fiction)"
    elif reading_ease >= 50.0:
        return "Fairly Difficult", "10th–12th Grade (Literary Fiction & Journalism)"
    elif reading_ease >= 30.0:
        return "Difficult", "College Level (Academic / Dense Narrative)"
    else:
        return "Very Difficult", "Graduate Level (Complex / Scholarly)"

def extract_dialogue_and_narrative(text: str) -> Tuple[int, int]:
    """Splits text into dialogue (within quotes) and narrative prose, returning word counts."""
    if not text:
        return 0, 0

    # Match text inside double quotes, curly quotes, or guillemets
    dialogue_matches = re.findall(r'["“«][^"”»]*["”»]', text)
    dialogue_text = " ".join(dialogue_matches)

    # Narrative is whatever remains outside quotes
    narrative_text = re.sub(r'["“«][^"”»]*["”»]', ' ', text)

    dialogue_words = len(re.findall(r'\b\w+\b', dialogue_text))
    narrative_words = len(re.findall(r'\b\w+\b', narrative_text))

    return dialogue_words, narrative_words

def format_reading_time(minutes: float) -> str:
    """Formats reading minutes into a clean human string (e.g. '2h 15m' or '45 min')."""
    mins = max(1, round(minutes))
    if mins < 60:
        return f"{mins} min"
    hours = mins // 60
    remaining_mins = mins % 60
    return f"{hours}h {remaining_mins}m" if remaining_mins > 0 else f"{hours}h"

def analyze_manuscript_reading_stats(ast: BookAST) -> Dict[str, Any]:
    """Computes comprehensive reading analytics across the BookAST."""
    total_words = 0
    total_characters = 0
    total_sentences = 0
    total_paragraphs = 0
    total_syllables = 0
    all_words_list: List[str] = []

    total_dialogue_words = 0
    total_narrative_words = 0

    chapter_stats: List[Dict[str, Any]] = []

    for idx, chapter in enumerate(ast.chapters):
        ch_title = chapter.title or f"Chapter {idx + 1}"
        ch_text_parts = []
        ch_paragraphs = 0

        for block in chapter.blocks:
            t = getattr(block, "text", "") or getattr(block, "body", "")
            if not t or not isinstance(t, str):
                continue
            # Strip HTML tags
            clean_t = re.sub(r"<[^>]+>", " ", t).strip()
            if clean_t:
                ch_text_parts.append(clean_t)
                ch_paragraphs += 1

        ch_full_text = " ".join(ch_text_parts)
        ch_words = re.findall(r'\b[a-zA-Z0-9_\'-]+\b', ch_full_text)
        ch_word_count = len(ch_words)

        # Sentence split
        ch_sentences = [s.strip() for s in re.split(r'[.!?]+(?:\s+|$)', ch_full_text) if s.strip()]
        ch_sentence_count = max(1, len(ch_sentences))

        # Syllables
        ch_syllable_count = sum(count_syllables(w) for w in ch_words)

        # Dialogue vs Narrative
        ch_dial_words, ch_narr_words = extract_dialogue_and_narrative(ch_full_text)

        # Per-chapter ease
        ch_ease = compute_flesch_reading_ease(ch_word_count, ch_sentence_count, ch_syllable_count)
        ch_grade = compute_flesch_kincaid_grade(ch_word_count, ch_sentence_count, ch_syllable_count)

        ch_total_prose = ch_dial_words + ch_narr_words
        ch_dial_percent = round((ch_dial_words / ch_total_prose * 100), 1) if ch_total_prose > 0 else 0.0
        ch_narr_percent = round((ch_narr_words / ch_total_prose * 100), 1) if ch_total_prose > 0 else 100.0

        # Accumulate totals
        total_words += ch_word_count
        total_characters += sum(len(w) for w in ch_words)
        total_sentences += ch_sentence_count
        total_paragraphs += ch_paragraphs
        total_syllables += ch_syllable_count
        all_words_list.extend([w.lower() for w in ch_words])

        total_dialogue_words += ch_dial_words
        total_narrative_words += ch_narr_words

        chapter_stats.append({
            "chapter_index": idx,
            "title": ch_title,
            "word_count": ch_word_count,
            "reading_time_minutes": round(ch_word_count / 225.0, 1),
            "flesch_reading_ease": ch_ease,
            "grade_level": ch_grade,
            "dialogue_percent": ch_dial_percent,
            "narrative_percent": ch_narr_percent
        })

    # Overall Metrics
    overall_sentences = max(1, total_sentences)
    overall_ease = compute_flesch_reading_ease(total_words, overall_sentences, total_syllables)
    overall_grade = compute_flesch_kincaid_grade(total_words, overall_sentences, total_syllables)
    ease_label, ease_audience = get_reading_level_label(overall_ease)

    # Reading Times
    avg_minutes = total_words / 225.0
    slow_audiobook_minutes = total_words / 150.0
    fast_skim_minutes = total_words / 300.0

    # Dialogue / Narrative Split
    combined_prose = total_dialogue_words + total_narrative_words
    overall_dial_percent = round((total_dialogue_words / combined_prose * 100), 1) if combined_prose > 0 else 0.0
    overall_narr_percent = round((total_narrative_words / combined_prose * 100), 1) if combined_prose > 0 else 100.0

    # Vocabulary diversity (Type-Token Ratio)
    unique_words_set = set(all_words_list)
    unique_words_count = len(unique_words_set)
    ttr = round((unique_words_count / total_words), 3) if total_words > 0 else 0.0
    lexical_diversity_percent = round(ttr * 100, 1)

    return {
        "status": "success",
        "total_words": total_words,
        "total_characters": total_characters,
        "total_sentences": total_sentences,
        "total_paragraphs": total_paragraphs,
        "reading_time": {
            "average_wpm": 225,
            "minutes": round(avg_minutes, 1),
            "formatted": format_reading_time(avg_minutes),
            "slow_audiobook_minutes": round(slow_audiobook_minutes, 1),
            "slow_audiobook_formatted": format_reading_time(slow_audiobook_minutes),
            "fast_skim_minutes": round(fast_skim_minutes, 1),
            "fast_skim_formatted": format_reading_time(fast_skim_minutes),
        },
        "readability": {
            "flesch_reading_ease": overall_ease,
            "flesch_kincaid_grade": overall_grade,
            "reading_level_label": ease_label,
            "target_audience": ease_audience
        },
        "dialogue_narrative": {
            "dialogue_words": total_dialogue_words,
            "narrative_words": total_narrative_words,
            "dialogue_percent": overall_dial_percent,
            "narrative_percent": overall_narr_percent
        },
        "vocabulary": {
            "unique_words": unique_words_count,
            "type_token_ratio": ttr,
            "lexical_diversity_percent": lexical_diversity_percent
        },
        "chapters": chapter_stats
    }
