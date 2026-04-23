"""Team Pydantic schemas"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class TeamBase(BaseModel):
    """Base team schema"""
    name: str = Field(..., min_length=1, max_length=100, description="团队名称")
    description: Optional[str] = Field(None, description="团队描述")
    categories: Optional[str] = Field(None, description="负责的工单类型，逗号分隔")
    production_lines: Optional[str] = Field(None, description="负责的生产线")


class TeamCreate(TeamBase):
    """Create team schema"""
    max_capacity: int = Field(default=50, ge=1, description="最大容量")


class TeamUpdate(BaseModel):
    """Update team schema"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    categories: Optional[str] = None
    production_lines: Optional[str] = None
    max_capacity: Optional[int] = Field(None, ge=1)
    is_active: Optional[bool] = None


class TeamResponse(TeamBase):
    """Team response schema"""
    id: int
    max_capacity: int
    current_load: int
    is_active: bool
    stats: Optional[dict] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TeamListResponse(BaseModel):
    """Team list response"""
    total: int
    items: List[TeamResponse]
