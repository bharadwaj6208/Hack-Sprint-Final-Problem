import unicodedata
import re
from langdetect import detect, detect_langs, LangDetectException
from dataclasses import dataclass

# Optional — only needed if you install fasttext
# import fasttext
# ft_model = fasttext.load_model("lid.176.bin")  # download from fastText website

CONFIDENCE_THRESHOLD = 0.85

# ISO 639-1 codes your system supports
SUPPORTED_LANGUAGES = {
    "en", "hi", "sa", "ta", "te", "kn", "ml",
    "bn", "gu", "mr", "pa", "ur", "or", "as"
}

# Unicode block ranges for script detection
SCRIPT_RANGES = {
    "devanagari": (0x0900, 0x097F),   # Hindi, Sanskrit, Marathi
    "tamil":      (0x0B80, 0x0BFF),
    "telugu":     (0x0C00, 0x0C7F),
    "kannada":    (0x0C80, 0x0CFF),
    "malayalam":  (0x0D00, 0x0D7F),
    "bengali":    (0x0980, 0x09FF),
    "gujarati":   (0x0A80, 0x0AFF),
    "gurmukhi":   (0x0A00, 0x0A7F),   # Punjabi
    "arabic":     (0x0600, 0x06FF),   # Urdu
    "latin":      (0x0000, 0x007F),
}

# Maps detected script → most likely language code
SCRIPT_TO_LANG = {
    "devanagari": "hi",    # could be sa, mr — langdetect refines this
    "tamil":      "ta",
    "telugu":     "te",
    "kannada":    "kn",
    "malayalam":  "ml",
    "bengali":    "bn",
    "gujarati":   "gu",
    "gurmukhi":   "pa",
    "arabic":     "ur",
    "latin":      None,    # could be anything — need langdetect
}


@dataclass
class DetectionResult:
    language: str          # ISO 639-1 code, e.g. "hi"
    script: str            # e.g. "devanagari"
    confidence: float      # 0.0 – 1.0
    is_supported: bool
    fallback_used: bool    # True if fastText was used


from typing import Optional, Any

def detect_script(text: str) -> str:
    """
    Identifies the dominant Unicode script in the text.
    Returns the script name (e.g. 'devanagari') or 'latin'.
    """
    script_counts: dict[str, int] = {name: 0 for name in SCRIPT_RANGES}

    for char in text:
        cp = ord(char)
        for script, (lo, hi) in SCRIPT_RANGES.items():
            if lo <= cp <= hi:
                script_counts[script] += 1
                break

    dominant = max(script_counts, key=lambda k: script_counts[k])
    # If no non-Latin characters found, default to latin
    if script_counts[dominant] == 0:
        return "latin"
    return dominant


def detect_language(text: str, hint: Optional[str] = None) -> DetectionResult:
    """
    Main entry point. Returns a DetectionResult with language + script.

    Args:
        text: The raw user message.
        hint: Optional ISO code from the frontend language picker.
    """
    # ── 1. Trust a UI hint immediately ───────────────────────
    if hint and hint in SUPPORTED_LANGUAGES:
        script = detect_script(text)
        return DetectionResult(
            language=hint,
            script=script,
            confidence=1.0,
            is_supported=True,
            fallback_used=False
        )

    # ── 2. Detect script first — fast, rule-based ────────────
    script = detect_script(text)
    script_lang = SCRIPT_TO_LANG.get(script)

    # Non-Latin scripts are almost certainly identified by script alone
    # (e.g. Tamil script → ta). Use langdetect to confirm.
    if script_lang and script != "latin":
        try:
            results = detect_langs(text)   # returns list ordered by probability
            top = results[0]
            if top.prob >= CONFIDENCE_THRESHOLD:
                return DetectionResult(
                    language=top.lang,
                    script=script,
                    confidence=round(top.prob, 3),
                    is_supported=top.lang in SUPPORTED_LANGUAGES,
                    fallback_used=False
                )
        except LangDetectException:
            pass

        # Script gave us a strong signal even if langdetect wobbled
        return DetectionResult(
            language=script_lang,
            script=script,
            confidence=0.80,
            is_supported=script_lang in SUPPORTED_LANGUAGES,
            fallback_used=False
        )

    # ── 3. Latin script — run langdetect ─────────────────────
    try:
        results = detect_langs(text)
        top = results[0]

        if top.prob >= CONFIDENCE_THRESHOLD:
            return DetectionResult(
                language=top.lang,
                script="latin",
                confidence=round(top.prob, 3),
                is_supported=top.lang in SUPPORTED_LANGUAGES,
                fallback_used=False
            )

        # ── 4. Low confidence — fallback to fastText ─────────
        # Uncomment if you install fastText:
        # ft_result = ft_model.predict(text.replace("\n", " "), k=1)
        # lang_code = ft_result[0][0].replace("__label__", "")
        # confidence = float(ft_result[1][0])
        # return DetectionResult(
        #     language=lang_code,
        #     script="latin",
        #     confidence=round(confidence, 3),
        #     is_supported=lang_code in SUPPORTED_LANGUAGES,
        #     fallback_used=True
        # )

        # Without fastText, fall back to langdetect's best guess
        return DetectionResult(
            language=top.lang,
            script="latin",
            confidence=round(top.prob, 3),
            is_supported=top.lang in SUPPORTED_LANGUAGES,
            fallback_used=False
        )

    except LangDetectException:
        # Absolute fallback — assume English
        return DetectionResult(
            language="en",
            script="latin",
            confidence=0.0,
            is_supported=True,
            fallback_used=True
        )


def is_sanskrit_transliteration(text: str) -> bool:
    """
    Heuristic: detects Sanskrit written in Latin script (IAST/ITRANS).
    Looks for common diacritics and Sanskrit word patterns.
    e.g. "dharma", "ātman", "śānti", "ṛta"
    """
    # IAST diacritic characters used in Sanskrit romanisation
    iast_chars = set("āīūṛṝḷṃḥśṣṭḍṇñṅ")
    text_chars = set(text.lower())

    if text_chars & iast_chars:
        return True

    # Common Sanskrit root words in ITRANS (no diacritics)
    sanskrit_words = {
        "dharma", "karma", "atman", "brahman", "moksha",
        "yoga", "ahimsa", "samsara", "nirvana", "vedanta",
        "shakti", "deva", "devi", "mantra", "sutra"
    }
    words_in_text = set(re.findall(r'\b\w+\b', text.lower()))
    overlap = words_in_text & sanskrit_words

    return len(overlap) >= 2   # at least 2 Sanskrit words → likely Sanskrit


# ── Convenience wrapper for use in pipeline.py ───────────────

def get_language_for_pipeline(text: str, hint: Optional[str] = None) -> dict[str, Any]:
    """
    Returns a dict ready for use in the RAG pipeline.
    Handles the Sanskrit transliteration edge case explicitly.
    """
    result = detect_language(text, hint)

    # If detected as English but looks like Sanskrit romanisation,
    # treat it as Sanskrit for retrieval purposes but respond in English
    if result.language == "en" and is_sanskrit_transliteration(text):
        return {
            "detected_lang": "sa",
            "response_lang": "en",    # respond in English
            "script": "latin",
            "confidence": result.confidence,
            "translate_query": False  # already in a Latin form, embed directly
        }

    return {
        "detected_lang": result.language,
        "response_lang": result.language,
        "script": result.script,
        "confidence": result.confidence,
        "translate_query": result.language != "en"
    }
