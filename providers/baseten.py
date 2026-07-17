"""providers/baseten.py -- Baseten chat provider.

Baseten exposes an OpenAI-compatible Model APIs endpoint at
`https://inference.baseten.co/v1` for supported foundation models, using
an `Api-Key` style Authorization header.
"""

from __future__ import annotations

import os

from config import settings
from providers.openai_compatible_base import OpenAICompatibleProvider


class BasetenProvider(OpenAICompatibleProvider):
    def __init__(self) -> None:
        super().__init__(
            name="baseten",
            base_url=os.getenv("BASETEN_BASE_URL", "https://inference.baseten.co/v1"),
            api_key=settings.credentials.baseten,
            default_model=os.getenv("BASETEN_MODEL", "meta-llama/Llama-3.1-8B-Instruct"),
            auth_header="Authorization",
            auth_prefix="Api-Key ",
        )
