"""providers/fireworks.py -- Fireworks AI chat provider (OpenAI-compatible)."""

from __future__ import annotations

import os

from config import settings
from providers.openai_compatible_base import OpenAICompatibleProvider


class FireworksProvider(OpenAICompatibleProvider):
    def __init__(self) -> None:
        super().__init__(
            name="fireworks",
            base_url="https://api.fireworks.ai/inference/v1",
            api_key=settings.credentials.fireworks,
            default_model=os.getenv("FIREWORKS_MODEL", "accounts/fireworks/models/llama-v3p1-8b-instruct"),
        )
