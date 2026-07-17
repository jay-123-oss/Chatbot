"""providers/chutes.py -- Chutes AI chat provider (OpenAI-compatible)."""

from __future__ import annotations

import os

from config import settings
from providers.openai_compatible_base import OpenAICompatibleProvider


class ChutesProvider(OpenAICompatibleProvider):
    def __init__(self) -> None:
        super().__init__(
            name="chutes",
            base_url="https://llm.chutes.ai/v1",
            api_key=settings.credentials.chutes,
            default_model=os.getenv("CHUTES_MODEL", "deepseek-ai/DeepSeek-V3"),
        )
