"""providers/openrouter.py -- OpenRouter chat provider (OpenAI-compatible)."""

from __future__ import annotations

import os

from config import settings
from providers.openai_compatible_base import OpenAICompatibleProvider


class OpenRouterProvider(OpenAICompatibleProvider):
    def __init__(self) -> None:
        super().__init__(
            name="openrouter",
            base_url="https://openrouter.ai/api/v1",
            api_key=settings.credentials.openrouter,
            default_model=os.getenv("OPENROUTER_MODEL", "meta-llama/llama-3.1-8b-instruct:free"),
            extra_headers={
                "HTTP-Referer": os.getenv("OPENROUTER_SITE_URL", "https://localhost"),
                "X-Title": os.getenv("OPENROUTER_APP_NAME", "multi-provider-chatbot"),
            },
        )
