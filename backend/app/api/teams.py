"""Team API routes"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models.team import Team
from app.schemas.team import TeamCreate, TeamUpdate, TeamResponse, TeamListResponse

router = APIRouter(prefix="/teams", tags=["客服组管理"])


@router.get("/", response_model=TeamListResponse)
async def list_teams(db: Session = Depends(get_db)):
    """获取所有客服组"""
    teams = db.query(Team).filter(Team.is_active == True).all()
    
    return TeamListResponse(
        total=len(teams),
        items=[TeamResponse.model_validate(t) for t in teams]
    )


@router.get("/all")
async def list_all_teams(include_inactive: bool = False, db: Session = Depends(get_db)):
    """获取所有客服组（包括停用的）"""
    query = db.query(Team)
    if not include_inactive:
        query = query.filter(Team.is_active == True)
    
    teams = query.all()
    
    return {
        "total": len(teams),
        "items": [
            {
                "id": t.id,
                "name": t.name,
                "description": t.description,
                "categories": t.categories,
                "production_lines": t.production_lines,
                "max_capacity": t.max_capacity,
                "current_load": t.current_load,
                "is_active": t.is_active
            }
            for t in teams
        ]
    }


@router.get("/{team_id}", response_model=TeamResponse)
async def get_team(team_id: int, db: Session = Depends(get_db)):
    """获取客服组详情"""
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="客服组不存在")
    return TeamResponse.model_validate(team)


@router.get("/{team_id}/stats")
async def get_team_stats(team_id: int, db: Session = Depends(get_db)):
    """获取客服组统计"""
    from app.models.ticket import Ticket
    from app.models.user import User
    
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="客服组不存在")
    
    # Ticket stats
    total_tickets = db.query(Ticket).filter(Ticket.assigned_team_id == team_id).count()
    
    # Member count
    member_count = db.query(User).filter(User.team_id == team_id).count()
    
    return {
        "team_id": team_id,
        "team_name": team.name,
        "max_capacity": team.max_capacity,
        "current_load": team.current_load,
        "available_slots": team.max_capacity - team.current_load,
        "utilization_rate": round((team.current_load / team.max_capacity * 100) if team.max_capacity > 0 else 0, 2),
        "total_tickets": total_tickets,
        "member_count": member_count
    }


@router.post("/", response_model=TeamResponse, status_code=201)
async def create_team(team_data: TeamCreate, db: Session = Depends(get_db)):
    """创建客服组"""
    # Check if name exists
    existing = db.query(Team).filter(Team.name == team_data.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="客服组名称已存在")
    
    team = Team(
        name=team_data.name,
        description=team_data.description,
        categories=team_data.categories,
        production_lines=team_data.production_lines,
        max_capacity=team_data.max_capacity
    )
    db.add(team)
    db.commit()
    db.refresh(team)
    
    return TeamResponse.model_validate(team)


@router.put("/{team_id}", response_model=TeamResponse)
async def update_team(
    team_id: int,
    team_data: TeamUpdate,
    db: Session = Depends(get_db)
):
    """更新客服组"""
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="客服组不存在")
    
    # Check if name conflicts
    if team_data.name and team_data.name != team.name:
        existing = db.query(Team).filter(Team.name == team_data.name).first()
        if existing:
            raise HTTPException(status_code=400, detail="客服组名称已存在")
    
    update_data = team_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(team, field, value)
    
    db.commit()
    db.refresh(team)
    
    return TeamResponse.model_validate(team)


@router.delete("/{team_id}")
async def delete_team(team_id: int, db: Session = Depends(get_db)):
    """删除客服组（软删除）"""
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="客服组不存在")
    
    # Soft delete
    team.is_active = False
    db.commit()
    
    return {"message": "客服组已停用", "team_id": team_id}


@router.post("/{team_id}/reset-load")
async def reset_team_load(team_id: int, db: Session = Depends(get_db)):
    """重置客服组负载计数"""
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="客服组不存在")
    
    team.current_load = 0
    db.commit()
    
    return {
        "message": "负载已重置",
        "team_id": team_id,
        "current_load": 0
    }
