from app.core.database import supabase
from app.schemas.user import UserCreate, UserUpdate, UserResponse, UserListResponse
from fastapi import HTTPException, status
from typing import Optional
import hashlib
import uuid
from datetime import datetime

def hash_password(password: str) -> str:
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def create_user(user: UserCreate) -> UserResponse:
    """Create a new user"""
    try:
        # Check if user with email already exists
        existing_user = supabase.table("users").select("id").eq("email", user.email).execute()
        if existing_user.data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this email already exists"
            )
        
        # Prepare user data
        user_data = user.dict()
        user_data["password"] = hash_password(user.password)
        user_data["created_at"] = datetime.utcnow().isoformat()
        user_data["updated_at"] = datetime.utcnow().isoformat()
        
        # Insert user into database
        result = supabase.table("users").insert(user_data).execute()
        
        if not result.data:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create user"
            )
        
        created_user = result.data[0]
        return UserResponse(**created_user)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )

def get_user_by_id(user_id: int) -> UserResponse:
    """Get user by ID"""
    try:
        result = supabase.table("users").select("*").eq("id", user_id).execute()
        
        if not result.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        return UserResponse(**result.data[0])
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )

def get_user_by_email(email: str) -> Optional[UserResponse]:
    """Get user by email"""
    try:
        result = supabase.table("users").select("*").eq("email", email).execute()
        
        if not result.data:
            return None
        
        return UserResponse(**result.data[0])
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )

def get_users(page: int = 1, per_page: int = 10, is_active: Optional[bool] = None) -> UserListResponse:
    """Get paginated list of users"""
    try:
        # Calculate offset
        offset = (page - 1) * per_page
        
        # Build query
        query = supabase.table("users").select("*", count="exact")
        
        # Add filters
        if is_active is not None:
            query = query.eq("is_active", is_active)
        
        # Add pagination
        result = query.range(offset, offset + per_page - 1).execute()
        
        # Get total count
        total = result.count if result.count is not None else 0
        
        # Convert to response models
        users = [UserResponse(**user) for user in result.data]
        
        return UserListResponse(
            users=users,
            total=total,
            page=page,
            per_page=per_page
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )

def update_user(user_id: int, user_update: UserUpdate) -> UserResponse:
    """Update user by ID"""
    try:
        # Check if user exists
        existing_user = get_user_by_id(user_id)
        
        # Prepare update data
        update_data = user_update.dict(exclude_unset=True)
        
        if not update_data:
            return existing_user
        
        # Hash password if provided
        if "password" in update_data:
            update_data["password"] = hash_password(update_data["password"])
        
        # Add updated timestamp
        update_data["updated_at"] = datetime.utcnow().isoformat()
        
        # Check if email is being updated and if it already exists
        if "email" in update_data:
            existing_email_user = get_user_by_email(update_data["email"])
            if existing_email_user and existing_email_user.id != user_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="User with this email already exists"
                )
        
        # Update user
        result = supabase.table("users").update(update_data).eq("id", user_id).execute()
        
        if not result.data:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update user"
            )
        
        return UserResponse(**result.data[0])
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )

def delete_user(user_id: int) -> dict:
    """Delete user by ID"""
    try:
        # Check if user exists
        get_user_by_id(user_id)
        
        # Delete user
        result = supabase.table("users").delete().eq("id", user_id).execute()
        
        if not result.data:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to delete user"
            )
        
        return {"message": "User deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )

def authenticate_user(email: str, password: str) -> Optional[UserResponse]:
    """Authenticate user with email and password"""
    try:
        user = get_user_by_email(email)
        if not user:
            return None
        
        # Get user with password for authentication
        result = supabase.table("users").select("*").eq("email", email).execute()
        user_data = result.data[0]
        
        if user_data["password"] == hash_password(password):
            return UserResponse(**user_data)
        
        return None
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )

def get_users_by_role(role: str, page: int = 1, per_page: int = 10) -> UserListResponse:
    """Get paginated list of users by role"""
    try:
        # Calculate offset
        offset = (page - 1) * per_page
        
        # Build query
        query = supabase.table("users").select("*", count="exact").eq("role", role)
        
        # Add pagination
        result = query.range(offset, offset + per_page - 1).execute()
        
        # Get total count
        total = result.count if result.count is not None else 0
        
        # Convert to response models
        users = [UserResponse(**user) for user in result.data]
        
        return UserListResponse(
            users=users,
            total=total,
            page=page,
            per_page=per_page
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )

def update_user_role(user_id: int, new_role: str) -> UserResponse:
    """Update user role (admin only)"""
    try:
        # Check if user exists
        existing_user = get_user_by_id(user_id)
        
        # Update role
        result = supabase.table("users").update({"role": new_role, "updated_at": datetime.utcnow().isoformat()}).eq("id", user_id).execute()
        
        if not result.data:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update user role"
            )
        
        return UserResponse(**result.data[0])
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )
