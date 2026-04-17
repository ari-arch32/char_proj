from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum


def utc_now() -> datetime:
    return datetime.now(tz=UTC)


class JobStatus(StrEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETE = "complete"
    FAILED = "failed"


@dataclass(slots=True)
class Character:
    id: str
    name: str
    role: str


@dataclass(slots=True)
class Project:
    id: str
    name: str
    description: str
    characters: list[Character] = field(default_factory=list)
    created_at: datetime = field(default_factory=utc_now)


@dataclass(slots=True)
class UploadJob:
    id: str
    project_id: str
    filename: str
    status: JobStatus
    character_count: int = 0
    error: str | None = None
    created_at: datetime = field(default_factory=utc_now)
    updated_at: datetime = field(default_factory=utc_now)


@dataclass(slots=True)
class JobUpdate:
    job_id: str
    status: JobStatus
    message: str
    character_count: int = 0
    error: str | None = None
