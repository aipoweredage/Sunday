from __future__ import annotations

from .config import Settings
from .models import ApprovalRequest, ChatRequest, ChatResponse, MemoryCreateRequest, ResearchRequest
from .providers import LocalStubProvider, OpenAIResponsesProvider
from .research import WebResearchService, is_research_query
from .security import assess_action_risk, extract_memory_candidate, is_time_query, reject_secret_memory
from .storage import SQLiteStore
from .tools import get_current_datetime


class SupervisorAgent:
    """Day 1 central supervisor.

    The supervisor owns routing, memory policy, safe tool execution, approval gates,
    and provider fallback. Specialist agents will be added behind this interface.
    """

    def __init__(self, settings: Settings, store: SQLiteStore):
        self.settings = settings
        self.store = store
        self.local_provider = LocalStubProvider()
        self.openai_provider = OpenAIResponsesProvider(settings)
        self.research_service = WebResearchService(settings)

    async def handle_chat(self, request: ChatRequest, trace_id: str) -> ChatResponse:
        risk = assess_action_risk(request.message)
        if risk.requires_approval and self.settings.require_confirmation:
            approval = self.store.create_approval(
                ApprovalRequest(
                    user_id=request.user_id,
                    action_type="chat.requested_risky_action",
                    action_payload={"message": request.message, "matched_policy": risk.matched_policy},
                    risk_level="high",
                    reason=risk.reason,
                ),
                trace_id=trace_id,
            )
            return ChatResponse(
                message=(
                    "I need your confirmation before taking that action. "
                    "I have created a pending approval request instead of executing anything."
                ),
                trace_id=trace_id,
                model_route="approval_required",
                requires_approval=True,
                approval_id=approval.id,
                confidence=0.95,
                warnings=[risk.reason],
            )

        memory_candidate = extract_memory_candidate(request.message)
        if memory_candidate:
            warning = reject_secret_memory(memory_candidate)
            if warning:
                return ChatResponse(
                    message=warning,
                    trace_id=trace_id,
                    model_route="memory_policy_denied",
                    confidence=0.94,
                    warnings=[warning],
                )
            memory = self.store.add_memory(
                MemoryCreateRequest(
                    user_id=request.user_id,
                    memory_type="semantic",
                    content=memory_candidate,
                    sensitivity=request.sensitivity,
                    source="chat.remember",
                    confidence=0.9,
                ),
                trace_id=trace_id,
            )
            return ChatResponse(
                message=f"Noted. I saved that memory: {memory.content}",
                trace_id=trace_id,
                model_route="memory.write",
                tool_calls=["memory.add"],
                confidence=0.9,
            )

        if is_time_query(request.message):
            iso_datetime, tz = get_current_datetime(self.settings)
            self.store.add_audit_log(
                "tool.called",
                {"tool": "get_current_datetime", "timezone": tz},
                request.user_id,
                trace_id,
            )
            return ChatResponse(
                message=f"The current date and time is {iso_datetime} ({tz}).",
                trace_id=trace_id,
                model_route="tool_only",
                tool_calls=["get_current_datetime"],
                confidence=0.99,
            )

        if is_research_query(request.message):
            research = await self.research_service.research(
                ResearchRequest(query=request.message, user_id=request.user_id, max_sources=4),
                trace_id=trace_id,
            )
            self.store.add_audit_log(
                "research.completed",
                {"provider": research.provider, "source_count": len(research.sources), "query": research.query},
                request.user_id,
                trace_id,
            )
            source_lines = "\n".join(
                f"[{index}] {source.title} — {source.url}"
                for index, source in enumerate(research.sources, start=1)
            )
            message = research.summary
            if source_lines:
                message = f"{message}\n\nSources:\n{source_lines}"
            return ChatResponse(
                message=message,
                trace_id=trace_id,
                model_route=f"research.{research.provider}",
                tool_calls=["web_research"],
                confidence=research.confidence,
                sources=[source.url for source in research.sources],
                warnings=research.warnings,
            )

        memories = self.store.search_memory(request.user_id, request.message, limit=5)
        provider = self.openai_provider if self.settings.is_openai_configured else self.local_provider
        result = await provider.generate(request.message, memories)
        self.store.add_audit_log(
            "chat.responded",
            {"route": result.route, "memory_hits": len(memories)},
            request.user_id,
            trace_id,
        )
        return ChatResponse(
            message=result.text,
            trace_id=trace_id,
            model_route=result.route,
            confidence=result.confidence,
            warnings=result.warnings,
        )
