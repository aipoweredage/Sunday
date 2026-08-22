# STARK X

STARK X is a secure, hybrid, multi-provider personal AI operating system prototype.

Current status: **V0.1 Day 1 build in progress**.

## What works in Day 1

- FastAPI backend
- Basic futuristic web interface served by the API
- Health endpoint
- Text chat endpoint
- Safe tool calling (`get_current_datetime`)
- Semantic long-term memory add/search backed by local SQLite hashed embeddings
- Real web research endpoint with Perplexity support and no-key open-web fallback
- Approval request flow for risky actions
- Structured audit logs
- Provider router with local fallback and optional OpenAI Responses API support
- Tests for health, tool, memory, chat, and approval behavior

## Quick start

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r services/api/requirements.txt
python -m pytest services/api/tests -q
uvicorn services.api.app.main:app --host 0.0.0.0 --port 8000
```

Open http://localhost:8000

## Optional provider config

Copy `.env.example` to `.env` and add API keys. If no keys are configured, STARK X uses a safe local stub response so the prototype remains usable offline.

For stronger web research, set `PERPLEXITY_API_KEY`. Without a key, `/research` attempts live open-web lookups through DuckDuckGo/Wikipedia-style public sources and degrades gracefully if the runtime environment blocks outbound web access.

## Safety posture

V0.1 denies or pauses risky actions by default. Delete/send/purchase/deploy/transfer/permission-changing actions create approval requests instead of executing.
