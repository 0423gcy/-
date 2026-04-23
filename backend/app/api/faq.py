"""FAQ API routes"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from app.core.database import get_db
from app.models.faq import FAQ
from app.schemas.faq import FAQCreate, FAQUpdate, FAQResponse, FAQListResponse
from app.services.faq_service import FAQService

router = APIRouter(prefix="/faq", tags=["FAQ管理"])


@router.get("/", response_model=FAQListResponse)
async def list_faqs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    is_active: Optional[bool] = None,
    search: Optional[str] = Query(None, description="搜索问题、答案或关键词"),
    db: Session = Depends(get_db)
):
    """获取FAQ列表"""
    query = db.query(FAQ)
    
    if category:
        query = query.filter(FAQ.category == category)
    if is_active is not None:
        query = query.filter(FAQ.is_active == is_active)
    
    # Search filter (question, answer, or keywords)
    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            (FAQ.question.like(search_pattern)) |
            (FAQ.answer.like(search_pattern)) |
            (FAQ.keywords.like(search_pattern))
        )
    
    total = query.count()
    offset = (page - 1) * page_size
    faqs = query.order_by(FAQ.created_at.desc()).offset(offset).limit(page_size).all()
    
    return FAQListResponse(
        total=total,
        items=[FAQResponse.model_validate(f) for f in faqs],
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size
    )


@router.get("/search")
async def search_faq(
    q: str = Query(..., min_length=1, description="搜索关键词"),
    category: Optional[str] = None,
    limit: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db)
):
    """搜索FAQ"""
    faq_service = FAQService(db)
    results = faq_service.search_faqs(q, category, limit)
    
    return {
        "query": q,
        "results": results,
        "total": len(results)
    }


@router.get("/{faq_id}", response_model=FAQResponse)
async def get_faq(faq_id: int, db: Session = Depends(get_db)):
    """获取FAQ详情"""
    faq = db.query(FAQ).filter(FAQ.id == faq_id).first()
    if not faq:
        raise HTTPException(status_code=404, detail="FAQ不存在")
    
    # Increment view count
    faq_service = FAQService(db)
    faq_service.increment_view(faq_id)
    
    return FAQResponse.model_validate(faq)


@router.post("/", response_model=FAQResponse, status_code=201)
async def create_faq(
    faq_data: FAQCreate,
    db: Session = Depends(get_db)
):
    """创建FAQ"""
    faq = FAQ(
        question=faq_data.question,
        answer=faq_data.answer,
        category=faq_data.category,
        keywords=faq_data.keywords
    )
    db.add(faq)
    db.commit()
    db.refresh(faq)
    
    return FAQResponse.model_validate(faq)


@router.put("/{faq_id}", response_model=FAQResponse)
async def update_faq(
    faq_id: int,
    faq_data: FAQUpdate,
    db: Session = Depends(get_db)
):
    """更新FAQ"""
    faq = db.query(FAQ).filter(FAQ.id == faq_id).first()
    if not faq:
        raise HTTPException(status_code=404, detail="FAQ不存在")
    
    update_data = faq_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(faq, field, value)
    
    db.commit()
    db.refresh(faq)
    
    return FAQResponse.model_validate(faq)


@router.delete("/{faq_id}")
async def delete_faq(faq_id: int, db: Session = Depends(get_db)):
    """删除FAQ"""
    faq = db.query(FAQ).filter(FAQ.id == faq_id).first()
    if not faq:
        raise HTTPException(status_code=404, detail="FAQ不存在")
    
    db.delete(faq)
    db.commit()
    
    return {"message": "FAQ已删除", "faq_id": faq_id}


@router.post("/{faq_id}/toggle")
async def toggle_faq(faq_id: int, db: Session = Depends(get_db)):
    """启用/禁用FAQ"""
    faq = db.query(FAQ).filter(FAQ.id == faq_id).first()
    if not faq:
        raise HTTPException(status_code=404, detail="FAQ不存在")
    
    faq.is_active = not faq.is_active
    db.commit()
    
    return {
        "faq_id": faq_id,
        "is_active": faq.is_active,
        "message": "已启用" if faq.is_active else "已禁用"
    }


@router.get("/stats/overview")
async def get_faq_stats(db: Session = Depends(get_db)):
    """获取FAQ统计信息"""
    total = db.query(FAQ).count()
    active = db.query(FAQ).filter(FAQ.is_active == True).count()
    
    # Calculate overall stats
    total_views = sum(f.view_count for f in db.query(FAQ).all())
    total_matches = sum(f.match_count for f in db.query(FAQ).all())
    total_success = sum(f.success_count for f in db.query(FAQ).all())
    
    avg_success_rate = (total_success / total_matches * 100) if total_matches > 0 else 0
    
    return {
        "total": total,
        "active": active,
        "inactive": total - active,
        "total_views": total_views,
        "total_matches": total_matches,
        "total_successful_matches": total_success,
        "average_success_rate": round(avg_success_rate, 2)
    }
