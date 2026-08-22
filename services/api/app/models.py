from __future__ import annotations

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field


Sensitivity = Literal["public", "personal", "confidential", "secret"]
ApprovalStatus = Literal["pending", "approved", "denied"]


class HealthResponse(BaseModel):
    status: Literal["ok"]
    app: str
    env: str
    storage: str
    provider_mode: str


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)
    user_id: str = Field(default="local-user", min_length=1, max_length=128)
    session_id: str | None = Field(default=None, max_length=128)
    sensitivity: Sensitivity = "personal"
    metadata: dict[str, Any] = Field(default_factory=dict)


class ChatResponse(BaseModel):
    message: str
    trace_id: str
    model_route: str
    tool_calls: list[str] = Field(default_factory=list)
    requires_approval: bool = False
    approval_id: UUID | None = None
    confidence: float = Field(default=0.8, ge=0, le=1)
    sources: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class TimeToolResponse(BaseModel):
    iso_datetime: str
    timezone: str
    trace_id: str


class MemoryCreateRequest(BaseModel):
    user_id: str = Field(default="local-user", min_length=1, max_length=128)
    memory_type: str = Field(default="semantic", min_length=1, max_length=64)
    content: str = Field(min_length=1, max_length=4000)
    sensitivity: Sensitivity = "personal"
    source: str | None = Field(default=None, max_length=256)
    confidence: float = Field(default=1.0, ge=0, le=1)


class MemoryRecord(BaseModel):
    id: UUID
    user_id: str
    memory_type: str
    content: str
    sensitivity: Sensitivity
    source: str | None
    confidence: float
    created_at: datetime
    semantic_score: float | None = Field(default=None, ge=-1, le=2)


class MemoryCreateResponse(BaseModel):
    memory: MemoryRecord
    trace_id: str


class MemorySearchRequest(BaseModel):
    user_id: str = Field(default="local-user", min_length=1, max_length=128)
    query: str = Field(min_length=1, max_length=1000)
    limit: int = Field(default=5, ge=1, le=25)


class MemorySearchResponse(BaseModel):
    results: list[MemoryRecord]
    trace_id: str


class ResearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=1200)
    user_id: str = Field(default="local-user", min_length=1, max_length=128)
    max_sources: int = Field(default=4, ge=1, le=8)


class ResearchSource(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    url: str = Field(min_length=1, max_length=2000)
    snippet: str = Field(default="", max_length=2000)


class ResearchResponse(BaseModel):
    query: str
    summary: str
    sources: list[ResearchSource]
    provider: str
    confidence: float = Field(ge=0, le=1)
    trace_id: str
    warnings: list[str] = Field(default_factory=list)


class ApprovalRequest(BaseModel):
    user_id: str = Field(default="local-user", min_length=1, max_length=128)
    action_type: str = Field(min_length=1, max_length=128)
    action_payload: dict[str, Any] = Field(default_factory=dict)
    risk_level: Literal["low", "medium", "high", "critical"] = "high"
    reason: str = Field(default="Risky action requires human approval", max_length=512)


class ApprovalResponse(BaseModel):
    id: UUID
    user_id: str
    action_type: str
    status: ApprovalStatus
    requires_approval: bool
    reason: str
    trace_id: str
