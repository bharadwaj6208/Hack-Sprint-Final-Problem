import chromadb
from chromadb.utils import embedding_functions
import os
from sentence_transformers import SentenceTransformer
from typing import Optional, Any

# ── Shared Embedding Logic ────────────────────────────────────

# Aligning with ingest.py: Always use the high-quality multilingual model
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "vedic_db")
COLLECTION_NAME = "vedic_knowledge"

# Load the model directly
model = SentenceTransformer('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')

client = chromadb.PersistentClient(path=DB_PATH)
collection = client.get_or_create_collection(
    name=COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"}
)

def retrieve(query: str, top_k: int = 4, source_filter: Optional[str] = None) -> list[dict[str, Any]]:
    # 1. Generate query embedding
    query_embedding = model.encode([query]).tolist()
    
    # 2. Setup filtering
    where = {"source": source_filter} if source_filter else None

    # 3. Query Chroma
    results = collection.query(
        query_embeddings=query_embedding,
        n_results=top_k,
        where=where,
        include=["documents", "metadatas", "distances"]
    )

    chunks: list[dict[str, Any]] = []
    if not results.get("documents") or not results["documents"][0]:
        return chunks
        
    for doc, meta, dist in zip(
        results["documents"][0] or [],
        results["metadatas"][0] or [],
        results["distances"][0] or []
    ):
        chunks.append({
            "text": doc,
            "source": meta["source"] if meta else "unknown",
            "metadata": meta, # Pass full metadata back for the UI/Blockchain
            "relevance_score": round(float(str(dist)), 3)
        })

    return chunks
