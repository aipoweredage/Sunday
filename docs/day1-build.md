# STARK X Day 1 Build Notes

Implemented in this milestone:

- FastAPI backend with health, chat, memory, research, approval, and safe time tool endpoints.
- Local SQLite persistence for zero-friction development.
- Semantic memory using deterministic local hashed embeddings, synonym expansion, cosine similarity, and keyword fusion.
- Real web research service with Perplexity Sonar support plus no-key open-web fallbacks through DuckDuckGo-style search, Instant Answer, and Wikipedia-style source lookup.
- Postgres + pgvector migration and Docker Compose production path.
- Supervisor agent with simple routing:
  - time/date query -> safe tool
  - remember command -> semantic memory write
  - research/search/source query -> web research tool
  - risky action -> approval request
  - all else -> configured provider or local fallback
- Basic futuristic browser UI served from the API.
- Test suite covering Day 1 behavior plus semantic memory and research routing.

Next coding milestone:

1. Add real realtime voice session broker.
2. Add OpenAI/Gemini provider registry and capability checks.
3. Add cloud/local embedding provider adapters beyond the current deterministic local semantic embedder.
4. Add calendar read-only integration.
5. Add WebSocket activity stream to the UI.
