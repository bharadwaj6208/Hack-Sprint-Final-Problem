import asyncio
from . import indictrans, llm_translate

# Languages where we always prefer the LLM regardless of pair
# (Sanskrit needs cultural + grammatical understanding, not just stats)
LLM_PREFERRED_LANGS = {"sa"}


async def translate(
    text: str,
    source_lang: str,
    target_lang: str,
    preserve_vedic_terms: bool = True
) -> str:
    """
    Unified translation entry point.

    Routing logic:
      1. Same language → return as-is
      2. Sanskrit involved → always use LLM
      3. English ↔ Indian language → use IndicTrans2
      4. Anything else → fall back to LLM
    """
    # ── No-op ─────────────────────────────────────────────────
    if source_lang == target_lang:
        return text

    # ── Sanskrit: always use LLM ──────────────────────────────
    if source_lang in LLM_PREFERRED_LANGS or target_lang in LLM_PREFERRED_LANGS:
        return await llm_translate.translate(
            text, source_lang, target_lang, preserve_vedic_terms
        )

    # ── IndicTrans2 path ──────────────────────────────────────
    if indictrans.can_translate(source_lang, target_lang):
        try:
            # IndicTrans2 is synchronous — run in thread pool
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                indictrans.translate,
                text,
                source_lang,
                target_lang
            )
            if result:
                return str(result)
        except Exception as e:
            print(f"IndicTrans2 failed ({e}), falling back to LLM")

    # ── LLM fallback (Indic→Indic, unsupported pairs) ─────────
    return await llm_translate.translate(
        text, source_lang, target_lang, preserve_vedic_terms
    )


async def translate_batch(
    texts: list[str],
    source_lang: str,
    target_lang: str
) -> list[str]:
    """Translate multiple strings concurrently."""
    tasks = [
        translate(t, source_lang, target_lang)
        for t in texts
    ]
    return list(await asyncio.gather(*tasks))
