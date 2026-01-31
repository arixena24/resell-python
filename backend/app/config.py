from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./dev.db"
    jwt_secret: str = "dev-secret-change-me"
    jwt_alg: str = "HS256"
    jwt_exp_minutes: int = 60 * 24 * 7

    aws_region: str = "us-east-1"
    s3_bucket: Optional[str] = None

settings = Settings()
