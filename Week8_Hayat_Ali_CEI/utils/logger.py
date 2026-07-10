"""
utils/logger.py – Structured logging for the AI Agent system.
"""

import logging
import sys
from datetime import datetime
from pathlib import Path


LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)


def get_logger(name: str) -> logging.Logger:
    """Return a configured logger with both console and file handlers."""
    logger = logging.getLogger(name)

    if logger.handlers:  # Avoid adding duplicate handlers
        return logger

    logger.setLevel(logging.DEBUG)

    # ── Formatter ──────────────────────────────────────────────────────────────
    fmt = logging.Formatter(
        "[%(asctime)s] %(levelname)-8s %(name)-25s │ %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # ── Console Handler ────────────────────────────────────────────────────────
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(fmt)

    # ── File Handler ───────────────────────────────────────────────────────────
    log_file = LOG_DIR / f"agent_{datetime.now().strftime('%Y-%m-%d')}.log"
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(fmt)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger
