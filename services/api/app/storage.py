from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator
from uuid import UUID, uuid4

from .config import Settings
from .models import ApprovalRequest, ApprovalResponse, MemoryCreateRequest, MemoryRecord


class SQLiteStore:
    """Small durable store for STARK X V0.1.

    This is intentionally simple and dependency-light. It provides a stable interface that
    can be replaced by Postgres + pgvector without changing API route code.
    """

    def __init__(self, settings: Settings):
        self.settings = settings
        self.path = settings.sqlite_path
        if self.path != Path(":memory:"):
            self.path.parent.mkdir(parents=True, exist_ok=True)
        self.ensure_schema()

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self.path), detect_types=sqlite3.PARSE_DECLTYPES)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def ensure_schema(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS memories (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    memory_type TEXT NOT NULL,
                    content TEXT NOT NULL,
                    sensitivity TEXT NOT NULL DEFAULT 'personal',
                    source TEXT,
                    confidence REAL DEFAULT 1.0,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    deleted_at TEXT
                );

                CREATE INDEX IF NOT EXISTS idx_memories_user ON memories(user_id);
                CREATE INDEX IF NOT EXISTS idx_memories_content ON memories(content);

                CREATE TABLE IF NOT EXISTS approvals (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    action_type TEXT NOT NULL,
                    action_payload TEXT NOT NULL,
                    risk_level TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending',
                    created_at TEXT NOT NULL,
                    decided_at TEXT
                );

                CREATE TABLE IF NOT EXISTS audit_logs (
                    id TEXT PRIMARY KEY,
                    user_id TEXT,
                    event_type TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    trace_id TEXT,
                    created_at TEXT NOT NULL
                );
                """
            )

    def add_audit_log(
        self,
        event_type: str,
        payload: dict[str, Any],
        user_id: str | None,
        trace_id: str,
    ) -> UUID:
        audit_id = uuid4()
        now = datetime.now(timezone.utc).isoformat()
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO audit_logs (id, user_id, event_type, payload, trace_id, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (str(audit_id), user_id, event_type, json.dumps(payload, sort_keys=True), trace_id, now),
            )
        return audit_id

    def add_memory(self, request: MemoryCreateRequest, trace_id: str) -> MemoryRecord:
        memory_id = uuid4()
        now = datetime.now(timezone.utc).isoformat()
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO memories
                    (id, user_id, memory_type, content, sensitivity, source, confidence, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    str(memory_id),
                    request.user_id,
                    request.memory_type,
                    request.content,
                    request.sensitivity,
                    request.source,
                    request.confidence,
                    now,
                    now,
                ),
            )
        self.add_audit_log(
            "memory.added",
            {"memory_id": str(memory_id), "memory_type": request.memory_type, "sensitivity": request.sensitivity},
            request.user_id,
            trace_id,
        )
        return MemoryRecord(
            id=memory_id,
            user_id=request.user_id,
            memory_type=request.memory_type,
            content=request.content,
            sensitivity=request.sensitivity,
            source=request.source,
            confidence=request.confidence,
            created_at=datetime.fromisoformat(now),
        )

    def search_memory(self, user_id: str, query: str, limit: int) -> list[MemoryRecord]:
        like_query = f"%{query.lower()}%"
        with self.connect() as conn:
            rows = conn.execute(
                """
                SELECT id, user_id, memory_type, content, sensitivity, source, confidence, created_at
                FROM memories
                WHERE user_id = ?
                  AND deleted_at IS NULL
                  AND lower(content) LIKE ?
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (user_id, like_query, limit),
            ).fetchall()
        return [
            MemoryRecord(
                id=UUID(row["id"]),
                user_id=row["user_id"],
                memory_type=row["memory_type"],
                content=row["content"],
                sensitivity=row["sensitivity"],
                source=row["source"],
                confidence=float(row["confidence"]),
                created_at=datetime.fromisoformat(row["created_at"]),
            )
            for row in rows
        ]

    def create_approval(self, request: ApprovalRequest, trace_id: str) -> ApprovalResponse:
        approval_id = uuid4()
        now = datetime.now(timezone.utc).isoformat()
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO approvals
                    (id, user_id, action_type, action_payload, risk_level, reason, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, 'pending', ?)
                """,
                (
                    str(approval_id),
                    request.user_id,
                    request.action_type,
                    json.dumps(request.action_payload, sort_keys=True),
                    request.risk_level,
                    request.reason,
                    now,
                ),
            )
        self.add_audit_log(
            "approval.requested",
            {"approval_id": str(approval_id), "action_type": request.action_type, "risk_level": request.risk_level},
            request.user_id,
            trace_id,
        )
        return ApprovalResponse(
            id=approval_id,
            user_id=request.user_id,
            action_type=request.action_type,
            status="pending",
            requires_approval=True,
            reason=request.reason,
            trace_id=trace_id,
        )
