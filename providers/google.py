"""providers/google.py -- Google Gemini chat provider.

Uses the native Gemini `generateContent` / `streamGenerateContent` REST API,
which has a different schema from OpenAI's, hence a bespoke implementation
rather than the shared OpenAICompatibleProvider base.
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
from utils import extract_system_and_turns, validate_response

logger = get_logger("providers.google")


class GoogleProvider(BaseProvider):
    name = "google"
    capability = ProviderCapability.CHAT

    BASE_URL = "https://generativelanguage.googleapis.com/v1beta"

    def __init__(self) -> None:
        super().__init__()
        self.api_key = settings.credentials.google
        self.default_model = os.getenv("GOOGLE_MODEL", "gemini-1.5-flash")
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

    # ------------------------------------------------------------------
    def _to_gemini_contents(self, messages: list[dict]) -> tuple[dict | None, list[dict]]:
        system_prompt, turns = extract_system_and_turns(messages)
        system_instruction = None
        if system_prompt:
            system_instruction = {"parts": [{"text": system_prompt}]}

        contents = []
        for msg in turns:
            role = "model" if msg.get("role") == "assistant" else "user"
            contents.append({"role": role, "parts": [{"text": msg.get("content", "")}]})
        return system_instruction, contents

    def _url(self, *, model: str, stream: bool) -> str:
        method = "streamGenerateContent" if stream else "generateContent"
        alt = "&alt=sse" if stream else ""
        return f"{self.BASE_URL}/models/{model}:{method}?key={self.api_key}{alt}"

    def _post(self, url: str, payload: dict, *, stream: bool) -> requests.Response:
        if self._session is None:
            self.initialize()
        try:
            response = self._session.post(  # type: ignore[union-attr]
                url,
                headers={"Content-Type": "application/json"},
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
        if not self.is_configured():
            raise AuthenticationError("Missing API key", provider=self.name)
        model = kwargs.get("model", self.default_model)
        system_instruction, contents = self._to_gemini_contents(messages)
        payload: dict = {"contents": contents}
        if system_instruction:
            payload["systemInstruction"] = system_instruction
        generation_config = {}
        for src_key, dst_key in (("temperature", "temperature"), ("max_tokens", "maxOutputTokens"), ("top_p", "topP")):
            if src_key in kwargs:
                generation_config[dst_key] = kwargs[src_key]
        if generation_config:
            payload["generationConfig"] = generation_config

        response = self._post(self._url(model=model, stream=False), payload, stream=False)
        try:
            data = response.json()
            text = data["candidates"][0]["content"]["parts"][0]["text"]
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise InvalidResponseError(f"Could not parse Gemini response: {exc}", provider=self.name, cause=exc) from exc
        return validate_response(text, provider=self.name)

    def stream(self, messages: list[dict], **kwargs: Any) -> Generator[str, None, None]:
        if not self.is_configured():
            raise AuthenticationError("Missing API key", provider=self.name)
        model = kwargs.get("model", self.default_model)
        system_instruction, contents = self._to_gemini_contents(messages)
        payload: dict = {"contents": contents}
        if system_instruction:
            payload["systemInstruction"] = system_instruction

        response = self._post(self._url(model=model, stream=True), payload, stream=True)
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
                text = chunk["candidates"][0]["content"]["parts"][0]["text"]
            except (json.JSONDecodeError, KeyError, IndexError, TypeError):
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
            self.invoke([{"role": "user", "content": "ping"}], max_tokens=1)
            return True
        except Exception as exc:  # noqa: BLE001
            logger.debug("Health check failed: %s", exc)
            return False
