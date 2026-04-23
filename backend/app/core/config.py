"""Application configuration"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    APP_NAME: str = "客服工单分流智能体"
    DEBUG: bool = True
    API_PREFIX: str = "/api/v1"
    
    # Database
    DATABASE_URL: str = "mysql+pymysql://root:password@localhost:3306/ticket_agent"
    
    # LLM Configuration
    LLM_PROVIDER: str = "openai"  # "openai" or "local"
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"
    MODEL_NAME: str = "gpt-3.5-turbo"
    
    # Local LLM (when LLM_PROVIDER="local")
    LOCAL_MODEL_URL: str = "http://localhost:8000/v1"
    LOCAL_MODEL_NAME: str = "chatglm3-6b"
    
    # Agent Settings
    FAQ_CONFIDENCE_THRESHOLD: float = 0.5
    AUTO_CLASSIFY_ENABLED: bool = True
    AUTO_PRIORITY_ENABLED: bool = True
    
    # Priority Keywords
    URGENT_KEYWORDS: list = ["紧急", "急", "马上", "立刻", "严重", "崩溃", "宕机"]
    HIGH_PRIORITY_KEYWORDS: list = ["重要", "问题", "故障", "无法", "不能", "错误"]
    
    # Ticket Categories
    TICKET_CATEGORIES: list = [
        "咨询", "投诉", "建议", "技术支持", "退款",
        "账号问题", "支付问题", "产品问题", "物流问题", "其他"
    ]
    
    # Production Lines
    PRODUCTION_LINES: list = [
        "电商平台", "支付系统", "物流系统", "客服系统", "其他"
    ]
    
    # Feishu (Lark) Webhook
    FEISHU_WEBHOOK_URL: str = ""
    FEISHU_WEBHOOK_ENABLED: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
