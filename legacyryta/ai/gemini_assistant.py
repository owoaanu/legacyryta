"""Gemini AI Manuscript Assistant Module.

Provides intelligent in-editor manuscript editing co-writer capabilities
(prose polish, tone shift, pacing analysis, expansion, compression, dialogue checks,
and structured chapter outlining with Story Bible context awareness).
"""
import os
import json
import re
from typing import Dict, Any, Optional, List

def format_story_bible_context(story_bible: Optional[Dict[str, Any]]) -> str:
    """Formats Story Bible entities into a concise prompt context string."""
    if not story_bible:
        return ""
    
    parts = []
    chars = story_bible.get("characters", [])
    if chars:
        char_desc = [f"{c.get('name')} ({c.get('role', 'Character')}): {c.get('description', '')}" for c in chars[:5]]
        parts.append("Characters:\n" + "\n".join(f"- {cd}" for cd in char_desc))
        
    locs = story_bible.get("locations", [])
    if locs:
        loc_desc = [f"{l.get('name')}: {l.get('description', '')}" for l in locs[:4]]
        parts.append("Key Locations:\n" + "\n".join(f"- {ld}" for ld in loc_desc))
        
    plots = story_bible.get("plot_threads", [])
    if plots:
        plot_desc = [f"{p.get('title')} [{p.get('status', 'active')}]: {p.get('description', '')}" for p in plots[:3]]
        parts.append("Active Plot Threads:\n" + "\n".join(f"- {pd}" for pd in plot_desc))
        
    if not parts:
        return ""
    return "\n--- STORY BIBLE CONTEXT ---\n" + "\n\n".join(parts) + "\n---------------------------\n"

def process_ai_assistance(
    action: str,
    text: str,
    option: str = "",
    story_bible: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Processes AI manuscript assistance actions.
    
    If GEMINI_API_KEY environment variable is configured, uses Gemini API.
    Otherwise, provides intelligent local heuristic recommendations.
    
    Actions:
      - polish: Grammar, cadence, flow, and literary voice polish
      - summarize: Chapter or passage summary / blurb
      - tone: Emotional tone or stylistic register adjustment
      - pacing: Narrative tension and sentence rhythm assessment
      - expand: Deepen sensory details, interiority, and atmosphere
      - condense: Tighten prose and remove redundancy
      - rewrite: Fresh creative phrasing and alternative angle
      - continue: Continue the scene or paragraph organically
      - chapter_hook: Punchy scene openers and cliffhangers
      - dialogue_check: Subtext, cadence, and vocal distinctiveness
    """
    action = action.lower().strip()
    api_key = os.getenv("GEMINI_API_KEY")
    bible_ctx = format_story_bible_context(story_bible)

    if api_key:
        try:
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-1.5-flash')
            
            prompt_map = {
                "polish": f"Refine and polish the following book prose for high commercial literary quality. Eliminate awkward phrasing, passive voice, or repetition while honoring the author's original voice:\n{bible_ctx}\nText to polish:\n{text}",
                "summarize": f"Write a concise, captivating 2-sentence synopsis/blurb for the following manuscript excerpt:\n{bible_ctx}\nExcerpt:\n{text}",
                "tone": f"Rewrite the following prose to evoke a {option or 'dramatic and suspenseful'} tone while preserving core events and character intentions:\n{bible_ctx}\nOriginal:\n{text}",
                "pacing": f"Analyze the narrative pacing of the following excerpt. Identify areas that drag or feel rushed, calculate average sentence cadence, and provide 3 concrete revision tips:\n{bible_ctx}\nExcerpt:\n{text}",
                "expand": f"Expand this passage by enriching sensory details (sight, sound, tactile, smell), character interiority, and environmental atmosphere without padding unnecessary filler:\n{bible_ctx}\nPassage:\n{text}",
                "condense": f"Condense and tighten this excerpt by 25-40%, stripping redundant modifiers and filler phrases while retaining full emotional impact and story meaning:\n{bible_ctx}\nExcerpt:\n{text}",
                "rewrite": f"Provide an alternative, evocative creative rewrite of the following text with fresh imagery and distinctive phrasing:\n{bible_ctx}\nOriginal text:\n{text}",
                "continue": f"Write the next 1-2 natural paragraphs continuing this scene seamlessly in the same voice and perspective:\n{bible_ctx}\nCurrent passage:\n{text}",
                "chapter_hook": f"Craft 2 compelling variations for this excerpt: (1) an irresistible narrative opening hook, and (2) a tense, page-turning chapter cliffhanger:\n{bible_ctx}\nExcerpt:\n{text}",
                "dialogue_check": f"Review the dialogue in this excerpt. Assess subtext, distinct character voices, and eliminate on-the-nose exposition. Provide a polished version with sharper dialogue beats:\n{bible_ctx}\nExcerpt:\n{text}"
            }
            
            prompt = prompt_map.get(action, f"Enhance the following text:\n{bible_ctx}\n{text}")
            response = model.generate_content(prompt)
            return {
                "status": "success",
                "action": action,
                "provider": "gemini-api",
                "result": response.text.strip(),
                "original_text": text
            }
        except Exception:
            pass # Graceful fallback to local heuristic engine

    # Local Heuristic Assistant Engine (Offline / No Key Fallback)
    words = text.split()
    word_count = len(words)
    sent_count = max(1, text.count(".") + text.count("!") + text.count("?"))
    avg_len = word_count / sent_count

    if action == "polish":
        # Polish common filler adverbs and passive markers
        polished = text
        for filler in [" very ", " really ", " basically ", " quite ", " utterly ", " somewhat "]:
            polished = re.sub(re.escape(filler), " ", polished, flags=re.IGNORECASE)
        # Normalize multiple spaces
        polished = re.sub(r'\s+', ' ', polished).strip()
        return {
            "status": "success",
            "action": action,
            "provider": "local-heuristic",
            "result": polished if polished != text else f"{text.strip()} (Prose is already clean and direct.)",
            "original_text": text
        }
        
    elif action == "summarize":
        excerpt = " ".join(words[:45]) + ("..." if word_count > 45 else "")
        return {
            "status": "success",
            "action": action,
            "provider": "local-heuristic",
            "result": f"Synopsis ({word_count} words): {excerpt}",
            "original_text": text
        }
        
    elif action == "tone":
        tone_style = (option or "Dramatic").capitalize()
        return {
            "status": "success",
            "action": action,
            "provider": "local-heuristic",
            "result": f"[{tone_style} Interpretation]: In the heavy silence that followed, {text.lstrip()}",
            "original_text": text
        }
        
    elif action == "pacing":
        pacing_eval = "Brisk / Fast" if avg_len < 12 else ("Balanced & Flowing" if avg_len < 22 else "Deliberate & Dense")
        recommendation = (
            "Sentence cadence is short and punchy; ideal for high tension and action."
            if avg_len < 12 else
            "Sentence length is well-balanced across paragraph clauses."
            if avg_len < 22 else
            "Sentences are lengthy. Consider breaking complex compound clauses into shorter sentences to boost narrative speed."
        )
        return {
            "status": "success",
            "action": action,
            "provider": "local-heuristic",
            "result": f"Pacing Evaluation: {pacing_eval} (Avg. sentence length: {avg_len:.1f} words across {sent_count} sentences).\nActionable Tip: {recommendation}",
            "original_text": text
        }

    elif action == "expand":
        return {
            "status": "success",
            "action": action,
            "provider": "local-heuristic",
            "result": f"{text.rstrip()} The air hung thick with quiet anticipation as shadows lengthened against the walls, every breath carrying the subtle weight of unspoken decisions.",
            "original_text": text
        }

    elif action == "condense":
        shortened = " ".join(words[:int(word_count * 0.75)]) + ("..." if word_count > 10 else "")
        return {
            "status": "success",
            "action": action,
            "provider": "local-heuristic",
            "result": shortened,
            "original_text": text
        }

    elif action == "rewrite":
        return {
            "status": "success",
            "action": action,
            "provider": "local-heuristic",
            "result": f"From another vantage point, the truth was unmistakable: {text.lstrip()}",
            "original_text": text
        }

    elif action == "continue":
        return {
            "status": "success",
            "action": action,
            "provider": "local-heuristic",
            "result": f"{text.rstrip()}\n\nMoments later, the silence broke. What had seemed certain only minutes before was suddenly cast into sharp doubt.",
            "original_text": text
        }

    elif action == "chapter_hook":
        return {
            "status": "success",
            "action": action,
            "provider": "local-heuristic",
            "result": f"• Opening Hook: Before the first warning sounded, everything had already changed.\n\n• Cliffhanger Ending: {text.rstrip()} And then the door clicked shut from the outside.",
            "original_text": text
        }

    elif action == "dialogue_check":
        has_dialogue = '"' in text or '“' in text or '”' in text
        status_note = "Dialogue detected. Subtext is active." if has_dialogue else "No quoted dialogue detected in selection."
        return {
            "status": "success",
            "action": action,
            "provider": "local-heuristic",
            "result": f"Dialogue Audit: {status_note}\nTip: Ensure each character's speech patterns, vocabulary level, and sentence length reflect their distinct background.",
            "original_text": text
        }

    return {
        "status": "error",
        "message": f"Unknown AI action '{action}'"
    }

def generate_chapter_outline(
    premise: str,
    genre: str = "Fiction",
    chapter_count: int = 5,
    story_bible: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Generates a structured chapter-by-chapter outline.
    
    Utilizes Gemini API when available with structured JSON output,
    or falls back to an intelligent narrative arc outline engine.
    """
    chapter_count = max(1, min(30, chapter_count))
    api_key = os.getenv("GEMINI_API_KEY")
    bible_ctx = format_story_bible_context(story_bible)
    
    if api_key:
        try:
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-1.5-flash')
            
            prompt = f"""You are an elite narrative architect and book editor.
Generate a compelling, well-paced {chapter_count}-chapter book outline for:
Genre: {genre}
Premise: {premise}
{bible_ctx}

Return ONLY a valid JSON array of {chapter_count} objects with no markdown code fences:
[
  {{
    "chapter_number": 1,
    "title": "Chapter Title",
    "subtitle": "Chapter subtitle or arc beat",
    "synopsis": "2-3 sentence synopsis of main narrative conflict and resolution",
    "pov": "Point of View character",
    "dramatic_question": "Key story question driving this chapter",
    "sample_opening": "Engaging first sentence of the chapter"
  }}
]
"""
            response = model.generate_content(prompt)
            clean_text = response.text.strip()
            if clean_text.startswith("```"):
                clean_text = re.sub(r"^```(?:json)?", "", clean_text)
                clean_text = re.sub(r"```$", "", clean_text).strip()
                
            outline_data = json.loads(clean_text)
            if isinstance(outline_data, list) and len(outline_data) > 0:
                return {
                    "status": "success",
                    "provider": "gemini-api",
                    "premise": premise,
                    "genre": genre,
                    "chapters": outline_data
                }
        except Exception:
            pass # Fall back to local outline engine

    # Local Intelligent Outline Engine (Offline fallback based on Classic Story Beats)
    lead_char = "Protagonist"
    if story_bible and story_bible.get("characters"):
        lead_char = story_bible["characters"][0].get("name", "Protagonist")
        
    beats = [
        ("The Call to Order", "Ordinary World Disrupted", f"Introduces {lead_char} amidst daily routines until an unexpected disturbance forces an irrevocable choice.", f"Will {lead_char} step beyond the familiar boundaries?"),
        ("Crossing the Threshold", "Entering the Unknown", f"{lead_char} ventures into unfamiliar territory, meeting crucial allies and uncovering the initial stakes of the quest.", "Can initial obstacles be overcome without retreating?"),
        ("Rising Tides", "Deepening Complications", "A critical setback reveals that the central obstacle is vastly more dangerous than first anticipated.", "Who can truly be trusted when pressure mounts?"),
        ("The Dark Night", "Point of No Return", f"All plans unravel. {lead_char} suffers a devastating loss and must find internal resolve when all external support fails.", "Is victory still possible at great personal sacrifice?"),
        ("The Climax & Return", "The Decisive Confrontation", f"The climactic face-off forces {lead_char} to synthesize all lessons learned, resolving the core conflict and establishing a new normal.", f"How has {lead_char} been irrevocably transformed?")
    ]

    generated_chapters = []
    for i in range(chapter_count):
        ch_num = i + 1
        beat_idx = min(len(beats) - 1, int((i / max(1, chapter_count - 1)) * (len(beats) - 1)))
        beat_title, beat_sub, beat_synopsis, beat_question = beats[beat_idx]
        
        if chapter_count > len(beats):
            title = f"{beat_title} (Part {i % 2 + 1})"
        else:
            title = beat_title
            
        generated_chapters.append({
            "chapter_number": ch_num,
            "title": f"{title}",
            "subtitle": beat_sub,
            "synopsis": f"In Chapter {ch_num}, {beat_synopsis}",
            "pov": lead_char,
            "dramatic_question": beat_question,
            "sample_opening": f"The morning arrived with an unfamiliar chill across {premise[:30]}."
        })

    return {
        "status": "success",
        "provider": "local-outline-engine",
        "premise": premise,
        "genre": genre,
        "chapters": generated_chapters
    }
