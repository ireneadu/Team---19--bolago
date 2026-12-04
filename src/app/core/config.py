from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "BolaGo"
    database_url: str = "postgresql+psycopg://bolago:bolago@localhost:5432/bolago"
    secret_key: str = "dev-only-change-me"


settings = Settings()
