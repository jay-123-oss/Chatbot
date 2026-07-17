"""providers/cohere.py -- Cohere chat provider (native Chat API v2)."""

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

logger = get_logger("providers.cohere")


class CohereProvider(BaseProvider):
    name = "cohere"
    capability = ProviderCapability.CHAT

    BASE_URL = "https://api.cohere.ai/v2"

    def __init__(self) -> None:
        super().__init__()
        self.api_key = settings.credentials.cohere
        self.default_model = os.getenv("COHERE_MODEL", "command-r")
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

    def _to_cohere_messages(self, messages: list[dict]) -> list[dict]:
        converted = []
        for msg in messages:
            role = msg.get("role", "user")
            role = {"assistant": "assistant", "system": "system", "user": "user"}.get(role, "user")
            converted.append({"role": role, "content": msg.get("content", "")})
        return converted

    def _post(self, payload: dict, *, stream: bool) -> requests.Response:
        if not self.is_configured():
            raise AuthenticationError("Missing API key", provider=self.name)
        if self._session is None:
            self.initialize()
        try:
            response = self._session.post(  # type: ignore[union-attr]
                f"{self.BASE_URL}/chat",
                headers=self._headers(),
                data=json.dumps(payload),
                timeout=settings.request_timeout_seconds,
                stream=stream,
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
        return response

    def invoke(self, messages: list[dict], **kwargs: Any) -> str:
        payload = {
            "model": kwargs.get("model", self.default_model),
            "messages": self._to_cohere_messages(messages),
        }
        response = self._post(payload, stream=False)
        try:
            data = response.json()
            text = data["message"]["content"][0]["text"]
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise InvalidResponseError(f"Could not parse Cohere response: {exc}", provider=self.name, cause=exc) from exc
        return validate_response(text, provider=self.name)

    def stream(self, messages: list[dict], **kwargs: Any) -> Generator[str, None, None]:
        payload = {
            "model": kwargs.get("model", self.default_model),
            "messages": self._to_cohere_messages(messages),
            "stream": True,
        }
        response = self._post(payload, stream=True)
        got_any = False
        for raw_line in response.iter_lines(decode_unicode=True):
            if not raw_line:
                continue
            try:
                chunk = json.loads(raw_line)
            except json.JSONDecodeError:
                continue
            if chunk.get("type") == "content-delta":
                try:
                    text = chunk["delta"]["message"]["content"]["text"]
                except (KeyError, TypeError):
                    continue
                if text:
                    got_any = True
                    yield text
        if not got_any:
            raise InvalidResponseError("Stream produced no content", provider=self.name)

    def health_check(self) -> bool:
        if not self.is_configured():
            return False
        try:
            self.invoke([{"role": "user", "content": "ping"}])
            return True
        except Exception as exc:  # noqa: BLE001
            logger.debug("Health check failed: %s", exc)
            return False
