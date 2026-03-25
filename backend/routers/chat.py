"""
Chat router — handles conversational interaction with the Vedic LLM chatbot.
Delegates to the advanced RAG pipeline in vedic_rag.
"""

from fastapi import APIRouter, HTTPException
from models import ChatRequest, ChatResponse
from vedic_rag.rag.pipeline import chat as vedic_chat

from fastapi.responses import StreamingResponse
from fastapi import BackgroundTasks
from blockchain_service import hash_response, log_to_chain, verify_on_chain, register_trusted_hash
import json
import asyncio

router = APIRouter()

# ── Prewritten Q&A Registry ──────────────────────────────────────────────────
PREWRITTEN_QA = {
    "core_message": {
        "question": "What is the core message of the Bhagavad Gita?",
        "answer": "The core message is Nishkama Karma: performing one's duty without attachment to the results (BG 2.47).",
        "source": "Bhagavad Gita"
    },
    "what_is_brahman": {
        "question": "What is Brahman?",
        "answer": "Brahman is the Ultimate Reality, the eternal, infinite, and unchanging source of all that exists in the Vedantic tradition.",
        "source": "Upanishads"
    },
    "meaning_of_veda": {
        "question": "What is the meaning of the word 'Veda'?",
        "answer": "The word 'Veda' comes from the Sanskrit root 'vid', meaning 'to know'. Thus, Veda means 'Divine Knowledge'.",
        "source": "Rig Veda"
    }
}


# ── /chat/message ─────────────────────────────────────────────────────────────
@router.post("/message", response_model=ChatResponse, summary="Send a chat message")
async def chat_message(req: ChatRequest, background_tasks: BackgroundTasks):
    """
    Advanced RAG conversational endpoint (blocking).
    """
    try:
        result = await vedic_chat(
            session_id=req.session_id,
            user_message=req.message,
            language=req.language,
            stream=False
        )
        
        reply = result["answer"]
        source = result.get("sources", [{"source": "unknown"}])[0]["source"] if result.get("sources") else "Vedic Oracle"
        
        # 1. Hashing and background logging
        resp_hash = hash_response(req.message, reply, source)
        background_tasks.add_task(log_to_chain, resp_hash, source)

        return ChatResponse(
            reply=reply,
            detected_language=result.get("language"),
            sources=result.get("sources"),
            response_hash=resp_hash # Add hash to response
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Vedic RAG Engine error: {str(exc)}")


# ── /chat/stream ──────────────────────────────────────────────────────────────
@router.post("/stream", summary="Send a chat message and stream the response")
async def chat_stream(req: ChatRequest, background_tasks: BackgroundTasks):
    """
    Advanced RAG conversational endpoint (streaming).
    """
    try:
        generator = await vedic_chat(
            session_id=req.session_id,
            user_message=req.message,
            language=req.language,
            stream=True
        )
        
        async def wrapped_generator():
            full_reply = ""
            source = "Vedic Oracle"
            
            async for chunk in generator():
                try:
                    data = json.loads(chunk)
                    if data.get("type") == "content":
                        full_reply += data.get("delta", "")
                    elif data.get("type") == "metadata" and data.get("sources"):
                        source = data["sources"][0]["source"]
                except:
                    pass
                yield chunk
            
            # Post-stream hashing and logging
            resp_hash = hash_response(req.message, full_reply, source)
            background_tasks.add_task(log_to_chain, resp_hash, source)
            
            # Send the hash as a final metadata chunk
            yield json.dumps({"type": "hash", "response_hash": resp_hash}) + "\n"

        return StreamingResponse(wrapped_generator(), media_type="text/event-stream")
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Vedic RAG Stream error: {str(exc)}")

@router.get("/verify/{response_hash}", summary="Verify a response on Shardeum")
async def verify(response_hash: str):
    """Checks the blockchain for a specific response hash."""
    return verify_on_chain(response_hash)


@router.get("/prewritten", summary="Get all prewritten Q&A pairs")
async def get_prewritten(background_tasks: BackgroundTasks):
    """Returns prewritten answers with hashes and triggers logging if needed."""
    results = {}
    for key, item in PREWRITTEN_QA.items():
        resp_hash = hash_response(item["question"], item["answer"], item["source"])
        # Ensure these are also logged to chain
        background_tasks.add_task(log_to_chain, resp_hash, item["source"])
        
        results[key] = {
            **item,
            "response_hash": resp_hash
        }
    return results

# ── Prewritten Registration ──────────────────────────────────────────────────
for item in PREWRITTEN_QA.values():
    h = hash_response(item["question"], item["answer"], item["source"])
    register_trusted_hash(h)

# ── /chat/history (placeholder) ───────────────────────────────────────────────
@router.get("/history", summary="Retrieve chat history (stub)")
async def chat_history():
    """
    Placeholder for persisted chat history.
    Integrate with a database (e.g., SQLite / PostgreSQL) if needed.
    """
    return {"history": [], "note": "Persistent history managed via Redis session_id."}
