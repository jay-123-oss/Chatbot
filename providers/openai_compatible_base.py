"""
providers/openai_compatible_base.py
====================================
Many providers (OpenRouter, Mistral, Fireworks, SambaNova, NVIDIA NIM,
DeepInfra, Novita, Chutes, LLM7, BigModel) all expose an OpenAI-compatible
`/chat/completions` endpoint. Rather than duplicating the HTTP handling,
retries-at-the-transport-level, and error mapping in 10 separate files,
this shared base class implements it once. Each concrete provider file
only supplies its base_url, api key, default model, and any header quirks.

This is what "no duplicated code" means in practice for this project.
"""

from __future__ import annotations

import json
from typing import Any, Generator

import requests

from config import settings
from exceptions import (
    AuthenticationError,
    ContextLimitExceededError,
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


class OpenAICompatibleProvider(BaseProvider):
    """Base class for any provider whose HTTP API mirrors OpenAI's
    `/v1/chat/completions` request/response schema."""

    capability = ProviderCapability.CHAT

    def __init__(
        self,
        *,
        name: str,
        base_url: str,
        api_key: str | None,
        default_model: str,
        extra_headers: dict[str, str] | None = None,
        auth_header: str = "Authorization",
        auth_prefix: str = "Bearer ",
    ) -> None:
        super().__init__()
        self.name = name
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.default_model = default_model
        self.extra_headers = extra_headers or {}
        self.auth_header = auth_header
        self.auth_prefix = auth_prefix
        self.logger = get_logger(f"providers.{name}")
        self._session: requests.Session | None = None

    # ------------------------------------------------------------------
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

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers[self.auth_header] = f"{self.auth_prefix}{self.api_key}"
        headers.update(self.extra_headers)
        return headers

    def _endpoint(self) -> str:
        return f"{self.base_url}/chat/completions"

    def _build_payload(self, messages: list[dict], stream: bool, **kwargs: Any) -> dict:
        payload = {
            "model": kwargs.get("model", self.default_model),
            "messages": messages,
            "stream": stream,
        }
        for key in ("temperature", "max_tokens", "top_p"):
            if key in kwargs:
                payload[key] = kwargs[key]
        return payload

    # ------------------------------------------------------------------
    def _request(self, messages: list[dict], *, stream: bool, **kwargs: Any) -> requests.Response:
        if not self.is_configured():
            raise AuthenticationError("Missing API key", provider=self.name)
        if self._session is None:
            self.initialize()
        payload = self._build_payload(messages, stream, **kwargs)
        try:
            response = self._session.post(  # type: ignore[union-attr]
                self._endpoint(),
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

        self._raise_for_status(response)
        return response

    def _raise_for_status(self, response: requests.Response) -> None:
        if response.status_code == 200:
            return
        try:
            body = response.text[:500]
        except Exception:  # noqa: BLE001
            body = "<unreadable body>"

        if response.status_code in (401, 403):
            raise AuthenticationError(f"HTTP {response.status_code}: {body}", provider=self.name)
        if response.status_code == 404:
            raise ModelNotFoundError(f"HTTP 404 (model not found): {body}", provider=self.name)
        if response.status_code == 429:
            retry_after = response.headers.get("Retry-After")
            raise RateLimitError(
                f"HTTP 429 rate limited: {body}",
                provider=self.name,
                retry_after=float(retry_after) if retry_after else None,
            )
        if response.status_code == 413 or "context" in body.lower() and "length" in body.lower():
            raise ContextLimitExceededError(f"HTTP {response.status_code}: {body}", provider=self.name)
        if 500 <= response.status_code < 600:
            raise ServerError(f"HTTP {response.status_code}: {body}", provider=self.name)
        raise InvalidResponseError(f"Unexpected HTTP {response.status_code}: {body}", provider=self.name)

    # ------------------------------------------------------------------
    def _extract_text(self, data: dict) -> str:
        try:
            choice = data["choices"][0]
            message = choice.get("message") or {}
            text = message.get("content")
            if text is None:
                text = choice.get("text")
            return validate_response(text, provider=self.name)
        except (KeyError, IndexError, TypeError) as exc:
            raise InvalidResponseError(f"Could not parse response schema: {exc}", provider=self.name, cause=exc) from exc

    def invoke(self, messages: list[dict], **kwargs: Any) -> str:
        response = self._request(messages, stream=False, **kwargs)
        try:
            data = response.json()
        except ValueError as exc:
            raise InvalidResponseError(f"Response was not valid JSON: {exc}", provider=self.name, cause=exc) from exc
        return self._extract_text(data)

    def stream(self, messages: list[dict], **kwargs: Any) -> Generator[str, None, None]:
        response = self._request(messages, stream=True, **kwargs)
        got_any = False
        for raw_line in response.iter_lines(decode_unicode=True):
            if not raw_line:
                continue
            line = raw_line.strip()
            if line.startswith("data:"):
                line = line[len("data:"):].strip()
            if line == "[DONE]":
                break
            try:
                chunk = json.loads(line)
            except json.JSONDecodeError:
                continue
            try:
                delta = chunk["choices"][0].get("delta", {})
                text = delta.get("content")
            except (KeyError, IndexError, TypeError):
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
            self.invoke(
                [{"role": "user", "content": "ping"}],
                max_tokens=1,
            )
            return True
        except Exception as exc:  # noqa: BLE001
            self.logger.debug("Health check failed: %s", exc)
            return False
