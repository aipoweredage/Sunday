from __future__ import annotations

from pathlib import Path

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from .config import Settings, get_settings
from .logging_config import TraceMiddleware, configure_logging
from .models import (
    ApprovalRequest,
    ApprovalResponse,
    ChatRequest,
    ChatResponse,
    HealthResponse,
    MemoryCreateRequest,
    MemoryCreateResponse,
    MemorySearchRequest,
    MemorySearchResponse,
    ResearchRequest,
    ResearchResponse,
    TimeToolResponse,
)
from .storage import SQLiteStore
from .supervisor import SupervisorAgent
from .tools import get_current_datetime


def create_app(settings: Settings | None = None) -> FastAPI:
    configure_logging()
    resolved_settings = settings or get_settings()
    store = SQLiteStore(resolved_settings)
    supervisor = SupervisorAgent(resolved_settings, store)

    app = FastAPI(
        title="STARK X API",
        version="0.1.0",
        description="Day 1 backend for the STARK X personal AI operating system prototype.",
    )

    app.add_middleware(TraceMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=resolved_settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.state.settings = resolved_settings
    app.state.store = store
    app.state.supervisor = supervisor

    def get_store() -> SQLiteStore:
        return app.state.store

    def get_supervisor() -> SupervisorAgent:
        return app.state.supervisor

    def trace_id(request: Request) -> str:
        return getattr(request.state, "trace_id", "-")

    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    async def index() -> str:
        index_path = Path(__file__).parent / "static" / "index.html"
        return index_path.read_text(encoding="utf-8")

    @app.get("/health", response_model=HealthResponse)
    async def health() -> HealthResponse:
        provider_mode = "openai" if resolved_settings.is_openai_configured else "local_stub"
        return HealthResponse(
            status="ok",
            app=resolved_settings.app_name,
            env=resolved_settings.env,
            storage="sqlite",
            provider_mode=provider_mode,
        )

    @app.post("/chat/text", response_model=ChatResponse)
    async def chat_text(
        request: ChatRequest,
        request_obj: Request,
        supervisor_agent: SupervisorAgent = Depends(get_supervisor),
    ) -> ChatResponse:
        return await supervisor_agent.handle_chat(request, trace_id(request_obj))

    @app.post("/tools/time", response_model=TimeToolResponse)
    async def time_tool(request_obj: Request) -> TimeToolResponse:
        iso_datetime, tz = get_current_datetime(resolved_settings)
        store.add_audit_log(
            "tool.called",
            {"tool": "get_current_datetime", "timezone": tz},
            user_id=None,
            trace_id=trace_id(request_obj),
        )
        return TimeToolResponse(iso_datetime=iso_datetime, timezone=tz, trace_id=trace_id(request_obj))

    @app.post("/memory/add", response_model=MemoryCreateResponse)
    async def add_memory(
        request: MemoryCreateRequest,
        request_obj: Request,
        memory_store: SQLiteStore = Depends(get_store),
    ) -> MemoryCreateResponse:
        memory = memory_store.add_memory(request, trace_id=trace_id(request_obj))
        return MemoryCreateResponse(memory=memory, trace_id=trace_id(request_obj))

    @app.post("/memory/search", response_model=MemorySearchResponse)
    async def search_memory(
        request: MemorySearchRequest,
        request_obj: Request,
        memory_store: SQLiteStore = Depends(get_store),
    ) -> MemorySearchResponse:
        results = memory_store.search_memory(request.user_id, request.query, request.limit)
        return MemorySearchResponse(results=results, trace_id=trace_id(request_obj))

    @app.post("/research", response_model=ResearchResponse)
    async def research(
        request: ResearchRequest,
        request_obj: Request,
        supervisor_agent: SupervisorAgent = Depends(get_supervisor),
    ) -> ResearchResponse:
        result = await supervisor_agent.research_service.research(request, trace_id=trace_id(request_obj))
        store.add_audit_log(
            "research.completed",
            {"provider": result.provider, "source_count": len(result.sources), "query": result.query},
            request.user_id,
            trace_id(request_obj),
        )
        return result

    @app.post("/approvals/request", response_model=ApprovalResponse)
    async def request_approval(
        request: ApprovalRequest,
        request_obj: Request,
        memory_store: SQLiteStore = Depends(get_store),
    ) -> ApprovalResponse:
        return memory_store.create_approval(request, trace_id=trace_id(request_obj))

    return app


app = create_app()
