from __future__ import annotations

from fastapi import UploadFile

from app.controllers.dtos import JobEventResponse, UploadJobResponse
from app.domain.models import JobUpdate
from app.services.job_service import JobService


class JobsController:
    def __init__(self, job_service: JobService) -> None:
        self._job_service = job_service

    async def upload_script(
        self,
        project_id: str,
        upload: UploadFile,
    ) -> UploadJobResponse:
        content = await upload.read()
        filename = upload.filename or "script.txt"
        job = await self._job_service.start_upload(
            project_id=project_id,
            filename=filename,
        )
        self._job_service.run_upload_in_background(job.id, filename, content)
        return UploadJobResponse(job_id=job.id)

    @staticmethod
    def to_job_event_response(update: JobUpdate) -> JobEventResponse:
        return JobEventResponse(
            job_id=update.job_id,
            status=update.status.value,
            message=update.message,
            character_count=update.character_count,
            error=update.error,
        )
