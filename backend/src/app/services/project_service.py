from __future__ import annotations

from collections.abc import Iterable

from app.domain.models import Character, Project
from app.repositories.project_repository import ProjectRepository


class ProjectService:
    def __init__(self, project_repository: ProjectRepository) -> None:
        self._project_repository = project_repository

    def list_projects(self) -> Iterable[Project]:
        return self._project_repository.list_projects()

    def create_project(self, name: str, description: str) -> Project:
        return self._project_repository.create_project(name=name, description=description)

    def list_characters(self, project_id: str) -> list[Character]:
        project = self._project_repository.get_project(project_id)
        if project is None:
            raise ValueError("Project not found")
        return project.characters
