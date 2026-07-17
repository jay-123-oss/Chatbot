"""
statistics.py
=============
Thread-safe, per-provider statistics tracking: success/failure counts,
request counts, latency, last-used timestamp, current health, and
cooldown state.
"""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass, field


@dataclass
class ProviderStats:
    """Snapshot of a single provider's runtime statistics."""

    name: str
    requests: int = 0
    successes: int = 0
    failures: int = 0
    total_latency_ms: float = 0.0
    last_used: float | None = None
    last_error: str | None = None
    healthy: bool = True
    cooldown_until: float | None = None
    consecutive_failures: int = 0

    @property
    def average_latency_ms(self) -> float:
        if self.successes == 0:
            return 0.0
        return self.total_latency_ms / self.successes

    @property
    def success_rate(self) -> float:
        if self.requests == 0:
            return 0.0
        return self.successes / self.requests
    @property
    def score(self) -> float:
        latency = self.average_latency_ms

        # No successful requests yet
        if latency == 0:
            latency_score = 50
        else:
            latency_score = max(0, 100 - (latency / 50))

        return (
            self.success_rate * 70
            + latency_score * 0.30
        )

    def in_cooldown(self) -> bool:
        return self.cooldown_until is not None and time.time() < self.cooldown_until

    def as_dict(self) -> dict:
        return {
            "name": self.name,
            "requests": self.requests,
            "successes": self.successes,
            "failures": self.failures,
            "success_rate": round(self.success_rate, 4),
            "average_latency_ms": round(self.average_latency_ms, 2),
            "last_used": self.last_used,
            "last_error": self.last_error,
            "healthy": self.healthy,
            "in_cooldown": self.in_cooldown(),
            "consecutive_failures": self.consecutive_failures,
        }


class StatisticsRegistry:
    """Holds ProviderStats for every registered provider, thread-safe."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._stats: dict[str, ProviderStats] = {}

    def register(self, name: str) -> None:
        with self._lock:
            self._stats.setdefault(name, ProviderStats(name=name))

    def get(self, name: str) -> ProviderStats:
        with self._lock:
            return self._stats.setdefault(name, ProviderStats(name=name))

    def record_success(self, name: str, latency_ms: float) -> None:
        with self._lock:
            stats = self._stats.setdefault(name, ProviderStats(name=name))
            stats.requests += 1
            stats.successes += 1
            stats.total_latency_ms += latency_ms
            stats.last_used = time.time()
            stats.consecutive_failures = 0

    def record_failure(self, name: str, error: Exception) -> None:
        with self._lock:
            stats = self._stats.setdefault(name, ProviderStats(name=name))
            stats.requests += 1
            stats.failures += 1
            stats.last_used = time.time()
            stats.last_error = f"{type(error).__name__}: {error}"
            stats.consecutive_failures += 1

    def set_health(self, name: str, healthy: bool) -> None:
        with self._lock:
            stats = self._stats.setdefault(name, ProviderStats(name=name))
            stats.healthy = healthy

    def set_cooldown(self, name: str, until_timestamp: float | None) -> None:
        with self._lock:
            stats = self._stats.setdefault(name, ProviderStats(name=name))
            stats.cooldown_until = until_timestamp

    def all_stats(self) -> dict[str, dict]:
        with self._lock:
            return {name: stats.as_dict() for name, stats in self._stats.items()}

    def report(self) -> str:
        lines = ["Provider Statistics Report", "=" * 60]
        for name, data in self.all_stats().items():
            lines.append(
                f"{name:15s} | reqs={data['requests']:<5d} ok={data['successes']:<5d} "
                f"fail={data['failures']:<5d} rate={data['success_rate']:.0%} "
                f"avg_latency={data['average_latency_ms']:.1f}ms "
                f"healthy={data['healthy']} cooldown={data['in_cooldown']}"
            )
        return "\n".join(lines)

      
# Process-wide singleton registry shared by ProviderManager and HealthMonitor.
stats_registry = StatisticsRegistry()
