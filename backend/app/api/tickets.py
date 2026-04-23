"""Ticket API routes"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from pydantic import BaseModel
from app.core.database import get_db
from app.core.config import settings
from app.models.ticket import Ticket, TicketStatus
from app.schemas.ticket import TicketCreate, TicketUpdate, TicketResponse, TicketListResponse, TicketProcessRequest, TicketProcessResponse
from app.services.agent import AgentService


class TicketStatusUpdate(BaseModel):
    status: str

router = APIRouter(prefix="/tickets", tags=["工单管理"])


@router.get("/", response_model=TicketListResponse)
async def list_tickets(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    category: Optional[str] = None,
    priority: Optional[str] = None,
    assigned_team_id: Optional[int] = None,
    search: Optional[str] = Query(None, description="搜索工单标题或内容"),
    db: Session = Depends(get_db)
):
    """获取工单列表"""
    query = db.query(Ticket)
    
    # Filters
    if status:
        query = query.filter(Ticket.status == status)
    if category:
        query = query.filter(Ticket.category == category)
    if priority:
        query = query.filter(Ticket.priority == priority)
    if assigned_team_id:
        query = query.filter(Ticket.assigned_team_id == assigned_team_id)
    
    # Search filter (title or content)
    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            (Ticket.title.like(search_pattern)) | 
            (Ticket.content.like(search_pattern))
        )
    
    # Total count
    total = query.count()
    
    # Pagination
    offset = (page - 1) * page_size
    tickets = query.order_by(Ticket.created_at.desc()).offset(offset).limit(page_size).all()
    
    return TicketListResponse(
        total=total,
        items=[TicketResponse.model_validate(t) for t in tickets],
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size
    )


@router.get("/{ticket_id}", response_model=TicketResponse)
async def get_ticket(ticket_id: int, db: Session = Depends(get_db)):
    """获取工单详情"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="工单不存在")
    return TicketResponse.model_validate(ticket)


@router.post("/", response_model=TicketResponse, status_code=201)
async def create_ticket(
    ticket_data: TicketCreate,
    auto_analyze: bool = Query(True, description="是否自动分析工单"),
    db: Session = Depends(get_db)
):
    """创建新工单"""
    # Create ticket
    ticket = Ticket(
        title=ticket_data.title,
        content=ticket_data.content,
        customer_id=ticket_data.customer_id,
        customer_name=ticket_data.customer_name,
        customer_email=ticket_data.customer_email,
        status=TicketStatus.PENDING.value
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    
    # Auto analyze if enabled
    if auto_analyze:
        try:
            agent = AgentService(db)
            await agent.analyze_ticket(ticket.id, auto_assign=True)
            db.refresh(ticket)
        except Exception as e:
            # Log error but don't fail the request
            print(f"Auto analyze failed: {e}")
    
    return TicketResponse.model_validate(ticket)


@router.put("/{ticket_id}", response_model=TicketResponse)
async def update_ticket(
    ticket_id: int,
    ticket_data: TicketUpdate,
    db: Session = Depends(get_db)
):
    """更新工单"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="工单不存在")
    
    # Update fields
    update_data = ticket_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(ticket, field, value)
    
    db.commit()
    db.refresh(ticket)
    
    return TicketResponse.model_validate(ticket)


@router.delete("/{ticket_id}")
async def delete_ticket(ticket_id: int, db: Session = Depends(get_db)):
    """删除工单"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="工单不存在")
    
    db.delete(ticket)
    db.commit()
    
    return {"message": "工单已删除", "ticket_id": ticket_id}


@router.patch("/{ticket_id}/status")
async def update_ticket_status(
    ticket_id: int,
    status_update: TicketStatusUpdate,
    db: Session = Depends(get_db)
):
    """更新工单状态"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="工单不存在")
    
    # Validate status value
    valid_statuses = [s.value for s in TicketStatus]
    if status_update.status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"无效的状态值，可选值: {valid_statuses}")
    
    ticket.status = status_update.status
    db.commit()
    db.refresh(ticket)
    
    return {"message": "状态已更新", "ticket_id": ticket_id, "status": ticket.status}


@router.post("/{ticket_id}/process", response_model=TicketProcessResponse)
async def process_ticket(
    ticket_id: int,
    action: str = Query("analyze", description="操作类型: analyze, reply, transfer"),
    db: Session = Depends(get_db)
):
    """处理工单（AI分析/生成回复/转人工）"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="工单不存在")
    
    agent = AgentService(db)
    
    if action == "analyze":
        result = await agent.analyze_ticket(ticket_id, auto_assign=True)
        
        return TicketProcessResponse(
            ticket_id=ticket_id,
            category=result.get("classification", {}).get("category"),
            priority=result.get("priority", {}).get("priority"),
            production_line=result.get("production_line", {}).get("production_line"),
            assigned_team_id=result.get("routing", {}).get("recommended_team_id"),
            assigned_team_name=result.get("routing", {}).get("recommended_team_name"),
            auto_reply=result.get("routing", {}).get("auto_reply"),
            confidence=result.get("classification", {}).get("confidence", 0),
            needs_transfer=result.get("routing", {}).get("needs_transfer", False),
            transfer_reason=result.get("routing", {}).get("transfer_reason"),
            analysis_details=result
        )
    
    elif action == "reply":
        reply = await agent.generate_reply(ticket_id)
        return TicketProcessResponse(
            ticket_id=ticket_id,
            auto_reply=reply,
            confidence=0.5
        )
    
    elif action == "transfer":
        result = agent.transfer_to_human(ticket_id)
        return TicketProcessResponse(
            ticket_id=ticket_id,
            needs_transfer=True,
            transfer_reason=result.get("reason")
        )
    
    else:
        raise HTTPException(status_code=400, detail=f"不支持的操作: {action}")


@router.post("/transfer/{ticket_id}")
async def transfer_to_human(
    ticket_id: int,
    reason: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """转人工处理"""
    agent = AgentService(db)
    result = agent.transfer_to_human(ticket_id, reason)
    
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error"))
    
    return result


@router.post("/batch-process")
async def batch_process_tickets(
    ticket_ids: List[int],
    action: str = Query("analyze"),
    db: Session = Depends(get_db)
):
    """批量处理工单"""
    results = []
    agent = AgentService(db)
    
    for ticket_id in ticket_ids:
        try:
            if action == "analyze":
                result = await agent.analyze_ticket(ticket_id, auto_assign=True)
                results.append({
                    "ticket_id": ticket_id,
                    "success": True,
                    "category": result.get("classification", {}).get("category"),
                    "priority": result.get("priority", {}).get("priority")
                })
        except Exception as e:
            results.append({
                "ticket_id": ticket_id,
                "success": False,
                "error": str(e)
            })
    
    return {
        "total": len(ticket_ids),
        "processed": sum(1 for r in results if r.get("success")),
        "failed": sum(1 for r in results if not r.get("success")),
        "results": results
    }


@router.get("/stats/overview")
async def get_stats(db: Session = Depends(get_db)):
    """获取工单统计概览"""
    total = db.query(Ticket).count()
    
    status_counts = {}
    for status in TicketStatus:
        count = db.query(Ticket).filter(Ticket.status == status.value).count()
        status_counts[status.value] = count
    
    category_counts = {}
    categories = db.query(Ticket.category).distinct().all()
    for (cat,) in categories:
        if cat:
            count = db.query(Ticket).filter(Ticket.category == cat).count()
            category_counts[cat] = count
    
    priority_counts = {}
    priorities = ["P0", "P1", "P2", "P3"]
    for p in priorities:
        count = db.query(Ticket).filter(Ticket.priority == p).count()
        priority_counts[p] = count
    
    return {
        "total": total,
        "by_status": status_counts,
        "by_category": category_counts,
        "by_priority": priority_counts
    }
