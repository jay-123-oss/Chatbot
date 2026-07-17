"""providers/bigmodel.py -- BigModel / Zhipu AI chat provider (OpenAI-compatible)."""

from __future__ import annotations

import os

from config import settings
from providers.openai_compatible_base import OpenAICompatibleProvider


class BigModelProvider(OpenAICompatibleProvider):
    def __init__(self) -> None:
        super().__init__(
            name="bigmodel",
            base_url="https://open.bigmodel.cn/api/paas/v4",
            api_key=settings.credentials.bigmodel,
            default_model=os.getenv("BIGMODEL_MODEL", "glm-4-flash"),
        )
