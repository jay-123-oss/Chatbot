"""providers/edenai.py -- Eden AI gateway provider.

Eden AI is itself an aggregation gateway in front of many underlying LLM
vendors, exposed as `capability=GATEWAY` so the ProviderManager can treat
it as a chat-capable fallback of last resort (after direct providers).
"""

from __future__ import annotations

import json
import os
from typing import Any, Generator

import requests

from config import settings
from exceptions import (
    AuthenticationError,
    InvalidResponseError,
    ModelNotFoundError,
    NetworkError,
    ProviderTimeoutError,
    RateLimitError,
    ServerError,
)
from logger import get_logger
from providers.base_provider import BaseProvider, ProviderCapability
from utils import validate_response

logger = get_logger("providers.edenai")


class EdenAIProvider(BaseProvider):
    name = "edenai"
    capability = ProviderCapability.GATEWAY

    BASE_URL = "https://api.edenai.run/v2"

    def __init__(self) -> None:
        super().__init__()
        self.api_key = settings.credentials.edenai
        # The underlying LLM vendor Eden AI should route to, e.g. "openai", "google", "cohere"
        self.default_provider = os.getenv("EDENAI_PROVIDER", "openai")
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

    def _headers(self) -> dict:
        return {"Content-Type": "application/json", "Authorization": f"Bearer {self.api_key}"}

    def invoke(self, messages: list[dict], **kwargs: Any) -> str:
        if not self.is_configured():
            raise AuthenticationError("Missing API key", provider=self.name)
        if self._session is None:
            self.initialize()

        # Eden AI's text/chat endpoint expects a single text blob plus history.
        history = [{"role": m.get("role", "user"), "message": m.get("content", "")} for m in messages[:-1]]
        last_text = messages[-1].get("content", "") if messages else ""

        payload = {
            "providers": kwargs.get("edenai_provider", self.default_provider),
            "text": last_text,
            "chatbot_global_action": "Act as an assistant.",
            "previous_history": history,
            "temperature": kwargs.get("temperature", 0.7),
            "max_tokens": kwargs.get("max_tokens", 512),
        }
        try:
            response = self._session.post(  # type: ignore[union-attr]
                f"{self.BASE_URL}/text/chat",
                headers=self._headers(),
                data=json.dumps(payload),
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
            if response.status_code == 404:
                raise ModelNotFoundError(f"HTTP 404: {body}", provider=self.name)
            if response.status_code == 429:
                raise RateLimitError(f"HTTP 429: {body}", provider=self.name)
            if 500 <= response.status_code < 600:
                raise ServerError(f"HTTP {response.status_code}: {body}", provider=self.name)
            raise InvalidResponseError(f"Unexpected HTTP {response.status_code}: {body}", provider=self.name)

        try:
            data = response.json()
            vendor_key = kwargs.get("edenai_provider", self.default_provider)
            text = data[vendor_key]["generated_text"]
        except (ValueError, KeyError, TypeError) as exc:
            raise InvalidResponseError(f"Could not parse Eden AI response: {exc}", provider=self.name, cause=exc) from exc
        return validate_response(text, provider=self.name)

    def stream(self, messages: list[dict], **kwargs: Any) -> Generator[str, None, None]:
        # Eden AI's chat endpoint does not support token streaming uniformly
        # across vendors; emulate streaming by yielding the full response once.
        yield self.invoke(messages, **kwargs)

    def health_check(self) -> bool:
        if not self.is_configured():
            return False
        try:
            self.invoke([{"role": "user", "content": "ping"}])
            return True
        except Exception as exc:  # noqa: BLE001
            logger.debug("Health check failed: %s", exc)
            return False
