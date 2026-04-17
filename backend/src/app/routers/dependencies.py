from __future__ import annotations

from fastapi import Request

from app.controllers.jobs_controller import JobsController
from app.controllers.projects_controller import ProjectsController
from app.services.container import ServiceContainer


def get_container(request: Request) -> ServiceContainer:
    return request.app.state.container


def get_projects_controller(request: Request) -> ProjectsController:
    container = get_container(request)
    return ProjectsController(project_service=container.project_service)


def get_jobs_controller(request: Request) -> JobsController:
    container = get_container(request)
    return JobsController(job_service=container.job_service)
