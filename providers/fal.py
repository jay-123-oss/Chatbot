"""providers/fal.py -- Fal.ai image generation provider."""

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

logger = get_logger("providers.fal")


class FalProvider(BaseProvider):
    name = "fal"
    capability = ProviderCapability.IMAGE

    BASE_URL = "https://fal.run"

    def __init__(self) -> None:
        super().__init__()
        self.api_key = settings.credentials.fal
        self.default_model = os.getenv("FAL_MODEL", "fal-ai/flux/schnell")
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

    def generate_image(self, prompt: str, **kwargs: Any) -> str:
        """Generate an image and return the resulting image URL."""
        if not self.is_configured():
            raise AuthenticationError("Missing API key", provider=self.name)
        if self._session is None:
            self.initialize()

        model = kwargs.get("model", self.default_model)
        try:
            response = self._session.post(  # type: ignore[union-attr]
                f"{self.BASE_URL}/{model}",
                headers={"Authorization": f"Key {self.api_key}", "Content-Type": "application/json"},
                json={"prompt": prompt, "image_size": kwargs.get("image_size", "square_hd")},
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

        if response.status_code != 200:
            body = response.text[:500]
            if response.status_code in (401, 403):
                raise AuthenticationError(f"HTTP {response.status_code}: {body}", provider=self.name)
            if response.status_code == 429:
                raise RateLimitError(f"HTTP 429: {body}", provider=self.name)
            if 500 <= response.status_code < 600:
                raise ServerError(f"HTTP {response.status_code}: {body}", provider=self.name)
            raise InvalidResponseError(f"Unexpected HTTP {response.status_code}: {body}", provider=self.name)

        try:
            data = response.json()
            url = data["images"][0]["url"]
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise InvalidResponseError(f"Could not parse Fal.ai response: {exc}", provider=self.name, cause=exc) from exc
        if not url:
            raise InvalidResponseError("Empty image URL", provider=self.name)
        return url

    # -- BaseProvider interface (chat-style methods are not applicable) --
    def invoke(self, messages: list[dict], **kwargs: Any) -> str:
        raise NotImplementedError("Fal.ai is an image provider; use generate_image() instead of invoke().")

    def stream(self, messages: list[dict], **kwargs: Any) -> Generator[str, None, None]:
        raise NotImplementedError("Fal.ai does not support chat streaming.")
        yield ""  # pragma: no cover

    def health_check(self) -> bool:
        return self.is_configured()
