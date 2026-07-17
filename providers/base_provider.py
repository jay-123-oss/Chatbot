"""
providers/base_provider.py
==========================
Abstract base class that every provider must inherit from.

Adding a new provider requires only:
  1. Subclassing BaseProvider (or OpenAICompatibleProvider for the common case).
  2. Implementing the required abstract methods.
  3. Registering an instance in provider_manager.py's `build_default_manager()`.

No other file needs to change.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from enum import Enum
from typing import Any, Generator


class ProviderCapability(str, Enum):
    """What kind of work a provider can perform."""

    CHAT = "chat"
    IMAGE = "image"
    SPEECH = "speech"
    GATEWAY = "gateway"  # meta-providers like Eden AI that can proxy multiple capabilities


class BaseProvider(ABC):
    """Every provider (chat, image, speech, or gateway) implements this interface."""

    #: Human readable identifier, e.g. "google", "openrouter"
    name: str = "base"
    #: What this provider is capable of doing
    capability: ProviderCapability = ProviderCapability.CHAT

    def __init__(self) -> None:
        self._initialized = False

    # ------------------------------------------------------------------
    # Required lifecycle methods
    # ------------------------------------------------------------------
    @abstractmethod
    def initialize(self) -> None:
        """Prepare the provider for use (build HTTP session, validate config, etc).
        Must be idempotent and cheap to call multiple times."""

    @abstractmethod
    def invoke(self, messages: list[dict], **kwargs: Any) -> str:
        """Send a chat request and return the complete text response.
        Must raise one of the exceptions in exceptions.py on any failure."""

    @abstractmethod
    def stream(self, messages: list[dict], **kwargs: Any) -> Generator[str, None, None]:
        """Send a chat request and yield the response incrementally as text chunks."""

    @abstractmethod
    def health_check(self) -> bool:
        """Lightweight liveness probe. Return True if the provider appears reachable
        and correctly configured. Must never raise."""

    @abstractmethod
    def close(self) -> None:
        """Release any held resources (HTTP sessions, sockets, etc)."""

    def get_name(self) -> str:
        return self.name

    def is_configured(self) -> bool:
        """Whether the required API key(s) for this provider are present.
        Providers without credentials are skipped entirely by the manager."""
        return True

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return f"<{self.__class__.__name__} name={self.name!r} capability={self.capability.value}>"
