"""Configuration from the environment. Every variable starts with SKS_."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SKS_", env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://sks:sks@localhost:5432/sks"

    # Stand-in for the sign-in that does not exist yet (SKS-16): the client says
    # which person it acts for. Anyone can be anyone. Never enable with real data.
    demo_sign_in: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()
