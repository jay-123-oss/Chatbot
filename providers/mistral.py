"""providers/mistral.py -- Mistral AI chat provider (OpenAI-compatible)."""

from __future__ import annotations

import os

from config import settings
from providers.openai_compatible_base import OpenAICompatibleProvider


class MistralProvider(OpenAICompatibleProvider):
    def __init__(self) -> None:
        super().__init__(
            name="mistral",
            base_url="https://api.mistral.ai/v1",
            api_key=settings.credentials.mistral,
            default_model=os.getenv("MISTRAL_MODEL", "mistral-small-latest"),
        )
