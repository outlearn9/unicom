from pydantic_settings import BaseSettings
from typing import List, Optional, Dict, Any

class Settings(BaseSettings):
    PROJECT_NAME: str = "UniComm Hub"
    VERSION: str = "0.1.0"
    API_V1_STR: str = "/api/v1"
    
    # Security
    SECRET_KEY: str = "your-secret-key-here"  # Change in production
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
    
    # APIs and Integration
    OPENROUTER_API_KEY: Optional[str] = None
    OPENROUTER_API_URL: str = "https://openrouter.ai/api/v1"
    
    # Microsoft Teams & Calendar
    MS_TENANT_ID: Optional[str] = None
    MS_CLIENT_ID: Optional[str] = None
    MS_CLIENT_SECRET: Optional[str] = None
    
    # Google Calendar
    GOOGLE_CALENDAR_CREDENTIALS: Dict[str, Any] = {}
    
    # Apple Calendar
    APPLE_CALENDAR_USERNAME: Optional[str] = None
    APPLE_CALENDAR_PASSWORD: Optional[str] = None
    
    # Zoho Calendar
    ZOHO_CLIENT_ID: Optional[str] = None
    ZOHO_CLIENT_SECRET: Optional[str] = None
    ZOHO_REFRESH_TOKEN: Optional[str] = None
    
    # Yahoo Calendar
    YAHOO_CLIENT_ID: Optional[str] = None
    YAHOO_CLIENT_SECRET: Optional[str] = None
    YAHOO_REFRESH_TOKEN: Optional[str] = None
    
    # Services URLs
    EMAIL_SERVICE_URL: Optional[str] = None
    WHATSAPP_SERVICE_URL: Optional[str] = None
    SLACK_SERVICE_URL: Optional[str] = None
    TEAMS_SERVICE_URL: Optional[str] = None
    
    # Database
    DATABASE_URL: str = "sqlite:///./unicomm.db"  # Default SQLite, change in production
    
    # MCP Configuration
    MCP_ENABLED: bool = True
    MCP_PROVIDERS: List[str] = []
    
    class Config:
        env_file = ".env"

settings = Settings()
