from fastapi import APIRouter, HTTPException, Query, Path, Depends, Response, status
from typing import List, Optional
from todo_app.app.api.v1 import schemas
from todo_app.services.project_manager import ProjectManager
from todo_app.exceptions.service_exceptions import ValidationError, DuplicateEntityError, LimitExceededError
from todo_app.exceptions.repository_exceptions import NotFoundError, RepositoryError

router = APIRouter(prefix="/projects", tags=["projects"])


def get_project_service() -> ProjectManager:
    return ProjectManager()


@router.post("", response_model=schemas.ProjectRead, status_code=status.HTTP_201_CREATED,
    summary="Create a new project",
    description="Create a new project with the provided name and optional description. Returns the created project with its ID and timestamps.",
    responses={
        201: {"description": "Project successfully created", "model": schemas.ProjectRead},
        400: {"description": "Invalid input (validation error)"},
        409: {"description": "Project name already exists"},
        500: {"description": "Internal server error"}
    }
)
def create_project(body: schemas.ProjectCreate, service: ProjectManager = Depends(get_project_service), response: Response = None):
    try:
        project = service.create_project(body.name, body.description)
        # Include Location header as best practice
        response.headers["Location"] = f"/projects/{project.id}"
        return schemas.ProjectRead.from_orm(project)
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=e.message)
    except DuplicateEntityError as e:
        raise HTTPException(status_code=409, detail=e.message)
    except LimitExceededError as e:
        raise HTTPException(status_code=400, detail=e.message)
    except RepositoryError as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("", response_model=List[schemas.ProjectRead],
    summary="List all projects",
    description="Retrieve a list of all projects with optional search filtering and pagination. Results include basic project info and task count.",
    responses={
        200: {"description": "List of projects", "model": List[schemas.ProjectRead]},
        500: {"description": "Internal server error"}
    }
)
def list_projects(
    q: Optional[str] = Query(None, description="Search text to filter projects by name or description"),
    limit: int = Query(10, ge=1, le=100, description="Maximum number of projects to return (1-100)"),
    offset: int = Query(0, ge=0, description="Number of projects to skip for pagination"),
    include_tasks: bool = Query(False, description="Include task count for each project"),
    service: ProjectManager = Depends(get_project_service)
):
    projects = service.list_projects()
    # Apply simple filtering and pagination as a sample; production code should push to DB
    if q:
        projects = [p for p in projects if q.lower() in (p.name.lower() or "") or q.lower() in (p.description.lower() if p.description else "")]
    total = len(projects)
    projects = projects[offset: offset + limit]
    return projects


@router.get("/{project_id}", response_model=schemas.ProjectRead,
    summary="Get project by ID",
    description="Retrieve a specific project by its ID, including all metadata and task count.",
    responses={
        200: {"description": "Project found", "model": schemas.ProjectRead},
        404: {"description": "Project not found"},
        500: {"description": "Internal server error"}
    }
)
def get_project(project_id: int = Path(..., gt=0, description="The unique project identifier"), service: ProjectManager = Depends(get_project_service)):
    project = service.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail=f"Project with id {project_id} not found")
    return project


@router.patch("/{project_id}", response_model=schemas.ProjectRead,
    summary="Update a project",
    description="Update a project's name and/or description. Only provided fields will be updated.",
    responses={
        200: {"description": "Project successfully updated", "model": schemas.ProjectRead},
        400: {"description": "Invalid input or validation error"},
        404: {"description": "Project not found"},
        500: {"description": "Internal server error"}
    }
)
def update_project(project_id: int = Path(..., gt=0, description="The unique project identifier"), body: schemas.ProjectUpdate = None, service: ProjectManager = Depends(get_project_service)):
    try:
        project = service.edit_project(project_id, body.name, body.description)
        return project
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=e.message)
    except RepositoryError as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a project",
    description="Delete a project and all its associated tasks. This action cannot be undone.",
    responses={
        204: {"description": "Project successfully deleted"},
        404: {"description": "Project not found"},
        500: {"description": "Internal server error"}
    }
)
def delete_project(project_id: int = Path(..., gt=0, description="The unique project identifier"), service: ProjectManager = Depends(get_project_service)):
    try:
        service.delete_project(project_id)
    except ValidationError:
        # The service uses ValidationError for not-found; map to 404
        raise HTTPException(status_code=404, detail=f"Project with id {project_id} not found")
    except RepositoryError as e:
        raise HTTPException(status_code=500, detail=str(e))
