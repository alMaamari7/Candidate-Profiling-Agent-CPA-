from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment or .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="CPA_",
    )

    debug: bool = False
    database_url: str = "sqlite:///./cpa.db"
    secret_key: str = "dev-secret-change-me"


    

@lru_cache
def get_settings() -> Settings:
    return Settings()