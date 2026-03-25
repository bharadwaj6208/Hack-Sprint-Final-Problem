# Vedic Chatbot — FastAPI Backend

A multilingual chatbot API powered by curated Vedic knowledge and LLMs.

## Project Structure

```
backend/
├── main.py                      # FastAPI app entry point
├── models.py                    # Pydantic request/response schemas
├── requirements.txt             # Python dependencies
├── .env.example                 # API key template (copy → .env)
├── knowledge/
│   └── vedic_knowledge.py       # Curated Vedic knowledge base + search
└── routers/
    ├── chat.py                  # POST /chat/message — LLM chat endpoint
    ├── search.py                # POST /search/ — Vedic knowledge search
    ├── translate.py             # POST /translate, /detect-language
    ├── recommend.py             # POST /recommend/ — context recommendations
    └── system.py                # GET /health, /info
```

## Quick Start

### 1. Install dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure environment
```bash
cp .env.example .env
# Edit .env and add your GROQ_API_KEY (free at console.groq.com)
```

### 3. Run the server
```bash
uvicorn main:app --reload --port 8000
```

### 4. Open interactive docs
```
http://localhost:8000/docs
```

---

## Key Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/chat/message` | Send a multilingual chat message |
| POST | `/search/` | Keyword search the Vedic knowledge base |
| POST | `/translate` | Translate text (20+ languages) |
| POST | `/detect-language` | Detect language of input text |
| GET  | `/languages` | List all supported languages |
| POST | `/recommend/` | Get topic-based recommendations |
| GET  | `/recommend/quote` | Random Sanskrit shloka |
| GET  | `/health` | API health check |
| GET  | `/info` | Full API information |

---

## LLM Backends (Priority Order)

1. **Groq** (`GROQ_API_KEY`) — LLaMA-3.3-70B, free tier, fastest  
2. **OpenAI** (`OPENAI_API_KEY`) — GPT-4o-mini, fallback  
3. **Mock** — built-in knowledge-base responses, no API key required  

---

## Supported Languages

English, Hindi, Sanskrit, Tamil, Telugu, Kannada, Malayalam, Marathi,
Bengali, Gujarati, Punjabi, Odia, French, German, Spanish, Chinese, Japanese, Arabic, Russian, Portuguese

---

## Knowledge Base Categories

- Vedas (Rigveda, Samaveda, Yajurveda, Atharvaveda)
- Upanishads (Brihadaranyaka, Chandogya, Mandukya, Katha)
- Bhagavad Gita (Karma, Jnana, Bhakti Yoga)
- Puranas (Ramayana, Mahabharata, Srimad Bhagavatam)
- Philosophy (Advaita Vedanta, Six Darshanas)
- Sanskrit (Panini's Grammar, Gayatri Mantra)
- Yoga (Patanjali's Eight Limbs)
- Ayurveda (Charaka, Sushruta, Doshas)
