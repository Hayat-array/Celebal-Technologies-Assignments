"""
routes/auth_routes.py – Blueprint defining authentication and user settings endpoints.
"""

from __future__ import annotations
from flask import Blueprint, request, jsonify, session

from database.auth import (
    register_user,
    authenticate_user,
    get_user_settings,
    update_user_settings
)
from utils.logger import get_logger

logger = get_logger("routes.auth_routes")
auth_bp = Blueprint("auth", __name__, url_prefix="/api")
ALLOWED_THEMES = {"dark", "light", "cyberpunk"}


@auth_bp.route("/auth/signup", methods=["POST"])
def signup():
    """Register a new user."""
    data = request.get_json(silent=True) or {}
    username = data.get("username", "").strip()
    password = data.get("password", "").strip()

    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400

    if len(username) < 3 or len(username) > 30:
        return jsonify({"error": "Username must be between 3 and 30 characters"}), 400

    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters long"}), 400

    res = register_user(username, password)
    if res["success"]:
        return jsonify({"message": res["message"], "success": True})
    return jsonify({"error": res["message"], "success": False}), 400


@auth_bp.route("/auth/login", methods=["POST"])
def login():
    """Authenticate user and establish session."""
    data = request.get_json(silent=True) or {}
    username = data.get("username", "").strip()
    password = data.get("password", "").strip()

    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400

    user = authenticate_user(username, password)
    if user:
        session["username"] = user["username"]
        # Save session permanently
        session.permanent = True
        settings = get_user_settings(user["username"])
        logger.info("User '%s' logged in successfully.", user["username"])
        return jsonify({
            "message": "Login successful",
            "username": user["username"],
            "settings": settings,
            "success": True
        })
    
    return jsonify({"error": "Invalid username or password", "success": False}), 401


@auth_bp.route("/auth/logout", methods=["POST"])
def logout():
    """Clear user session."""
    username = session.pop("username", None)
    if username:
        logger.info("User '%s' logged out.", username)
    return jsonify({"message": "Logout successful", "success": True})


@auth_bp.route("/auth/me", methods=["GET"])
def me():
    """Check active authentication state."""
    username = session.get("username")
    if username:
        return jsonify({
            "logged_in": True,
            "username": username,
            "settings": get_user_settings(username)
        })
    return jsonify({
        "logged_in": False
    })


@auth_bp.route("/user/settings", methods=["GET"])
def get_settings():
    """Retrieve settings for the logged-in user."""
    username = session.get("username")
    if not username:
        return jsonify({"error": "Unauthorized"}), 401

    settings = get_user_settings(username)
    return jsonify(settings)


@auth_bp.route("/user/settings", methods=["POST"])
def update_settings():
    """Update settings for the logged-in user."""
    username = session.get("username")
    if not username:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json(silent=True) or {}
    provider = data.get("provider", "").strip().lower()
    model = data.get("model", "").strip()
    temperature = data.get("temperature")
    theme = data.get("theme", "dark").strip().lower()

    if not provider or not model or temperature is None:
        return jsonify({"error": "Missing required configuration fields"}), 400

    try:
        temperature = float(temperature)
        if not (0.0 <= temperature <= 2.0):
            return jsonify({"error": "Temperature must be between 0.0 and 2.0"}), 400
    except ValueError:
        return jsonify({"error": "Temperature must be a number"}), 400

    allowed_providers = {"groq", "openai", "gemini"}
    if provider not in allowed_providers:
        return jsonify({"error": f"Invalid LLM provider. Must be one of {allowed_providers}"}), 400

    if theme not in ALLOWED_THEMES:
        return jsonify({"error": f"Invalid theme. Must be one of {sorted(ALLOWED_THEMES)}"}), 400

    success = update_user_settings(
        username=username,
        provider=provider,
        model=model,
        temperature=temperature,
        theme=theme
    )
    if success:
        return jsonify({"message": "Settings updated successfully", "success": True})
    return jsonify({"error": "Failed to save settings", "success": False}), 500
