import json
import time
import redis
import tiktoken
from dataclasses import dataclass, asdict
from typing import Literal

# ── Config ────────────────────────────────────────────────────

try:
    redis_client = redis.Redis(host="localhost", port=6379, decode_responses=True)
    redis_client.ping()
    REDIS_AVAILABLE = True
except Exception:
    print("Redis not available. Using in-memory fallback for session history.")
    REDIS_AVAILABLE = False
    _memory_sessions = {}

tokenizer = tiktoken.get_encoding("cl100k_base")  # works for GPT-4o

SESSION_TTL       = 60 * 60 * 24   # 24 hours
MAX_HISTORY_TOKENS = 2000           # reserved for conversation history
MAX_TOTAL_TOKENS   = 6000           # total prompt budget (history + RAG + query)
SYSTEM_TOKEN_EST   = 300            # rough estimate for system prompt tokens


# ── Data model ────────────────────────────────────────────────

@dataclass
class Message:
    role: Literal["user", "assistant", "system"]
    content: str
    timestamp: float
    language: str = "en"        # original language of this message
    token_count: int = 0        # pre-computed at save time

    def to_llm_dict(self) -> dict:
        """Strip metadata — only role + content go to the LLM."""
        return {"role": self.role, "content": self.content}


@dataclass
class Session:
    session_id: str
    messages: list[Message]
    created_at: float
    last_active: float
    total_exchanges: int = 0    # number of user/assistant pairs


# ── Token counting ────────────────────────────────────────────

def count_tokens(text: str) -> int:
    return len(tokenizer.encode(text))


def count_message_tokens(messages: list[Message]) -> int:
    # Each message has ~4 tokens overhead for role formatting
    return sum(m.token_count + 4 for m in messages)


# ── Redis helpers ─────────────────────────────────────────────

def _session_key(session_id: str) -> str:
    return f"vedic:session:{session_id}"


def load_session(session_id: str) -> Session:
    raw = None
    if REDIS_AVAILABLE:
        try:
            raw = redis_client.get(_session_key(session_id))
        except Exception:
            pass
    else:
        raw = _memory_sessions.get(session_id)

    if not raw:
        now = time.time()
        return Session(
            session_id=session_id,
            messages=[],
            created_at=now,
            last_active=now
        )

    data = json.loads(str(raw))
    messages = [
        Message(
            role=m["role"],
            content=m["content"],
            timestamp=m["timestamp"],
            language=m.get("language", "en"),
            token_count=m.get("token_count", 0)
        )
        for m in data["messages"]
    ]
    return Session(
        session_id=session_id,
        messages=messages,
        created_at=data["created_at"],
        last_active=data["last_active"],
        total_exchanges=data.get("total_exchanges", 0)
    )


def save_session(session: Session):
    data = {
        "messages":        [
            {
                "role": m.role,
                "content": m.content,
                "timestamp": m.timestamp,
                "language": m.language,
                "token_count": m.token_count
            } 
            for m in session.messages
        ],
        "created_at":      session.created_at,
        "last_active":     session.last_active,
        "total_exchanges": session.total_exchanges
    }
    
    if REDIS_AVAILABLE:
        try:
            redis_client.setex(
                _session_key(session.session_id),
                SESSION_TTL,
                json.dumps(data)
            )
        except Exception:
            _memory_sessions[session.session_id] = json.dumps(data)
    else:
        _memory_sessions[session.session_id] = json.dumps(data)


def delete_session(session_id: str):
    if REDIS_AVAILABLE:
        try:
            redis_client.delete(_session_key(session_id))
        except Exception:
            pass
    
    if session_id in _memory_sessions:
        del _memory_sessions[session_id]


# ── Trimming strategy ─────────────────────────────────────────

def trim_to_budget(messages: list[Message], budget: int) -> list[Message]:
    """
    Removes oldest messages (in pairs) until the token count fits.
    Always keeps at least the most recent exchange intact.
    Drops in user+assistant pairs to avoid orphaned messages.
    """
    while count_message_tokens(messages) > budget and len(messages) >= 2:
        # Drop the oldest pair (index 0 = oldest user, 1 = oldest assistant)
        messages = messages[2:]  # type: ignore[index]

    return messages


# ── Context window builder ─────────────────────────────────────

def build_context_window(
    session: Session,
    new_user_message: str,
    rag_context_tokens: int = 1000   # tokens used by retrieved Vedic chunks
) -> list[dict]:
    """
    Assembles the message list to send to the LLM.
    Returns a list of {"role": ..., "content": ...} dicts.

    Budget allocation:
      MAX_TOTAL_TOKENS
      - SYSTEM_TOKEN_EST        (system prompt)
      - rag_context_tokens      (retrieved Vedic passages)
      - new message tokens      (current query)
      = remaining budget for history
    """
    new_msg_tokens = count_tokens(new_user_message)

    history_budget = (
        MAX_TOTAL_TOKENS
        - SYSTEM_TOKEN_EST
        - rag_context_tokens
        - new_msg_tokens
    )
    history_budget = max(history_budget, 0)

    # Trim history to fit
    trimmed = trim_to_budget(list(session.messages), history_budget)

    # Return as plain dicts for the LLM (no metadata)
    return [m.to_llm_dict() for m in trimmed]


# ── Main interface (called from pipeline.py) ──────────────────

def get_history_for_prompt(
    session_id: str,
    new_user_message: str,
    rag_context_tokens: int = 1000
) -> list[dict]:
    """
    Load session and return trimmed history ready for the LLM prompt.
    """
    session = load_session(session_id)
    return build_context_window(session, new_user_message, rag_context_tokens)


def append_exchange(
    session_id: str,
    user_message: str,
    assistant_reply: str,
    user_language: str = "en"
):
    """
    Save a completed user/assistant exchange back to Redis.
    Call this AFTER the LLM has responded.
    """
    session = load_session(session_id)

    now = time.time()
    session.messages.append(Message(
        role="user",
        content=user_message,
        timestamp=now,
        language=user_language,
        token_count=count_tokens(user_message)
    ))
    session.messages.append(Message(
        role="assistant",
        content=assistant_reply,
        timestamp=now,
        language="en",           # always store English internally
        token_count=count_tokens(assistant_reply)
    ))
    session.last_active = now
    session.total_exchanges += 1

    save_session(session)


def get_session_summary(session_id: str) -> dict:
    """
    Returns metadata about a session — useful for the /recommend route
    and for debugging.
    """
    session = load_session(session_id)
    total_tokens = count_message_tokens(session.messages)
    topics = _extract_topics(session.messages)

    return {
        "session_id":      session_id,
        "exchanges":       session.total_exchanges,
        "total_tokens":    total_tokens,
        "created_at":      session.created_at,
        "last_active":     session.last_active,
        "recent_topics":   topics
    }


def _extract_topics(messages: list[Message]) -> list[str]:
    """
    Lightweight keyword scan to identify which Vedic topics
    have come up — used by the /recommend route.
    """
    vedic_keywords = {
        "dharma", "karma", "moksha", "brahman", "atman",
        "yoga", "vedanta", "upanishad", "gita", "samsara",
        "ahimsa", "maya", "shakti", "prana", "mantra",
        "shloka", "veda", "rigveda", "bhagavad"
    }
    found = set()
    for msg in messages:
        words = set(msg.content.lower().split())
        found |= words & vedic_keywords

    return sorted(found)
