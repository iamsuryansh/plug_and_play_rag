try:
    from pydantic_settings import BaseSettings
except ImportError:
    from pydantic import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    # API Keys
    gemini_api_key: Optional[str] = None
    openai_api_key: Optional[str] = None
    
    # User Database Connection (for RAG context)
    user_database_type: str = "postgresql"
    user_database_url: str = "postgresql://user:password@localhost:5432/your_database"
    user_mongodb_url: str = "mongodb://localhost:27017/your_database"
    
    # Vector Database
    chroma_persist_dir: str = "./data/chroma_db"
    
    # App Configuration
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    debug: bool = False
    
    # LLM Configuration
    default_llm: str = "gemini"
    max_tokens: int = 1000
    temperature: float = 0.7
    
    # Document Processing
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    allowed_extensions: str = "pdf,txt,md"  # Comma-separated list
    
    # Folder Processing
    document_folders: str = "./documents,./data/documents"  # Comma-separated folders
    auto_process_folders: bool = False  # Auto-process files in folders on startup
    folder_scan_interval: int = 300  # Seconds between folder scans (0 = disabled)
    
    @property
    def allowed_extensions_list(self) -> list:
        """Get allowed extensions as a list"""
        return [ext.strip() for ext in self.allowed_extensions.split(",") if ext.strip()]
    
    @property  
    def document_folders_list(self) -> list:
        """Get document folders as a list"""
        return [folder.strip() for folder in self.document_folders.split(",") if folder.strip()]
    
    # Logging
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = False

# Global settings instance
settings = Settings()