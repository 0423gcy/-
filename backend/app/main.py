"""FastAPI application entry point"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import init_db
from app.api import (
    tickets_router,
    faq_router,
    teams_router,
    users_router,
    agent_router
)

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="客服工单分流智能体 - 自动分类、优先级判断、FAQ智能问答",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers
app.include_router(tickets_router, prefix=settings.API_PREFIX)
app.include_router(faq_router, prefix=settings.API_PREFIX)
app.include_router(teams_router, prefix=settings.API_PREFIX)
app.include_router(users_router, prefix=settings.API_PREFIX)
app.include_router(agent_router, prefix=settings.API_PREFIX)


@app.on_event("startup")
async def startup_event():
    """Initialize on startup"""
    print(f"[START] {settings.APP_NAME} starting...")
    try:
        init_db()
        print("[OK] Database initialized")
    except Exception as e:
        print(f"[WARN] Database init failed: {e}")
    print("[OK] Service started")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": settings.APP_NAME,
        "version": "1.0.0",
        "docs": "/docs",
        "status": "running"
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}


# Export app for uvicorn
__all__ = ["app"]
