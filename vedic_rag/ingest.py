import re
import os
import json
import unicodedata
from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.utils import embedding_functions

# ── Configuration ─────────────────────────────────────────────

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
DB_PATH = os.path.join(os.path.dirname(__file__), "vedic_db")
COLLECTION_NAME = "vedic_knowledge"

# Use paraphrase-multilingual-MiniLM-L12-v2 for great Sanskrit/Hindi support
# It's much lighter than E5 but still highly accurate for multilingual RAG
print("Loading multilingual-MiniLM model...")
EMBED_MODEL = SentenceTransformer('sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2')

TOPIC_KEYWORDS = {
    "karma":      ["karma", "action", "duty", "fruit", "deed", "कर्म"],
    "dharma":     ["dharma", "righteousness", "duty", "law", "धर्म"],
    "moksha":     ["liberation", "moksha", "freedom", "release", "मोक्ष"],
    "brahman":    ["brahman", "absolute", "ultimate reality", "ब्रह्म"],
    "atman":      ["atman", "self", "soul", "consciousness", "आत्मन्"],
    "yoga":       ["yoga", "union", "discipline", "path", "योग"],
    "bhakti":     ["devotion", "love", "worship", "bhakti", "भक्ति"],
    "jnana":      ["knowledge", "wisdom", "understanding", "jnana", "ज्ञान"],
    "maya":       ["illusion", "maya", "appearance", "मायá"],
    "ahimsa":     ["non-violence", "ahimsa", "harm", "अहिंसा"],
}

# ── Text Processing Functions ──────────────────────────────────

def clean_vedic_text(raw: str) -> str:
    """Removes XML, normalizes Unicode, and cleans verse numbering."""
    # remove XML/HTML tags
    text = re.sub(r'<[^>]+>', '', raw)
    
    # normalize Unicode to NFC — critical for Devanagari consistency
    text = unicodedata.normalize('NFC', text)
    
    # collapse multiple blank lines
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    # remove verse numbering artifacts like "||1.1||" or "१.१"
    text = re.sub(r'\|\|\s*[\d\.]+\s*\|\|', '', text)
    
    # strip trailing whitespace per line
    text = '\n'.join(line.rstrip() for line in text.splitlines())
    
    return text.strip()

def extract_section(text: str, label: str) -> str:
    """Extracts a section (Sanskrit, Translation, Commentary) from a verse body."""
    pattern = rf"{label}:\s*(.*?)(?=\n[A-Z][a-z]+:|$)"
    match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
    return match.group(1).strip() if match else ""

def tag_topics(text: str) -> List[str]:
    """Auto-tags text based on Vedic concept keywords."""
    text_lower = text.lower()
    matched = []
    for topic, keywords in TOPIC_KEYWORDS.items():
        if any(kw in text_lower for kw in keywords):
            matched.append(topic)
    return matched

# ── Chunking & Ingestion ───────────────────────────────────────

def chunk_file(filepath: str, source_name: str) -> List[Dict[str, Any]]:
    """Chunks a file by shloka using [chapter.verse] markers."""
    chunks = []
    with open(filepath, encoding='utf-8') as f:
        content = f.read()
    
    # split on verse markers like [2.47]
    parts = re.split(r'\[(\d+\.\d+)\]', content)
    
    # index 0 is anything before the first [x.y]
    for i in range(1, len(parts), 2):
        verse_ref = parts[i]          # e.g. "2.47"
        verse_body = parts[i+1].strip()
        
        sanskrit = extract_section(verse_body, 'Sanskrit')
        translation = extract_section(verse_body, 'Translation')
        commentary = extract_section(verse_body, 'Commentary')
        
        chapter, verse = verse_ref.split('.')
        
        chunks.append({
            "text": f"{sanskrit}\n\n{translation}",  # embedded text
            "metadata": {
                "source":      source_name,
                "chapter":     int(chapter),
                "verse":       int(verse),
                "verse_id":    f"{source_name}_{verse_ref}",
                "sanskrit":    sanskrit,
                "translation": translation,
                "commentary":  commentary,
                "language":    "sa,en", # Chroma metadata supports strings/numbers/bools
                "topics":      ",".join(tag_topics(translation + " " + commentary)),
                "translator":  "Scholar Curated",
            }
        })
    
    return chunks

def ingest_to_chroma(chunks: List[Dict[str, Any]]):
    """Embeds and stores chunks into ChromaDB."""
    client = chromadb.PersistentClient(path=DB_PATH)
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )
    
    texts = [c["text"] for c in chunks]
    metadatas = [c["metadata"] for c in chunks]
    ids = [c["metadata"]["verse_id"] for c in chunks]
    
    # No prefix needed for MiniLM models
    print(f"Encoding {len(texts)} passages...")
    embeddings = EMBED_MODEL.encode(
        texts,
        batch_size=32,
        show_progress_bar=True
    ).tolist()
    
    collection.add(
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas,
        ids=ids
    )
    print(f"Successfully ingested {len(chunks)} chunks into {COLLECTION_NAME}")

# ── Main / CLI ────────────────────────────────────────────────

if __name__ == "__main__":
    # Check for raw files in data/
    files_to_process = [f for f in os.listdir(DATA_DIR) if f.endswith(".txt")]
    
    if not files_to_process:
        print(f"No .txt files found in {DATA_DIR}. Please add source material.")
    else:
        all_chunks = []
        for filename in files_to_process:
            source_name = filename.replace(".txt", "").title()
            print(f"Processing {filename}...")
            filepath = os.path.join(DATA_DIR, filename)
            chunks = chunk_file(filepath, source_name)
            all_chunks.extend(chunks)
        
        if all_chunks:
            ingest_to_chroma(all_chunks)
        else:
            print("No valid shloka chunks found. Ensure files use [chapter.verse] markers.")
