"""
utils.py
========
Small, shared helper functions used across providers and the manager.
"""

from __future__ import annotations

import json
import time
from typing import Any, Iterable

from exceptions import InvalidResponseError


def now_ms() -> float:
    return time.time() * 1000.0


def is_valid_text_response(text: Any) -> bool:
    """A response is valid only if it's a non-empty, non-whitespace string."""
    return isinstance(text, str) and text.strip() != ""


def validate_response(text: Any, *, provider: str) -> str:
    """Raise InvalidResponseError if the response is missing/empty/malformed."""
    if text is None:
        raise InvalidResponseError("Provider returned None", provider=provider)
    if not isinstance(text, str):
        raise InvalidResponseError(f"Provider returned non-string response: {type(text)!r}", provider=provider)
    if text.strip() == "":
        raise InvalidResponseError("Provider returned an empty response", provider=provider)
    return text


def safe_json_loads(raw: str, *, provider: str) -> dict:
    try:
        return json.loads(raw)
    except (json.JSONDecodeError, TypeError) as exc:
        raise InvalidResponseError(f"Malformed JSON response: {exc}", provider=provider, cause=exc) from exc


def messages_to_prompt(messages: Iterable[dict]) -> str:
    """Flatten a chat-style messages list into a single plain-text prompt.
    Used by providers whose native API is not multi-turn / role-based."""
    parts = []
    for msg in messages:
        role = msg.get("role", "user").capitalize()
        content = msg.get("content", "")
        parts.append(f"{role}: {content}")
    parts.append("Assistant:")
    return "\n".join(parts)


def extract_system_and_turns(messages: list[dict]) -> tuple[str | None, list[dict]]:
    """Split a standard OpenAI-style messages list into (system_prompt, remaining_turns)."""
    system_prompt = None
    turns = []
    for msg in messages:
        if msg.get("role") == "system" and system_prompt is None:
            system_prompt = msg.get("content", "")
        else:
            turns.append(msg)
    return system_prompt, turns


def mask_secret(secret: str | None) -> str:
    """Mask an API key for safe logging, e.g. 'sk-ab...wxyz'."""
    if not secret:
        return "<none>"
    if len(secret) <= 8:
        return "****"
    return f"{secret[:4]}...{secret[-4:]}"
