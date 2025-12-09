from typing import List, Optional
from sqlalchemy.orm import Session, joinedload, configure_mappers
from sqlalchemy import select
from contextlib import contextmanager

from todo_app.models.project import Project
from todo_app.utils.validators import Validator, ValidationError
from todo_app.config import Config
from todo_app.db.session import SessionLocal, init_db


class ProjectManager:
    """Service layer for managing projects"""
    
    def __init__(self):
        # Initialize database on first use
        init_db()
        # Ensure mappers are configured for lazy loading
        configure_mappers()
    
    def _get_db(self) -> Session:
        """Get database session"""
        return SessionLocal()
    
    @contextmanager
    def _session(self):
        """Context manager for database sessions"""
        db = self._get_db()
        try:
            yield db
        finally:
            db.close()
    
    def create_project(self, name: str, description: Optional[str] = None) -> Project:
        """Create a new project"""
        with self._session() as db:
            # Validate max projects
            stmt = select(Project)
            projects = db.scalars(stmt).all()
            if len(projects) >= Config.MAX_NUMBER_OF_PROJECTS:
                raise ValidationError(f"Maximum number of projects ({Config.MAX_NUMBER_OF_PROJECTS}) reached")
            
            # Validate name
            is_valid, error = Validator.validate_name(name)
            if not is_valid:
                raise ValidationError(error)
            
            # Check uniqueness
            if self._is_name_exists(db, name):
                raise ValidationError(f"Project with name '{name}' already exists")
            
            # Validate description
            is_valid, error = Validator.validate_description(description)
            if not is_valid:
                raise ValidationError(error)
            
            # Create project using keyword arguments
            project = Project(name=name, description=description)
            db.add(project)
            db.commit()
            db.refresh(project)
            # Eagerly load tasks relationship
            db.refresh(project, attribute_names=['tasks'])
            # Set task_count explicitly 
            project.task_count = len(project.tasks) if project.tasks else 0
            # Expunge to detach but preserve loaded data
            db.expunge(project)
            return project
    
    def edit_project(self, project_id: int, name: Optional[str] = None, 
                    description: Optional[str] = None) -> Project:
        """Edit an existing project"""
        with self._session() as db:
            project = db.get(Project, project_id)
            if not project:
                raise ValidationError(f"Project with ID {project_id} not found")
            
            # Validate and update name if provided
            if name is not None:
                is_valid, error = Validator.validate_name(name)
                if not is_valid:
                    raise ValidationError(error)
                
                # Check uniqueness (excluding current project)
                if self._is_name_exists(db, name, exclude_id=project_id):
                    raise ValidationError(f"Project with name '{name}' already exists")
                
                project.name = name
            
            # Validate and update description if provided
            if description is not None:
                is_valid, error = Validator.validate_description(description)
                if not is_valid:
                    raise ValidationError(error)
                
                project.description = description
            
            db.commit()
            db.refresh(project)
            # Eagerly load tasks relationship
            db.refresh(project, attribute_names=['tasks'])
            # Set task_count explicitly 
            project.task_count = len(project.tasks) if project.tasks else 0
            # Expunge to detach but preserve loaded data
            db.expunge(project)
            return project
    
    def delete_project(self, project_id: int) -> bool:
        """Delete a project (cascade delete tasks)"""
        with self._session() as db:
            project = db.get(Project, project_id)
            if not project:
                raise ValidationError(f"Project with ID {project_id} not found")
            
            db.delete(project)
            db.commit()
            return True
    
    def list_projects(self) -> List[Project]:
        """List all projects sorted by creation date"""
        with self._session() as db:
            # Eagerly load tasks relationship
            stmt = select(Project).options(joinedload(Project.tasks)).order_by(Project.created_at)
            projects = db.scalars(stmt).unique().all()
            projects_list = list(projects)
            # Set task_count for each project
            for p in projects_list:
                p.task_count = len(p.tasks) if p.tasks else 0
                # Access attributes to ensure they're loaded while in session
                _ = p.id, p.name, p.description, p.created_at, len(p.tasks)
                # Expunge to detach but preserve loaded data
                db.expunge(p)
            return projects_list
    
    def _get_project_by_id(self, db: Session, project_id: int) -> Optional[Project]:
        """Get project by ID"""
        return db.get(Project, project_id)

    def get_project(self, project_id: int) -> Optional[Project]:
        """Public method to return a project by id."""
        with self._session() as db:
            project = db.get(Project, project_id)
            if project:
                # Eagerly load tasks relationship
                db.refresh(project, attribute_names=['tasks'])
                # Set task_count explicitly 
                project.task_count = len(project.tasks) if project.tasks else 0
                # Expunge to detach but preserve loaded data
                db.expunge(project)
                return project
            return None
    
    def _is_name_exists(self, db: Session, name: str, exclude_id: Optional[int] = None) -> bool:
        """Check if project name already exists"""
        stmt = select(Project).where(Project.name.ilike(name))
        if exclude_id:
            stmt = stmt.where(Project.id != exclude_id)
        project = db.scalar(stmt)
        return project is not None
