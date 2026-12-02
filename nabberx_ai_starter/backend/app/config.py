from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str = "sqlite:///./nabberx_ai.db"
    openai_api_key: str = ""
    openai_model: str = "gpt-6"
    cors_origins: str = "http://localhost:8000,http://127.0.0.1:8000"
    app_env: str = "development"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def origins(self) -> list[str]:
        return [x.strip() for x in self.cors_origins.split(",") if x.strip()]

settings = Settings()
