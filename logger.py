"""
logger.py
=========
Central logging configuration. All modules obtain their logger via
`get_logger(__name__)` so output is consistently formatted and always
written both to stdout and to `logs/chatbot.log`.
"""

from __future__ import annotations

import logging
import os
import sys
from logging.handlers import RotatingFileHandler

from config import settings

_CONFIGURED = False


def _configure_root() -> None:
    global _CONFIGURED
    if _CONFIGURED:
        return

    log_dir = os.path.dirname(settings.log_file) or "."
    os.makedirs(log_dir, exist_ok=True)

    root = logging.getLogger("chatbot")
    root.setLevel(settings.log_level.upper())
    root.propagate = False

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(formatter)
    root.addHandler(stream_handler)

    file_handler = RotatingFileHandler(
        settings.log_file, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
    )
    file_handler.setFormatter(formatter)
    root.addHandler(file_handler)

    _CONFIGURED = True


def get_logger(name: str) -> logging.Logger:
    """Return a namespaced logger, e.g. get_logger('providers.google')."""
    _configure_root()
    return logging.getLogger(f"chatbot.{name}")


# --- Convenience helpers used throughout the codebase for structured events ---

def log_provider_selected(logger: logging.Logger, provider: str) -> None:
    logger.info("Provider selected -> %s", provider)


def log_provider_failed(logger: logging.Logger, provider: str, error: Exception) -> None:
    logger.warning("Provider failed -> %s | %s: %s", provider, type(error).__name__, error)


def log_provider_recovered(logger: logging.Logger, provider: str) -> None:
    logger.info("Provider recovered -> %s", provider)


def log_retry_attempt(logger: logging.Logger, provider: str, attempt: int, max_attempts: int, delay: float) -> None:
    logger.info(
        "Retrying %s | attempt %d/%d | next attempt in %.2fs",
        provider, attempt, max_attempts, delay,
    )


def log_timeout(logger: logging.Logger, provider: str, timeout: float) -> None:
    logger.warning("Provider timeout -> %s | timeout=%.2fs", provider, timeout)


def log_latency(logger: logging.Logger, provider: str, latency_ms: float) -> None:
    logger.debug("Provider latency -> %s | %.2fms", provider, latency_ms)


def log_health_change(logger: logging.Logger, provider: str, healthy: bool) -> None:
    state = "HEALTHY" if healthy else "UNHEALTHY"
    logger.info("Health change -> %s is now %s", provider, state)
