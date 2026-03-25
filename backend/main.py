import os
import sys

# Ensure project root is in sys.path so sibling packages (like vedic_rag) are discoverable
root_path = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if root_path not in sys.path:
    sys.path.insert(0, root_path)

from dotenv import load_dotenv
load_dotenv()  # Load GROQ_API_KEY / OPENAI_API_KEY from .env

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Vedic Chatbot API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in production
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers from separate files
from routers import chat, search, translate, recommend, system

app.include_router(chat.router,      prefix="/chat",       tags=["Chat"])
app.include_router(search.router,    prefix="/search",     tags=["Search"])
app.include_router(translate.router, prefix="",            tags=["Language"])
app.include_router(recommend.router, prefix="/recommend",  tags=["Recommend"])
app.include_router(system.router,    prefix="",            tags=["System"])
