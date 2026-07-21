"""
config.py
=========
Central, typed configuration for the entire framework.

Everything is loaded from environment variables (via `.env` + python-dotenv)
so no secrets are ever hardcoded. Every tunable (retry counts, timeouts,
cooldowns, provider priority, logging level, etc.) is configurable here.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()


RANKING = {
    "success_weight": 0.7,
    "latency_weight": 0.3,
}
def _env_int(name: str, default: int) -> int:
    value = os.getenv(name)
    return int(value) if value not in (None, "") else default


def _env_float(name: str, default: float) -> float:
    value = os.getenv(name)
    return float(value) if value not in (None, "") else default


def _env_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value in (None, ""):
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


def _env_list(name: str, default: list[str]) -> list[str]:
    value = os.getenv(name)
    if not value:
        return default
    return [item.strip() for item in value.split(",") if item.strip()]


@dataclass(frozen=True)
class ProviderCredentials:
    """Container for every provider's API key / secret, loaded from env."""

    groq: str | None = field(default_factory=lambda: os.getenv("GROQ_API_KEY"))
    google: str | None = field(default_factory=lambda: os.getenv("GOOGLE_API_KEY"))
    openrouter: str | None = field(default_factory=lambda: os.getenv("OPENROUTER_API_KEY"))
    cohere: str | None = field(default_factory=lambda: os.getenv("COHERE_API_KEY"))
    mistral: str | None = field(default_factory=lambda: os.getenv("MISTRAL_API_KEY"))
    fireworks: str | None = field(default_factory=lambda: os.getenv("FIREWORKS_API_KEY"))
    sambanova: str | None = field(default_factory=lambda: os.getenv("SAMBANOVA_API_KEY"))
    cloudflare: str | None = field(default_factory=lambda: os.getenv("CLOUDFLARE_API_KEY"))
    cloudflare_account_id: str | None = field(default_factory=lambda: os.getenv("CLOUDFLARE_ACCOUNT_ID"))
    nvidia: str | None = field(default_factory=lambda: os.getenv("NVIDIA_API_KEY"))
    deepinfra: str | None = field(default_factory=lambda: os.getenv("DEEPINFRA_API_KEY"))
    replicate: str | None = field(default_factory=lambda: os.getenv("REPLICATE_API_TOKEN"))
    baseten: str | None = field(default_factory=lambda: os.getenv("BASETEN_API_KEY"))
    novita: str | None = field(default_factory=lambda: os.getenv("NOVITA_API_KEY"))
    chutes: str | None = field(default_factory=lambda: os.getenv("CHUTES_API_KEY"))
    edenai: str | None = field(default_factory=lambda: os.getenv("EDENAI_API_KEY"))
    assemblyai: str | None = field(default_factory=lambda: os.getenv("ASSEMBLYAI_API_KEY"))
    stability: str | None = field(default_factory=lambda: os.getenv("STABILITY_AI_API_KEY"))
    fal: str | None = field(default_factory=lambda: os.getenv("FAL_API_KEY"))
    llm7: str | None = field(default_factory=lambda: os.getenv("LLM7_API_KEY"))
    bigmodel: str | None = field(default_factory=lambda: os.getenv("BIGMODEL_API_KEY"))


@dataclass(frozen=True)
class Settings:
    """Global tunables for retries, timeouts, health checks, and logging."""

    # Retry behaviour
    max_retries: int = field(default_factory=lambda: _env_int("MAX_RETRIES", 3))
    backoff_base_seconds: float = field(default_factory=lambda: _env_float("BACKOFF_BASE_SECONDS", 0.5))
    backoff_max_seconds: float = field(default_factory=lambda: _env_float("BACKOFF_MAX_SECONDS", 20.0))
    backoff_jitter: float = field(default_factory=lambda: _env_float("BACKOFF_JITTER", 0.25))

    # Networking
    request_timeout_seconds: float = field(default_factory=lambda: _env_float("REQUEST_TIMEOUT_SECONDS", 30.0))

    # Health / circuit breaker
    failure_threshold: int = field(default_factory=lambda: _env_int("FAILURE_THRESHOLD", 3))
    cooldown_seconds: float = field(default_factory=lambda: _env_float("COOLDOWN_SECONDS", 60.0))
    health_check_interval_seconds: float = field(
        default_factory=lambda: _env_float("HEALTH_CHECK_INTERVAL_SECONDS", 30.0)
    )

    # Model defaults (overridable per-provider via env)
    default_model: str = field(default_factory=lambda: os.getenv("DEFAULT_MODEL", ""))
    stream_mode: bool = field(default_factory=lambda: _env_bool("STREAM_MODE", False))

    # Logging
    log_level: str = field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))
    log_file: str = field(default_factory=lambda: os.getenv("LOG_FILE", "logs/chatbot.log"))

    # Provider priority order (chat providers only). Anything not listed is
    # appended afterwards in registration order.
    chat_provider_priority: list[str] = field(
        default_factory=lambda: _env_list(
            "CHAT_PROVIDER_PRIORITY",
            [
                "groq", "google", "openrouter", "mistral", "fireworks", "sambanova",
                "nvidia", "deepinfra", "novita", "chutes", "cohere",
                "cloudflare", "baseten", "bigmodel", "llm7", "edenai",
            ],
        )
    )

    credentials: ProviderCredentials = field(default_factory=ProviderCredentials)


settings = Settings()
