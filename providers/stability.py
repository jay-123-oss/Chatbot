"""providers/stability.py -- Stability AI image generation provider."""

from __future__ import annotations

import os
from typing import Any, Generator

import requests

from config import settings
from exceptions import (
    AuthenticationError,
    InvalidResponseError,
    NetworkError,
    ProviderTimeoutError,
    RateLimitError,
    ServerError,
)
from logger import get_logger
from providers.base_provider import BaseProvider, ProviderCapability

logger = get_logger("providers.stability")


class StabilityProvider(BaseProvider):
    name = "stability"
    capability = ProviderCapability.IMAGE

    BASE_URL = "https://api.stability.ai/v2beta/stable-image/generate"

    def __init__(self) -> None:
        super().__init__()
        self.api_key = settings.credentials.stability
        self.default_model = os.getenv("STABILITY_MODEL", "core")  # core | sd3 | ultra
        self._session: requests.Session | None = None

    def is_configured(self) -> bool:
        return bool(self.api_key)

    def initialize(self) -> None:
        if self._session is None:
            self._session = requests.Session()
        self._initialized = True

    def close(self) -> None:
        if self._session is not None:
            self._session.close()
            self._session = None

    def generate_image(self, prompt: str, **kwargs: Any) -> bytes:
        """Generate an image and return raw image bytes."""
        if not self.is_configured():
            raise AuthenticationError("Missing API key", provider=self.name)
        if self._session is None:
            self.initialize()

        model = kwargs.get("model", self.default_model)
        try:
            response = self._session.post(  # type: ignore[union-attr]
                f"{self.BASE_URL}/{model}",
                headers={"Authorization": f"Bearer {self.api_key}", "Accept": "image/*"},
                files={"none": ""},
                data={"prompt": prompt, "output_format": kwargs.get("output_format", "png")},
                timeout=settings.request_timeout_seconds,
            )
        except requests.exceptions.Timeout as exc:
            raise ProviderTimeoutError(f"Request timed out: {exc}", provider=self.name, cause=exc) from exc
        except requests.exceptions.SSLError as exc:
            raise NetworkError(f"SSL error: {exc}", provider=self.name, cause=exc) from exc
        except requests.exceptions.ConnectionError as exc:
            raise NetworkError(f"Connection error: {exc}", provider=self.name, cause=exc) from exc
        except requests.exceptions.RequestException as exc:
            raise NetworkError(f"Network error: {exc}", provider=self.name, cause=exc) from exc

        if response.status_code == 200:
            if not response.content:
                raise InvalidResponseError("Empty image payload", provider=self.name)
            return response.content

        body = response.text[:500]
        if response.status_code in (401, 403):
            raise AuthenticationError(f"HTTP {response.status_code}: {body}", provider=self.name)
        if response.status_code == 429:
            raise RateLimitError(f"HTTP 429: {body}", provider=self.name)
        if 500 <= response.status_code < 600:
            raise ServerError(f"HTTP {response.status_code}: {body}", provider=self.name)
        raise InvalidResponseError(f"Unexpected HTTP {response.status_code}: {body}", provider=self.name)

    # -- BaseProvider interface (chat-style methods are not applicable) --
    def invoke(self, messages: list[dict], **kwargs: Any) -> str:
        raise NotImplementedError("Stability AI is an image provider; use generate_image() instead of invoke().")

    def stream(self, messages: list[dict], **kwargs: Any) -> Generator[str, None, None]:
        raise NotImplementedError("Stability AI does not support chat streaming.")
        yield ""  # pragma: no cover

    def health_check(self) -> bool:
        if not self.is_configured():
            return False
        if self._session is None:
            self.initialize()
        try:
            response = self._session.get(  # type: ignore[union-attr]
                "https://api.stability.ai/v1/user/account",
                headers={"Authorization": f"Bearer {self.api_key}"},
                timeout=settings.request_timeout_seconds,
            )
            return response.status_code == 200
        except Exception as exc:  # noqa: BLE001
            logger.debug("Health check failed: %s", exc)
            return False
