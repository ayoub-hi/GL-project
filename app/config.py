from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_SECRET = "dev-only-secret-change-me-in-production"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./medqueue.db"
    jwt_secret: str = DEFAULT_SECRET
    jwt_expire_minutes: int = 60
    cors_origins: str = "http://localhost:5173"
    timezone: str = "Africa/Algiers"

    @model_validator(mode="after")
    def check_production(self):
        # Neon and Supabase give "postgresql://" URLs; we use the psycopg 3 driver.
        for prefix in ("postgresql://", "postgres://"):
            if self.database_url.startswith(prefix):
                self.database_url = (
                    "postgresql+psycopg://" + self.database_url[len(prefix) :]
                )
        if not self.database_url.startswith("sqlite") and (
            self.jwt_secret == DEFAULT_SECRET or len(self.jwt_secret) < 32
        ):
            raise ValueError("JWT_SECRET must be set to at least 32 random characters")
        return self


settings = Settings()
