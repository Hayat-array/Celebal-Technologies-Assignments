"""
database/auth.py – Authentication and user settings persistence layer.
Handles SQLite (default, stored at database/auth.db) and MongoDB (fallback/configured).
Uses werkzeug.security for secure password hashing.
"""

from __future__ import annotations
import os
import sqlite3
from typing import Optional, Dict, Any
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

from config import config
from utils.logger import get_logger
from database.mongodb import _get_db

logger = get_logger("database.auth")

DB_PATH = os.path.join(config.base_dir, "database", "auth.db")


def init_auth_db():
    """Initialise SQLite tables if MongoDB is not active."""
    db = _get_db()
    if db is not None:
        try:
            # Create indexes in MongoDB for fast username lookup
            db.users.create_index("username", unique=True)
            db.settings.create_index("username", unique=True)
            logger.info("MongoDB auth collections and indexes verified.")
            return
        except Exception as exc:
            logger.error("Failed to configure MongoDB auth index: %s", exc)

    # Fallback to SQLite
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create settings table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                username TEXT PRIMARY KEY,
                provider TEXT NOT NULL DEFAULT 'groq',
                model TEXT NOT NULL DEFAULT 'llama-3.3-70b-versatile',
                temperature REAL NOT NULL DEFAULT 0.3,
                theme TEXT NOT NULL DEFAULT 'dark',
                FOREIGN KEY (username) REFERENCES users (username) ON DELETE CASCADE
            )
        """)
        
        conn.commit()
        logger.info("SQLite auth database initialised at %s", DB_PATH)
    except Exception as exc:
        logger.error("Failed to initialise SQLite auth database: %s", exc)
    finally:
        if conn:
            conn.close()


def register_user(username: str, password: str) -> Dict[str, Any]:
    """
    Register a new user and create default settings.
    Returns a dict with success indicator and status message.
    """
    username = username.strip().lower()
    if not username or not password:
        return {"success": False, "message": "Username and password are required"}

    password_hash = generate_password_hash(password)
    
    # Check MongoDB first
    db = _get_db()
    if db is not None:
        try:
            # Check if user exists
            if db.users.find_one({"username": username}):
                return {"success": False, "message": "Username already exists"}
            
            # Insert user
            db.users.insert_one({
                "username": username,
                "password_hash": password_hash,
                "created_at": datetime.utcnow()
            })
            
            # Create default settings
            db.settings.insert_one({
                "username": username,
                "provider": config.llm.PROVIDER,
                "model": config.llm.MODEL,
                "temperature": config.llm.TEMPERATURE,
                "theme": "dark"
            })
            logger.info("Registered user '%s' in MongoDB", username)
            return {"success": True, "message": "Registration successful"}
        except Exception as exc:
            logger.error("Failed to register user in MongoDB: %s", exc)
            return {"success": False, "message": "Registration failed database error"}

    # Fallback to SQLite
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Check if username exists
        cursor.execute("SELECT 1 FROM users WHERE username = ?", (username,))
        if cursor.fetchone():
            return {"success": False, "message": "Username already exists"}
        
        # Insert user
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, password_hash)
        )
        
        # Insert default settings
        cursor.execute(
            "INSERT INTO settings (username, provider, model, temperature, theme) VALUES (?, ?, ?, ?, ?)",
            (username, config.llm.PROVIDER, config.llm.MODEL, config.llm.TEMPERATURE, "dark")
        )
        
        conn.commit()
        logger.info("Registered user '%s' in SQLite", username)
        return {"success": True, "message": "Registration successful"}
    except Exception as exc:
        logger.error("Failed to register user in SQLite: %s", exc)
        return {"success": False, "message": f"Registration failed: {str(exc)}"}
    finally:
        if conn:
            conn.close()


def authenticate_user(username: str, password: str) -> Optional[Dict[str, Any]]:
    """
    Authenticate a user. Returns the user dict if successful, None otherwise.
    """
    username = username.strip().lower()
    if not username or not password:
        return None

    db = _get_db()
    if db is not None:
        try:
            user = db.users.find_one({"username": username})
            if user and check_password_hash(user["password_hash"], password):
                return {"username": username}
            return None
        except Exception as exc:
            logger.error("MongoDB authentication error: %s", exc)
            return None

    # Fallback to SQLite
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT password_hash FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        if row and check_password_hash(row[0], password):
            return {"username": username}
        return None
    except Exception as exc:
        logger.error("SQLite authentication error: %s", exc)
        return None
    finally:
        if conn:
            conn.close()


def get_user_settings(username: str) -> Dict[str, Any]:
    """Retrieve settings for a user. Returns defaults if user has no saved settings."""
    username = username.strip().lower()
    defaults = {
        "provider": config.llm.PROVIDER,
        "model": config.llm.MODEL,
        "temperature": config.llm.TEMPERATURE,
        "theme": "dark"
    }

    db = _get_db()
    if db is not None:
        try:
            settings = db.settings.find_one({"username": username}, {"_id": 0})
            if settings:
                # Remove username from output dict
                settings.pop("username", None)
                return settings
            return defaults
        except Exception as exc:
            logger.error("Failed to get MongoDB user settings: %s", exc)
            return defaults

    # Fallback to SQLite
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT provider, model, temperature, theme FROM settings WHERE username = ?",
            (username,)
        )
        row = cursor.fetchone()
        if row:
            return dict(row)
        return defaults
    except Exception as exc:
        logger.error("Failed to get SQLite user settings: %s", exc)
        return defaults
    finally:
        if conn:
            conn.close()


def update_user_settings(username: str, provider: str, model: str, temperature: float, theme: str) -> bool:
    """Update settings for a user. Creates them if they do not exist."""
    username = username.strip().lower()
    
    db = _get_db()
    if db is not None:
        try:
            db.settings.update_one(
                {"username": username},
                {"$set": {
                    "provider": provider,
                    "model": model,
                    "temperature": temperature,
                    "theme": theme
                }},
                upsert=True
            )
            logger.info("Updated MongoDB settings for user '%s'", username)
            return True
        except Exception as exc:
            logger.error("Failed to update MongoDB user settings: %s", exc)
            return False

    # Fallback to SQLite
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Check if settings row exists
        cursor.execute("SELECT 1 FROM settings WHERE username = ?", (username,))
        exists = cursor.fetchone()
        
        if exists:
            cursor.execute("""
                UPDATE settings
                SET provider = ?, model = ?, temperature = ?, theme = ?
                WHERE username = ?
            """, (provider, model, temperature, theme, username))
        else:
            cursor.execute("""
                INSERT INTO settings (username, provider, model, temperature, theme)
                VALUES (?, ?, ?, ?, ?)
            """, (username, provider, model, temperature, theme))
            
        conn.commit()
        logger.info("Updated SQLite settings for user '%s'", username)
        return True
    except Exception as exc:
        logger.error("Failed to update SQLite user settings: %s", exc)
        return False
    finally:
        if conn:
            conn.close()


# Initialize database schemas
init_auth_db()
