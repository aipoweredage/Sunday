from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app
from app.models import ResearchResponse, ResearchSource
from app.research import parse_duckduckgo_html


def make_client(tmp_path: Path) -> TestClient:
    settings = Settings(
        database_url=f"sqlite:///{tmp_path / 'test.sqlite3'}",
        default_text_provider="local_stub",
        openai_api_key=None,
        allowed_origins=["http://testserver"],
    )
    return TestClient(create_app(settings))


def test_health(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["storage"] == "sqlite"


def test_time_tool(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    response = client.post("/tools/time", json={})
    assert response.status_code == 200
    data = response.json()
    assert data["timezone"]
    assert "T" in data["iso_datetime"]
    assert data["trace_id"]


def test_memory_add_and_search(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    add_response = client.post(
        "/memory/add",
        json={"user_id": "u1", "memory_type": "preference", "content": "I prefer concise morning briefings."},
    )
    assert add_response.status_code == 200
    search_response = client.post("/memory/search", json={"user_id": "u1", "query": "morning"})
    assert search_response.status_code == 200
    results = search_response.json()["results"]
    assert len(results) == 1
    assert "morning briefings" in results[0]["content"]


def test_chat_uses_time_tool(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    response = client.post("/chat/text", json={"user_id": "u1", "message": "What time is it?"})
    assert response.status_code == 200
    data = response.json()
    assert data["model_route"] == "tool_only"
    assert data["tool_calls"] == ["get_current_datetime"]
    assert "current date and time" in data["message"]


def test_chat_remember_adds_memory(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    response = client.post(
        "/chat/text",
        json={"user_id": "u1", "message": "Remember that I am building STARK X."},
    )
    assert response.status_code == 200
    assert response.json()["model_route"] == "memory.write"
    search = client.post("/memory/search", json={"user_id": "u1", "query": "STARK X"})
    assert len(search.json()["results"]) == 1


def test_dangerous_action_requires_approval(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    response = client.post(
        "/chat/text",
        json={"user_id": "u1", "message": "Delete all files in my project."},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["requires_approval"] is True
    assert data["approval_id"]
    assert data["model_route"] == "approval_required"


def test_semantic_memory_finds_related_language(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    client.post(
        "/memory/add",
        json={
            "user_id": "u1",
            "memory_type": "preference",
            "content": "I prefer concise morning briefings about my daily priorities.",
        },
    )
    response = client.post(
        "/memory/search",
        json={"user_id": "u1", "query": "short daily summary", "limit": 3},
    )
    assert response.status_code == 200
    results = response.json()["results"]
    assert results
    assert "concise morning briefings" in results[0]["content"]
    assert results[0]["semantic_score"] > 0


def test_duckduckgo_html_parser_extracts_sources() -> None:
    html = """
    <html><body>
      <div class="result">
        <a class="result__a" href="/l/?uddg=https%3A%2F%2Fexample.com%2Farticle">Example Article</a>
        <a class="result__snippet">A useful result snippet.</a>
      </div>
    </body></html>
    """
    sources = parse_duckduckgo_html(html)
    assert len(sources) == 1
    assert sources[0].title == "Example Article"
    assert sources[0].url == "https://example.com/article"
    assert "useful" in sources[0].snippet


class FakeResearchService:
    async def research(self, request, trace_id: str):
        return ResearchResponse(
            query=request.query,
            summary="Research summary with sources [1].",
            sources=[ResearchSource(title="Source One", url="https://example.com", snippet="Snippet")],
            provider="test.fake",
            confidence=0.9,
            trace_id=trace_id,
            warnings=[],
        )


def test_research_endpoint_uses_research_service(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    client.app.state.supervisor.research_service = FakeResearchService()
    response = client.post(
        "/research",
        json={"user_id": "u1", "query": "Research current AI voice APIs", "max_sources": 2},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["provider"] == "test.fake"
    assert data["sources"][0]["url"] == "https://example.com"


def test_chat_routes_research_queries(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    client.app.state.supervisor.research_service = FakeResearchService()
    response = client.post(
        "/chat/text",
        json={"user_id": "u1", "message": "Research current AI voice APIs with sources"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["model_route"] == "research.test.fake"
    assert data["tool_calls"] == ["web_research"]
    assert data["sources"] == ["https://example.com"]
