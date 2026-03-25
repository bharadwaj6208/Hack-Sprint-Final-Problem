"""
Search router — full-text keyword search over the Vedic knowledge base.
"""

from fastapi import APIRouter, Query
from models import SearchRequest, SearchResponse, KnowledgeEntry, CategoryListResponse
from knowledge.vedic_knowledge import search_entries, VEDIC_KNOWLEDGE, CATEGORIES

router = APIRouter()


@router.post("/", response_model=SearchResponse, summary="Search Vedic knowledge base")
async def search_knowledge(req: SearchRequest):
    """
    Search the curated Vedic knowledge base by keyword.
    Optionally filter by category (Vedas, Upanishads, Bhagavad Gita, etc.).
    """
    results = search_entries(req.query, category=req.category, limit=req.limit)
    return SearchResponse(
        query=req.query,
        results=[KnowledgeEntry(**e) for e in results],
        total=len(results),
    )


@router.get("/categories", response_model=CategoryListResponse, summary="List all knowledge categories")
async def list_categories():
    """Return all available knowledge categories."""
    return CategoryListResponse(categories=sorted(CATEGORIES))


@router.get("/entry/{entry_id}", summary="Get a specific knowledge entry by ID")
async def get_entry(entry_id: str):
    """Retrieve a single knowledge entry by its unique ID (e.g. 'v001')."""
    entry = next((e for e in VEDIC_KNOWLEDGE if e["id"] == entry_id), None)
    if not entry:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail=f"Entry '{entry_id}' not found.")
    return KnowledgeEntry(**entry)


@router.get("/all", summary="List all knowledge entries (paginated)")
async def list_all(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=50),
    category: str = Query(None),
):
    """Return all knowledge entries with optional category filter and pagination."""
    entries = VEDIC_KNOWLEDGE
    if category:
        entries = [e for e in entries if e["category"].lower() == category.lower()]
    paginated = entries[skip : skip + limit]  # type: ignore[index]
    return {
        "total": len(entries),
        "skip": skip,
        "limit": limit,
        "results": [KnowledgeEntry(**e) for e in paginated],
    }
