"""
app.py – Flask application entry point.

Run with:
    python app.py

Or with the virtual environment:
    .venv\\Scripts\\activate  (Windows)
    python app.py
"""

import os
import sys

# Fix Windows console encoding so emoji/unicode in logs don't crash the process
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

from flask import Flask, send_from_directory
from flask_cors import CORS

from config import config
from utils.logger import get_logger

logger = get_logger("app")


def create_app() -> Flask:
    """Application factory — creates and configures the Flask app."""
    app = Flask(
        __name__,
        static_folder="static",
        static_url_path="",
    )

    # ── Configuration ──────────────────────────────────────────────────────────
    app.config["SECRET_KEY"] = config.flask.SECRET_KEY
    app.config["DEBUG"] = config.flask.DEBUG
    app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # 50 MB upload limit

    # ── CORS ───────────────────────────────────────────────────────────────────
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # ── Register Blueprints ────────────────────────────────────────────────────
    from routes.chat import chat_bp
    from routes.auth_routes import auth_bp
    app.register_blueprint(chat_bp)
    app.register_blueprint(auth_bp)

    # ── Serve Frontend SPA ─────────────────────────────────────────────────────
    @app.route("/")
    def index():
        return send_from_directory("static", "index.html")

    @app.route("/<path:path>")
    def serve_static(path):
        """Serve any static file (CSS, JS, images)."""
        static_file = os.path.join(app.static_folder, path)
        if os.path.exists(static_file):
            return send_from_directory(app.static_folder, path)
        return send_from_directory("static", "index.html")

    # ── Error Handlers ─────────────────────────────────────────────────────────
    @app.errorhandler(404)
    def not_found(e):
        from flask import jsonify
        return jsonify({"error": "Endpoint not found", "status": 404}), 404

    @app.errorhandler(413)
    def file_too_large(e):
        from flask import jsonify
        return jsonify({"error": "File too large. Maximum size is 50 MB.", "status": 413}), 413

    @app.errorhandler(500)
    def internal_error(e):
        from flask import jsonify
        logger.error("Internal server error: %s", e)
        return jsonify({"error": "Internal server error", "status": 500}), 500

    logger.info("Flask app created | Provider: %s | Model: %s",
                config.llm.PROVIDER, config.llm.MODEL)
    return app


# ── Entry Point ────────────────────────────────────────────────────────────────
app = create_app()

if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("  Claudex Agent Server")
    logger.info("  URL: http://localhost:%d", config.flask.PORT)
    logger.info("  LLM: %s / %s", config.llm.PROVIDER, config.llm.MODEL)
    logger.info("=" * 60)

    app.run(
        host="0.0.0.0",
        port=config.flask.PORT,
        debug=config.flask.DEBUG,
    )
