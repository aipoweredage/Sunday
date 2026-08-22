from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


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
