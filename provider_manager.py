"""
provider_manager.py
====================
The heart of the framework. The application NEVER calls a provider
directly -- every chat request goes through:

    response = provider_manager.invoke(messages)

ProviderManager is responsible for:
  * Loading and initializing every configured provider
  * Maintaining provider priority order
  * Skipping unconfigured / unhealthy providers
  * Retrying a provider (via retry.py) before giving up on it
  * Automatically failing over to the next provider on any error
  * Recording statistics and reporting health changes
  * Validating every response before returning it to the caller
  * Supporting both invoke() (blocking) and stream() (generator) modes
"""

from __future__ import annotations
import re
import time
from typing import Any, Generator

from config import settings
from exceptions import AllProvidersFailedError, NON_RETRYABLE_EXCEPTIONS, RETRYABLE_EXCEPTIONS
from health_check import HealthMonitor
from logger import get_logger, log_latency, log_provider_failed, log_provider_recovered, log_provider_selected
from providers.base_provider import BaseProvider, ProviderCapability
from retry import RetryResult, retry_call
from statistics import stats_registry
from utils import now_ms

logger = get_logger("provider_manager")


class ProviderManager:
    """Orchestrates a prioritized list of providers with automatic failover."""
    
    def __init__(self, providers: list[BaseProvider], *, priority: list[str] | None = None) -> None:
        self._all_providers: dict[str, BaseProvider] = {p.get_name(): p for p in providers}
        self._priority = priority or list(self._all_providers.keys())
        self.health_monitor = HealthMonitor(providers)

        for provider in providers:
            stats_registry.register(provider.get_name())
            try:
                provider.initialize()
            except Exception as exc:  # noqa: BLE001
                logger.warning("Failed to initialize provider %s during startup: %s", provider.get_name(), exc)

        self.health_monitor.start()

    # ------------------------------------------------------------------
    def _ordered_chat_providers(self) -> list[BaseProvider]:
        """Return chat-capable providers in priority order, configured providers
        first, unconfigured / unhealthy ones filtered out."""
        ordered_names = [n for n in self._priority if n in self._all_providers]
        # Append anything registered but missing from the explicit priority list.
        ordered_names += [n for n in self._all_providers if n not in ordered_names]

        result = []
        for name in ordered_names:
            provider = self._all_providers[name]
            if provider.capability not in (ProviderCapability.CHAT, ProviderCapability.GATEWAY):
                continue
            if not provider.is_configured():
                continue
            result.append(provider)
        return result

    def get_provider(self, name: str) -> BaseProvider | None:
        return self._all_providers.get(name)

    # ------------------------------------------------------------------
    def invoke(self, messages: list[dict], **kwargs: Any) -> str:
        """Send a chat request, automatically failing over across providers.

        Raises AllProvidersFailedError only if every configured, reachable
        provider has failed.
        """
        candidates = self._ordered_chat_providers()
        candidates.sort(
                key=lambda p: stats_registry.get(p.get_name()).score,
                reverse=True
            )
        if not candidates:
            raise AllProvidersFailedError("No chat providers are configured (missing API keys).")

        errors: dict[str, Exception] = {}

        for provider in candidates:
            name = provider.get_name()

            if not self.health_monitor.is_available(name):
                logger.info("Skipping unhealthy provider (in cooldown) -> %s", name)
                continue

            log_provider_selected(logger, name)
            start = now_ms()
            retry_log = RetryResult()
            try:
                result = retry_call(
                    lambda: provider.invoke(messages, **kwargs),
                    provider_name=name,
                    retry_log=retry_log,
                )
            except Exception as exc:  # noqa: BLE001
                latency = now_ms() - start
                errors[name] = exc
                stats_registry.record_failure(name, exc)
                log_provider_failed(logger, name, exc)
                was_healthy = stats_registry.get(name).healthy
                self.health_monitor.report_failure(name)
                if was_healthy and not stats_registry.get(name).healthy:
                    logger.warning("Circuit breaker tripped for %s after repeated failures", name)
                continue

            latency = now_ms() - start
            stats_registry.record_success(name, latency)
            log_latency(logger, name, latency)
            was_unhealthy = not stats_registry.get(name).healthy
            self.health_monitor.report_success(name)
            if was_unhealthy:
                log_provider_recovered(logger, name)
            return result

        raise AllProvidersFailedError(
            f"All {len(candidates)} configured chat providers failed.", errors=errors
        )

    # ------------------------------------------------------------------
    def stream(self, messages: list[dict], **kwargs: Any) -> Generator[str, None, None]:
        """Streaming variant of invoke(). Fails over to the next provider if a
        provider fails before yielding anything; once tokens have started
        streaming from a provider, a mid-stream failure is surfaced to the
        caller rather than silently restarting (to avoid duplicate output)."""
        candidates = self._ordered_chat_providers()
        if not candidates:
            raise AllProvidersFailedError("No chat providers are configured (missing API keys).")

        errors: dict[str, Exception] = {}

        for provider in candidates:
            name = provider.get_name()
            if not self.health_monitor.is_available(name):
                logger.info("Skipping unhealthy provider (in cooldown) -> %s", name)
                continue

            log_provider_selected(logger, name)
            start = now_ms()
            produced_any = False

            try:
                try:
                    # Real provider streaming
                    for chunk in provider.stream(messages, **kwargs):
                        produced_any = True
                        yield chunk

                except NotImplementedError:
                    # Provider has no streaming implementation
                    text = provider.invoke(messages, **kwargs)
                    produced_any = True
                    yield from self._manual_stream(text)
            except Exception as exc:  # noqa: BLE001
                errors[name] = exc
                stats_registry.record_failure(name, exc)
                log_provider_failed(logger, name, exc)
                self.health_monitor.report_failure(name)
                if produced_any:
                    # We already streamed partial content to the caller; re-raising
                    # here would duplicate output on failover, so surface the error.
                    raise AllProvidersFailedError(
                        f"Provider {name} failed mid-stream after producing partial output.",
                        errors=errors,
                    ) from exc
                continue

            latency = now_ms() - start
            stats_registry.record_success(name, latency)
            log_latency(logger, name, latency)
            self.health_monitor.report_success(name)
            return

        raise AllProvidersFailedError(
            f"All {len(candidates)} configured chat providers failed.", errors=errors
        )

    # ------------------------------------------------------------------
    def health_report(self) -> str:
        return self.health_monitor.report()

    def statistics(self) -> dict:
        return stats_registry.all_stats()

    def shutdown(self) -> None:
        self.health_monitor.stop()
        for provider in self._all_providers.values():
            try:
                provider.close()
            except Exception as exc:  # noqa: BLE001
                logger.debug("Error closing provider %s: %s", provider.get_name(), exc)
    def _manual_stream(self, text: str):
    
        for part in re.findall(r"\S+\s*", text):
            yield part
            time.sleep(0.02)

# ----------------------------------------------------------------------
def build_default_manager() -> ProviderManager:
    """Construct a ProviderManager with every supported provider registered.

    To add a new provider to the framework:
      1. Create providers/<new_provider>.py implementing BaseProvider.
      2. Import it below and add an instance to `all_providers`.
    No other code needs to change.
    """
    from providers.assemblyai import AssemblyAIProvider
    from providers.baseten import BasetenProvider
    from providers.bigmodel import BigModelProvider
    from providers.chutes import ChutesProvider
    from providers.cloudflare import CloudflareProvider
    from providers.cohere import CohereProvider
    from providers.deepinfra import DeepInfraProvider
    from providers.edenai import EdenAIProvider
    from providers.fal import FalProvider
    from providers.fireworks import FireworksProvider
    from providers.google import GoogleProvider
    from providers.groq import GroqProvider
    from providers.llm7 import LLM7Provider
    from providers.mistral import MistralProvider
    from providers.novita import NovitaProvider
    from providers.nvidia import NvidiaProvider
    from providers.openrouter import OpenRouterProvider
    from providers.replicate import ReplicateProvider
    from providers.sambanova import SambaNovaProvider
    from providers.stability import StabilityProvider

    all_providers: list[BaseProvider] = [
        GroqProvider(),
        GoogleProvider(),
        OpenRouterProvider(),
        CohereProvider(),
        MistralProvider(),
        FireworksProvider(),
        SambaNovaProvider(),
        CloudflareProvider(),
        NvidiaProvider(),
        DeepInfraProvider(),
        ReplicateProvider(),
        BasetenProvider(),
        NovitaProvider(),
        ChutesProvider(),
        EdenAIProvider(),
        AssemblyAIProvider(),
        StabilityProvider(),
        FalProvider(),
        LLM7Provider(),
        BigModelProvider(),
    ]


    return ProviderManager(all_providers, priority=settings.chat_provider_priority)
