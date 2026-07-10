"""
memory/conversation.py – Conversation buffer memory for multi-turn sessions.
Stores per-session message history in memory (optionally persisted to MongoDB).
"""

from __future__ import annotations
from typing import Dict, List, Any
from collections import defaultdict
from datetime import datetime

from utils.logger import get_logger

logger = get_logger("memory.conversation")

# In-process store: session_id → list of {"role": ..., "content": ..., "ts": ...}
_store: Dict[str, List[Dict[str, Any]]] = defaultdict(list)

# Max messages kept per session (older ones are pruned)
MAX_HISTORY = 30


def add_message(session_id: str, role: str, content: str) -> None:
    """
    Append a message to the session's conversation history.

    Parameters
    ----------
    session_id : str
    role       : "user" | "assistant" | "system"
    content    : message text
    """
    _store[session_id].append({
        "role": role,
        "content": content,
        "timestamp": datetime.utcnow().isoformat() + "Z",
    })
    # Prune to keep only the last MAX_HISTORY messages
    if len(_store[session_id]) > MAX_HISTORY:
        _store[session_id] = _store[session_id][-MAX_HISTORY:]
    logger.debug("Memory [%s] → %s (%d chars)", session_id, role, len(content))


def get_history(session_id: str) -> List[Dict[str, Any]]:
    """Return the full conversation history for a session."""
    return list(_store.get(session_id, []))


def get_formatted_history(session_id: str, max_turns: int = 6) -> str:
    """
    Return the last `max_turns` exchanges as a formatted string
    suitable for injecting into a prompt.
    """
    history = _store.get(session_id, [])
    # Take the last max_turns * 2 messages (user + assistant pairs)
    recent = history[-(max_turns * 2):]
    lines = []
    for msg in recent:
        prefix = "Human" if msg["role"] == "user" else "Assistant"
        lines.append(f"{prefix}: {msg['content']}")
    return "\n".join(lines)


def get_langchain_messages(session_id: str, max_turns: int = 6) -> List[Any]:
    """
    Return history as LangChain BaseMessage objects for use in chat models.
    """
    from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

    history = _store.get(session_id, [])
    recent = history[-(max_turns * 2):]
    messages = []
    for msg in recent:
        role = msg["role"]
        content = msg["content"]
        if role == "user":
            messages.append(HumanMessage(content=content))
        elif role == "assistant":
            messages.append(AIMessage(content=content))
        elif role == "system":
            messages.append(SystemMessage(content=content))
    return messages


def clear_session(session_id: str) -> None:
    """Clear the conversation history for a session."""
    if session_id in _store:
        del _store[session_id]
        logger.info("Cleared memory for session: %s", session_id)


def get_all_sessions() -> List[str]:
    """Return a list of all active session IDs."""
    return list(_store.keys())


def session_summary(session_id: str) -> Dict[str, Any]:
    """Return a brief summary of a session's memory state."""
    history = _store.get(session_id, [])
    return {
        "session_id": session_id,
        "message_count": len(history),
        "first_message": history[0]["timestamp"] if history else None,
        "last_message": history[-1]["timestamp"] if history else None,
    }
