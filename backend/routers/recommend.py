"""
Recommend router — context-based recommendations from the Vedic knowledge base.
Suggests related texts, concepts, or Sanskrit quotes based on topic/category.
"""

import random
from fastapi import APIRouter
from models import RecommendRequest, RecommendResponse, KnowledgeEntry
from knowledge.vedic_knowledge import (
    VEDIC_KNOWLEDGE, CATEGORIES, search_entries
)

router = APIRouter()

# Curated topic → category mapping
TOPIC_CATEGORY_MAP = {
    "meditation": "Yoga",
    "yoga": "Yoga",
    "asana": "Yoga",
    "pranayama": "Yoga",
    "health": "Ayurveda",
    "medicine": "Ayurveda",
    "healing": "Ayurveda",
    "dosha": "Ayurveda",
    "vata": "Ayurveda",
    "pitta": "Ayurveda",
    "kapha": "Ayurveda",
    "philosophy": "Philosophy",
    "advaita": "Philosophy",
    "vedanta": "Philosophy",
    "brahman": "Philosophy",
    "atman": "Philosophy",
    "gita": "Bhagavad Gita",
    "karma": "Bhagavad Gita",
    "arjuna": "Bhagavad Gita",
    "krishna": "Bhagavad Gita",
    "dharma": "Bhagavad Gita",
    "upanishad": "Upanishads",
    "consciousness": "Upanishads",
    "vedas": "Vedas",
    "rigveda": "Vedas",
    "mantra": "Vedas",
    "ramayana": "Puranas",
    "mahabharata": "Puranas",
    "purana": "Puranas",
    "sanskrit": "Sanskrit",
    "grammar": "Sanskrit",
    "gayatri": "Sanskrit",
}


def _build_reason(topic: str | None, category: str | None, found: int) -> str:
    if topic and category:
        return f"Recommendations for topic '{topic}' in category '{category}' ({found} results)."
    if topic:
        return f"Recommendations matching topic '{topic}' ({found} results)."
    if category:
        return f"Top picks from the '{category}' category ({found} results)."
    return f"Curated Vedic knowledge highlights ({found} results)."


@router.post("/", response_model=RecommendResponse, summary="Get Vedic knowledge recommendations")
async def get_recommendations(req: RecommendRequest):
    """
    Return context-based recommendations from the Vedic knowledge base.

    - If a **topic** is provided, it's matched against known Vedic themes to find the
      most relevant category and entries.
    - If a **category** is provided directly, entries are filtered by that category.
    - Otherwise, a random curated selection is returned.
    """
    category = req.category

    # Infer category from topic keywords
    if req.topic and not category:
        topic_lower = req.topic.lower()
        for keyword, cat in TOPIC_CATEGORY_MAP.items():
            if keyword in topic_lower:
                category = cat
                break

    # Search or sample
    if req.topic:
        entries = search_entries(req.topic, category=category, limit=req.limit)
    elif category:
        entries = [e for e in VEDIC_KNOWLEDGE if e["category"].lower() == category.lower()]
        entries = entries[: req.limit]  # type: ignore[index]
    else:
        # Random curated picks when no topic/category given
        entries = random.sample(VEDIC_KNOWLEDGE, min(req.limit, len(VEDIC_KNOWLEDGE)))

    reason = _build_reason(req.topic, category, len(entries))

    return RecommendResponse(
        recommendations=[KnowledgeEntry(**e) for e in entries],
        reason=reason,
    )


@router.get("/quote", summary="Get a random Sanskrit quote")
async def random_quote():
    """Return a random Sanskrit shloka/quote from the knowledge base."""
    with_quotes = [e for e in VEDIC_KNOWLEDGE if e.get("sanskrit_ref")]
    if not with_quotes:
        return {"quote": "ॐ तत् सत्", "source": "General Vedic"}
    pick = random.choice(with_quotes)
    return {
        "quote": pick["sanskrit_ref"],
        "source": pick["title"],
        "category": pick["category"],
    }


@router.get("/categories", summary="Available recommendation categories")
async def recommendation_categories():
    """Return all categories available for recommendations."""
    return {"categories": sorted(CATEGORIES)}
