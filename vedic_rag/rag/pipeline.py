import os
import redis
import json
from openai import AsyncOpenAI
from .language_detector import get_language_for_pipeline
from .retriever import retrieve
from .prompts import build_rag_prompt
from .conversation import get_history_for_prompt, append_exchange, count_tokens
from ..translation.translator import translate




from typing import Any, AsyncGenerator

# OpenAI client for RAG generation
openai_client = AsyncOpenAI(api_key=os.environ.get("OPENAI_API_KEY", "dummy"))


async def chat(session_id: str, user_message: str, language: str = "auto", stream: bool = False) -> Any:
    """
    Main RAG chat pipeline. Returns answer + source chunks used.
    """
    # ── Step 1: Detect language ───────────────────────────────
    hint = None if language == "auto" else language
    lang_info = get_language_for_pipeline(user_message, hint=hint)

    # ── Step 2: Translate to English only if needed ───────────
    query_en = user_message
    if lang_info["translate_query"]:
        query_en = await translate(
            user_message,
            source_lang=lang_info["detected_lang"],
            target_lang="en"
        )

    # ── Step 3: Retrieve relevant Vedic chunks ────────────────
    chunks = retrieve(query_en, top_k=4)
    rag_tokens = sum(count_tokens(c["text"]) for c in chunks)

    if not chunks:
        return {
            "answer": "I could not find relevant passages in the Vedic knowledge base for your question.",
            "sources": [],
            "language": lang_info["response_lang"]
        }

    # ── Step 4: Load trimmed history ──────────────────────────
    history = get_history_for_prompt(
        session_id,
        new_user_message=query_en,
        rag_context_tokens=rag_tokens
    )

    # ── Step 5: Build full prompt and call LLM ────────────────
    messages = build_rag_prompt(query_en, chunks, history)

    if not stream:
        # Standard non-streaming path
        response = await openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            max_tokens=800,
            temperature=0.4
        )
        answer_en = response.choices[0].message.content.strip()

        # Save exchange
        append_exchange(session_id, query_en, answer_en, lang_info["detected_lang"])

        # Translate back if needed
        answer = answer_en
        response_lang = lang_info["response_lang"]
        if response_lang not in ("en", "en-us", "en-gb"):
            answer = await translate(answer_en, source_lang="en", target_lang=response_lang, preserve_vedic_terms=True)

        return {
            "answer": answer,
            "language": response_lang,
            "sources": [
                {"source": c["source"], "excerpt": c["text"][:120] + "...", "score": c["relevance_score"]}
                for c in chunks
            ]
        }

    else:
        # Streaming path
        async def stream_generator() -> AsyncGenerator[str, None]:
            full_answer_en = []
            response_lang = lang_info["response_lang"]
            
            # Initial metadata chunk
            yield json.dumps({
                "type": "metadata",
                "detected_language": lang_info["detected_lang"],
                "response_language": response_lang,
                "sources": [
                    {"source": c["source"], "excerpt": c["text"][:120] + "...", "score": c["relevance_score"]}
                    for c in chunks
                ]
            }) + "\n"

            stream_resp = await openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                max_tokens=800,
                temperature=0.4,
                stream=True
            )

            # If translating, we need to buffer sentences to avoid broken grammar in chunks
            buffer = ""
            async for chunk in stream_resp:
                content = chunk.choices[0].delta.content or ""
                if not content: continue
                
                full_answer_en.append(content)
                
                if response_lang in ("en", "en-us", "en-gb"):
                    # Direct streaming for English
                    yield json.dumps({"type": "content", "delta": content}) + "\n"
                else:
                    # Buffer and translate sentences for Indic languages
                    buffer = buffer + content
                    if any(p in content for p in (".", "?", "!", "\n")):
                        # Found a likely sentence boundary
                        translated_sentence = await translate(
                            buffer, 
                            source_lang="en", 
                            target_lang=response_lang,
                            preserve_vedic_terms=True
                        )
                        yield json.dumps({"type": "content", "delta": translated_sentence}) + "\n"
                        buffer = ""

            # Final buffer flush
            if buffer.strip():
                translated_sentence = await translate(
                    buffer, 
                    source_lang="en", 
                    target_lang=response_lang,
                    preserve_vedic_terms=True
                )
                yield json.dumps({"type": "content", "delta": translated_sentence}) + "\n"

            # Save the full exchange to history
            final_answer_en = "".join(full_answer_en)
            append_exchange(session_id, query_en, final_answer_en, lang_info["detected_lang"])
            yield json.dumps({"type": "end"}) + "\n"

        return stream_generator()
