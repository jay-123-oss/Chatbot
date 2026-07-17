"""
retry.py
========
Configurable retry system with exponential backoff + jitter.

Only exceptions in RETRYABLE_EXCEPTIONS are retried. Anything in
NON_RETRYABLE_EXCEPTIONS (e.g. AuthenticationError) is raised immediately
so the ProviderManager can move on to the next provider without wasting
time re-hitting a dead key.
"""

from __future__ import annotations

import random
import time
from dataclasses import dataclass, field
from typing import Callable, TypeVar

from config import settings
from exceptions import NON_RETRYABLE_EXCEPTIONS, RETRYABLE_EXCEPTIONS
from logger import get_logger, log_retry_attempt

logger = get_logger("retry")

T = TypeVar("T")


@dataclass
class RetryAttemptLog:
    attempt: int
    delay_seconds: float
    error: str


@dataclass
class RetryResult:
    """Detailed record of everything that happened during a retry sequence."""

    attempts: list[RetryAttemptLog] = field(default_factory=list)

    def add(self, attempt: int, delay_seconds: float, error: Exception) -> None:
        self.attempts.append(
            RetryAttemptLog(attempt=attempt, delay_seconds=delay_seconds, error=f"{type(error).__name__}: {error}")
        )


def compute_backoff(attempt: int) -> float:
    """Exponential backoff with jitter, capped at backoff_max_seconds."""
    raw = settings.backoff_base_seconds * (2 ** (attempt - 1))
    raw = min(raw, settings.backoff_max_seconds)
    jitter = raw * settings.backoff_jitter * random.uniform(-1, 1)
    return max(0.0, raw + jitter)


def retry_call(
    func: Callable[[], T],
    *,
    provider_name: str,
    max_retries: int | None = None,
    retry_log: RetryResult | None = None,
) -> T:
    """
    Execute `func` with retries on retryable errors.

    Raises immediately (no retry) on NON_RETRYABLE_EXCEPTIONS.
    Re-raises the last error once retries are exhausted.
    """
    attempts_allowed = max_retries if max_retries is not None else settings.max_retries
    retry_log = retry_log if retry_log is not None else RetryResult()

    last_error: Exception | None = None
    for attempt in range(1, attempts_allowed + 1):
        try:
            return func()
        except NON_RETRYABLE_EXCEPTIONS as exc:
            logger.error("Non-retryable error from %s: %s", provider_name, exc)
            raise
        except RETRYABLE_EXCEPTIONS as exc:
            last_error = exc
            if attempt >= attempts_allowed:
                logger.error(
                    "Exhausted %d retries for %s, giving up: %s", attempts_allowed, provider_name, exc
                )
                break
            delay = compute_backoff(attempt)
            retry_log.add(attempt, delay, exc)
            log_retry_attempt(logger, provider_name, attempt, attempts_allowed, delay)
            time.sleep(delay)
        except Exception as exc:  # noqa: BLE001 - unexpected errors are still retried defensively
            last_error = exc
            if attempt >= attempts_allowed:
                logger.error("Exhausted %d retries for %s (unexpected error): %s", attempts_allowed, provider_name, exc)
                break
            delay = compute_backoff(attempt)
            retry_log.add(attempt, delay, exc)
            log_retry_attempt(logger, provider_name, attempt, attempts_allowed, delay)
            time.sleep(delay)

    assert last_error is not None
    raise last_error
