"""API routes"""
from app.api.tickets import router as tickets_router
from app.api.faq import router as faq_router
from app.api.teams import router as teams_router
from app.api.users import router as users_router
from app.api.agent import router as agent_router

__all__ = [
    "tickets_router",
    "faq_router",
    "teams_router",
    "users_router",
    "agent_router"
]
