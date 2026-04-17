from __future__ import annotations

import asyncio

from app.domain.models import JobStatus
from app.main import create_app
from app.controllers.dtos import CreateProjectRequest
from app.controllers.projects_controller import ProjectsController
from app.services.container import create_container


def test_app_registers_bootstrap_routes_and_controller_dtos() -> None:
    app = create_app()
    route_paths = {route.path for route in app.routes}
    assert "/projects" in route_paths
    assert "/projects/{project_id}/characters" in route_paths
    assert "/projects/{project_id}/upload" in route_paths
    assert "/jobs/{job_id}/sse" in route_paths

    container = create_container()
    controller = ProjectsController(project_service=container.project_service)
    projects = controller.list_projects()
    assert projects
    assert {"id", "name", "description", "created_at"} <= set(projects[0].model_dump())

    created = controller.create_project(CreateProjectRequest(name="New Project", description="Thin slice")).model_dump()
    assert created["name"] == "New Project"
    assert "characters" not in created


def test_job_service_streams_terminal_updates_for_uploads() -> None:
    container = create_container()
    project_id = next(iter(container.project_service.list_projects())).id

    async def main() -> list[dict[str, object]]:
        job = await container.job_service.start_upload(project_id, "scene.txt")
        container.job_service.run_upload_in_background(job.id, "scene.txt", b"Mara\nIon\nCaptain Reyes\nScout Vale\n")
        payloads: list[dict[str, object]] = []
        async for update in container.job_service.stream_updates(job.id):
            payloads.append(
                {
                    "status": update.status.value,
                    "character_count": update.character_count,
                }
            )
        return payloads

    payloads = asyncio.run(main())
    assert payloads
    assert payloads[0]["status"] == JobStatus.PENDING.value
    assert payloads[-1]["status"] == JobStatus.COMPLETE.value
    assert payloads[-1]["character_count"] >= 1
