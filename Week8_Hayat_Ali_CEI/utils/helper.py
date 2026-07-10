"""
utils/helper.py – General utility functions used across the project.
"""

import re
import uuid
import time
from typing import Any, Optional
from datetime import datetime


def generate_session_id() -> str:
    """Generate a unique session identifier."""
    return str(uuid.uuid4())


def timestamp() -> str:
    """Return current UTC timestamp as ISO string."""
    return datetime.utcnow().isoformat() + "Z"


def sanitize_query(query: str) -> str:
    """Remove leading/trailing whitespace and collapse internal spaces."""
    return re.sub(r"\s+", " ", query.strip())


def truncate_text(text: str, max_chars: int = 500) -> str:
    """Truncate text to max_chars and append ellipsis if needed."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rsplit(" ", 1)[0] + "…"


def extract_json_block(text: str) -> Optional[str]:
    """Extract first JSON block from a text that may contain markdown fences."""
    pattern = r"```(?:json)?\s*([\s\S]*?)```"
    match = re.search(pattern, text, re.IGNORECASE)
    if match:
        return match.group(1).strip()
    # Try to find raw JSON object
    match = re.search(r"\{[\s\S]*\}", text)
    return match.group(0) if match else None


def retry_with_backoff(func, max_retries: int = 3, base_delay: float = 1.0):
    """
    Retry a callable with exponential backoff.
    Returns (result, attempts) tuple.
    """
    last_error: Any = None
    for attempt in range(1, max_retries + 1):
        try:
            result = func()
            return result, attempt
        except Exception as exc:
            last_error = exc
            if attempt < max_retries:
                delay = base_delay * (2 ** (attempt - 1))
                time.sleep(delay)
    raise last_error


def format_trajectory(trajectory: list) -> list:
    """Clean trajectory for JSON serialisation."""
    cleaned = []
    for step in trajectory:
        cleaned.append({
            "node": step.get("node", "unknown"),
            "status": step.get("status", "ok"),
            "duration_ms": round(step.get("duration_ms", 0), 2),
            "detail": str(step.get("detail", ""))[:200],
            "timestamp": step.get("timestamp", timestamp()),
        })
    return cleaned


def allowed_file(filename: str, allowed: set) -> bool:
    """Check if the file extension is in the allowed set."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed
