"""Agent API routes"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.agent import AgentAnalysisRequest, AgentAnalysisResponse
from app.services.agent import AgentService

router = APIRouter(prefix="/agent", tags=["智能体"])


@router.post("/analyze", response_model=AgentAnalysisResponse)
async def analyze_ticket(
    request: AgentAnalysisRequest,
    db: Session = Depends(get_db)
):
    """
    分析工单内容，返回完整的AI分析结果
    
    包括：
    - 工单分类
    - 优先级判断
    - 生产线识别
    - FAQ匹配
    - 团队分配建议
    """
    agent = AgentService(db)
    
    try:
        # First create a temporary ticket for analysis
        from app.models.ticket import Ticket, TicketStatus
        from datetime import datetime
        
        temp_ticket = Ticket(
            title=request.title,
            content=request.content,
            customer_id=request.customer_id,
            status=TicketStatus.PENDING.value
        )
        db.add(temp_ticket)
        db.commit()
        db.refresh(temp_ticket)
        
        # Analyze
        result = await agent.analyze_ticket(temp_ticket.id, auto_assign=True)
        
        # Build response
        classification = result.get("classification", {})
        priority = result.get("priority", {})
        production_line = result.get("production_line", {})
        faq_match = result.get("faq_match", {})
        routing = result.get("routing", {})
        
        return AgentAnalysisResponse(
            classification={
                "category": classification.get("category", "unknown"),
                "confidence": classification.get("confidence", 0),
                "reasoning": classification.get("reasoning", ""),
                "keywords_matched": classification.get("keywords_matched", [])
            },
            priority={
                "priority": priority.get("priority", "P2"),
                "confidence": priority.get("confidence", 0),
                "reasoning": priority.get("reasoning", ""),
                "factors": priority.get("factors", {}),
                "sla_hours": priority.get("sla_hours")
            },
            production_line={
                "production_line": production_line.get("production_line", "其他"),
                "confidence": production_line.get("confidence", 0),
                "reasoning": production_line.get("reasoning", "")
            },
            faq_match={
                "matched": faq_match.get("matched", False),
                "faq_id": faq_match.get("faq_id"),
                "answer": faq_match.get("answer"),
                "confidence": faq_match.get("confidence", 0),
                "matched_question": faq_match.get("matched_question")
            },
            recommended_team_id=routing.get("recommended_team_id"),
            recommended_team_name=routing.get("recommended_team_name"),
            routing_reason=routing.get("routing_reason"),
            needs_transfer=routing.get("needs_transfer", False),
            transfer_reason=routing.get("transfer_reason"),
            suggested_action=routing.get("suggested_action", "pending_review"),
            processing_time_ms=result.get("processing_time_ms", 0),
            model_used=result.get("model_used", "unknown")
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")


@router.post("/reply")
async def generate_reply(
    title: str,
    content: str,
    category: str = None,
    db: Session = Depends(get_db)
):
    """
    为工单生成回复内容
    """
    agent = AgentService(db)
    
    # Create temp ticket
    from app.models.ticket import Ticket, TicketStatus
    temp_ticket = Ticket(
        title=title,
        content=content,
        category=category,
        status=TicketStatus.PENDING.value
    )
    db.add(temp_ticket)
    db.commit()
    db.refresh(temp_ticket)
    
    reply = await agent.generate_reply(temp_ticket.id)
    
    # Clean up temp ticket
    db.delete(temp_ticket)
    db.commit()
    
    return {
        "reply": reply,
        "generated": reply is not None
    }


@router.get("/capabilities")
async def get_capabilities():
    """
    获取智能体的能力信息
    """
    from app.core.config import settings
    
    return {
        "name": "客服工单分流智能体",
        "version": "1.0.0",
        "capabilities": [
            "工单分类",
            "优先级判断",
            "生产线识别",
            "FAQ智能匹配",
            "自动回复生成",
            "工单分流",
            "转人工升级"
        ],
        "config": {
            "auto_classify": settings.AUTO_CLASSIFY_ENABLED,
            "auto_priority": settings.AUTO_PRIORITY_ENABLED,
            "faq_confidence_threshold": settings.FAQ_CONFIDENCE_THRESHOLD,
            "llm_provider": settings.LLM_PROVIDER,
            "model_name": settings.MODEL_NAME
        },
        "categories": settings.TICKET_CATEGORIES,
        "production_lines": settings.PRODUCTION_LINES
    }


@router.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "service": "ticket-agent"
    }
