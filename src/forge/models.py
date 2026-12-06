"""Domain models and state transitions."""
from datetime import datetime, timezone
from enum import StrEnum
from uuid import uuid4
from pydantic import BaseModel, Field


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class RunStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    WAITING = "waiting"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"


class TaskRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=20_000)
    schedule: str | None = None
    recurring: bool = False
    max_steps: int | None = Field(default=None, ge=1, le=200)


class RunRecord(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    prompt: str
    status: RunStatus = RunStatus.QUEUED
    created_at: datetime = Field(default_factory=utcnow)
    updated_at: datetime = Field(default_factory=utcnow)
    step_count: int = 0
    summary: str = ""
    error: str | None = None


class StepResult(BaseModel):
    text: str
    conversation_id: str | None = None
    usage_exhausted: bool = False
    requires_auth: bool = False
    blocked: bool = False


class Decision(BaseModel):
    action: str
    reason: str
    next_prompt: str | None = None
    complete: bool = False
    paused: bool = False
