from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    organization_id: str = "eurotrans-group"
    log_level: str = "INFO"
    api_cors_origins: str = "http://localhost:3000"
    sample_output_dir: str = "data/samples"
    llm_provider: str = "mock"
    llm_timeout_seconds: int = 30
    llm_max_tokens: int = 1024
    llm_budget_usd_per_day: float = 0.0


@lru_cache
def get_settings() -> Settings:
    return Settings()
