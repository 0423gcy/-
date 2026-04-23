"""Ticket Pydantic schemas"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class TicketBase(BaseModel):
    """Base ticket schema"""
    title: str = Field(..., min_length=1, max_length=255, description="工单标题")
    content: str = Field(..., min_length=1, description="工单内容")
    customer_id: Optional[str] = Field(None, description="客户ID")
    customer_name: Optional[str] = Field(None, description="客户名称")
    customer_email: Optional[str] = Field(None, description="客户邮箱")


class TicketCreate(TicketBase):
    """Create ticket schema"""
    pass


class TicketUpdate(BaseModel):
    """Update ticket schema"""
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    content: Optional[str] = Field(None, min_length=1)
    category: Optional[str] = None
    priority: Optional[str] = None
    production_line: Optional[str] = None
    status: Optional[str] = None
    assigned_team_id: Optional[int] = None
    assigned_to: Optional[int] = None


class TicketResponse(TicketBase):
    """Ticket response schema"""
    id: int
    category: Optional[str] = None
    priority: Optional[str] = None
    production_line: Optional[str] = None
    status: str
    assigned_team_id: Optional[int] = None
    assigned_to: Optional[int] = None
    analysis_result: Optional[dict] = None
    auto_reply: Optional[str] = None
    confidence: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TicketListResponse(BaseModel):
    """Ticket list response with pagination"""
    total: int
    items: List[TicketResponse]
    page: int
    page_size: int
    pages: int


class TicketProcessRequest(BaseModel):
    """Request to process a ticket with AI"""
    ticket_id: int
    action: str = Field(default="analyze", description="操作类型: analyze, reply, transfer")


class TicketProcessResponse(BaseModel):
    """Response from ticket processing"""
    ticket_id: int
    category: Optional[str] = None
    priority: Optional[str] = None
    production_line: Optional[str] = None
    assigned_team_id: Optional[int] = None
    assigned_team_name: Optional[str] = None
    auto_reply: Optional[str] = None
    confidence: float = 0.0
    needs_transfer: bool = False
    transfer_reason: Optional[str] = None
    analysis_details: Optional[dict] = None
