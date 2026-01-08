"""
Configuration management for Chanakya application.
Loads environment variables and provides typed configuration.
"""

from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    app_name: str = "Acharya"
    app_version: str = "1.0.0"
    environment: str = "development"
    debug: bool = True
    host: str = "0.0.0.0"
    port: int = 8000
    
    # Database
    db_host: str = "localhost"
    db_port: int = 3306
    db_user: str
    db_password: str
    db_name: str = "acharya_db"
    
    # Google Gemini
    gemini_api_key: str
    gemini_model: str = "gemini-pro"
    
    # OpenAI
    openai_api_key: Optional[str] = None
    
    # ElevenLabs
    elevenlabs_api_key: str
    elevenlabs_voice_id: str
    
    # Job Market APIs
    adzuna_app_id: Optional[str] = None
    adzuna_app_key: Optional[str] = None
    linkedin_client_id: Optional[str] = None
    linkedin_client_secret: Optional[str] = None
    
    # Email
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str
    smtp_password: str
    email_from: str
    
    # JWT
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # File Storage
    upload_dir: str = "./uploads"
    temp_dir: str = "./temp"
    output_dir: str = "./outputs"
    
    # Audio Settings
    sample_rate: int = 16000
    audio_channels: int = 1
    chunk_size: int = 1024
    
    # Redis
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "logs/chanakya.log"
    
    # CORS
    cors_origins: str = "http://localhost:3000,http://localhost:8000"
    
    # RAG Settings
    embedding_model: str = "all-MiniLM-L6-v2"
    vector_db_path: str = "./vector_db"
    chunk_size: int = 500
    chunk_overlap: int = 50
    
    # Career Simulation
    simulation_timeout: int = 300
    max_simulation_turns: int = 20
    
    # PDF Generation
    pdf_template_dir: str = "./templates/pdf"
    pdf_output_dir: str = "./outputs/pdfs"
    
    # Rate Limiting
    rate_limit_per_minute: int = 60
    
    @property
    def database_url(self) -> str:
        """Get MySQL database URL."""
        return f"mysql+pymysql://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"
    
    @property
    def cors_origins_list(self) -> list:
        """Get CORS origins as a list."""
        return [origin.strip() for origin in self.cors_origins.split(",")]
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
