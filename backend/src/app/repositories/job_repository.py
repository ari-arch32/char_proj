from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import uuid4

from app.domain.models import JobStatus, UploadJob, utc_now


class JobRepository(ABC):
    @abstractmethod
    def create(self, project_id: str, filename: str) -> UploadJob:
        raise NotImplementedError

    @abstractmethod
    def update(
        self,
        job_id: str,
        *,
        status: JobStatus,
        character_count: int | None = None,
        error: str | None = None,
    ) -> UploadJob | None:
        raise NotImplementedError

    @abstractmethod
    def get(self, job_id: str) -> UploadJob | None:
        raise NotImplementedError


class InMemoryJobRepository(JobRepository):
    def __init__(self) -> None:
        self._jobs: dict[str, UploadJob] = {}

    def create(self, project_id: str, filename: str) -> UploadJob:
        job = UploadJob(
            id=str(uuid4()),
            project_id=project_id,
            filename=filename,
            status=JobStatus.PENDING,
        )
        self._jobs[job.id] = job
        return job

    def update(
        self,
        job_id: str,
        *,
        status: JobStatus,
        character_count: int | None = None,
        error: str | None = None,
    ) -> UploadJob | None:
        job = self._jobs.get(job_id)
        if job is None:
            return None
        job.status = status
        if character_count is not None:
            job.character_count = character_count
        job.error = error
        job.updated_at = utc_now()
        return job

    def get(self, job_id: str) -> UploadJob | None:
        return self._jobs.get(job_id)
