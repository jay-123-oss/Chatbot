"""providers/novita.py -- Novita AI chat provider (OpenAI-compatible)."""

from __future__ import annotations

import os

from config import settings
from providers.openai_compatible_base import OpenAICompatibleProvider


class NovitaProvider(OpenAICompatibleProvider):
    def __init__(self) -> None:
        super().__init__(
            name="novita",
            base_url="https://api.novita.ai/v3/openai",
            api_key=settings.credentials.novita,
            default_model=os.getenv("NOVITA_MODEL", "meta-llama/llama-3.1-8b-instruct"),
        )
