
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    API_KEYS: str
    COURIER_TIMEOUT_SECONDS: float = 10.0
    WEBHOOK_SECRET: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True
    )


settings = Settings()
