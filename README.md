
# Create an attractive README file with embedded SVG animations and formatting
# Since we can't use external images easily, we'll create inline SVG animations

readme_content = """<div align="center">

<!-- Animated Header Banner -->
<svg width="100%" height="200" viewBox="0 0 800 200" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <!-- Gradient Background -->
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#0f0c29;stop-opacity:1" />
      <stop offset="50%" style="stop-color:#302b63;stop-opacity:1" />
      <stop offset="100%" style="stop-color:#24243e;stop-opacity:1" />
    </linearGradient>
    
    <!-- Glow Filter -->
    <filter id="glow">
      <feGaussianBlur stdDeviation="3" result="coloredBlur"/>
      <feMerge>
        <feMergeNode in="coloredBlur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    
    <!-- Animated Gradient for Text -->
    <linearGradient id="textGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" style="stop-color:#00d2ff">
        <animate attributeName="stop-color" values="#00d2ff;#3a7bd5;#00d2ff" dur="4s" repeatCount="indefinite" />
      </stop>
      <stop offset="50%" style="stop-color:#3a7bd5">
        <animate attributeName="stop-color" values="#3a7bd5;#00d2ff;#3a7bd5" dur="4s" repeatCount="indefinite" />
      </stop>
      <stop offset="100%" style="stop-color:#00d2ff">
        <animate attributeName="stop-color" values="#00d2ff;#3a7bd5;#00d2ff" dur="4s" repeatCount="indefinite" />
      </stop>
    </linearGradient>
  </defs>
  
  <!-- Background -->
  <rect width="100%" height="100%" fill="url(#bgGrad)" rx="15"/>
  
  <!-- Animated Particles/Circuits -->
  <g opacity="0.3">
    <circle cx="100" cy="50" r="2" fill="#00d2ff">
      <animate attributeName="cy" values="50;150;50" dur="6s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.3;0.8;0.3" dur="3s" repeatCount="indefinite"/>
    </circle>
    <circle cx="700" cy="150" r="2" fill="#3a7bd5">
      <animate attributeName="cy" values="150;50;150" dur="5s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.3;0.8;0.3" dur="4s" repeatCount="indefinite"/>
    </circle>
    <circle cx="300" cy="30" r="1.5" fill="#00d2ff">
      <animate attributeName="cx" values="300;500;300" dur="7s" repeatCount="indefinite"/>
    </circle>
    <circle cx="500" cy="170" r="1.5" fill="#3a7bd5">
      <animate attributeName="cx" values="500;300;500" dur="8s" repeatCount="indefinite"/>
    </circle>
  </g>
  
  <!-- Connection Lines -->
  <g stroke="#00d2ff" stroke-width="0.5" opacity="0.2">
    <line x1="100" y1="50" x2="300" y2="30">
      <animate attributeName="opacity" values="0.1;0.4;0.1" dur="3s" repeatCount="indefinite"/>
    </line>
    <line x1="300" y1="30" x2="500" y2="170">
      <animate attributeName="opacity" values="0.1;0.4;0.1" dur="4s" repeatCount="indefinite"/>
    </line>
    <line x1="500" y1="170" x2="700" y2="150">
      <animate attributeName="opacity" values="0.1;0.4;0.1" dur="3.5s" repeatCount="indefinite"/>
    </line>
  </g>
  
  <!-- Title -->
  <text x="400" y="85" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="32" font-weight="bold" fill="url(#textGrad)" filter="url(#glow)">
    🤖 Multi-Provider AI Chatbot
  </text>
  <text x="400" y="120" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="18" fill="#a0a0c0">
    19 Providers · One Interface · Zero Downtime
  </text>
  
  <!-- Animated Underline -->
  <rect x="250" y="135" width="300" height="2" fill="#00d2ff" opacity="0.6">
    <animate attributeName="width" values="0;300;0" dur="4s" repeatCount="indefinite"/>
    <animate attributeName="x" values="400;250;400" dur="4s" repeatCount="indefinite"/>
  </rect>
  
  <!-- Status Badge Animation -->
  <g transform="translate(400, 165)">
    <rect x="-60" y="-12" width="120" height="24" rx="12" fill="none" stroke="#00d2ff" stroke-width="1.5" opacity="0.8">
      <animate attributeName="stroke-dasharray" values="0,240;240,0;0,240" dur="3s" repeatCount="indefinite"/>
    </rect>
    <text x="0" y="4" text-anchor="middle" font-family="monospace" font-size="11" fill="#00d2ff">
      <animate attributeName="opacity" values="0.5;1;0.5" dur="2s" repeatCount="indefinite"/>
      ⚡ PRODUCTION READY
    </text>
  </g>
</svg>

<br>

<!-- Badges Row -->
<p>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Providers-19-00d2ff?style=for-the-badge&logo=cloud&logoColor=white" alt="19 Providers">
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License">
  <img src="https://img.shields.io/badge/Status-Active-success?style=for-the-badge" alt="Status">
</p>

<!-- Animated Divider -->
<svg width="100%" height="30" viewBox="0 0 800 30" xmlns="http://www.w3.org/2000/svg">
  <line x1="0" y1="15" x2="800" y2="15" stroke="#302b63" stroke-width="1"/>
  <circle cx="0" cy="15" r="3" fill="#00d2ff">
    <animate attributeName="cx" values="0;800" dur="3s" repeatCount="indefinite"/>
  </circle>
</svg>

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
<svg width="100%" height="80" viewBox="0 0 800 80" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="footerGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" style="stop-color:#0f0c29"/>
      <stop offset="100%" style="stop-color:#24243e"/>
    </linearGradient>
  </defs>
  <rect width="100%" height="100%" fill="url(#footerGrad)" rx="10"/>
  <text x="400" y="35" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="16" fill="#a0a0c0">
    Built with 💙 for resilient AI infrastructure
  </text>
  <text x="400" y="58" text-anchor="middle" font-family="monospace" font-size="11" fill="#00d2ff" opacity="0.7">
    <animate attributeName="opacity" values="0.4;0.9;0.4" dur="3s" repeatCount="indefinite"/>
    19 Providers · Automatic Failover · Circuit Breaker · Health Monitoring
  </text>
</svg>

<br><br>

**⭐ Star this repo if it helps you build resilient AI systems!**

</div>
"""

# Save to output directory
output_path = "/mnt/agents/output/README.md"
with open(output_path, "w", encoding="utf-8") as f:
    f.write(readme_content)

print(f"README saved to: {output_path}")
print(f"File size: {len(readme_content)} characters")
