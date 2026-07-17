"""providers/assemblyai.py -- AssemblyAI speech-to-text provider.

This is a SPEECH capability provider, not CHAT. It is not part of the
text failover chain; instead it exposes `transcribe()` for audio input.
It still implements the full BaseProvider lifecycle (initialize, health_check,
close) so it participates in the same statistics/health-check machinery.
"""

from __future__ import annotations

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

logger = get_logger("providers.assemblyai")


class AssemblyAIProvider(BaseProvider):
    name = "assemblyai"
    capability = ProviderCapability.SPEECH

    BASE_URL = "https://api.assemblyai.com/v2"

    def __init__(self) -> None:
        super().__init__()
        self.api_key = settings.credentials.assemblyai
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
        return {"authorization": self.api_key or ""}

    def _wrap_errors(self, func):
        try:
            return func()
        except requests.exceptions.Timeout as exc:
            raise ProviderTimeoutError(f"Request timed out: {exc}", provider=self.name, cause=exc) from exc
        except requests.exceptions.SSLError as exc:
            raise NetworkError(f"SSL error: {exc}", provider=self.name, cause=exc) from exc
        except requests.exceptions.ConnectionError as exc:
            raise NetworkError(f"Connection error: {exc}", provider=self.name, cause=exc) from exc
        except requests.exceptions.RequestException as exc:
            raise NetworkError(f"Network error: {exc}", provider=self.name, cause=exc) from exc

    def transcribe(self, audio_url: str, *, poll_interval: float = 3.0, max_wait_seconds: float = 300.0) -> str:
        """Submit an audio URL for transcription and poll until complete."""
        if not self.is_configured():
            raise AuthenticationError("Missing API key", provider=self.name)
        if self._session is None:
            self.initialize()

        def submit():
            return self._session.post(  # type: ignore[union-attr]
                f"{self.BASE_URL}/transcript",
                json={"audio_url": audio_url},
                headers=self._headers(),
                timeout=settings.request_timeout_seconds,
            )

        response = self._wrap_errors(submit)
        if response.status_code in (401, 403):
            raise AuthenticationError(f"HTTP {response.status_code}: {response.text[:300]}", provider=self.name)
        if response.status_code == 429:
            raise RateLimitError(f"HTTP 429: {response.text[:300]}", provider=self.name)
        if 500 <= response.status_code < 600:
            raise ServerError(f"HTTP {response.status_code}: {response.text[:300]}", provider=self.name)
        if response.status_code >= 400:
            raise InvalidResponseError(f"HTTP {response.status_code}: {response.text[:300]}", provider=self.name)

        transcript_id = response.json().get("id")
        if not transcript_id:
            raise InvalidResponseError("No transcript id returned", provider=self.name)

        elapsed = 0.0
        while elapsed < max_wait_seconds:
            poll = self._wrap_errors(
                lambda: self._session.get(  # type: ignore[union-attr]
                    f"{self.BASE_URL}/transcript/{transcript_id}",
                    headers=self._headers(),
                    timeout=settings.request_timeout_seconds,
                )
            )
            data = poll.json()
            status = data.get("status")
            if status == "completed":
                text = data.get("text")
                if not text:
                    raise InvalidResponseError("Empty transcript text", provider=self.name)
                return text
            if status == "error":
                raise InvalidResponseError(f"Transcription failed: {data.get('error')}", provider=self.name)
            time.sleep(poll_interval)
            elapsed += poll_interval
        raise ProviderTimeoutError("Transcription polling timed out", provider=self.name)

    # -- BaseProvider interface (chat-style methods are not applicable) --
    def invoke(self, messages: list[dict], **kwargs: Any) -> str:
        raise NotImplementedError("AssemblyAI is a speech provider; use transcribe() instead of invoke().")

    def stream(self, messages: list[dict], **kwargs: Any) -> Generator[str, None, None]:
        raise NotImplementedError("AssemblyAI is a speech provider; streaming chat is not supported.")
        yield ""  # pragma: no cover

    def health_check(self) -> bool:
        if not self.is_configured():
            return False
        try:
            if self._session is None:
                self.initialize()
            response = self._session.get(  # type: ignore[union-attr]
                f"{self.BASE_URL}/transcript?limit=1",
                headers=self._headers(),
                timeout=settings.request_timeout_seconds,
            )
            return response.status_code == 200
        except Exception as exc:  # noqa: BLE001
            logger.debug("Health check failed: %s", exc)
            return False
