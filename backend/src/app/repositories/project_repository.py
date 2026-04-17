from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable
from uuid import uuid4

from app.domain.models import Character, Project


class ProjectRepository(ABC):
    @abstractmethod
    def list_projects(self) -> Iterable[Project]:
        raise NotImplementedError

    @abstractmethod
    def create_project(self, name: str, description: str) -> Project:
        raise NotImplementedError

    @abstractmethod
    def get_project(self, project_id: str) -> Project | None:
        raise NotImplementedError


class InMemoryProjectRepository(ProjectRepository):
    def __init__(self) -> None:
        demo_project = Project(
            id=str(uuid4()),
            name="Prototype Narrative Pack",
            description="Default local project used for the thin-slice upload flow.",
            characters=[
                Character(id=str(uuid4()), name="Mara Voss", role="Squad leader"),
                Character(id=str(uuid4()), name="Ion", role="Field mechanic"),
            ],
        )
        self._projects: dict[str, Project] = {demo_project.id: demo_project}

    def list_projects(self) -> Iterable[Project]:
        return self._projects.values()

    def create_project(self, name: str, description: str) -> Project:
        project = Project(id=str(uuid4()), name=name, description=description)
        self._projects[project.id] = project
        return project

    def get_project(self, project_id: str) -> Project | None:
        return self._projects.get(project_id)
