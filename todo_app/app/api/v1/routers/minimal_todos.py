from fastapi import APIRouter, HTTPException, Query, Depends, Response, status
from typing import List, Optional
from todo_app.app.api.v1 import schemas
from todo_app.services.project_manager import ProjectManager
from todo_app.services.task_manager import TaskManager

# Use a router prefix for projects (top-level `/api/v1` is applied by the parent router)
router = APIRouter(prefix="/projects", tags=["minimal-todos"])


def get_project_service() -> ProjectManager:
    return ProjectManager()


def get_task_service() -> TaskManager:
    return TaskManager(project_manager=get_project_service())


@router.get("", response_model=List[schemas.ProjectRead])
def get_lists(q: Optional[str] = Query(None), limit: int = 10, offset: int = 0, service: ProjectManager = Depends(get_project_service)):
    projects = service.list_projects()
    # Pagination (in-memory for the example)
    return projects[offset: offset + limit]


@router.post("", response_model=schemas.ProjectRead, status_code=status.HTTP_201_CREATED)
def create_list(body: schemas.ProjectCreate, response: Response, service: ProjectManager = Depends(get_project_service)):
    project = service.create_project(body.name, body.description)
    response.headers["Location"] = f"/projects/{project.id}"
    return project


@router.get("/{project_id}", response_model=schemas.ProjectRead)
def get_list(project_id: int, service: ProjectManager = Depends(get_project_service)):
    project = service.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.get("/{project_id}/tasks", response_model=List[schemas.TaskRead])
def get_tasks(project_id: int, q: Optional[str] = Query(None), limit: int = 10, offset: int = 0, service: TaskManager = Depends(get_task_service)):
    tasks = service.list_tasks(project_id)
    return tasks[offset: offset + limit]


@router.post("/{project_id}/tasks", response_model=schemas.TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(project_id: int, body: schemas.TaskCreate, response: Response, service: TaskManager = Depends(get_task_service)):
    due_date = body.due_date.strftime('%Y-%m-%d') if body.due_date else None
    task = service.create_task(project_id, body.title, due_date, body.description, done=body.done)
    response.headers["Location"] = f"/projects/{project_id}/tasks/{task.id}"
    return task


@router.get("/{project_id}/tasks/{task_id}", response_model=schemas.TaskRead)
def get_task(project_id: int, task_id: int, service: TaskManager = Depends(get_task_service)):
    task = service.get_task(project_id, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/{project_id}/tasks/{task_id}", response_model=schemas.TaskRead)
def patch_task(project_id: int, task_id: int, body: schemas.TaskUpdate, service: TaskManager = Depends(get_task_service)):
    due_date = body.due_date.strftime('%Y-%m-%d') if body.due_date else None
    task = service.edit_task(project_id, task_id, body.title, body.description, status=None, due_date=due_date, done=body.done)
    return task


@router.delete("/{project_id}/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(project_id: int, task_id: int, service: TaskManager = Depends(get_task_service)):
    service.delete_task(project_id, task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/tasks/autoclose", status_code=status.HTTP_200_OK)
def autoclose(service: TaskManager = Depends(get_task_service)):
    closed = service.auto_close_overdue()
    return {"closed": closed}
