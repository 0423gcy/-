"""Router Service - Ticket routing and team assignment"""
from typing import Dict, Any, Optional, List
from sqlalchemy.orm import Session
from app.models.team import Team
from app.models.user import User


class RouterService:
    """Ticket routing and team assignment service"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_all_teams(self) -> List[Dict[str, Any]]:
        """Get all active teams"""
        teams = self.db.query(Team).filter(Team.is_active == True).all()
        return [
            {
                "id": team.id,
                "name": team.name,
                "categories": team.categories,
                "production_lines": team.production_lines,
                "max_capacity": team.max_capacity,
                "current_load": team.current_load,
                "available_slots": team.max_capacity - team.current_load
            }
            for team in teams
        ]
    
    def _parse_list_field(self, field_value: str) -> List[str]:
        """Parse comma-separated field into list"""
        if not field_value:
            return []
        return [item.strip().lower() for item in field_value.split(',')]
    
    def _calculate_team_score(
        self,
        team: Team,
        category: Optional[str],
        production_line: Optional[str],
        priority: Optional[str]
    ) -> float:
        """
        Calculate team suitability score for a ticket
        
        Higher score = better fit
        """
        score = 0.0
        
        # Category match (most important)
        team_categories = self._parse_list_field(team.categories)
        if category and team_categories:
            category_lower = category.lower()
            if category_lower in team_categories:
                score += 50
            # Partial match
            for tc in team_categories:
                if tc in category_lower or category_lower in tc:
                    score += 30
                    break
        
        # Production line match
        team_lines = self._parse_list_field(team.production_lines)
        if production_line and team_lines:
            line_lower = production_line.lower()
            if line_lower in team_lines:
                score += 30
            for tl in team_lines:
                if tl in line_lower or line_lower in tl:
                    score += 20
                    break
        
        # Capacity availability
        available = team.max_capacity - team.current_load
        if available > 0:
            # Prefer teams with more available capacity
            capacity_score = min(20, (available / team.max_capacity) * 20)
            score += capacity_score
        else:
            # Penalize full teams
            score -= 100
        
        # Priority handling bonus
        if priority == "P0":
            # For critical issues, prefer teams with lower load
            score += (team.max_capacity - team.current_load) * 2
        
        return score
    
    def find_best_team(
        self,
        category: Optional[str] = None,
        production_line: Optional[str] = None,
        priority: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Find the best team for a ticket
        
        Args:
            category: Ticket category
            production_line: Production line
            priority: Ticket priority
            
        Returns:
            Best matching team or None
        """
        teams = self.db.query(Team).filter(Team.is_active == True).all()
        
        if not teams:
            return None
        
        # Calculate scores for all teams
        team_scores = []
        for team in teams:
            score = self._calculate_team_score(team, category, production_line, priority)
            team_scores.append((team, score))
        
        # Sort by score descending
        team_scores.sort(key=lambda x: x[1], reverse=True)
        
        # Get best team
        best_team, best_score = team_scores[0]
        
        if best_score < 0:
            # No suitable team found
            return None
        
        return {
            "team_id": best_team.id,
            "team_name": best_team.name,
            "score": best_score,
            "reason": self._get_routing_reason(
                best_team, category, production_line, priority
            )
        }
    
    def _get_routing_reason(
        self,
        team: Team,
        category: Optional[str],
        production_line: Optional[str],
        priority: Optional[str]
    ) -> str:
        """Generate human-readable routing reason"""
        reasons = []
        
        team_categories = self._parse_list_field(team.categories)
        if category and team_categories:
            category_lower = category.lower()
            if category_lower in team_categories:
                reasons.append(f"负责{category}类工单")
        
        team_lines = self._parse_list_field(team.production_lines)
        if production_line and team_lines:
            line_lower = production_line.lower()
            if line_lower in team_lines:
                reasons.append(f"负责{production_line}业务线")
        
        available = team.max_capacity - team.current_load
        if available > 0:
            reasons.append(f"当前可用坐席: {available}")
        else:
            reasons.append("团队已满负荷")
        
        if priority == "P0":
            reasons.append("紧急工单优先分配")
        
        return "; ".join(reasons) if reasons else "默认分配"
    
    def assign_ticket(
        self,
        ticket_id: int,
        team_id: Optional[int] = None,
        force: bool = False
    ) -> Dict[str, Any]:
        """
        Assign ticket to a team
        
        Args:
            ticket_id: Ticket ID
            team_id: Specific team to assign (optional)
            force: Force assignment even if team is full
            
        Returns:
            Assignment result
        """
        from app.models.ticket import Ticket
        
        ticket = self.db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if not ticket:
            return {"success": False, "error": "工单不存在"}
        
        # Get team
        if team_id:
            team = self.db.query(Team).filter(Team.id == team_id).first()
            if not team:
                return {"success": False, "error": "团队不存在"}
            
            # Check capacity
            if team.current_load >= team.max_capacity and not force:
                return {
                    "success": False,
                    "error": "团队已达到最大容量",
                    "team_id": team_id,
                    "current_load": team.current_load,
                    "max_capacity": team.max_capacity
                }
        else:
            # Auto-select best team
            best = self.find_best_team(
                ticket.category,
                ticket.production_line,
                ticket.priority
            )
            
            if not best:
                return {
                    "success": False,
                    "error": "未找到合适的团队"
                }
            
            team_id = best["team_id"]
            team = self.db.query(Team).filter(Team.id == team_id).first()
        
        # Assign
        ticket.assigned_team_id = team_id
        team.current_load += 1
        
        self.db.commit()
        
        return {
            "success": True,
            "ticket_id": ticket_id,
            "team_id": team_id,
            "team_name": team.name,
            "current_load": team.current_load,
            "max_capacity": team.max_capacity
        }
    
    def release_ticket(self, ticket_id: int) -> bool:
        """Release ticket from current team (decrement load)"""
        from app.models.ticket import Ticket
        
        ticket = self.db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if not ticket or not ticket.assigned_team_id:
            return False
        
        team = self.db.query(Team).filter(Team.id == ticket.assigned_team_id).first()
        if team and team.current_load > 0:
            team.current_load -= 1
        
        ticket.assigned_team_id = None
        self.db.commit()
        
        return True
    
    def get_team_stats(self, team_id: int) -> Optional[Dict[str, Any]]:
        """Get team statistics"""
        team = self.db.query(Team).filter(Team.id == team_id).first()
        if not team:
            return None
        
        return {
            "team_id": team.id,
            "team_name": team.name,
            "max_capacity": team.max_capacity,
            "current_load": team.current_load,
            "available_slots": team.max_capacity - team.current_load,
            "utilization_rate": (team.current_load / team.max_capacity * 100) if team.max_capacity > 0 else 0
        }
