"""
routes/chat.py – Flask Blueprint defining all API endpoints.

Endpoints:
  POST /api/chat     — Send a message to the agent
  POST /api/upload   — Upload a document for RAG
  GET  /api/history  — Get conversation history
  GET  /api/metrics  — Get aggregate metrics
  POST /api/clear    — Clear session memory
  GET  /api/health   — Health check
"""

from __future__ import annotations
import os
import uuid
from pathlib import Path

from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename

from config import config
from utils.logger import get_logger
from utils.helper import sanitize_query, generate_session_id, allowed_file

logger = get_logger("routes.chat")
chat_bp = Blueprint("chat", __name__, url_prefix="/api")

# ─── Health Check ─────────────────────────────────────────────────────────────
@chat_bp.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    from rag.retriever import has_knowledge
    return jsonify({
        "status": "ok",
        "llm_provider": config.llm.PROVIDER,
        "llm_model": config.llm.MODEL,
        "vector_store": config.rag.VECTOR_STORE,
        "has_documents": has_knowledge(),
        "version": "1.0.0",
    })


# ─── Chat Endpoint ────────────────────────────────────────────────────────────
@chat_bp.route("/chat", methods=["POST"])
def chat():
    """
    Send a message to the AI agent.

    Request JSON:
        {
            "query":      "What is 25 * 4?",          (required)
            "session_id": "abc-123"                    (optional, generated if missing)
        }

    Response JSON:
        {
            "response":   "...",
            "route":      "calculator",
            "plan":       "...",
            "tool_name":  "Calculator",
            "trajectory": [...],
            "metrics":    {...},
            "session_id": "abc-123"
        }
    """
    # ── Parse request ──────────────────────────────────────────────────────────
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be valid JSON"}), 400

    query = data.get("query", "").strip()
    if not query:
        return jsonify({"error": "Field 'query' is required and cannot be empty"}), 400

    if len(query) > 4000:
        return jsonify({"error": "Query exceeds maximum length of 4000 characters"}), 400

    session_id = data.get("session_id") or generate_session_id()
    query = sanitize_query(query)

    logger.info("POST /api/chat | session=%s | query='%s…'", session_id, query[:50])

    # ── Run agent ──────────────────────────────────────────────────────────────
    try:
        from flask import session
        username = session.get("username")
        provider_override = None
        model_override = None
        temp_override = None

        if username:
            from database.auth import get_user_settings
            user_settings = get_user_settings(username)
            provider_override = user_settings.get("provider")
            model_override = user_settings.get("model")
            temp_override = user_settings.get("temperature")

        from agents.agent import run_agent
        result = run_agent(
            query=query,
            session_id=session_id,
            provider=provider_override,
            model=model_override,
            temperature=temp_override
        )
        return jsonify({
            "session_id": session_id,
            "query": query,
            **result,
        })
    except Exception as exc:
        logger.error("Chat endpoint error: %s", exc, exc_info=True)
        return jsonify({
            "error": "Internal server error",
            "detail": str(exc),
        }), 500


# ─── Upload Endpoint ──────────────────────────────────────────────────────────
@chat_bp.route("/upload", methods=["POST"])
def upload():
    """
    Upload a document (PDF, TXT, MD) for RAG ingestion.

    Request: multipart/form-data with field 'file'

    Response JSON:
        {
            "message":     "Document ingested successfully",
            "filename":    "report.pdf",
            "chunks":      42,
            "success":     true
        }
    """
    if "file" not in request.files:
        return jsonify({"error": "No file provided. Use field name 'file'"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    if not allowed_file(file.filename, config.rag.ALLOWED_EXTENSIONS):
        return jsonify({
            "error": f"File type not supported. Allowed: {', '.join(config.rag.ALLOWED_EXTENSIONS)}"
        }), 400

    filename = secure_filename(file.filename)
    upload_path = Path(config.rag.UPLOAD_FOLDER) / filename
    file.save(str(upload_path))
    logger.info("File uploaded: %s (%d bytes)", filename, upload_path.stat().st_size)

    try:
        from rag.retriever import ingest_document
        chunk_count, _ = ingest_document(str(upload_path))
        return jsonify({
            "message": "Document ingested successfully",
            "filename": filename,
            "chunks": chunk_count,
            "success": True,
        })
    except Exception as exc:
        logger.error("Ingestion failed for %s: %s", filename, exc)
        return jsonify({
            "error": f"Document ingestion failed: {str(exc)}",
            "success": False,
        }), 500


# ─── History Endpoint ─────────────────────────────────────────────────────────
@chat_bp.route("/history", methods=["GET"])
def history():
    """
    Get conversation history for a session.

    Query params:
        session_id (required)
        limit      (optional, default 20)
    """
    session_id = request.args.get("session_id", "")
    if not session_id:
        return jsonify({"error": "session_id query parameter is required"}), 400

    limit = int(request.args.get("limit", 20))

    from memory.conversation import get_history
    msgs = get_history(session_id)[-limit:]
    return jsonify({
        "session_id": session_id,
        "messages": msgs,
        "total": len(msgs),
    })


# ─── Clear Session ────────────────────────────────────────────────────────────
@chat_bp.route("/clear", methods=["POST"])
def clear():
    """Clear conversation memory for a session."""
    data = request.get_json(silent=True) or {}
    session_id = data.get("session_id", "")
    if not session_id:
        return jsonify({"error": "session_id is required"}), 400

    from memory.conversation import clear_session
    clear_session(session_id)
    return jsonify({"message": "Session cleared", "session_id": session_id})


# ─── Reset Knowledge Base ─────────────────────────────────────────────────────
@chat_bp.route("/reset-knowledge", methods=["POST"])
def reset_knowledge():
    """Reset (delete) all uploaded documents from the vector store."""
    try:
        from rag.vectorstore import reset_vectorstore
        reset_vectorstore()
        return jsonify({"message": "Knowledge base reset successfully", "success": True})
    except Exception as exc:
        return jsonify({"error": str(exc), "success": False}), 500


# ─── Metrics Endpoint ─────────────────────────────────────────────────────────
@chat_bp.route("/metrics", methods=["GET"])
def metrics():
    """Return aggregate performance metrics."""
    from database.mongodb import get_aggregate_metrics
    agg = get_aggregate_metrics()
    return jsonify({
        "aggregate": agg,
        "note": "Detailed metrics require MongoDB. Add MONGODB_URI to .env",
    })
