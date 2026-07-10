"""
database/mongodb.py – Optional MongoDB client for logging sessions and metrics.
Falls back gracefully if no MONGODB_URI is configured.
"""

from __future__ import annotations
from typing import Optional, Dict, Any, List
from datetime import datetime

from config import config
from utils.logger import get_logger

logger = get_logger("database.mongodb")

_client = None
_db = None


def _get_db():
    """Lazy-initialise MongoDB connection."""
    global _client, _db
    if _db is not None:
        return _db

    if not config.db.USE_MONGODB:
        return None

    try:
        from pymongo import MongoClient
        _client = MongoClient(config.db.MONGODB_URI, serverSelectionTimeoutMS=3000)
        _client.server_info()  # Force connection test
        _db = _client[config.db.MONGODB_DB]
        logger.info("MongoDB connected to database: %s", config.db.MONGODB_DB)
        return _db
    except Exception as exc:
        logger.warning("MongoDB unavailable (%s). Using file-based logging only.", exc)
        return None


def log_session(session_data: Dict[str, Any]) -> bool:
    """
    Persist a completed agent session to MongoDB.

    Parameters
    ----------
    session_data : dict
        Must contain at minimum: session_id, query, response, trajectory.

    Returns
    -------
    bool
        True if saved to MongoDB, False if MongoDB is unavailable.
    """
    db = _get_db()
    if db is None:
        return False

    try:
        session_data.setdefault("created_at", datetime.utcnow())
        db.sessions.insert_one(session_data)
        return True
    except Exception as exc:
        logger.error("Failed to log session to MongoDB: %s", exc)
        return False


def get_session_history(session_id: str, limit: int = 20) -> List[Dict]:
    """Retrieve recent messages for a session."""
    db = _get_db()
    if db is None:
        return []

    try:
        docs = (
            db.sessions
            .find({"session_id": session_id}, {"_id": 0})
            .sort("created_at", -1)
            .limit(limit)
        )
        return list(docs)
    except Exception as exc:
        logger.error("Failed to retrieve session history: %s", exc)
        return []


def log_metrics(metrics: Dict[str, Any]) -> bool:
    """Save agent performance metrics to MongoDB."""
    db = _get_db()
    if db is None:
        return False

    try:
        metrics.setdefault("recorded_at", datetime.utcnow())
        db.metrics.insert_one(metrics)
        return True
    except Exception as exc:
        logger.error("Failed to log metrics: %s", exc)
        return False


def get_aggregate_metrics() -> Dict[str, Any]:
    """Return aggregated metrics across all sessions."""
    db = _get_db()
    if db is None:
        return {}

    try:
        pipeline = [
            {
                "$group": {
                    "_id": None,
                    "total_sessions": {"$sum": 1},
                    "avg_response_time_ms": {"$avg": "$response_time_ms"},
                    "success_count": {"$sum": {"$cond": ["$success", 1, 0]}},
                }
            }
        ]
        result = list(db.sessions.aggregate(pipeline))
        return result[0] if result else {}
    except Exception as exc:
        logger.error("Failed to get aggregate metrics: %s", exc)
        return {}
