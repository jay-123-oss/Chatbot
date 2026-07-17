"""
exceptions.py
=============
Custom exception hierarchy used across the entire framework.

Every provider-related failure is normalized into one of these exception
types so that the ProviderManager / retry system can reason about
whether a failure is retryable, whether it should trigger an immediate
provider switch, or whether it should trip the circuit breaker.
"""

from __future__ import annotations


class ChatbotError(Exception):
    """Base class for every exception raised by this framework."""

    def __init__(self, message: str, *, provider: str | None = None, cause: Exception | None = None) -> None:
        self.provider = provider
        self.cause = cause
        prefix = f"[{provider}] " if provider else ""
        super().__init__(f"{prefix}{message}")


class ProviderError(ChatbotError):
    """Generic error raised by a provider implementation."""


class ProviderTimeoutError(ProviderError):
    """Raised when a provider does not respond within the configured timeout."""


class AuthenticationError(ProviderError):
    """Raised on invalid / missing / expired API keys. Never retried."""


class NetworkError(ProviderError):
    """Raised on DNS failures, connection resets, SSL errors, etc."""


class RateLimitError(ProviderError):
    """Raised when a provider returns HTTP 429 or an equivalent rate-limit signal."""

    def __init__(self, message: str, *, provider: str | None = None, retry_after: float | None = None,
                 cause: Exception | None = None) -> None:
        super().__init__(message, provider=provider, cause=cause)
        self.retry_after = retry_after


class ServerError(ProviderError):
    """Raised on 5xx responses from a provider."""


class InvalidResponseError(ProviderError):
    """Raised when a provider returns an empty, malformed, or unparsable response."""


class ProviderUnavailableError(ProviderError):
    """Raised when a provider is known-unhealthy and is skipped by the manager."""


class ModelNotFoundError(ProviderError):
    """Raised when the requested model does not exist / is not deployed."""


class ContextLimitExceededError(ProviderError):
    """Raised when the input exceeds the provider's context window."""


class AllProvidersFailedError(ChatbotError):
    """Raised by the ProviderManager when every configured provider has failed."""

    def __init__(self, message: str, *, errors: dict[str, Exception] | None = None) -> None:
        self.errors = errors or {}
        super().__init__(message)


# Exceptions that should NEVER be retried and should immediately advance
# to the next provider without burning retry attempts.
NON_RETRYABLE_EXCEPTIONS = (AuthenticationError, ModelNotFoundError)

# Exceptions that are safe to retry against the SAME provider a few times
# before giving up and moving on.
RETRYABLE_EXCEPTIONS = (
    ProviderTimeoutError,
    NetworkError,
    RateLimitError,
    ServerError,
    InvalidResponseError,
)
