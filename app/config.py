from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./lms.db"
    secret_key: str = "dev-secret-change-in-production-use-openssl-rand-hex-32"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24 * 7
    courses_json_path: Path | None = None

    def resolve_courses_path(self, backend_dir: Path) -> Path:
        if self.courses_json_path and self.courses_json_path.is_file():
            return self.courses_json_path
        return backend_dir.parent / "assets" / "data" / "courses.json"


settings = Settings()
