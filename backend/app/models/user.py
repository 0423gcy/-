"""User model"""
from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class UserRole(str, enum.Enum):
    """User role enumeration"""
    ADMIN = "admin"        # 管理员
    MANAGER = "manager"    # 主管
    AGENT = "agent"        # 客服
    VIEWER = "viewer"      # 访客


class User(Base):
    """User model for customer service agents and admins"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), nullable=False, unique=True, index=True, comment="用户名")
    email = Column(String(100), nullable=False, unique=True, comment="邮箱")
    hashed_password = Column(String(255), nullable=False, comment="密码哈希")
    
    # Profile
    full_name = Column(String(100), nullable=True, comment="全名")
    avatar = Column(String(255), nullable=True, comment="头像URL")
    phone = Column(String(20), nullable=True, comment="电话")
    
    # Role and team
    role = Column(String(20), default=UserRole.AGENT.value, comment="角色")
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=True, comment="所属团队")
    
    # Status
    is_active = Column(Boolean, default=True, comment="是否启用")
    is_online = Column(Boolean, default=False, comment="是否在线")
    
    # Capacity
    max_tickets = Column(Integer, default=20, comment="最大处理工单数")
    current_tickets = Column(Integer, default=0, comment="当前工单数")
    
    # Timestamps
    created_at = Column(DateTime, server_default=func.now(), nullable=False, comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False, comment="更新时间")
    last_login = Column(DateTime, nullable=True, comment="最后登录时间")
    
    # Relationships
    team = relationship("Team", back_populates="members")
    assigned_tickets = relationship("Ticket", back_populates="assigned_user")
    
    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}', role='{self.role}')>"
