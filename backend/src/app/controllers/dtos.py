from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class CreateProjectRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=500)


class CharacterResponse(BaseModel):
    id: str
    name: str
    role: str


class ProjectResponse(BaseModel):
    id: str
    name: str
    description: str
    created_at: datetime


class ProjectWithCharactersResponse(ProjectResponse):
    characters: list[CharacterResponse]


class UploadJobResponse(BaseModel):
    job_id: str


class JobEventResponse(BaseModel):
    job_id: str
    status: str
    message: str
    character_count: int = 0
    error: str | None = None
