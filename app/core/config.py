from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_ignore_empty=True,
        extra="ignore",
    )

    app_name: str = "TaskFlow"
    database_url: str = "sqlite:///./todo.db"
    auth0_domain: str = ""
    auth0_client_id: str = ""
    auth0_api_audience: str = ""
    auth0_algorithms: tuple[str, ...] = ("RS256",)


settings = Settings()
