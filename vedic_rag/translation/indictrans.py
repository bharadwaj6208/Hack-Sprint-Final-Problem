from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
import torch

# IndicTrans2 language codes differ from ISO 639-1
# Map our internal codes → IndicTrans2 format
INDIC_LANG_MAP = {
    "hi": "hin_Deva",   # Hindi (Devanagari)
    "ta": "tam_Taml",   # Tamil
    "te": "tel_Telu",   # Telugu
    "kn": "kan_Knda",   # Kannada
    "ml": "mal_Mlym",   # Malayalam
    "bn": "ben_Beng",   # Bengali
    "gu": "guj_Gujr",   # Gujarati
    "mr": "mar_Deva",   # Marathi
    "pa": "pan_Guru",   # Punjabi (Gurmukhi)
    "or": "ory_Orya",   # Odia
    "as": "asm_Beng",   # Assamese
    "ur": "urd_Arab",   # Urdu
    "en": "eng_Latn",   # English
}

# Languages IndicTrans2 supports (excludes Sanskrit — use LLM for that)
SUPPORTED_LANGS = set(INDIC_LANG_MAP.keys()) - {"sa"}

_model = None
_tokenizer = None


def _load_model():
    """Lazy-load the model on first use (it's ~1.5GB)."""
    global _model, _tokenizer
    if _model is None:
        model_name = "ai4bharat/indictrans2-en-indic-dist-200M"
        print("Loading IndicTrans2 model...")
        _tokenizer = AutoTokenizer.from_pretrained(
            model_name, trust_remote_code=True
        )
        _model = AutoModelForSeq2SeqLM.from_pretrained(
            model_name, trust_remote_code=True
        )
        _model.eval()
        if torch.cuda.is_available():
            _model = _model.cuda()
        print("IndicTrans2 ready.")
    return _model, _tokenizer


def can_translate(source_lang: str, target_lang: str) -> bool:
    """
    IndicTrans2 handles English ↔ Indian language pairs.
    It does NOT do Indian language → Indian language directly.
    """
    en_to_indic = source_lang == "en" and target_lang in SUPPORTED_LANGS
    indic_to_en = source_lang in SUPPORTED_LANGS and target_lang == "en"
    return en_to_indic or indic_to_en


def translate(text: str, source_lang: str, target_lang: str) -> str:
    if not can_translate(source_lang, target_lang):
        raise ValueError(
            f"IndicTrans2 cannot handle {source_lang} → {target_lang}"
        )

    model, tokenizer = _load_model()

    src_code = INDIC_LANG_MAP[source_lang]
    tgt_code = INDIC_LANG_MAP[target_lang]

    inputs = tokenizer(
        text,
        return_tensors="pt",
        padding=True,
        truncation=True,
        max_length=512,
        src_lang=src_code
    )

    if torch.cuda.is_available():
        inputs = {k: v.cuda() for k, v in inputs.items()}

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            forced_bos_token_id=tokenizer.lang_code_to_id[tgt_code],
            max_new_tokens=512,
            num_beams=4,
            early_stopping=True
        )

    return tokenizer.decode(outputs[0], skip_special_tokens=True)
