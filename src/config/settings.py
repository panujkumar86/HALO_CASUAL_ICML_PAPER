import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field, validator


class Settings(BaseSettings):
    APP_NAME: str = "Causal Discovery Platform"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = Field(default=False, env="DEBUG")
    ENVIRONMENT: str = Field(default="production", env="ENVIRONMENT")
    
    API_HOST: str = Field(default="0.0.0.0", env="API_HOST")
    API_PORT: int = Field(default=8000, env="API_PORT")
    API_WORKERS: int = Field(default=4, env="API_WORKERS")
    
    SECRET_KEY: str = Field(..., env="SECRET_KEY")
    API_KEY_HEADER: str = "X-API-Key"
    ALLOWED_HOSTS: list[str] = Field(default=["*"], env="ALLOWED_HOSTS")
    CORS_ORIGINS: list[str] = Field(default=[], env="CORS_ORIGINS")
    
    RATE_LIMIT_PER_MINUTE: int = Field(default=60, env="RATE_LIMIT_PER_MINUTE")
    RATE_LIMIT_PER_HOUR: int = Field(default=1000, env="RATE_LIMIT_PER_HOUR")
    
    DATABASE_URL: str = Field(default="sqlite:///./causal_discovery.db", env="DATABASE_URL")
    REDIS_URL: str = Field(default="redis://localhost:6379/0", env="REDIS_URL")
    
    MAX_VARIABLES: int = Field(default=1000, env="MAX_VARIABLES")
    MAX_SAMPLES: int = Field(default=100000, env="MAX_SAMPLES")
    TIMEOUT_SECONDS: int = Field(default=3600, env="TIMEOUT_SECONDS")
    
    CELERY_BROKER_URL: str = Field(default="redis://localhost:6379/1", env="CELERY_BROKER_URL")
    CELERY_RESULT_BACKEND: str = Field(default="redis://localhost:6379/2", env="CELERY_RESULT_BACKEND")
    
    SENTRY_DSN: Optional[str] = Field(default=None, env="SENTRY_DSN")
    PROMETHEUS_PORT: int = Field(default=9090, env="PROMETHEUS_PORT")
    
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    LOG_FORMAT: str = "json"
    
    DATA_DIR: str = Field(default="./data", env="DATA_DIR")
    CACHE_DIR: str = Field(default="./cache", env="CACHE_DIR")
    RESULTS_DIR: str = Field(default="./results", env="RESULTS_DIR")
    
    @validator("SECRET_KEY")
    def validate_secret_key(cls, v):
        if len(v) < 32:
            raise ValueError("SECRET_KEY must be at least 32 characters")
        return v
    
    @validator("ENVIRONMENT")
    def validate_environment(cls, v):
        allowed = ["development", "staging", "production"]
        if v not in allowed:
            raise ValueError(f"ENVIRONMENT must be one of {allowed}")
        return v
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
        extra = "ignore"


settings = Settings()

for directory in [settings.DATA_DIR, settings.CACHE_DIR, settings.RESULTS_DIR]:
    os.makedirs(directory, exist_ok=True)
