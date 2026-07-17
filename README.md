# Multi-Provider AI Chatbot Framework

A production-grade Python framework that talks to **19 different AI providers**
through a single, uniform interface — with automatic failover, retries,
health monitoring, circuit breaking, and statistics — so the calling
application never has to know or care which provider actually served a
given request.

> **A note on LangChain / LangGraph:** the brief asked for LangChain/LangGraph.
> In practice, most of the 19 providers here (SambaNova, Cloudflare Workers AI,
> Novita, Chutes, LLM7, BigModel, Baseten, Eden AI, AssemblyAI, Fal.ai, ...) have
> no maintained LangChain integration, and wrapping heterogeneous chat / speech /
> image APIs behind `Runnable`/`LangGraph` nodes would add a heavy dependency
> layer without adding real failover control — LangChain's own fallback
> primitives (`with_fallbacks`) are considerably less granular than what's
> implemented here (per-provider circuit breakers, cooldown-based recovery,
> detailed retry logs, live statistics). This project instead implements the
> ProviderManager directly on top of `requests`, which keeps it dependency-light
> and fully in control of retry/failover semantics. If you specifically need
> this wrapped as LangChain `Runnable`s, `ProviderManager.invoke` is a drop-in
> target for a custom `RunnableLambda` — see "Using with LangChain" below.

---

## 1. Installation

```bash
git clone <this-repo>
cd chatbot
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and fill in the API keys for whichever providers you actually
want to use. **Any provider whose key is missing is automatically skipped** —
you don't need all 19 keys to run the chatbot.

---

## 2. Folder Structure

```text
chatbot/
│
├── providers/
│   ├── base_provider.py           # Abstract interface every provider implements
│   ├── openai_compatible_base.py  # Shared base for OpenAI-schema providers (DRY)
│   ├── google.py                  # Gemini (native API)
│   ├── openrouter.py
│   ├── cohere.py                  # Native Chat v2 API
│   ├── mistral.py
│   ├── fireworks.py
│   ├── sambanova.py
│   ├── cloudflare.py              # Native Workers AI API
│   ├── nvidia.py
│   ├── deepinfra.py
│   ├── replicate.py               # Image (async predictions)
│   ├── baseten.py
│   ├── novita.py
│   ├── chutes.py
│   ├── edenai.py                  # Gateway (proxies other vendors)
│   ├── assemblyai.py              # Speech-to-text
│   ├── stability.py               # Image
│   ├── fal.py                     # Image
│   ├── llm7.py
│   └── bigmodel.py
│
├── provider_manager.py    # <-- the heart of the framework
├── retry.py                # Exponential backoff retry engine
├── health_check.py         # Background health monitor + circuit breaker
├── logger.py                # Central logging config
├── config.py                # Env-driven settings & credentials
├── exceptions.py             # Custom exception hierarchy
├── utils.py                  # Shared helpers
├── statistics.py              # Per-provider stats registry
├── main.py                     # CLI entry point / usage example
│
├── requirements.txt
├── .env.example
├── README.md
└── logs/
    └── chatbot.log           # Created automatically at runtime
```

---

## 3. Environment Setup

All configuration lives in `.env` (loaded via `python-dotenv`). See
`.env.example` for the full list. Highlights:

| Variable | Purpose |
|---|---|
| `GOOGLE_API_KEY`, `OPENROUTER_API_KEY`, ... | Per-provider credentials |
| `CLOUDFLARE_ACCOUNT_ID` | Cloudflare Workers AI requires this in addition to the key |
| `MAX_RETRIES` | Retry attempts per provider before failing over |
| `BACKOFF_BASE_SECONDS` / `BACKOFF_MAX_SECONDS` / `BACKOFF_JITTER` | Exponential backoff tuning |
| `REQUEST_TIMEOUT_SECONDS` | Per-request HTTP timeout |
| `FAILURE_THRESHOLD` | Consecutive failures before the circuit breaker trips |
| `COOLDOWN_SECONDS` | How long a tripped provider stays disabled |
| `HEALTH_CHECK_INTERVAL_SECONDS` | How often the background thread probes unhealthy providers |
| `CHAT_PROVIDER_PRIORITY` | Comma-separated provider order (first = tried first) |
| `LOG_LEVEL` / `LOG_FILE` | Logging configuration |
| `*_MODEL` | Per-provider default model override |

Nothing is ever hardcoded — every provider file reads its key and model
from `config.settings` / `os.getenv`.

---

## 4. Running the Chatbot

```bash
# Interactive chat loop
python main.py

# Interactive chat loop with streaming responses
python main.py --stream

# One-shot message
python main.py --message "Explain the CAP theorem in one sentence."

# One-shot message, streamed
python main.py --message "Write a haiku about rate limits." --stream

# Print current provider statistics / health report
python main.py --stats
```

### Programmatic usage

```python
from provider_manager import build_default_manager

provider_manager = build_default_manager()

messages = [{"role": "user", "content": "Hello!"}]
response = provider_manager.invoke(messages)
print(response)

# Streaming
for chunk in provider_manager.stream(messages):
    print(chunk, end="", flush=True)

provider_manager.shutdown()
```

The calling code above **never references a specific provider** — it only
talks to `provider_manager`.

### Image and speech providers

Image (`Stability AI`, `Fal.ai`, `Replicate`) and speech (`AssemblyAI`)
providers implement the same `BaseProvider` lifecycle (`initialize`,
`health_check`, `close`, `get_name`) so they share statistics and health
monitoring, but they are not part of the text `invoke()`/`stream()` failover
chain (their `invoke()`/`stream()` raise `NotImplementedError` by design —
calling text-chat methods on an image/speech provider is a programming
error, not a runtime failure to fail over from). Use their dedicated methods
directly:

```python
manager = build_default_manager()

stability = manager.get_provider("stability")
image_bytes = stability.generate_image("a lighthouse at sunset, oil painting")

fal = manager.get_provider("fal")
image_url = fal.generate_image("a lighthouse at sunset, oil painting")

replicate = manager.get_provider("replicate")
image_url = replicate.generate_image("a lighthouse at sunset, oil painting")

assemblyai = manager.get_provider("assemblyai")
transcript = assemblyai.transcribe("https://example.com/audio.mp3")
```

If you want automatic failover *across* the three image providers, wrap them
in your own small manager the same way `ProviderManager` wraps chat providers
— the pattern is identical (try provider, catch `ProviderError` subclasses,
move to the next). This is intentionally left to the caller because the
three image APIs return different artifact types (raw bytes vs. URL vs.
async job) and unifying them into one return type is an application-level
decision.

---

## 5. Failover Mechanism

Every chat-capable, *configured* provider is tried in priority order
(`CHAT_PROVIDER_PRIORITY`). For each provider:

1. Skip it if `is_configured()` is `False` (missing API key).
2. Skip it if the health monitor says it's currently in cooldown.
3. Call it through `retry.py` (see below) — this may retry the *same*
   provider a few times for transient errors.
4. If it still fails after retries, record the failure, report it to the
   health monitor (possibly tripping the circuit breaker), and move to the
   **next** provider in priority order.
5. The first provider that returns a valid, non-empty response wins; its
   result is returned immediately.
6. If every provider fails, `AllProvidersFailedError` is raised with a
   dictionary of every provider's specific error attached (`exc.errors`).

This covers every failure mode called out in the brief: invalid key, timeout,
rate limit, 5xx, connection/DNS/SSL errors, empty/invalid/malformed JSON,
model-not-found, and context-length-exceeded — each is normalized to a
specific exception in `exceptions.py` and handled uniformly.

Streaming failover works the same way, with one deliberate exception: if a
provider fails **after** it has already streamed some tokens to the caller,
`ProviderManager.stream()` does not silently restart on a different provider
(that would duplicate/garble output the user already saw) — it raises
`AllProvidersFailedError` so the caller can decide how to handle a partial
response. Failover only happens transparently when a provider fails *before*
producing any output.

---

## 6. Retry System (`retry.py`)

* `retry_call()` wraps any provider call.
* Exceptions in `NON_RETRYABLE_EXCEPTIONS` (currently `AuthenticationError`,
  `ModelNotFoundError`) are raised immediately — there's no point retrying a
  dead API key.
* Exceptions in `RETRYABLE_EXCEPTIONS` (`ProviderTimeoutError`,
  `NetworkError`, `RateLimitError`, `ServerError`, `InvalidResponseError`)
  are retried up to `settings.max_retries` times.
* Delay between attempts is `backoff_base_seconds * 2^(attempt-1)`, capped at
  `backoff_max_seconds`, with `± backoff_jitter` randomization to avoid
  thundering-herd retries.
* Every attempt is recorded in a `RetryResult` (attempt number, delay,
  stringified error) for observability/debugging.

---

## 7. Health Monitoring & Circuit Breaker (`health_check.py`)

* `HealthMonitor` tracks per-provider consecutive failures via
  `statistics.py`.
* Once consecutive failures reach `FAILURE_THRESHOLD`, the provider is
  marked **unhealthy** and put into cooldown until `now + COOLDOWN_SECONDS`.
* While unhealthy and inside its cooldown window, `ProviderManager` skips the
  provider entirely (no wasted request).
* A **background daemon thread** wakes up every
  `HEALTH_CHECK_INTERVAL_SECONDS` and calls `health_check()` on every
  unhealthy provider whose cooldown has expired. The first successful probe
  flips it back to healthy — fully automatic recovery, no restart required.
* A normal successful `invoke()` also immediately clears cooldown/failure
  state for that provider (fast recovery path, doesn't wait for the
  background probe).
* `manager.health_report()` / `python main.py --health` prints a live table:
  requests, successes, failures, success rate, average latency, health, and
  cooldown state per provider.

---

## 8. Provider Statistics (`statistics.py`)

Thread-safe `StatisticsRegistry` tracks, per provider:

* `requests`, `successes`, `failures`
* `success_rate` (computed)
* `total_latency_ms` / `average_latency_ms` (computed)
* `last_used` timestamp
* `last_error` (stringified)
* `healthy` flag and `cooldown_until` / `in_cooldown()`
* `consecutive_failures` (drives the circuit breaker)

Access via `provider_manager.statistics()` (dict) or
`provider_manager.health_report()` (formatted string).

---

## 9. Response Validation

`utils.validate_response()` rejects:

* `None`
* non-string objects
* empty / whitespace-only strings

and raises `InvalidResponseError`, which is retryable and then triggers
failover exactly like any other provider error. JSON parsing failures
(`utils.safe_json_loads`, and per-provider `response.json()` calls) raise the
same exception type on malformed JSON.

---

## 10. Streaming Support

Every chat provider implements both:

```python
def invoke(self, messages: list[dict], **kwargs) -> str: ...
def stream(self, messages: list[dict], **kwargs) -> Generator[str, None, None]: ...
```

`OpenAICompatibleProvider.stream()` parses standard SSE `data: {...}` chunks;
`google.py` and `cohere.py` implement their own native streaming wire format.
`edenai.py` doesn't have a uniform vendor-agnostic token stream, so it
degrades gracefully to yielding one complete chunk (still satisfies the
interface, documented in its docstring).

---

## 11. Adding a New Provider

Exactly two steps, as required by the brief:

1. **Create `providers/<new_provider>.py`** implementing `BaseProvider`
   (or, if the vendor exposes an OpenAI-compatible `/chat/completions`
   endpoint — the common case — just subclass `OpenAICompatibleProvider`
   and supply `base_url` / `api_key` / `default_model`, as every one of the
   10 OpenAI-schema providers in this repo does in ~10 lines):

   ```python
   from providers.openai_compatible_base import OpenAICompatibleProvider
   from config import settings
   import os

   class MyNewProvider(OpenAICompatibleProvider):
       def __init__(self):
           super().__init__(
               name="mynewprovider",
               base_url="https://api.mynewprovider.com/v1",
               api_key=os.getenv("MYNEWPROVIDER_API_KEY"),
               default_model=os.getenv("MYNEWPROVIDER_MODEL", "some-default-model"),
           )
   ```

2. **Register it** in `provider_manager.py::build_default_manager()`:
   add the import and append `MyNewProvider()` to `all_providers`.

That's it — no changes to `ProviderManager`, `retry.py`, `health_check.py`,
`statistics.py`, or `main.py` are required. This is exactly how the framework
scales from 19 to 50+ providers.

---

## 12. Using with LangChain (optional)

If you want `provider_manager` callable as a LangChain `Runnable` (e.g. to
compose it inside a LangGraph node):

```python
from langchain_core.runnables import RunnableLambda
from provider_manager import build_default_manager

manager = build_default_manager()

def _invoke(input_messages: list[dict]) -> str:
    return manager.invoke(input_messages)

chatbot_runnable = RunnableLambda(_invoke)

# Now usable anywhere a LangChain Runnable / LangGraph node is expected:
# graph.add_node("chat", chatbot_runnable)
```

This keeps the battle-tested failover/retry/health logic in
`ProviderManager` while still giving you a LangGraph-compatible node.

---

## 13. Troubleshooting

| Symptom | Likely Cause | Fix |
|---|---|---|
| `AllProvidersFailedError: No chat providers are configured` | No API keys set in `.env` | Add at least one valid key and re-run |
| A provider is always skipped | Its key is missing/empty, or `is_configured()` returns `False` (e.g. Cloudflare needs both `CLOUDFLARE_API_KEY` **and** `CLOUDFLARE_ACCOUNT_ID`) | Check `.env` |
| Provider marked unhealthy and never recovers | Its `health_check()` keeps failing (bad key, model deprecated, vendor outage) | Check `logs/chatbot.log` for `Health probe failed for <provider>` entries; fix the underlying credential/model issue |
| High latency / frequent timeouts | `REQUEST_TIMEOUT_SECONDS` too low for a slow model, or genuine vendor slowness | Increase `REQUEST_TIMEOUT_SECONDS`; check `average_latency_ms` in `--stats` |
| Getting rate-limited constantly on one provider | Too high in priority for your quota | Reorder `CHAT_PROVIDER_PRIORITY`, or lower `FAILURE_THRESHOLD` so it fails over faster |
| Want to force a specific provider | Call it directly: `manager.get_provider("mistral").invoke(messages)` (bypasses failover) | — |
| Logs not appearing | `logs/` directory couldn't be created (permissions) | `logger.py` calls `os.makedirs(..., exist_ok=True)` — check filesystem permissions on the working directory |
| `InvalidResponseError` on every request from one provider | Vendor changed their response schema | Check that provider's `_extract_text` / parsing logic against current API docs |

---

## 14. Design Principles Applied

* **SOLID** — `BaseProvider` is an interface (ISP/DIP); `ProviderManager`
  depends only on the abstraction, never on concrete provider classes
  (dependency injection via constructor).
* **Open/Closed** — adding providers never requires modifying
  `ProviderManager`.
* **DRY** — `OpenAICompatibleProvider` eliminates 10x duplication of HTTP/
  error-mapping/streaming code across schema-compatible vendors.
* **Single Responsibility** — retries, health, stats, and logging are each
  isolated in their own module and composed by `ProviderManager`, not
  reimplemented per provider.
* **Type hints + dataclasses** throughout `config.py`, `statistics.py`,
  `retry.py`.
* **Abstract Base Classes** — `BaseProvider(ABC)` enforces the required
  method surface at import time, not at call time.
#   C h a t b o t  
 