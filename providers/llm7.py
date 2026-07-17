"""providers/llm7.py -- LLM7 chat provider (OpenAI-compatible, free tier)."""

from __future__ import annotations

import os

from config import settings
from providers.openai_compatible_base import OpenAICompatibleProvider


class LLM7Provider(OpenAICompatibleProvider):
    def __init__(self) -> None:
        super().__init__(
            name="llm7",
            base_url="https://api.llm7.io/v1",
            api_key=settings.credentials.llm7,
            default_model=os.getenv("LLM7_MODEL", "gpt-5.4-mini"),
        )

    def is_configured(self) -> bool:
        # LLM7 offers a free public tier; an API key is optional.
        return True
