from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    organization_id: str = "eurotrans-group"
    log_level: str = "INFO"
    api_cors_origins: str = "http://localhost:3000,http://localhost:3360,http://127.0.0.1:3360"
    sample_output_dir: str = "data/samples"
    llm_provider: str = "mock"
    llm_timeout_seconds: int = 30
    llm_max_tokens: int = 1024
    llm_budget_usd_per_day: float = 0.0
    jwt_secret: str = "change-me-local-only"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    gold_dir: str = "data/gold"


@lru_cache
def get_settings() -> Settings:
    return Settings()
