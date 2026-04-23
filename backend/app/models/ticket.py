"""Ticket model"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class TicketStatus(str, enum.Enum):
    """Ticket status enumeration"""
    PENDING = "pending"           # 待处理
    PROCESSING = "processing"     # 处理中
    AUTO_REPLIED = "auto_replied" # 自动答复
    TRANSFERRED = "transferred"   # 已转人工
    RESOLVED = "resolved"         # 已解决
    CLOSED = "closed"             # 已关闭


class TicketPriority(str, enum.Enum):
    """Ticket priority enumeration"""
    P0_CRITICAL = "P0"  # 紧急
    P1_HIGH = "P1"      # 高
    P2_MEDIUM = "P2"    # 中
    P3_LOW = "P3"       # 低


class TicketCategory(str, enum.Enum):
    """Ticket category enumeration"""
    CONSULT = "consult"           # 咨询
    COMPLAINT = "complaint"       # 投诉
    SUGGESTION = "suggestion"     # 建议
    TECH_SUPPORT = "tech_support" # 技术支持
    REFUND = "refund"             # 退款
    ACCOUNT = "account"           # 账号问题
    PAYMENT = "payment"           # 支付问题
    PRODUCT = "product"           # 产品问题
    LOGISTICS = "logistics"       # 物流问题
    OTHER = "other"               # 其他


class Ticket(Base):
    """Ticket model for customer service tickets"""
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(255), nullable=False, index=True, comment="工单标题")
    content = Column(Text, nullable=False, comment="工单内容")
    
    # Classification results
    category = Column(String(50), nullable=True, index=True, comment="工单类型")
    priority = Column(String(20), nullable=True, index=True, comment="优先级")
    production_line = Column(String(50), nullable=True, comment="生产线")
    
    # Status and assignment
    status = Column(String(20), default=TicketStatus.PENDING.value, index=True, comment="状态")
    assigned_team_id = Column(Integer, ForeignKey("teams.id"), nullable=True, comment="分配的客服组")
    assigned_to = Column(Integer, ForeignKey("users.id"), nullable=True, comment="分配的客服")
    
    # Customer info
    customer_id = Column(String(50), nullable=True, index=True, comment="客户ID")
    customer_name = Column(String(100), nullable=True, comment="客户名称")
    customer_email = Column(String(100), nullable=True, comment="客户邮箱")
    
    # AI Analysis results
    analysis_result = Column(JSON, nullable=True, comment="AI分析结果")
    auto_reply = Column(Text, nullable=True, comment="自动回复内容")
    confidence = Column(String(20), nullable=True, comment="置信度")
    
    # SLA
    sla_due_time = Column(DateTime, nullable=True, comment="SLA截止时间")
    
    # Timestamps
    created_at = Column(DateTime, server_default=func.now(), nullable=False, comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False, comment="更新时间")
    
    # Relationships
    assigned_team = relationship("Team", back_populates="tickets")
    assigned_user = relationship("User", back_populates="assigned_tickets")
    
    def __repr__(self):
        return f"<Ticket(id={self.id}, title='{self.title}', status='{self.status}')>"
