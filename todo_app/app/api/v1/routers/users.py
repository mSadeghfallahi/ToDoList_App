from fastapi import APIRouter, HTTPException, Query, Path, Depends, Response, status
from typing import List, Optional
from todo_app.app.api.v1 import schemas
from todo_app.services.user_manager import UserManager

router = APIRouter(prefix="/users", tags=["users"])


def get_user_service() -> UserManager:
    return UserManager()


@router.post("", response_model=schemas.UserRead, status_code=status.HTTP_201_CREATED,
    summary="Create a new user",
    description="Create a new user account with email and password. Returns the created user with ID and creation timestamp.",
    responses={
        201: {"description": "User successfully created", "model": schemas.UserRead},
        400: {"description": "Invalid input or validation error"},
        500: {"description": "Internal server error"}
    }
)
def create_user(body: schemas.UserCreate = None, service: UserManager = Depends(get_user_service), response: Response = None):
    try:
        user = service.create_user(body.email, body.name, body.password)
        response.headers["Location"] = f"/users/{user.id}"
        return user
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("", response_model=List[schemas.UserRead],
    summary="List all users",
    description="Retrieve a list of all users with optional search filtering by email or name, with pagination.",
    responses={
        200: {"description": "List of users", "model": List[schemas.UserRead]},
        501: {"description": "User management not implemented"},
        500: {"description": "Internal server error"}
    }
)
def list_users(
    q: Optional[str] = Query(None, description="Search query to filter users by email or name"),
    limit: int = Query(10, ge=1, le=100, description="Maximum number of users to return (1-100)"),
    offset: int = Query(0, ge=0, description="Number of users to skip for pagination"),
    service: UserManager = Depends(get_user_service)
):
    try:
        users = service.list_users(limit, offset)
        # For demos, we assume `list_users` returns fully populated UserRead-like objects
        return users
    except NotImplementedError:
        raise HTTPException(status_code=501, detail="User management not implemented")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{user_id}", response_model=schemas.UserRead,
    summary="Get user by ID",
    description="Retrieve a specific user by their ID, including email, name, and account creation date.",
    responses={
        200: {"description": "User found", "model": schemas.UserRead},
        404: {"description": "User not found"},
        501: {"description": "User management not implemented"},
        500: {"description": "Internal server error"}
    }
)
def get_user(user_id: int = Path(..., gt=0, description="The unique user identifier"), service: UserManager = Depends(get_user_service)):
    try:
        user = service.get_user(user_id)
        if not user:
            raise HTTPException(status_code=404, detail=f"User {user_id} not found")
        return user
    except NotImplementedError:
        raise HTTPException(status_code=501, detail="User management not implemented")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{user_id}", response_model=schemas.UserRead,
    summary="Update a user",
    description="Update a user's display name and/or password. Only provided fields will be updated.",
    responses={
        200: {"description": "User successfully updated", "model": schemas.UserRead},
        400: {"description": "Invalid input or validation error"},
        404: {"description": "User not found"},
        501: {"description": "User management not implemented"},
        500: {"description": "Internal server error"}
    }
)
def update_user(user_id: int = Path(..., gt=0, description="The unique user identifier"), body: schemas.UserUpdate = None, service: UserManager = Depends(get_user_service)):
    try:
        user = service.update_user(user_id, body.name, body.password)
        return user
    except NotImplementedError:
        raise HTTPException(status_code=501, detail="User management not implemented")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a user",
    description="Delete a user account. This action cannot be undone.",
    responses={
        204: {"description": "User successfully deleted"},
        404: {"description": "User not found"},
        501: {"description": "User management not implemented"},
        500: {"description": "Internal server error"}
    }
)
def delete_user(user_id: int = Path(..., gt=0, description="The unique user identifier"), service: UserManager = Depends(get_user_service)):
    try:
        service.delete_user(user_id)
    except NotImplementedError:
        raise HTTPException(status_code=501, detail="User management not implemented")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
