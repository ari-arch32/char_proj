from __future__ import annotations

from app.controllers.dtos import CharacterResponse, CreateProjectRequest, ProjectResponse
from app.services.project_service import ProjectService


class ProjectsController:
    def __init__(self, project_service: ProjectService) -> None:
        self._project_service = project_service

    def list_projects(self) -> list[ProjectResponse]:
        return [
            ProjectResponse(
                id=project.id,
                name=project.name,
                description=project.description,
                created_at=project.created_at,
            )
            for project in self._project_service.list_projects()
        ]

    def create_project(self, payload: CreateProjectRequest) -> ProjectResponse:
        project = self._project_service.create_project(name=payload.name, description=payload.description)
        return ProjectResponse(
            id=project.id,
            name=project.name,
            description=project.description,
            created_at=project.created_at,
        )

    def list_characters(self, project_id: str) -> list[CharacterResponse]:
        return [
            CharacterResponse(id=character.id, name=character.name, role=character.role)
            for character in self._project_service.list_characters(project_id)
        ]
