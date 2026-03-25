from openai import AsyncOpenAI
import os

client = AsyncOpenAI(api_key=os.environ.get("OPENAI_API_KEY", "dummy"))

LANGUAGE_NAMES = {
    "en": "English", "hi": "Hindi", "sa": "Sanskrit",
    "ta": "Tamil",   "te": "Telugu", "kn": "Kannada",
    "ml": "Malayalam", "bn": "Bengali", "gu": "Gujarati",
    "mr": "Marathi", "pa": "Punjabi", "ur": "Urdu",
}

VEDIC_TERMS_NOTE = """
Preserve these Sanskrit terms untranslated (they are proper Vedic concepts):
dharma, karma, moksha, brahman, atman, yoga, ahimsa, samsara, maya,
shakti, prana, mantra, shloka, sutra, vedanta, nirvana, samadhi, guru.
If you must translate them, keep the original in parentheses after.
"""


async def translate(
    text: str,
    source_lang: str,
    target_lang: str,
    preserve_vedic_terms: bool = True
) -> str:
    src_name = LANGUAGE_NAMES.get(source_lang, source_lang)
    tgt_name = LANGUAGE_NAMES.get(target_lang, target_lang)

    vedic_note = VEDIC_TERMS_NOTE if preserve_vedic_terms else ""

    system_prompt = f"""You are an expert translator specialising in Indian languages,
Sanskrit, and Vedic literature. Translate accurately and naturally.
{vedic_note}
Return only the translated text — no explanations, no preamble."""

    user_prompt = f"Translate from {src_name} to {tgt_name}:\n\n{text}"

    response = await client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_prompt}
        ],
        max_tokens=1000,
        temperature=0.1    # very low — we want literal accuracy
    )

    return response.choices[0].message.content.strip()
