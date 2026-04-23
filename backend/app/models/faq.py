"""FAQ model"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean
from sqlalchemy.sql import func
from app.core.database import Base


class FAQ(Base):
    """FAQ knowledge base model"""
    __tablename__ = "faqs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    question = Column(Text, nullable=False, comment="问题")
    answer = Column(Text, nullable=False, comment="答案")
    
    # Category and keywords
    category = Column(String(50), nullable=True, index=True, comment="分类")
    keywords = Column(Text, nullable=True, comment="关键词，逗号分隔")
    
    # Metadata
    view_count = Column(Integer, default=0, comment="查看次数")
    match_count = Column(Integer, default=0, comment="匹配次数")
    success_count = Column(Integer, default=0, comment="成功匹配次数")
    success_rate = Column(Float, default=0.0, comment="成功率")
    
    # Status
    is_active = Column(Boolean, default=True, comment="是否启用")
    
    # Timestamps
    created_at = Column(DateTime, server_default=func.now(), nullable=False, comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False, comment="更新时间")
    
    def __repr__(self):
        return f"<FAQ(id={self.id}, question='{self.question[:30]}...')>"
