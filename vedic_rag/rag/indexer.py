import os
import chromadb
from chromadb.utils import embedding_functions
from pathlib import Path

# Use local SentenceTransformers embeddings by default (free, NO API KEY)
ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")

client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_or_create_collection(
    name="vedic_texts",
    embedding_function=ef,
    metadata={"hnsw:space": "cosine"}
)

def chunk_text(text: str, source: str, chunk_size: int = 400) -> list[dict]:
    """
    Splits text into chunks. For Vedic texts, we try to split
    on double newlines (shloka boundaries) first, then by size.
    """
    # Split on shloka/verse boundaries
    raw_chunks = [c.strip() for c in text.split("\n\n") if c.strip()]
    
    chunks: list[dict[str, str]] = []
    buffer = ""
    chunk_idx: int = 0

    for piece in raw_chunks:
        if len(buffer) + len(piece) < chunk_size:
            if buffer:
                buffer += " " + piece
            else:
                buffer = piece
        else:
            if buffer:
                chunks.append({
                    "text": buffer.strip(),
                    "source": source,
                    "chunk_id": f"{source}_{chunk_idx}"
                })
                chunk_idx = chunk_idx + 1
            buffer = piece

    if buffer:
        chunks.append({
            "text": buffer.strip(),
            "source": source,
            "chunk_id": f"{source}_{chunk_idx}"
        })

    return chunks


def index_file(filepath: str, source_name: str):
    text = Path(filepath).read_text(encoding="utf-8")
    chunks = chunk_text(text, source_name)

    print(f"Indexing {len(chunks)} chunks from {source_name}...")

    # Batch upsert into ChromaDB (max 100 at a time)
    batch_size = 100
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i + batch_size]  # type: ignore[index]
        collection.upsert(
            ids=[c["chunk_id"] for c in batch],
            documents=[c["text"] for c in batch],
            metadatas=[{"source": c["source"]} for c in batch]
        )

    print(f"Done. Total docs in collection: {collection.count()}")


def index_all():
    sources = {
        "data/bhagavad_gita.txt": "bhagavad_gita",
        "data/upanishads.txt":    "upanishads",
        "data/rigveda.txt":       "rigveda",
    }
    for filepath, name in sources.items():
        if os.path.exists(filepath):
            index_file(filepath, name)


if __name__ == "__main__":
    index_all()
