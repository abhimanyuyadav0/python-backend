from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from enum import Enum

class UserRole(str, Enum):
    ADMIN = "admin"
    TENANT = "tenant"
    USER = "user"

class UserBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="User's full name")
    email: EmailStr = Field(..., description="User's email address")
    is_active: bool = Field(default=True, description="Whether the user account is active")
    role: UserRole = Field(default=UserRole.USER, description="User's role in the system")

class UserCreate(UserBase):
    password: str = Field(..., min_length=8, description="User's password (minimum 8 characters)")

class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100, description="User's full name")
    email: Optional[EmailStr] = Field(None, description="User's email address")
    is_active: Optional[bool] = Field(None, description="Whether the user account is active")
    role: Optional[UserRole] = Field(None, description="User's role in the system")
    password: Optional[str] = Field(None, min_length=8, description="User's password (minimum 8 characters)")

class UserResponse(UserBase):
    id: int = Field(..., description="User's unique identifier")
    created_at: datetime = Field(..., description="User creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="User last update timestamp")
    
    class Config:
        from_attributes = True

class UserListResponse(BaseModel):
    users: list[UserResponse]
    total: int
    page: int
    per_page: int

class LoginResponse(BaseModel):
    user: UserResponse
    token: str
    expires_at: int
