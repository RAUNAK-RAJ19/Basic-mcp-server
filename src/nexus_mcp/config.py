from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="NEXUS_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    name: str = "Nexus MCP"
    version: str = "0.1.0"
    workspace: Path = Path("./workspace")
    log_level: str = "INFO"
    http_host: str = "127.0.0.1"
    http_port: int = Field(default=8000, ge=1, le=65535)
    max_file_bytes: int = Field(default=2_000_000, ge=1, le=20_000_000)
    allow_file_writes: bool = False
    allow_http_fetch: bool = False


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.workspace = settings.workspace.expanduser().resolve()
    settings.workspace.mkdir(parents=True, exist_ok=True)
    return settings
