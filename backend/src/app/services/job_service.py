from __future__ import annotations

import asyncio
from pathlib import Path
from threading import Thread
from time import sleep

from app.domain.models import JobStatus, JobUpdate, UploadJob
from app.repositories.job_repository import JobRepository
from app.repositories.project_repository import ProjectRepository


class JobService:
    def __init__(
        self,
        job_repository: JobRepository,
        project_repository: ProjectRepository,
    ) -> None:
        self._job_repository = job_repository
        self._project_repository = project_repository

    async def start_upload(self, project_id: str, filename: str) -> UploadJob:
        project = self._project_repository.get_project(project_id)
        if project is None:
            raise ValueError("Project not found")
        return self._job_repository.create(project_id=project_id, filename=filename)

    def run_upload_in_background(self, job_id: str, filename: str, content: bytes) -> None:
        Thread(target=self._process_upload_sync, args=(job_id, filename, content), daemon=True).start()

    def _process_upload_sync(self, job_id: str, filename: str, content: bytes) -> None:
        sleep(0.05)
        self._job_repository.update(job_id, status=JobStatus.PROCESSING)
        sleep(0.05)

        suffix = Path(filename).suffix.lower()
        if suffix != ".txt":
            self._job_repository.update(
                job_id,
                status=JobStatus.FAILED,
                error="Only .txt uploads are supported in the local thin slice.",
            )
            return

        decoded = content.decode("utf-8", errors="ignore")
        character_count = max(1, min(8, sum(1 for line in decoded.splitlines() if line.strip()) // 2 or 1))
        self._job_repository.update(
            job_id,
            status=JobStatus.COMPLETE,
            character_count=character_count,
        )

    async def stream_updates(self, job_id: str):
        job = self._job_repository.get(job_id)
        if job is None:
            raise ValueError("Job not found")
        seen_status: JobStatus | None = None
        while True:
            current = self._job_repository.get(job_id)
            if current is None:
                raise ValueError("Job not found")
            if current.status != seen_status:
                yield JobUpdate(
                    job_id=current.id,
                    status=current.status,
                    message=self._message_for_status(current.status),
                    character_count=current.character_count,
                    error=current.error,
                )
                seen_status = current.status
            if current.status in {JobStatus.COMPLETE, JobStatus.FAILED}:
                break
            await asyncio.sleep(0.05)

    @staticmethod
    def _message_for_status(status: JobStatus) -> str:
        messages = {
            JobStatus.PENDING: "Upload accepted.",
            JobStatus.PROCESSING: "Processing script text.",
            JobStatus.COMPLETE: "Upload processed successfully.",
            JobStatus.FAILED: "Upload failed.",
        }
        return messages[status]
