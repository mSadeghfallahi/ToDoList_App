from typing import Optional, List
from enum import Enum
from pydantic import BaseModel, Field, validator, ConfigDict
from datetime import timezone
from datetime import datetime


class TaskStatus(str, Enum):
    todo = "to-do"
    in_progress = "in-progress"
    done = "done"
    cancelled = "cancelled"


class Pagination(BaseModel):
    limit: int = Field(10, ge=1, le=100)
    offset: int = Field(0, ge=0)


class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, example="My Project", description="Project name (required)")
    description: Optional[str] = Field(None, max_length=1024, example="A project to organize my tasks", description="Optional project description")


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255, example="Updated Project Name", description="Project name to update")
    description: Optional[str] = Field(None, max_length=1024, example="Updated description", description="Project description to update")


class ProjectRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int = Field(..., example=1, description="Unique project identifier")
    name: str = Field(..., example="My Project", description="Project name")
    description: Optional[str] = Field(None, example="A project to organize my tasks", description="Project description")
    created_at: Optional[datetime] = Field(None, example="2025-01-15T10:30:00Z", description="Project creation timestamp")
    updated_at: Optional[datetime] = Field(None, example="2025-01-15T14:20:00Z", description="Project last update timestamp")
    task_count: Optional[int] = Field(0, example=5, description="Number of tasks in this project")


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255, example="Complete project report", description="Task title (required)")
    description: Optional[str] = Field(None, max_length=1024, example="Finalize Q1 reports", description="Detailed task description")
    due_date: Optional[datetime] = Field(None, example="2025-02-15T17:00:00Z", description="Task due date and time (optional)")
    done: Optional[bool] = Field(False, example=False, description="Task completion status (default: false)")

    @staticmethod
    def _ensure_tz(v: datetime) -> datetime:
        if v.tzinfo is None:
            return v.replace(tzinfo=timezone.utc)
        return v

    @staticmethod
    def _validate_due_date(v: Optional[datetime]) -> Optional[datetime]:
        # Allow None
        if v is None:
            return None
        # Accept naive datetimes by assuming UTC - optional
        if v.tzinfo is None:
            v = v.replace(tzinfo=timezone.utc)
        return v

    @validator("due_date")
    def due_date_must_be_valid(cls, v: Optional[datetime]):
        return cls._validate_due_date(v)

    @validator("title")
    def title_must_not_be_blank(cls, v: str) -> str:
        s = v.strip()
        if not s:
            raise ValueError("title must not be blank")
        return s


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255, example="Update project report", description="Task title to update")
    description: Optional[str] = Field(None, max_length=1024, example="Updated task details", description="Task description to update")
    due_date: Optional[datetime] = Field(None, example="2025-02-20T17:00:00Z", description="Task due date to update")
    done: Optional[bool] = Field(None, example=True, description="Task completion status to update")

    @validator("due_date")
    def due_date_must_be_valid(cls, v: Optional[datetime]):
        if v is None:
            return None
        if v.tzinfo is None:
            v = v.replace(tzinfo=timezone.utc)
        return v

    @validator("title")
    def title_must_not_be_blank(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        s = v.strip()
        if not s:
            raise ValueError("title must not be blank")
        return s


class TaskRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int = Field(..., example=1, description="Unique task identifier")
    title: str = Field(..., example="Complete project report", description="Task title")
    description: Optional[str] = Field(None, example="Finalize Q1 reports", description="Task description")
    done: bool = Field(..., example=False, description="Task completion status")
    due_date: Optional[datetime] = Field(None, example="2025-02-15T17:00:00Z", description="Task due date")
    project_id: int = Field(..., example=1, description="Associated project ID")
    created_at: Optional[datetime] = Field(None, example="2025-01-15T10:30:00Z", description="Task creation timestamp")
    updated_at: Optional[datetime] = Field(None, example="2025-01-15T14:20:00Z", description="Task last update timestamp")


# Alias for TaskRead as TaskOut for API user expectations
class TaskOut(TaskRead):
    pass

    # Add validators? Not necessary for read schema, but we can add useful alias if needed


class UserCreate(BaseModel):
    email: str = Field(..., pattern=r"[^@\s]+@[^@\s]+\.[^@\s]+", example="user@example.com", description="User email address (required)")
    name: Optional[str] = Field(None, example="John Doe", description="Optional user display name")
    password: str = Field(..., min_length=8, example="securePass123!", description="User password (minimum 8 characters)")


class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, example="Jane Doe", description="User display name to update")
    password: Optional[str] = Field(None, min_length=8, example="newSecurePass456!", description="User password to update (minimum 8 characters)")


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int = Field(..., example=1, description="Unique user identifier")
    email: str = Field(..., example="user@example.com", description="User email address")
    name: Optional[str] = Field(None, example="John Doe", description="User display name")
    created_at: Optional[datetime] = Field(None, example="2025-01-15T10:30:00Z", description="User account creation timestamp")
