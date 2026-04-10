from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    database_url: str = "sqlite:///./app/data/stillwater.db"
    anthropic_api_key: str = ""
    bearer_token: str = "dev-token"
    environment: str = "development"
    cors_origins: str = "*"

settings = Settings()
