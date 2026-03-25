from pydantic import BaseModel, Field
from typing import List, Optional


# ── Chat ──────────────────────────────────────────────────────────────────────

class Message(BaseModel):
    role: str = Field(..., description="'user' or 'assistant'")
    content: str


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="User's message")
    language: str = Field("auto", description="ISO 639-1 language code or 'auto'")
    session_id: str = Field(..., description="Unique session identifier for history tracking")
    history: List[Message] = Field(default_factory=list, description="Conversation history (if not using Redis)")


class VedicSource(BaseModel):
    source: str
    excerpt: str
    score: float


class ChatResponse(BaseModel):
    reply: str
    sanskrit_quote: Optional[str] = None
    source: Optional[str] = None
    detected_language: Optional[str] = None
    sources: Optional[List[VedicSource]] = None
    response_hash: Optional[str] = None


# ── Search ────────────────────────────────────────────────────────────────────

class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1)
    category: Optional[str] = None
    limit: int = Field(5, ge=1, le=20)


class KnowledgeEntry(BaseModel):
    id: str
    category: str
    title: str
    content: str
    tags: List[str]
    sanskrit_ref: Optional[str] = None


class SearchResponse(BaseModel):
    query: str
    results: List[KnowledgeEntry]
    total: int


class CategoryListResponse(BaseModel):
    categories: List[str]


# ── Translate ─────────────────────────────────────────────────────────────────

class TranslateRequest(BaseModel):
    text: str = Field(..., min_length=1)
    target_language: str = Field(..., description="Target ISO 639-1 code, e.g. 'hi', 'sa', 'fr'")
    source_language: str = Field("en", description="Source ISO 639-1 code")


class TranslateResponse(BaseModel):
    original: str
    translated: str
    source_language: str
    target_language: str


class DetectLanguageRequest(BaseModel):
    text: str = Field(..., min_length=1)


class DetectLanguageResponse(BaseModel):
    text: str
    detected_language: str
    confidence: float


class SupportedLanguagesResponse(BaseModel):
    languages: dict  # code: name


# ── Recommend ─────────────────────────────────────────────────────────────────

class RecommendRequest(BaseModel):
    topic: Optional[str] = None
    category: Optional[str] = None
    language: str = Field("en")
    limit: int = Field(3, ge=1, le=10)


class RecommendResponse(BaseModel):
    recommendations: List[KnowledgeEntry]
    reason: str


# ── System ────────────────────────────────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str
    version: str
    llm_backend: str


class LanguageListResponse(BaseModel):
    supported: List[str]
