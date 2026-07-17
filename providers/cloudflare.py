"""providers/cloudflare.py -- Cloudflare Workers AI chat provider.

Cloudflare's endpoint is account-scoped:
POST /client/v4/accounts/{account_id}/ai/run/{model}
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

logger = get_logger("providers.cloudflare")


class CloudflareProvider(BaseProvider):
    name = "cloudflare"
    capability = ProviderCapability.CHAT

    def __init__(self) -> None:
        super().__init__()
        self.api_key = settings.credentials.cloudflare
        self.account_id = settings.credentials.cloudflare_account_id
        self.default_model = os.getenv("CLOUDFLARE_MODEL", "@cf/meta/llama-3.1-8b-instruct")
        self._session: requests.Session | None = None

    def is_configured(self) -> bool:
        return bool(self.api_key and self.account_id)

    def initialize(self) -> None:
        if self._session is None:
            self._session = requests.Session()
        self._initialized = True

    def close(self) -> None:
        if self._session is not None:
            self._session.close()
            self._session = None

    def _url(self, model: str) -> str:
        return f"https://api.cloudflare.com/client/v4/accounts/{self.account_id}/ai/run/{model}"

    def _post(self, model: str, payload: dict, *, stream: bool) -> requests.Response:
        if not self.is_configured():
            raise AuthenticationError("Missing API key or account id", provider=self.name)
        if self._session is None:
            self.initialize()
        headers = {"Content-Type": "application/json", "Authorization": f"Bearer {self.api_key}"}
        try:
            response = self._session.post(  # type: ignore[union-attr]
                self._url(model),
                headers=headers,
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
        model = kwargs.get("model", self.default_model)
        payload = {"messages": messages}
        response = self._post(model, payload, stream=False)
        try:
            data = response.json()
            text = data["result"]["response"]
        except (ValueError, KeyError, TypeError) as exc:
            raise InvalidResponseError(f"Could not parse Cloudflare response: {exc}", provider=self.name, cause=exc) from exc
        return validate_response(text, provider=self.name)

    def stream(self, messages: list[dict], **kwargs: Any) -> Generator[str, None, None]:
        model = kwargs.get("model", self.default_model)
        payload = {"messages": messages, "stream": True}
        response = self._post(model, payload, stream=True)
        got_any = False
        for raw_line in response.iter_lines(decode_unicode=True):
            if not raw_line:
                continue
            line = raw_line.strip()
            if line.startswith("data:"):
                line = line[len("data:"):].strip()
            if not line or line == "[DONE]":
                continue
            try:
                chunk = json.loads(line)
                text = chunk.get("response", "")
            except json.JSONDecodeError:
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
