"""Team model"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Team(Base):
    """Customer service team model"""
    __tablename__ = "teams"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True, comment="团队名称")
    description = Column(Text, nullable=True, comment="团队描述")
    
    # Capabilities
    categories = Column(Text, nullable=True, comment="负责的工单类型，逗号分隔")
    production_lines = Column(Text, nullable=True, comment="负责的生产线")
    
    # Capacity
    max_capacity = Column(Integer, default=50, comment="最大容量")
    current_load = Column(Integer, default=0, comment="当前负载")
    
    # Status
    is_active = Column(Boolean, default=True, comment="是否启用")
    
    # Statistics
    stats = Column(JSON, nullable=True, comment="统计信息")
    
    # Timestamps
    created_at = Column(DateTime, server_default=func.now(), nullable=False, comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False, comment="更新时间")
    
    # Relationships
    tickets = relationship("Ticket", back_populates="assigned_team")
    members = relationship("User", back_populates="team")
    
    def __repr__(self):
        return f"<Team(id={self.id}, name='{self.name}', load={self.current_load}/{self.max_capacity})>"
