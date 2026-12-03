from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application, database, and JWT security settings."""

    database_url: str = "sqlite:///./aster_dev.db"
    db_pool_size: int = 5
    db_max_overflow: int = 10
    db_echo: bool = False

    # JWT Security (override JWT_SECRET_KEY via .env in production)
    jwt_secret_key: str = "aster-dev-secret-change-in-production-32bytes"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 120

    # File Upload & CORS
    upload_dir: str = "uploads/resumes"
    max_resume_bytes: int = 5 * 1024 * 1024  # 5 MB
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Bootstrap Administrator (override via DEFAULT_ADMIN_EMAIL / DEFAULT_ADMIN_PASSWORD in production)
    default_admin_email: str = "admin@aster.edu"
    default_admin_password: str = "Admin@123"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        origins: list[str] = []
        for raw in self.cors_origins.split(","):
            origin = raw.strip().rstrip("/")
            if not origin:
                continue
            if not (origin.startswith("http://") or origin.startswith("https://")):
                origin = f"https://{origin}"
            origins.append(origin)
        return origins


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
