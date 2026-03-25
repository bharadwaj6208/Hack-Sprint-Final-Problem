"""
Translate router — multilingual translation and language detection.

Uses deep_translator (LibreTranslate-compatible, free) as a primary engine,
with a comprehensive mock fallback so the backend works without any API key.
"""

import os
from fastapi import APIRouter, HTTPException
from models import (
    TranslateRequest, TranslateResponse,
    DetectLanguageRequest, DetectLanguageResponse,
    SupportedLanguagesResponse,
)

router = APIRouter()

# ── Supported languages ───────────────────────────────────────────────────────
SUPPORTED_LANGUAGES = {
    "en": "English",
    "hi": "Hindi (हिन्दी)",
    "sa": "Sanskrit (संस्कृत)",
    "ta": "Tamil (தமிழ்)",
    "te": "Telugu (తెలుగు)",
    "kn": "Kannada (ಕನ್ನಡ)",
    "ml": "Malayalam (മലയാളം)",
    "mr": "Marathi (मराठी)",
    "bn": "Bengali (বাংলা)",
    "gu": "Gujarati (ગુજરાતી)",
    "pa": "Punjabi (ਪੰਜਾਬੀ)",
    "or": "Odia (ଓଡ଼ିଆ)",
    "fr": "French",
    "de": "German",
    "es": "Spanish",
    "zh-CN": "Chinese (Simplified)",
    "ja": "Japanese",
    "ar": "Arabic",
    "ru": "Russian",
    "pt": "Portuguese",
}

# ── Translation backend setup ─────────────────────────────────────────────────

_translator_backend = "mock"

try:
    from deep_translator import GoogleTranslator
    _translator_backend = "google"
except ImportError:
    GoogleTranslator = None

# ── Greeting translations for mock mode ──────────────────────────────────────
MOCK_TRANSLATIONS = {
    "hi": {
        "hello": "नमस्ते",
        "knowledge": "ज्ञान",
        "peace": "शांति",
        "truth": "सत्य",
        "dharma": "धर्म",
        "yoga": "योग",
        "om": "ॐ",
    },
    "sa": {
        "hello": "नमस्कारः",
        "knowledge": "ज्ञानम्",
        "peace": "शान्तिः",
        "truth": "सत्यम्",
        "dharma": "धर्मः",
        "yoga": "योगः",
        "om": "ॐ",
    },
    "ta": {
        "hello": "வணக்கம்",
        "knowledge": "அறிவு",
        "peace": "சாந்தி",
        "truth": "உண்மை",
        "dharma": "தர்மம்",
        "yoga": "யோகா",
    },
    "fr": {
        "hello": "Bonjour",
        "knowledge": "connaissance",
        "peace": "paix",
        "truth": "vérité",
        "dharma": "dharma",
        "yoga": "yoga",
    },
    "de": {
        "hello": "Hallo",
        "knowledge": "Wissen",
        "peace": "Frieden",
        "truth": "Wahrheit",
        "dharma": "Dharma",
        "yoga": "Yoga",
    },
    "es": {
        "hello": "Hola",
        "knowledge": "conocimiento",
        "peace": "paz",
        "truth": "verdad",
        "dharma": "dharma",
        "yoga": "yoga",
    },
}


def _mock_translate(text: str, target: str, source: str) -> str:
    """Simple word-substitution mock for demonstration purposes."""
    t = text.lower()
    target_dict = MOCK_TRANSLATIONS.get(target, {})
    for word, translation in target_dict.items():
        t = t.replace(word, translation)
    if t == text.lower():
        return f"[{SUPPORTED_LANGUAGES.get(target, target)}] {text}"
    return t


def _detect_language_mock(text: str) -> tuple[str, float]:
    """Best-effort language detection by script/character range."""
    # Devanagari
    if any("\u0900" <= c <= "\u097F" for c in text):
        return "hi", 0.85
    # Tamil
    if any("\u0B80" <= c <= "\u0BFF" for c in text):
        return "ta", 0.85
    # Telugu
    if any("\u0C00" <= c <= "\u0C7F" for c in text):
        return "te", 0.85
    # Kannada
    if any("\u0C80" <= c <= "\u0CFF" for c in text):
        return "kn", 0.85
    # Malayalam
    if any("\u0D00" <= c <= "\u0D7F" for c in text):
        return "ml", 0.85
    # Bengali
    if any("\u0980" <= c <= "\u09FF" for c in text):
        return "bn", 0.85
    # Arabic
    if any("\u0600" <= c <= "\u06FF" for c in text):
        return "ar", 0.85
    # Chinese
    if any("\u4E00" <= c <= "\u9FFF" for c in text):
        return "zh-CN", 0.85
    # Japanese
    if any("\u3040" <= c <= "\u30FF" for c in text):
        return "ja", 0.85
    return "en", 0.70


# ── /languages ────────────────────────────────────────────────────────────────
@router.get("/languages", response_model=SupportedLanguagesResponse, summary="List supported languages")
async def supported_languages():
    """Return all language codes and their human-readable names."""
    return SupportedLanguagesResponse(languages=SUPPORTED_LANGUAGES)


# ── /translate ────────────────────────────────────────────────────────────────
@router.post("/translate", response_model=TranslateResponse, summary="Translate text to another language")
async def translate_text(req: TranslateRequest):
    """
    Translate text from one language to another.
    Uses GoogleTranslator (via deep_translator) if installed, otherwise falls back
    to a built-in mock that handles common Vedic terms and greeting phrases.
    """
    if req.target_language not in SUPPORTED_LANGUAGES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported target language '{req.target_language}'. "
                   f"Use GET /languages for supported codes."
        )

    if req.source_language == req.target_language:
        return TranslateResponse(
            original=req.text,
            translated=req.text,
            source_language=req.source_language,
            target_language=req.target_language,
        )

    try:
        if _translator_backend == "google" and GoogleTranslator:
            translated = GoogleTranslator(
                source=req.source_language,
                target=req.target_language,
            ).translate(req.text)
        else:
            translated = _mock_translate(req.text, req.target_language, req.source_language)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Translation failed: {str(exc)}")

    return TranslateResponse(
        original=req.text,
        translated=translated,
        source_language=req.source_language,
        target_language=req.target_language,
    )


# ── /detect-language ──────────────────────────────────────────────────────────
@router.post("/detect-language", response_model=DetectLanguageResponse, summary="Detect language of input text")
async def detect_language(req: DetectLanguageRequest):
    """
    Detect the language of the provided text.
    Uses langdetect if installed, otherwise falls back to Unicode-range heuristics.
    """
    try:
        from langdetect import detect, DetectorFactory
        DetectorFactory.seed = 42
        lang = detect(req.text)
        confidence = 0.90
    except ImportError:
        lang, confidence = _detect_language_mock(req.text)
    except Exception:
        lang, confidence = _detect_language_mock(req.text)

    return DetectLanguageResponse(
        text=req.text,
        detected_language=lang,
        confidence=float(f"{float(confidence):.2f}"),
    )
