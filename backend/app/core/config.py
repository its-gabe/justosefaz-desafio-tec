from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "PayFlow Analytics API"
    app_env: str = "development"
    database_url: str = "postgresql+asyncpg://payflow:payflow@localhost:5432/payflow"
    pagsmile_base_url: str = "https://gateway-test.pagsmile.com"
    pagsmile_app_id: str = ""
    pagsmile_security_key: SecretStr = SecretStr("")
    pagsmile_webhook_secret: SecretStr = SecretStr("")
    cors_origins: str = "http://localhost:3000"

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )


settings = Settings()
