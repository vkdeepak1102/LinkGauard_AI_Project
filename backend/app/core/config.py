from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "LinkGuard AI"
    DEBUG: bool = False
    DATABASE_URL: str = ""
    ALLOWED_ORIGINS: str = "*"

    def validate_setup(self):
        from app.core.logger import setup_logger
        logger = setup_logger(__name__)
        if not self.DATABASE_URL:
            logger.error("DATABASE_URL is not set!")


settings = Settings()