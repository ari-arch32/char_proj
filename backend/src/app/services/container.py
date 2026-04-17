from __future__ import annotations

from dataclasses import dataclass

from app.repositories.job_repository import InMemoryJobRepository
from app.repositories.project_repository import InMemoryProjectRepository
from app.services.job_service import JobService
from app.services.project_service import ProjectService


@dataclass(slots=True)
class ServiceContainer:
    project_service: ProjectService
    job_service: JobService


def create_container() -> ServiceContainer:
    project_repository = InMemoryProjectRepository()
    job_repository = InMemoryJobRepository()
    return ServiceContainer(
        project_service=ProjectService(project_repository=project_repository),
        job_service=JobService(
            job_repository=job_repository,
            project_repository=project_repository,
        ),
    )
