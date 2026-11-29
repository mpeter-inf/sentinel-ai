from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SENTINEL_", extra="ignore")
    database_url: SecretStr = SecretStr("")


@lru_cache
def settings() -> Settings:
    return Settings()
