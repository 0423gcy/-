"""Agent analysis schemas"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class AgentAnalysisRequest(BaseModel):
    """Request for agent analysis"""
    title: str = Field(..., description="工单标题")
    content: str = Field(..., description="工单内容")
    customer_id: Optional[str] = Field(None, description="客户ID")
    customer_history: Optional[List[Dict]] = Field(None, description="客户历史工单")


class ClassificationResult(BaseModel):
    """Classification result"""
    category: str
    confidence: float
    reasoning: str
    keywords_matched: List[str] = []


class PriorityResult(BaseModel):
    """Priority assessment result"""
    priority: str
    confidence: float
    reasoning: str
    factors: Dict[str, Any] = {}  # Allow nested structures
    sla_hours: Optional[int] = None


class ProductionLineResult(BaseModel):
    """Production line classification result"""
    production_line: str
    confidence: float
    reasoning: str


class FAQMatchResult(BaseModel):
    """FAQ matching result"""
    matched: bool
    faq_id: Optional[int] = None
    answer: Optional[str] = None
    confidence: float = 0.0
    matched_question: Optional[str] = None


class AgentAnalysisResponse(BaseModel):
    """Full agent analysis response"""
    model_config = {"protected_namespaces": ()}
    # Classification
    classification: ClassificationResult
    priority: PriorityResult
    production_line: ProductionLineResult
    
    # FAQ matching
    faq_match: FAQMatchResult
    
    # Routing
    recommended_team_id: Optional[int] = None
    recommended_team_name: Optional[str] = None
    routing_reason: Optional[str] = None
    
    # Overall decision
    needs_transfer: bool = False
    transfer_reason: Optional[str] = None
    suggested_action: str  # "auto_reply", "transfer", "escalate"
    
    # Metadata
    processing_time_ms: float
    model_used: str
    timestamp: datetime = Field(default_factory=datetime.now)


class BatchProcessRequest(BaseModel):
    """Batch ticket processing request"""
    ticket_ids: List[int]
    actions: List[str] = ["analyze"]


class BatchProcessResponse(BaseModel):
    """Batch processing response"""
    total: int
    processed: int
    failed: int
    results: List[AgentAnalysisResponse]
