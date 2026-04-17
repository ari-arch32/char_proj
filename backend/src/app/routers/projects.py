from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, UploadFile

from app.controllers.dtos import CharacterResponse, CreateProjectRequest, ProjectResponse, UploadJobResponse
from app.controllers.jobs_controller import JobsController
from app.controllers.projects_controller import ProjectsController
from app.routers.dependencies import get_jobs_controller, get_projects_controller

router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("", response_model=list[ProjectResponse])
def list_projects(controller: ProjectsController = Depends(get_projects_controller)) -> list[ProjectResponse]:
    return controller.list_projects()


@router.post("", response_model=ProjectResponse, status_code=201)
def create_project(
    payload: CreateProjectRequest,
    controller: ProjectsController = Depends(get_projects_controller),
) -> ProjectResponse:
    return controller.create_project(payload)


@router.get("/{project_id}/characters", response_model=list[CharacterResponse])
def list_characters(
    project_id: str,
    controller: ProjectsController = Depends(get_projects_controller),
) -> list[CharacterResponse]:
    try:
        return controller.list_characters(project_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{project_id}/upload", response_model=UploadJobResponse)
async def upload_project_script(
    project_id: str,
    file: UploadFile,
    controller: JobsController = Depends(get_jobs_controller),
) -> UploadJobResponse:
    try:
        return await controller.upload_script(project_id, file)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
