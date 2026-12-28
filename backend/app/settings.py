"""Environment-based application settings."""
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuration for local development; no secrets are committed."""

    app_name: str = "Family Finance Tracker API"
    app_env: str = "development"
    database_url: str = ""
    neon_auth_base_url: str = ""
    neon_auth_jwks_url: str = ""
    api_prefix: str = "/api/v1"
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    @field_validator("cors_origins")
    @classmethod
    def include_local_development_origins(cls, origins: list[str]) -> list[str]:
        """Allow both Vite localhost spellings even when Render sets CORS_ORIGINS."""
        return list(dict.fromkeys([
            *origins,
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ]))

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
