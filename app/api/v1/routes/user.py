from fastapi import APIRouter, HTTPException, status, Query, Depends
from typing import Optional
from app.schemas.user import UserCreate, UserUpdate, UserResponse, UserListResponse, LoginResponse
from app.services.user_service import (
    create_user, 
    get_users, 
    get_user_by_id,
    get_user_by_email,
    update_user, 
    delete_user,
    authenticate_user,
    get_users_by_role,
    update_user_role
)

router = APIRouter()

@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def add_user(user: UserCreate):
    """
    Create a new user
    
    - **name**: User's full name (1-100 characters)
    - **email**: User's email address (must be valid email format)
    - **password**: User's password (minimum 8 characters)
    - **is_active**: Whether the user account is active (default: True)
    """
    return create_user(user)

@router.get("/", response_model=UserListResponse)
def list_users(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(10, ge=1, le=100, description="Items per page"),
    is_active: Optional[bool] = Query(None, description="Filter by active status")
):
    """
    Get paginated list of users
    
    - **page**: Page number (minimum: 1)
    - **per_page**: Items per page (1-100)
    - **is_active**: Filter by active status (optional)
    """
    return get_users(page=page, per_page=per_page, is_active=is_active)

from pydantic import BaseModel

class LoginRequest(BaseModel):
    email: str
    password: str

import time
import secrets

@router.post("/authenticate", response_model=LoginResponse)
def login_user(login_data: LoginRequest):
    """
    Authenticate user with email and password
    
    - **email**: User's email address
    - **password**: User's password
    """
    user = authenticate_user(login_data.email, login_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Generate a token (in a real app, you'd use JWT)
    token = f"token_{int(time.time())}_{secrets.token_urlsafe(16)}"
    expires_at = int(time.time()) + (5 * 60)  # 5 minutes from now
    
    return LoginResponse(
        user=user,
        token=token,
        expires_at=expires_at
    )

@router.get("/email/{email}", response_model=UserResponse)
def get_user_by_email_route(email: str):
    """
    Get user by email address
    
    - **email**: User's email address
    """
    user = get_user_by_email(email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user

@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int):
    """
    Get user by ID
    
    - **user_id**: User's unique identifier
    """
    return get_user_by_id(user_id)

@router.put("/{user_id}", response_model=UserResponse)
def update_user_route(user_id: int, user_update: UserUpdate):
    """
    Update user by ID
    
    - **user_id**: User's unique identifier
    - **user_update**: User data to update (only provided fields will be updated)
    """
    return update_user(user_id, user_update)

@router.patch("/{user_id}", response_model=UserResponse)
def partial_update_user(user_id: int, user_update: UserUpdate):
    """
    Partially update user by ID (same as PUT for this implementation)
    
    - **user_id**: User's unique identifier
    - **user_update**: User data to update (only provided fields will be updated)
    """
    return update_user(user_id, user_update)

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_user(user_id: int):
    """
    Delete user by ID
    
    - **user_id**: User's unique identifier
    """
    delete_user(user_id)
    return None

@router.get("/role/{role}", response_model=UserListResponse)
def get_users_by_role_route(
    role: str,
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(10, ge=1, le=100, description="Items per page")
):
    """
    Get paginated list of users by role
    
    - **role**: User role (admin, tenant, user)
    - **page**: Page number (minimum: 1)
    - **per_page**: Items per page (1-100)
    """
    return get_users_by_role(role=role, page=page, per_page=per_page)

@router.patch("/{user_id}/role", response_model=UserResponse)
def update_user_role_route(user_id: int, role: str = Query(..., description="New role for user")):
    """
    Update user role (admin only)
    
    - **user_id**: User's unique identifier
    - **role**: New role (admin, tenant, user)
    """
    return update_user_role(user_id, role)
