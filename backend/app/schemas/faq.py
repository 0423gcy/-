"""FAQ Pydantic schemas"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class FAQBase(BaseModel):
    """Base FAQ schema"""
    question: str = Field(..., min_length=1, description="问题")
    answer: str = Field(..., min_length=1, description="答案")
    category: Optional[str] = Field(None, description="分类")
    keywords: Optional[str] = Field(None, description="关键词，逗号分隔")


class FAQCreate(FAQBase):
    """Create FAQ schema"""
    pass


class FAQUpdate(BaseModel):
    """Update FAQ schema"""
    question: Optional[str] = Field(None, min_length=1)
    answer: Optional[str] = Field(None, min_length=1)
    category: Optional[str] = None
    keywords: Optional[str] = None
    is_active: Optional[bool] = None


class FAQResponse(FAQBase):
    """FAQ response schema"""
    id: int
    view_count: int = 0
    match_count: int = 0
    success_count: int = 0
    success_rate: float = 0.0
    is_active: bool = True
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class FAQListResponse(BaseModel):
    """FAQ list response with pagination"""
    total: int
    items: List[FAQResponse]
    page: int
    page_size: int
    pages: int


class FAQMatchResult(BaseModel):
    """FAQ matching result"""
    faq_id: int
    question: str
    answer: str
    similarity: float
    keywords_matched: List[str] = []
