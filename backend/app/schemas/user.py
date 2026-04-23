"""User Pydantic schemas"""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from datetime import datetime


class UserBase(BaseModel):
    """Base user schema"""
    username: str = Field(..., min_length=3, max_length=50, description="用户名")
    email: EmailStr = Field(..., description="邮箱")
    full_name: Optional[str] = Field(None, description="全名")
    phone: Optional[str] = Field(None, description="电话")


class UserCreate(UserBase):
    """Create user schema"""
    password: str = Field(..., min_length=6, description="密码")
    role: str = Field(default="agent", description="角色")
    team_id: Optional[int] = Field(None, description="所属团队")


class UserUpdate(BaseModel):
    """Update user schema"""
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    phone: Optional[str] = None
    role: Optional[str] = None
    team_id: Optional[int] = None
    is_active: Optional[bool] = None
    max_tickets: Optional[int] = Field(None, ge=1)


class UserResponse(UserBase):
    """User response schema"""
    id: int
    role: str
    team_id: Optional[int] = None
    is_active: bool
    is_online: bool
    current_tickets: int
    max_tickets: int
    created_at: datetime
    last_login: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserListResponse(BaseModel):
    """User list response"""
    total: int
    items: List[UserResponse]


class LoginRequest(BaseModel):
    """Login request schema"""
    username: str
    password: str


class LoginResponse(BaseModel):
    """Login response schema"""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
