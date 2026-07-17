"""providers/deepinfra.py -- DeepInfra chat provider (OpenAI-compatible)."""

from __future__ import annotations

import os

from config import settings
from providers.openai_compatible_base import OpenAICompatibleProvider


class DeepInfraProvider(OpenAICompatibleProvider):
    def __init__(self) -> None:
        super().__init__(
            name="deepinfra",
            base_url="https://api.deepinfra.com/v1/openai",
            api_key=settings.credentials.deepinfra,
            default_model=os.getenv("DEEPINFRA_MODEL", "meta-llama/Meta-Llama-3.1-8B-Instruct"),
        )
