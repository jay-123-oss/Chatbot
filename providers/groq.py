"""providers/groq.py -- Groq chat provider (OpenAI-compatible)."""

from __future__ import annotations

import os

from config import settings
from providers.openai_compatible_base import OpenAICompatibleProvider


class GroqProvider(OpenAICompatibleProvider):
    def __init__(self) -> None:
        super().__init__(
            name="groq",
            base_url="https://api.groq.com/openai/v1",
            api_key=settings.credentials.groq,
            default_model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        )
