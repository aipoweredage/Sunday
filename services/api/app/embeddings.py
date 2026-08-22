from __future__ import annotations

import hashlib
import math
import re
from collections import Counter
from dataclasses import dataclass


TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9+.#_-]*", re.IGNORECASE)

# A tiny domain lexicon gives the local fallback some semantic behavior without
# requiring a cloud embedding provider. It is not a replacement for production
# embeddings, but it makes V0.1 semantic memory useful offline and testable.
SEMANTIC_EXPANSIONS: dict[str, tuple[str, ...]] = {
    "concise": ("short", "brief", "compact", "summary"),
    "brief": ("concise", "short", "summary"),
    "briefing": ("summary", "digest", "update", "report"),
    "morning": ("daily", "today", "day"),
    "job": ("role", "position", "career", "work"),
    "jobs": ("roles", "positions", "career", "work"),
    "role": ("job", "position"),
    "visa": ("sponsorship", "immigration", "relocation"),
    "sponsorship": ("visa", "relocation", "immigration"),
    "relocation": ("visa", "sponsorship", "move"),
    "germany": ("deutschland", "german", "berlin", "munich"),
    "deutschland": ("germany", "german"),
    "sql": ("database", "postgres", "mysql", "query"),
    "salesforce": ("crm", "apex", "admin", "developer"),
    "research": ("search", "investigate", "sources", "web"),
    "search": ("research", "find", "lookup", "web"),
    "summary": ("brief", "briefing", "digest", "concise"),
}


@dataclass(frozen=True)
class LocalSemanticEmbedder:
    """Deterministic hashed embedding provider for local/offline semantic memory.

    The production path can swap this for OpenAI/Gemini/Qwen/local model embeddings.
    The vector space is intentionally small so SQLite JSON storage is practical.
    """

    dimensions: int = 256

    def tokenize(self, text: str) -> list[str]:
        raw_tokens = [token.lower() for token in TOKEN_RE.findall(text)]
        expanded: list[str] = []
        for token in raw_tokens:
            expanded.append(token)
            expanded.extend(SEMANTIC_EXPANSIONS.get(token, ()))
            # Lightweight character shingles help match related variants.
            if len(token) >= 5:
                expanded.extend(token[i : i + 4] for i in range(0, len(token) - 3))
        return expanded

    def embed(self, text: str) -> list[float]:
        vector = [0.0] * self.dimensions
        counts = Counter(self.tokenize(text))
        if not counts:
            return vector
        for token, count in counts.items():
            digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
            bucket = int.from_bytes(digest, "big") % self.dimensions
            # Stable signed hashing reduces collision bias.
            sign = 1.0 if digest[0] % 2 == 0 else -1.0
            vector[bucket] += sign * (1.0 + math.log(count))
        norm = math.sqrt(sum(value * value for value in vector))
        if norm == 0:
            return vector
        return [value / norm for value in vector]


def cosine_similarity(left: list[float], right: list[float]) -> float:
    if not left or not right or len(left) != len(right):
        return 0.0
    return float(sum(a * b for a, b in zip(left, right)))


def keyword_overlap_score(query: str, text: str) -> float:
    query_tokens = set(LocalSemanticEmbedder().tokenize(query))
    text_tokens = set(LocalSemanticEmbedder().tokenize(text))
    if not query_tokens or not text_tokens:
        return 0.0
    return len(query_tokens & text_tokens) / max(1, len(query_tokens))
