from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "PayFlow Analytics API"
    app_env: str = "development"
    database_url: str = "postgresql+asyncpg://payflow:payflow@localhost:5432/payflow"
    public_api_url: str = "http://localhost:8000"
    frontend_url: str = "http://localhost:3000"
    juntosefaz_base_url: str = "https://www.juntosefaz.com.br/gateway/api/v1"
    juntosefaz_api_token: SecretStr = SecretStr("")
    juntosefaz_timeout_seconds: float = 15.0
    pagsmile_base_url: str = "https://gateway-test.pagsmile.com"
    pagsmile_app_id: str = ""
    pagsmile_security_key: SecretStr = SecretStr("")
    pagsmile_webhook_secret: SecretStr = SecretStr("")
    pagsmile_timeout_seconds: float = 15.0
    pagsmile_signature_tolerance_seconds: int = 300
    cors_origins: str = "http://localhost:3000"

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )


settings = Settings()
