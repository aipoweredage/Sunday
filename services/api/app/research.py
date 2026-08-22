from __future__ import annotations

import html
import logging
import re
from dataclasses import dataclass
from typing import Any
from urllib.parse import parse_qs, unquote, urlparse

import httpx
from bs4 import BeautifulSoup

from .config import Settings
from .embeddings import LocalSemanticEmbedder, cosine_similarity, keyword_overlap_score
from .models import ResearchRequest, ResearchResponse, ResearchSource

logger = logging.getLogger("starkx.research")

RESEARCH_PATTERNS = tuple(
    re.compile(pattern, re.IGNORECASE)
    for pattern in [
        r"\bresearch\b",
        r"\bsearch\b",
        r"\blook\s*up\b",
        r"\bfind\s+(me\s+)?(latest|current|recent|sources|information|news|web)\b",
        r"\bwhat'?s\s+new\b",
        r"\bwith\s+sources\b",
        r"\bcitations?\b",
    ]
)

SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")


def is_research_query(message: str) -> bool:
    return any(pattern.search(message) for pattern in RESEARCH_PATTERNS)


def normalize_duckduckgo_url(href: str) -> str | None:
    href = html.unescape(href.strip())
    if not href:
        return None
    parsed = urlparse(href)
    if parsed.path.startswith("/l/") or parsed.netloc.endswith("duckduckgo.com"):
        params = parse_qs(parsed.query)
        if "uddg" in params and params["uddg"]:
            return unquote(params["uddg"][0])
    if parsed.scheme in {"http", "https"}:
        return href
    return None


def parse_duckduckgo_html(markup: str, max_results: int = 5) -> list[ResearchSource]:
    soup = BeautifulSoup(markup, "html.parser")
    sources: list[ResearchSource] = []
    seen: set[str] = set()
    for result in soup.select(".result"):
        anchor = result.select_one("a.result__a") or result.find("a")
        if not anchor or not anchor.get("href"):
            continue
        url = normalize_duckduckgo_url(anchor.get("href", ""))
        if not url or url in seen:
            continue
        title = anchor.get_text(" ", strip=True) or url
        snippet_node = result.select_one(".result__snippet")
        snippet = snippet_node.get_text(" ", strip=True) if snippet_node else ""
        sources.append(ResearchSource(title=title, url=url, snippet=snippet))
        seen.add(url)
        if len(sources) >= max_results:
            break
    return sources


def extract_page_text(markup: str, max_chars: int = 2500) -> tuple[str | None, str]:
    soup = BeautifulSoup(markup, "html.parser")
    for tag in soup(["script", "style", "noscript", "svg", "canvas"]):
        tag.decompose()
    title = soup.title.get_text(" ", strip=True) if soup.title else None
    meta = soup.find("meta", attrs={"name": "description"})
    chunks: list[str] = []
    if meta and meta.get("content"):
        chunks.append(str(meta["content"]))
    for node in soup.find_all(["h1", "h2", "p", "li"]):
        text = node.get_text(" ", strip=True)
        if len(text) > 40:
            chunks.append(text)
        if sum(len(chunk) for chunk in chunks) >= max_chars:
            break
    clean_text = "\n".join(chunks)
    return title, clean_text[:max_chars]


@dataclass
class WebResearchService:
    settings: Settings

    async def research(self, request: ResearchRequest, trace_id: str) -> ResearchResponse:
        if self.settings.perplexity_api_key:
            try:
                return await self._research_with_perplexity(request, trace_id)
            except Exception as exc:  # noqa: BLE001 - fallback provider must survive provider errors
                logger.warning("Perplexity research failed: %s", exc, extra={"trace_id": trace_id})
        return await self._research_with_open_web(request, trace_id)

    async def _research_with_perplexity(self, request: ResearchRequest, trace_id: str) -> ResearchResponse:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                "https://api.perplexity.ai/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.settings.perplexity_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": "sonar",
                    "messages": [
                        {
                            "role": "system",
                            "content": "Answer with current web evidence. Be concise and include citations.",
                        },
                        {"role": "user", "content": request.query},
                    ],
                },
            )
            response.raise_for_status()
            data = response.json()
        answer = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        sources = self._sources_from_perplexity(data, request.max_sources)
        return ResearchResponse(
            query=request.query,
            summary=answer or "Perplexity returned no summary.",
            sources=sources,
            provider="perplexity.sonar",
            confidence=0.84 if sources else 0.7,
            trace_id=trace_id,
            warnings=[] if sources else ["No sources were returned by the provider."],
        )

    def _sources_from_perplexity(self, data: dict[str, Any], limit: int) -> list[ResearchSource]:
        sources: list[ResearchSource] = []
        for result in data.get("search_results", []) or []:
            url = result.get("url")
            if url:
                sources.append(
                    ResearchSource(
                        title=result.get("title") or url,
                        url=url,
                        snippet=result.get("snippet") or result.get("date") or "",
                    )
                )
        for idx, url in enumerate(data.get("citations", []) or [], start=1):
            if url and all(source.url != url for source in sources):
                sources.append(ResearchSource(title=f"Citation {idx}", url=url, snippet=""))
        return sources[:limit]

    async def _research_with_open_web(self, request: ResearchRequest, trace_id: str) -> ResearchResponse:
        warnings: list[str] = []
        async with httpx.AsyncClient(
            timeout=12.0,
            follow_redirects=True,
            headers={"User-Agent": "STARK-X-ResearchBot/0.1 (+https://github.com/aipoweredage/Sunday)"},
        ) as client:
            try:
                sources = await self._search_duckduckgo(client, request.query, request.max_sources)
            except Exception as exc:  # noqa: BLE001 - web search must degrade gracefully
                warnings.append(f"DuckDuckGo HTML search failed: {type(exc).__name__}.")
                sources = []
            if not sources:
                warnings.append("DuckDuckGo HTML search returned no parseable results; tried Instant Answer fallback.")
                try:
                    sources = await self._duckduckgo_instant_answer(client, request.query, request.max_sources)
                except Exception as exc:  # noqa: BLE001
                    warnings.append(f"DuckDuckGo Instant Answer fallback failed: {type(exc).__name__}.")
            if not sources:
                warnings.append("Instant Answer fallback returned no sources; tried Wikipedia fallback.")
                try:
                    sources = await self._wikipedia_fallback(client, request.query, request.max_sources)
                except Exception as exc:  # noqa: BLE001
                    warnings.append(f"Wikipedia fallback failed: {type(exc).__name__}.")

            enriched: list[tuple[ResearchSource, str]] = []
            for source in sources[: request.max_sources]:
                page_text = ""
                try:
                    page = await client.get(source.url)
                    if page.status_code < 400 and "text/html" in page.headers.get("content-type", ""):
                        title, text = extract_page_text(page.text)
                        if title and source.title == source.url:
                            source = source.model_copy(update={"title": title})
                        page_text = text
                except Exception as exc:  # noqa: BLE001 - one bad source should not fail research
                    warnings.append(f"Could not fetch source: {source.url} ({type(exc).__name__})")
                enriched.append((source, page_text or source.snippet))

        summary = self._summarize_extractively(request.query, enriched)
        provider = "open_web.duckduckgo" if sources else "open_web.no_results"
        if not sources:
            summary = "I could not find reliable web sources for that query using the no-key open-web fallback. Configure PERPLEXITY_API_KEY for stronger research."
        return ResearchResponse(
            query=request.query,
            summary=summary,
            sources=sources[: request.max_sources],
            provider=provider,
            confidence=0.66 if sources else 0.25,
            trace_id=trace_id,
            warnings=warnings,
        )

    async def _search_duckduckgo(
        self, client: httpx.AsyncClient, query: str, max_results: int
    ) -> list[ResearchSource]:
        response = await client.get("https://duckduckgo.com/html/", params={"q": query})
        response.raise_for_status()
        return parse_duckduckgo_html(response.text, max_results=max_results)

    async def _duckduckgo_instant_answer(
        self, client: httpx.AsyncClient, query: str, max_results: int
    ) -> list[ResearchSource]:
        response = await client.get(
            "https://api.duckduckgo.com/",
            params={"q": query, "format": "json", "no_html": 1, "skip_disambig": 1},
        )
        response.raise_for_status()
        data = response.json()
        sources: list[ResearchSource] = []
        if data.get("AbstractURL"):
            sources.append(
                ResearchSource(
                    title=data.get("Heading") or data["AbstractURL"],
                    url=data["AbstractURL"],
                    snippet=data.get("AbstractText") or "",
                )
            )
        for topic in data.get("RelatedTopics", []) or []:
            if len(sources) >= max_results:
                break
            if "Topics" in topic:
                nested = topic.get("Topics") or []
                for child in nested:
                    if child.get("FirstURL") and len(sources) < max_results:
                        sources.append(
                            ResearchSource(
                                title=child.get("Text", child["FirstURL"])[:120],
                                url=child["FirstURL"],
                                snippet=child.get("Text", ""),
                            )
                        )
            elif topic.get("FirstURL"):
                sources.append(
                    ResearchSource(
                        title=topic.get("Text", topic["FirstURL"])[:120],
                        url=topic["FirstURL"],
                        snippet=topic.get("Text", ""),
                    )
                )
        return sources[:max_results]

    async def _wikipedia_fallback(
        self, client: httpx.AsyncClient, query: str, max_results: int
    ) -> list[ResearchSource]:
        response = await client.get(
            "https://en.wikipedia.org/w/api.php",
            params={"action": "opensearch", "search": query, "limit": max_results, "format": "json"},
        )
        response.raise_for_status()
        data = response.json()
        titles = data[1] if len(data) > 1 else []
        snippets = data[2] if len(data) > 2 else []
        urls = data[3] if len(data) > 3 else []
        return [
            ResearchSource(title=title, url=url, snippet=snippet)
            for title, snippet, url in zip(titles, snippets, urls)
            if url
        ][:max_results]

    def _summarize_extractively(self, query: str, enriched: list[tuple[ResearchSource, str]]) -> str:
        if not enriched:
            return "No source text was available to summarize."
        embedder = LocalSemanticEmbedder()
        query_embedding = embedder.embed(query)
        scored: list[tuple[float, str]] = []
        for index, (source, text) in enumerate(enriched, start=1):
            sentences = [sentence.strip() for sentence in SENTENCE_RE.split(text.replace("\n", " "))]
            for sentence in sentences:
                if len(sentence) < 40 or len(sentence) > 360:
                    continue
                score = cosine_similarity(query_embedding, embedder.embed(sentence))
                score += keyword_overlap_score(query, sentence)
                if source.title.lower() in sentence.lower():
                    score += 0.05
                scored.append((score, f"{sentence} [{index}]"))
        if not scored:
            snippets = [f"{source.snippet or source.title} [{idx}]" for idx, (source, _) in enumerate(enriched, start=1)]
            return " ".join(snippets[:4])
        scored.sort(key=lambda item: item[0], reverse=True)
        selected: list[str] = []
        seen: set[str] = set()
        for _, sentence in scored:
            normalized = sentence[:90].lower()
            if normalized in seen:
                continue
            selected.append(sentence)
            seen.add(normalized)
            if len(selected) >= 5:
                break
        return " ".join(selected)
