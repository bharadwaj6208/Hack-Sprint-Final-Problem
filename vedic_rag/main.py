from fastapi import FastAPI
from pydantic import BaseModel
from rag.pipeline import chat as rag_chat

app = FastAPI(title="Vedic RAG API")

class ChatRequest(BaseModel):
    session_id: str
    message: str
    language: str = "auto"

@app.post("/chat")
async def chat_endpoint(req: ChatRequest):
    return await rag_chat(req.session_id, req.message, req.language)
