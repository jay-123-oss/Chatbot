"""providers/nvidia.py -- NVIDIA NIM chat provider (OpenAI-compatible)."""

from __future__ import annotations

import os

from config import settings
from providers.openai_compatible_base import OpenAICompatibleProvider


class NvidiaProvider(OpenAICompatibleProvider):
    def __init__(self) -> None:
        super().__init__(
            name="nvidia",
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=settings.credentials.nvidia,
            default_model=os.getenv("NVIDIA_MODEL", "meta/llama-3.1-8b-instruct"),
        )
