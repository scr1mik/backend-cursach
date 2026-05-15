from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Social Network API"
    secret_key: str = "change_me_in_env"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24

    postgres_user: str = "postgres"
    postgres_password: str = "postgres"
    postgres_db: str = "social_network"
    postgres_host: str = "postgres"
    postgres_port: int = 5432

    mongodb_url: str = "mongodb://mongo:27017"
    mongodb_db_name: str = "social_network"

    redis_url: str = "redis://redis:6379/0"

    cors_origins: str = "http://localhost,http://localhost:80,http://localhost:5173"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def sync_database_url(self) -> str:
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
