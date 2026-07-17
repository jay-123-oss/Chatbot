"""providers/sambanova.py -- SambaNova chat provider (OpenAI-compatible)."""

from __future__ import annotations

import os

from config import settings
from providers.openai_compatible_base import OpenAICompatibleProvider


class SambaNovaProvider(OpenAICompatibleProvider):
    def __init__(self) -> None:
        super().__init__(
            name="sambanova",
            base_url="https://api.sambanova.ai/v1",
            api_key=settings.credentials.sambanova,
            default_model=os.getenv("SAMBANOVA_MODEL", "Meta-Llama-3.1-8B-Instruct"),
        )
