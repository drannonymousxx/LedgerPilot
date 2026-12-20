from pydantic_settings import BaseSettings
from typing import List, Union, Optional
from urllib.parse import urlsplit
from pydantic import field_validator, model_validator


LOCAL_DATABASE_URL = "postgresql://postgres:postgres@127.0.0.1:5432/ledgerpilot"


class Settings(BaseSettings):
    ENVIRONMENT: str = "development"
    ALLOW_UNVERIFIED_JWT: bool = False

    RATE_LIMIT_JOIN_ORG: str = "5/minute"
    RATE_LIMIT_SET_PASSWORD: str = "5/minute"
    RATE_LIMIT_IMPORT: str = "3/minute"

    # Default local development PostgreSQL database connection string
    DATABASE_URL: str = LOCAL_DATABASE_URL

    CORS_ORIGINS: Union[str, List[str]] = ["http://localhost:3000"]
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL: str = "gemini-flash-latest"

    SUPABASE_URL: Optional[str] = None
    SUPABASE_JWT_SECRET: Optional[str] = None
    SUPABASE_ANON_KEY: Optional[str] = None

    @model_validator(mode="after")
    def validate_production_settings(self):
        if self.ENVIRONMENT.strip().lower() == "production":
            if not self.DATABASE_URL or urlsplit(self.DATABASE_URL).password == "postgres":
                raise ValueError("Configure a dedicated DATABASE_URL in production")
            if self.SUPABASE_URL and not self.SUPABASE_URL.startswith("https://"):
                raise ValueError("SUPABASE_URL must use HTTPS in production")
            if not self.SUPABASE_URL and not self.SUPABASE_JWT_SECRET:
                raise ValueError("Configure Supabase authentication in production")
            if "*" in self.CORS_ORIGINS:
                raise ValueError("Use explicit frontend origins in production")
        return self


    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",") if i.strip()]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    class Config:
        env_file = ".env"
        extra = "ignore"
        hide_input_in_errors = True


settings = Settings()
