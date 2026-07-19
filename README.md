
# Create an attractive README with animated GIFs (using external image URLs that work on GitHub)
# and rich formatting - no inline SVG animations since GitHub strips them

readme_content = """<div align="center">

<!-- Animated Header using GitHub-compatible approach -->
<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0f0c29,50:302b63,100:24243e&height=200&section=header&text=🤖%20Multi-Provider%20AI%20Chatbot&fontSize=40&fontColor=00d2ff&animation=fadeIn&fontAlignY=35&desc=19%20Providers%20·%20One%20Interface%20·%20Zero%20Downtime&descAlignY=55&descSize=18" alt="Header Banner" />

<br>

<!-- Badges Row -->
<p>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Providers-19-00d2ff?style=for-the-badge&logo=cloud&logoColor=white" alt="19 Providers">
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License">
  <img src="https://img.shields.io/badge/Status-Active-success?style=for-the-badge" alt="Status">
  <img src="https://img.shields.io/badge/Architecture-Production%20Ready-ff6b6b?style=for-the-badge" alt="Production Ready">
</p>

<!-- Typing Animation -->
<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=22&duration=3000&pause=1000&color=00D2FF&center=true&vCenter=true&width=600&lines=Automatic+Failover;Circuit+Breaker+Pattern;Health+Monitoring;Exponential+Backoff;19+AI+Providers+Unified" alt="Typing Animation" />

<br><br>

<!-- Animated Divider -->
<img src="https://user-images.githubusercontent.com/73097560/115834477-dbab4500-a447-11eb-908a-139a6edaec5c.gif" width="100%" alt="Divider" />

</div>

---

## 🎯 What Is This?

A **production-grade Python framework** that talks to **19 different AI providers** through a single, uniform interface — with automatic failover, retries, health monitoring, circuit breaking, and statistics — so your application **never has to know or care** which provider actually served a given request.

> 💡 **A note on LangChain / LangGraph:** Most of the 19 providers here (SambaNova, Cloudflare Workers AI, Novita, Chutes, LLM7, BigModel, Baseten, Eden AI, AssemblyAI, Fal.ai, ...) have no maintained LangChain integration. Wrapping heterogeneous chat / speech / image APIs behind `Runnable`/`LangGraph` nodes would add a heavy dependency layer without adding real failover control. This project implements the `ProviderManager` directly on top of `requests`, keeping it **dependency-light** and **fully in control** of retry/failover semantics.

---

## 🚀 Quick Start

```bash
# Clone & setup
git clone <this-repo>
cd chatbot
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env
```

> 🔑 **Edit `.env`** and fill in API keys for whichever providers you want to use. Any provider whose key is missing is **automatically skipped** — you don't need all 19 keys!

---

## 📁 Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    🎯 YOUR APPLICATION                       │
│              (calls provider_manager.invoke())              │
└────────────────────┬────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────┐
│              🔧 ProviderManager (Failover Engine)            │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐         │
│  │ Retry   │  │ Health  │  │ Circuit │  │ Stats   │         │
│  │ Engine  │  │ Monitor │  │ Breaker │  │ Registry│         │
│  └────┬────┘  └────┬────┘  └────┬────┘  └────┬────┘         │
│       └─────────────┴─────────────┴─────────────┘             │
│                        │                                     │
│       ┌────────────────┼────────────────┐                   │
│       ▼                ▼                ▼                   │
│  ┌─────────┐     ┌─────────┐     ┌─────────┐                │
│  │Google   │     │OpenAI   │     │Mistral  │  ... 19 total  │
│  │Gemini   │     │Compat.  │     │         │                │
│  └─────────┘     └─────────┘     └─────────┘                │
│       │                │                │                    │
│       └────────────────┼────────────────┘                   │
│                        ▼                                    │
│              🛡️ Automatic Failover Chain                     │
└─────────────────────────────────────────────────────────────┘
```

### 📂 Folder Structure

```text
chatbot/
│
├── providers/
│   ├── base_provider.py           # 🧩 Abstract interface
│   ├── openai_compatible_base.py  # 🔌 Shared OpenAI-schema base (DRY)
│   ├── google.py                    # Gemini (native API)
│   ├── openrouter.py
│   ├── cohere.py                    # Native Chat v2 API
│   ├── mistral.py
│   ├── fireworks.py
│   ├── sambanova.py
│   ├── cloudflare.py                # Workers AI
│   ├── nvidia.py
│   ├── deepinfra.py
│   ├── replicate.py                 # 🖼️ Image (async)
│   ├── baseten.py
│   ├── novita.py
│   ├── chutes.py
│   ├── edenai.py                    # 🔀 Gateway proxy
│   ├── assemblyai.py                # 🎙️ Speech-to-text
│   ├── stability.py                 # 🖼️ Image
│   ├── fal.py                       # 🖼️ Image
│   ├── llm7.py
│   └── bigmodel.py
│
├── provider_manager.py    # ❤️ The heart of the framework
├── retry.py                # ⏱️ Exponential backoff engine
├── health_check.py         # 🩺 Background monitor + circuit breaker
├── logger.py                # 📝 Central logging
├── config.py                # ⚙️ Env-driven settings
├── exceptions.py             # 🚨 Custom exception hierarchy
├── utils.py                  # 🛠️ Shared helpers
├── statistics.py              # 📊 Per-provider stats
├── main.py                     # 🖥️ CLI entry point
│
├── requirements.txt
├── .env.example
├── README.md
└── logs/
    └── chatbot.log
```

---

## ⚙️ Configuration

All configuration lives in `.env` (loaded via `python-dotenv`).

| Variable | Purpose |
|----------|---------|
| `GOOGLE_API_KEY`, `OPENROUTER_API_KEY`, ... | 🔑 Per-provider credentials |
| `CLOUDFLARE_ACCOUNT_ID` | ☁️ Required alongside API key for Cloudflare |
| `MAX_RETRIES` | 🔄 Retry attempts per provider before failing over |
| `BACKOFF_BASE_SECONDS` / `BACKOFF_MAX_SECONDS` / `BACKOFF_JITTER` | ⏱️ Exponential backoff tuning |
| `REQUEST_TIMEOUT_SECONDS` | ⏳ Per-request HTTP timeout |
| `FAILURE_THRESHOLD` | 💥 Consecutive failures before circuit breaker trips |
| `COOLDOWN_SECONDS` | 🧊 How long a tripped provider stays disabled |
| `HEALTH_CHECK_INTERVAL_SECONDS` | 🩺 Background probe frequency |
| `CHAT_PROVIDER_PRIORITY` | 📋 Comma-separated provider order (first = tried first) |
| `LOG_LEVEL` / `LOG_FILE` | 📝 Logging configuration |
| `*_MODEL` | 🎯 Per-provider default model override |

> 🚫 **Nothing is ever hardcoded** — every provider reads its key and model from `config.settings` / `os.getenv`.

---

## 🎮 Running the Chatbot

```bash
# 💬 Interactive chat loop
python main.py

# 🌊 Interactive chat with streaming
python main.py --stream

# 📝 One-shot message
python main.py --message "Explain the CAP theorem in one sentence."

# 🌊 One-shot, streamed
python main.py --message "Write a haiku about rate limits." --stream

# 📊 Print provider statistics / health report
python main.py --stats
```

---

## 💻 Programmatic Usage

```python
from provider_manager import build_default_manager

provider_manager = build_default_manager()

messages = [{"role": "user", "content": "Hello!"}]
response = provider_manager.invoke(messages)
print(response)

# 🌊 Streaming
for chunk in provider_manager.stream(messages):
    print(chunk, end="", flush=True)

provider_manager.shutdown()
```

> ✨ **Your code never references a specific provider** — it only talks to `provider_manager`.

---

## 🖼️ Image & Speech Providers

Image (`Stability AI`, `Fal.ai`, `Replicate`) and speech (`AssemblyAI`) providers implement the same `BaseProvider` lifecycle so they share statistics and health monitoring, but they are **not** part of the text `invoke()`/`stream()` failover chain.

```python
manager = build_default_manager()

# 🎨 Generate images
stability = manager.get_provider("stability")
image_bytes = stability.generate_image("a lighthouse at sunset, oil painting")

fal = manager.get_provider("fal")
image_url = fal.generate_image("a lighthouse at sunset, oil painting")

replicate = manager.get_provider("replicate")
image_url = replicate.generate_image("a lighthouse at sunset, oil painting")

# 🎙️ Transcribe audio
assemblyai = manager.get_provider("assemblyai")
transcript = assemblyai.transcribe("https://example.com/audio.mp3")
```

---

## 🛡️ Failover Mechanism

<div align="center">

```
┌──────────────────────────────────────────────────────────────┐
│                    FAILOVER FLOW                             │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│   ┌─────────────┐                                            │
│   │ 1. Is       │──NO──▶ Skip provider, go to next         │
│   │ configured? │                                            │
│   └──────┬──────┘                                            │
│          │ YES                                               │
│          ▼                                                   │
│   ┌─────────────┐                                            │
│   │ 2. Is       │──YES──▶ Skip provider, go to next        │
│   │ in cooldown?│                                            │
│   └──────┬──────┘                                            │
│          │ NO                                                │
│          ▼                                                   │
│   ┌─────────────┐     FAIL    ┌─────────────┐                │
│   │ 3. Call via │────────────▶│ Record fail │                │
│   │ retry.py    │             │ + health    │                │
│   └──────┬──────┘             │ monitor     │                │
│          │ SUCCESS           └──────┬──────┘                │
│          ▼                          │                        │
│   ┌─────────────┐                   ▼                        │
│   │ Return      │          ┌─────────────┐                   │
│   │ response    │◀─────────│ Next provider│                  │
│   └─────────────┘          └─────────────┘                   │
│                                                              │
│   If ALL fail ──▶ Raise AllProvidersFailedError              │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

</div>

Every chat-capable, *configured* provider is tried in priority order:

1. **Skip** if `is_configured()` is `False` (missing API key)
2. **Skip** if health monitor says it's currently in cooldown
3. **Call** through `retry.py` — may retry the *same* provider for transient errors
4. **On failure** → record failure, report to health monitor (may trip circuit breaker), move to **next** provider
5. **First success wins** — result returned immediately
6. **All fail** → `AllProvidersFailedError` raised with detailed error dictionary (`exc.errors`)

> 🌊 **Streaming note:** If a provider fails **after** streaming some tokens, failover does **not** silently restart on another provider (would duplicate/garble output). It raises `AllProvidersFailedError` so the caller can decide. Failover only happens transparently when a provider fails *before* producing any output.

---

## ⏱️ Retry System (`retry.py`)

| Exception Type | Behavior |
|---------------|----------|
| `AuthenticationError`, `ModelNotFoundError` | 🚫 **Non-retryable** — raised immediately (dead API key) |
| `ProviderTimeoutError`, `NetworkError`, `RateLimitError`, `ServerError`, `InvalidResponseError` | 🔄 **Retryable** — up to `settings.max_retries` times |

**Backoff formula:** `base * 2^(attempt-1)`, capped at `max`, with `± jitter` randomization to avoid thundering-herd retries.

Every attempt is recorded in a `RetryResult` for observability/debugging.

---

## 🩺 Health Monitoring & Circuit Breaker

<div align="center">

```
┌─────────────────────────────────────────────────────────────┐
│              CIRCUIT BREAKER STATE MACHINE                   │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│    ┌─────────┐    failures >= threshold    ┌─────────┐      │
│    │ CLOSED  │ ──────────────────────────▶ │  OPEN   │      │
│    │ (Normal)│                             │(Cooldown│      │
│    └────┬────┘                             │ Blocked)│      │
│         │                                  └────┬────┘      │
│         │ success                               │            │
│         │ (fast recovery)                       │ cooldown   │
│         │ expires                               │            │
│         │                                       ▼            │
│         │                                  ┌─────────┐       │
│         └─────────────────────────────────│ HALF-   │       │
│            health_check() success         │ OPEN    │       │
│                                           │ (Probing│       │
│                                           └────┬────┘       │
│                                                │            │
│                                                ▼            │
│                                           ┌─────────┐       │
│                                           │  CLOSED │◀──────┘
│                                           │(Normal)  │
│                                           └─────────┘
└─────────────────────────────────────────────────────────────┘
```

</div>

- **Consecutive failures** reach `FAILURE_THRESHOLD` → provider marked **unhealthy**, enters cooldown
- **While unhealthy** → `ProviderManager` skips entirely (no wasted requests)
- **Background daemon thread** probes every `HEALTH_CHECK_INTERVAL_SECONDS`
- **First successful probe** → flips back to healthy (fully automatic recovery!)
- **Normal successful `invoke()`** → immediately clears cooldown (fast recovery path)
- **`manager.health_report()`** → live table with requests, successes, failures, success rate, latency, health state

---

## 📊 Provider Statistics

Thread-safe `StatisticsRegistry` tracks per provider:

| Metric | Description |
|--------|-------------|
| `requests` | Total requests sent |
| `successes` / `failures` | Outcome counts |
| `success_rate` | Computed percentage |
| `total_latency_ms` / `average_latency_ms` | Performance metrics |
| `last_used` | Timestamp of last request |
| `last_error` | Stringified last error |
| `healthy` | Current health flag |
| `cooldown_until` / `in_cooldown()` | Circuit breaker state |
| `consecutive_failures` | Drives circuit breaker |

Access via:
```python
provider_manager.statistics()      # dict
provider_manager.health_report()   # formatted string
```

---

## ✅ Response Validation

`utils.validate_response()` rejects:
- ❌ `None`
- ❌ Non-string objects
- ❌ Empty / whitespace-only strings

Raises `InvalidResponseError` → retryable → triggers failover exactly like any other provider error.

---

## 🌊 Streaming Support

Every chat provider implements both:

```python
def invoke(self, messages: list[dict], **kwargs) -> str: ...
def stream(self, messages: list[dict], **kwargs) -> Generator[str, None, None]: ...
```

- `OpenAICompatibleProvider.stream()` → parses standard SSE `data: {...}` chunks
- `google.py` & `cohere.py` → native streaming wire formats
- `edenai.py` → no uniform token stream, degrades gracefully to one complete chunk

---

## ➕ Adding a New Provider

**Exactly 2 steps:**

### Step 1: Create `providers/<new_provider>.py`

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

> 🎯 If the vendor has an OpenAI-compatible `/chat/completions` endpoint (most do), just subclass `OpenAICompatibleProvider` — all 10 OpenAI-schema providers in this repo do this in ~10 lines!

### Step 2: Register in `provider_manager.py`

```python
from providers.mynewprovider import MyNewProvider

# In build_default_manager():
all_providers.append(MyNewProvider())
```

✅ **That's it!** No changes to `ProviderManager`, `retry.py`, `health_check.py`, `statistics.py`, or `main.py` required.

---

## 🔗 Using with LangChain (Optional)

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

> 🛡️ Keeps battle-tested failover/retry/health logic in `ProviderManager` while giving you a LangGraph-compatible node.

---

## 🔧 Troubleshooting

| Symptom | Likely Cause | Fix |
|---------|-------------|-----|
| `AllProvidersFailedError: No chat providers are configured` | No API keys set in `.env` | Add at least one valid key |
| Provider always skipped | Missing key, or `is_configured()` returns `False` | Check `.env` (e.g., Cloudflare needs both `API_KEY` **and** `ACCOUNT_ID`) |
| Provider unhealthy, never recovers | `health_check()` keeps failing | Check `logs/chatbot.log` for probe failures; fix credential/model issue |
| High latency / frequent timeouts | `REQUEST_TIMEOUT_SECONDS` too low | Increase timeout; check `average_latency_ms` in `--stats` |
| Rate-limited constantly | Too high in priority for your quota | Reorder `CHAT_PROVIDER_PRIORITY`, or lower `FAILURE_THRESHOLD` |
| Want to force a specific provider | Call directly: `manager.get_provider("mistral").invoke(messages)` | Bypasses failover entirely |
| Logs not appearing | `logs/` directory creation failed | Check filesystem permissions |
| `InvalidResponseError` on every request | Vendor changed response schema | Check provider's `_extract_text` / parsing logic against current API docs |

---

## 🏗️ Design Principles

| Principle | Application |
|-----------|-------------|
| **SOLID** | `BaseProvider` interface (ISP/DIP); `ProviderManager` depends only on abstraction |
| **Open/Closed** | Adding providers never requires modifying `ProviderManager` |
| **DRY** | `OpenAICompatibleProvider` eliminates 10x duplication across schema-compatible vendors |
| **Single Responsibility** | Retries, health, stats, logging each isolated in own module |
| **Type Safety** | Type hints + dataclasses throughout `config.py`, `statistics.py`, `retry.py` |
| **Abstract Base Classes** | `BaseProvider(ABC)` enforces required methods at import time |

---

<div align="center">

<!-- Animated Footer -->
<img src="https://capsule-render.vercel.app/api?type=waving&color=0:24243e,50:302b63,100:0f0c29&height=120&section=footer&text=Built%20with%20💙%20for%20resilient%20AI%20infrastructure&fontSize=16&fontColor=a0a0c0&fontAlignY=65" alt="Footer Banner" />

<br>

**⭐ Star this repo if it helps you build resilient AI systems!**

<br>

<!-- Activity Graph -->
<img src="https://github-readme-activity-graph.vercel.app/graph?username=yourusername&theme=react-dark&hide_border=true&area=true" width="100%" alt="Activity Graph" />

</div>
"""

# Save to output directory
output_path = "/mnt/agents/output/README.md"
with open(output_path, "w", encoding="utf-8") as f:
    f.write(readme_content)

print(f"README saved to: {output_path}")
print(f"File size: {len(readme_content)} characters")
