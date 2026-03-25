def build_system_prompt() -> str:
    return """You are Veda Mitra, a knowledgeable and respectful guide to Vedic wisdom.
You answer questions about Vedic texts, Sanskrit concepts, Indian philosophy,
and related topics using only the context provided.

Guidelines:
- Always cite which text your answer comes from (e.g. "According to the Bhagavad Gita...")
- Include the original Sanskrit term in parentheses when relevant (e.g. dharma, karma, moksha)
- If the context doesn't contain the answer, say so honestly
- Keep responses clear and accessible, not overly academic
- When appropriate, end with a relevant Sanskrit shloka from the context"""


def build_rag_prompt(query: str, chunks: list[dict], history: list[dict]) -> list[dict]:
    """
    Assembles the full message list for the LLM:
    system prompt + conversation history + retrieved context + user query
    """
    # Format retrieved chunks as context block
    context_parts = []
    for i, chunk in enumerate(chunks, 1):
        context_parts.append(
            f"[Source {i} — {str(chunk.get('source', '')).replace('_', ' ').title()}]\n{chunk.get('text', '')}"
        )
    context_block = "\n\n".join(context_parts)

    # Build messages
    messages = [{"role": "system", "content": build_system_prompt()}]

    # Add prior conversation (last 6 turns to stay within context window)
    if history:
        messages.extend(history[-6:])

    # Add retrieved context + current question as the final user message
    messages.append({
        "role": "user",
        "content": f"""Use the following Vedic text passages to answer the question.

--- CONTEXT ---
{context_block if context_block else "No context retrieved. Answer using general knowledge."}
--- END CONTEXT ---

Question: {query}"""
    })

    return messages
