"""providers/replicate.py -- Replicate image generation provider.

Replicate's prediction API is asynchronous: create a prediction, then poll
until it completes.
"""

from __future__ import annotations

import os
import time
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

logger = get_logger("providers.replicate")


class ReplicateProvider(BaseProvider):
    supports_streaming = False
    name = "replicate"
    capability = ProviderCapability.IMAGE

    BASE_URL = "https://api.replicate.com/v1"

    def __init__(self) -> None:
        super().__init__()
        self.api_token = settings.credentials.replicate
        self.default_model_version = os.getenv(
            "REPLICATE_MODEL_VERSION",
            "black-forest-labs/flux-schnell",
        )
        self._session: requests.Session | None = None

    def is_configured(self) -> bool:
        return bool(self.api_token)

    def initialize(self) -> None:
        if self._session is None:
            self._session = requests.Session()
        self._initialized = True

    def close(self) -> None:
        if self._session is not None:
            self._session.close()
            self._session = None

    def _headers(self) -> dict:
        return {"Authorization": f"Bearer {self.api_token}", "Content-Type": "application/json"}

    def generate_image(self, prompt: str, *, poll_interval: float = 2.0, max_wait_seconds: float = 120.0, **kwargs: Any) -> str:
        """Create a prediction and poll until it succeeds, returning the output image URL."""
        if not self.is_configured():
            raise AuthenticationError("Missing API token", provider=self.name)
        if self._session is None:
            self.initialize()

        model = kwargs.get("model", self.default_model_version)
        try:
            response = self._session.post(  # type: ignore[union-attr]
                f"{self.BASE_URL}/models/{model}/predictions",
                headers=self._headers(),
                json={"input": {"prompt": prompt}},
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

        if response.status_code not in (200, 201):
            body = response.text[:500]
            if response.status_code in (401, 403):
                raise AuthenticationError(f"HTTP {response.status_code}: {body}", provider=self.name)
            if response.status_code == 429:
                raise RateLimitError(f"HTTP 429: {body}", provider=self.name)
            if 500 <= response.status_code < 600:
                raise ServerError(f"HTTP {response.status_code}: {body}", provider=self.name)
            raise InvalidResponseError(f"Unexpected HTTP {response.status_code}: {body}", provider=self.name)

        prediction = response.json()
        get_url = prediction.get("urls", {}).get("get")
        if not get_url:
            raise InvalidResponseError("No polling URL returned", provider=self.name)

        elapsed = 0.0
        while elapsed < max_wait_seconds:
            poll = self._session.get(get_url, headers=self._headers(), timeout=settings.request_timeout_seconds)  # type: ignore[union-attr]
            data = poll.json()
            status = data.get("status")
            if status == "succeeded":
                output = data.get("output")
                url = output[0] if isinstance(output, list) else output
                if not url:
                    raise InvalidResponseError("Empty prediction output", provider=self.name)
                return url
            if status == "failed" or status == "canceled":
                raise InvalidResponseError(f"Prediction {status}: {data.get('error')}", provider=self.name)
            time.sleep(poll_interval)
            elapsed += poll_interval
        raise ProviderTimeoutError("Prediction polling timed out", provider=self.name)

    # -- BaseProvider interface (chat-style methods are not applicable) --
    def invoke(self, messages: list[dict], **kwargs: Any) -> str:
        raise NotImplementedError("Replicate is an image provider; use generate_image() instead of invoke().")

    def stream(self, messages: list[dict], **kwargs: Any) -> Generator[str, None, None]:
        raise NotImplementedError("Replicate does not support chat streaming.")
        yield ""  # pragma: no cover

    def health_check(self) -> bool:
        if not self.is_configured():
            return False
        if self._session is None:
            self.initialize()
        try:
            response = self._session.get(  # type: ignore[union-attr]
                f"{self.BASE_URL}/account", headers=self._headers(), timeout=settings.request_timeout_seconds
            )
            return response.status_code == 200
        except Exception as exc:  # noqa: BLE001
            logger.debug("Health check failed: %s", exc)
            return False
