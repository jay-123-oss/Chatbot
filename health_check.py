"""
health_check.py
================
Background health monitoring + circuit breaker for every registered
provider.

Circuit breaker behaviour:
  * Each failed invocation increments a consecutive-failure counter.
  * Once the counter reaches `settings.failure_threshold`, the provider is
    marked UNHEALTHY and placed into cooldown for `settings.cooldown_seconds`.
  * While unhealthy, the ProviderManager skips the provider entirely.
  * A background thread periodically calls `health_check()` on unhealthy
    providers; the first successful check clears the cooldown and marks
    the provider healthy again (automatic recovery).
  * A successful invocation via the normal request path also immediately
    resets the failure counter and clears any cooldown.
"""

from __future__ import annotations

import threading
import time
from typing import TYPE_CHECKING

from config import settings
from logger import get_logger, log_health_change
from statistics import stats_registry

if TYPE_CHECKING:
    from providers.base_provider import BaseProvider

logger = get_logger("health_check")


class HealthMonitor:
    """Tracks health state for a collection of providers and runs a
    background thread that periodically probes unhealthy providers for
    recovery."""

    def __init__(self, providers: list["BaseProvider"]) -> None:
        self._providers = {p.get_name(): p for p in providers}
        self._lock = threading.Lock()
        self._thread: threading.Thread | None = None
        self._stop_event = threading.Event()

        for name in self._providers:
            stats_registry.register(name)

    # ------------------------------------------------------------------
    # Failure / success reporting (called by ProviderManager)
    # ------------------------------------------------------------------
    def report_failure(self, name: str) -> None:
        stats = stats_registry.get(name)
        with self._lock:
            if stats.consecutive_failures >= settings.failure_threshold and stats.healthy:
                self._mark_unhealthy(name)

    def report_success(self, name: str) -> None:
        stats = stats_registry.get(name)
        with self._lock:
            if not stats.healthy:
                self._mark_healthy(name)
            stats_registry.set_cooldown(name, None)

    def _mark_unhealthy(self, name: str) -> None:
        stats_registry.set_health(name, False)
        stats_registry.set_cooldown(name, time.time() + settings.cooldown_seconds)
        log_health_change(logger, name, healthy=False)

    def _mark_healthy(self, name: str) -> None:
        stats_registry.set_health(name, True)
        stats_registry.set_cooldown(name, None)
        log_health_change(logger, name, healthy=True)

    # ------------------------------------------------------------------
    # Availability check used by ProviderManager before selecting a provider
    # ------------------------------------------------------------------
    def is_available(self, name: str) -> bool:
        stats = stats_registry.get(name)
        if stats.healthy:
            return True
        # Cooldown expired -> allow a probing attempt through the normal path.
        if not stats.in_cooldown():
            return True
        return False

    # ------------------------------------------------------------------
    # Background recovery thread
    # ------------------------------------------------------------------
    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run_loop, name="health-monitor", daemon=True)
        self._thread.start()
        logger.info("Health monitor background thread started (interval=%.1fs)", settings.health_check_interval_seconds)

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=2)

    def _run_loop(self) -> None:
        while not self._stop_event.is_set():
            self._probe_unhealthy_providers()
            self._stop_event.wait(settings.health_check_interval_seconds)

    def _probe_unhealthy_providers(self) -> None:
        for name, provider in self._providers.items():
            stats = stats_registry.get(name)
            if stats.healthy:
                continue
            if stats.in_cooldown():
                continue
            try:
                ok = provider.health_check()
            except Exception as exc:  # noqa: BLE001
                logger.debug("Health probe failed for %s: %s", name, exc)
                ok = False
            if ok:
                with self._lock:
                    self._mark_healthy(name)
            else:
                # Extend cooldown so we don't hammer a still-broken provider.
                stats_registry.set_cooldown(name, time.time() + settings.cooldown_seconds)

    def report(self) -> str:
        return stats_registry.report()
