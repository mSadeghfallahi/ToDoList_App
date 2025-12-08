from fastapi import APIRouter, HTTPException, Query, Path, Depends, Response, status
from typing import List, Optional
from datetime import datetime
from todo_app.app.api.v1 import schemas
from todo_app.services.task_manager import TaskManager
from todo_app.services.project_manager import ProjectManager
from todo_app.exceptions.service_exceptions import ValidationError
from todo_app.exceptions.repository_exceptions import NotFoundError, RepositoryError

router = APIRouter(prefix="/projects", tags=["tasks"])


def get_task_service() -> TaskManager:
    return TaskManager(project_manager=ProjectManager())


@router.post("/{project_id}/tasks", response_model=schemas.TaskRead, status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
    description="Create a new task within a project. Returns the created task with ID, timestamps, and all metadata.",
    responses={
        201: {"description": "Task successfully created", "model": schemas.TaskRead},
        400: {"description": "Invalid input or validation error"},
        500: {"description": "Internal server error"}
    }
)
def create_task(project_id: int = Path(..., gt=0, description="The unique project identifier"), body: schemas.TaskCreate = None, service: TaskManager = Depends(get_task_service), response: Response = None):
    try:
        # TaskManager expects due_date string; convert if provided
        due_date = body.due_date.strftime('%Y-%m-%d') if body.due_date else None
        task = service.create_task(project_id, body.title, due_date, body.description, done=body.done)
        response.headers["Location"] = f"/projects/{project_id}/tasks/{task.id}"
        return task
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=e.message)
    except RepositoryError as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{project_id}/tasks", response_model=List[schemas.TaskRead],
    summary="List project tasks",
    description="Retrieve a list of tasks for a project with optional search, filtering by status, date range, sorting, and pagination.",
    responses={
        200: {"description": "List of tasks", "model": List[schemas.TaskRead]},
        400: {"description": "Invalid filter parameters"},
        500: {"description": "Internal server error"}
    }
)
def list_tasks(
    project_id: int = Path(..., gt=0, description="The unique project identifier"),
    q: Optional[str] = Query(None, description="Search query to filter tasks by title or description"),
    status: Optional[schemas.TaskStatus] = Query(None, description="Filter tasks by status (to-do, in-progress, done, cancelled)"),
    due_before: Optional[datetime] = Query(None, description="Filter tasks with due date before this datetime"),
    due_after: Optional[datetime] = Query(None, description="Filter tasks with due date after this datetime"),
    limit: int = Query(10, ge=1, le=100, description="Maximum number of tasks to return (1-100)"),
    offset: int = Query(0, ge=0, description="Number of tasks to skip for pagination"),
    sort: Optional[str] = Query("created_at", description="Sort by field: created_at or deadline"),
    service: TaskManager = Depends(get_task_service)
):
    try:
        tasks = service.list_tasks(project_id)
        # Filters (in-memory). Move to service/db for scale.
        if q:
            tasks = [t for t in tasks if q.lower() in (t.title.lower() or "") or q.lower() in (t.description.lower() if t.description else "")]
        if status:
            tasks = [t for t in tasks if (t.done and status.value == "done") or (not t.done and status.value != "done")]
        if due_before:
            tasks = [t for t in tasks if t.due_date and t.due_date <= due_before]
        if due_after:
            tasks = [t for t in tasks if t.due_date and t.due_date >= due_after]
        # Simple sorting
        if sort == "created_at":
            tasks.sort(key=lambda t: t.created_at)
        elif sort == "deadline":
            tasks.sort(key=lambda t: (t.deadline or datetime.max))
        total = len(tasks)
        return tasks[offset: offset + limit]
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=e.message)
    except RepositoryError as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{project_id}/tasks/{task_id}", response_model=schemas.TaskRead,
    summary="Get task by ID",
    description="Retrieve a specific task within a project by its ID, including all metadata and timestamps.",
    responses={
        200: {"description": "Task found", "model": schemas.TaskRead},
        404: {"description": "Task or project not found"},
        500: {"description": "Internal server error"}
    }
)
def get_task(project_id: int = Path(..., gt=0, description="The unique project identifier"), task_id: int = Path(..., gt=0, description="The unique task identifier"), service: TaskManager = Depends(get_task_service)):
    task = service.get_task(project_id, task_id)
    if not task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found in project {project_id}")
    return task


@router.patch("/{project_id}/tasks/{task_id}", response_model=schemas.TaskRead,
    summary="Update a task",
    description="Update a task's title, description, due date, and/or completion status. Only provided fields will be updated.",
    responses={
        200: {"description": "Task successfully updated", "model": schemas.TaskRead},
        400: {"description": "Invalid input or validation error"},
        404: {"description": "Task or project not found"},
        500: {"description": "Internal server error"}
    }
)
def update_task(project_id: int = Path(..., gt=0, description="The unique project identifier"), task_id: int = Path(..., gt=0, description="The unique task identifier"), body: schemas.TaskUpdate = None, service: TaskManager = Depends(get_task_service)):
    try:
        due_date = body.due_date.strftime('%Y-%m-%d') if body.due_date else None
        task = service.edit_task(project_id, task_id, body.title, body.description, status=None, due_date=due_date, done=body.done)
        return task
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=e.message)
    except RepositoryError as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{project_id}/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a task",
    description="Delete a specific task within a project. This action cannot be undone.",
    responses={
        204: {"description": "Task successfully deleted"},
        404: {"description": "Task or project not found"},
        500: {"description": "Internal server error"}
    }
)
def delete_task(project_id: int = Path(..., gt=0, description="The unique project identifier"), task_id: int = Path(..., gt=0, description="The unique task identifier"), service: TaskManager = Depends(get_task_service)):
    try:
        service.delete_task(project_id, task_id)
    except ValidationError:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found in project {project_id}")
    except RepositoryError as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/tasks/autoclose", status_code=200,
    summary="Auto-close overdue tasks",
    description="Trigger automatic closure of overdue tasks across all projects. Tasks past their due date with done=false will be marked as done. Intended for scheduled execution or administrative use.",
    responses={
        200: {"description": "Auto-close operation completed", "model": dict},
        500: {"description": "Internal server error"}
    }
)
def auto_close(service: TaskManager = Depends(get_task_service)):
    # Endpoint to trigger auto-close across all projects. In practice, use proper authentication or a scheduled job.
    closed = service.auto_close_overdue()
    return {"closed": closed}
