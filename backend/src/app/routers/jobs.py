from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse

from app.controllers.jobs_controller import JobsController
from app.routers.dependencies import get_container, get_jobs_controller
from app.services.container import ServiceContainer
from app.utils.sse import encode_sse

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.get("/{job_id}/sse")
async def stream_job_status(
    job_id: str,
    controller: JobsController = Depends(get_jobs_controller),
    container: ServiceContainer = Depends(get_container),
) -> StreamingResponse:
    try:
        stream = container.job_service.stream_updates(job_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    async def event_stream():
        async for update in stream:
            payload = controller.to_job_event_response(update).model_dump()
            yield encode_sse(payload, event="job_update")

    return StreamingResponse(event_stream(), media_type="text/event-stream")
