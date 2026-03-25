"""
System router — health check, API info, and language capabilities.
"""

import sys
import os
from fastapi import APIRouter
from models import HealthResponse

router = APIRouter()

# Detect LLM backend (mirrors logic in chat.py)
def _detect_llm_backend() -> str:
    if os.getenv("GROQ_API_KEY"):
        return "groq (llama-3.3-70b-versatile)"
    if os.getenv("OPENAI_API_KEY"):
        return "openai (gpt-4o-mini)"
    return "mock (no API key set)"


@router.get("/health", response_model=HealthResponse, summary="Health check")
async def health_check():
    """Returns API health status, version, and active LLM backend."""
    return HealthResponse(
        status="ok",
        version="1.0",
        llm_backend=_detect_llm_backend(),
    )


@router.get("/info", summary="API information")
async def api_info():
    """Returns detailed information about the Vedic Chatbot API."""
    return {
        "name": "Vedic Chatbot API",
        "version": "1.0",
        "description": (
            "A multilingual chatbot powered by curated data from Vedic India and Sanskrit "
            "knowledge. Supports conversational AI, knowledge search, translation, and "
            "context-based recommendations."
        ),
        "endpoints": {
            "chat": {
                "POST /chat/message": "Send a chat message and receive an AI response",
                "GET  /chat/history": "Retrieve chat history (stub)",
            },
            "search": {
                "POST /search/": "Search Vedic knowledge base",
                "GET  /search/categories": "List all categories",
                "GET  /search/entry/{id}": "Get entry by ID",
                "GET  /search/all": "List all entries (paginated)",
            },
            "translate": {
                "POST /translate": "Translate text to another language",
                "POST /detect-language": "Detect language of input text",
                "GET  /languages": "List supported languages",
            },
            "recommend": {
                "POST /recommend/": "Get context-based recommendations",
                "GET  /recommend/quote": "Get a random Sanskrit quote",
                "GET  /recommend/categories": "Available categories",
            },
            "system": {
                "GET  /health": "Health check",
                "GET  /info": "API information",
                "GET  /docs": "Interactive Swagger documentation",
            },
        },
        "supported_knowledge_categories": [
            "Vedas", "Upanishads", "Bhagavad Gita",
            "Puranas", "Philosophy", "Sanskrit", "Yoga", "Ayurveda",
        ],
        "python_version": sys.version,
        "llm_backend": _detect_llm_backend(),
    }
