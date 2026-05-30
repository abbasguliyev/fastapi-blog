from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

class Settings(BaseSettings):
    SECRET_KEY: str
    DEBUG: bool = True
    
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MIN: int = 30
    REFRESH_TOKEN_EXPIRE_DAY: int = 7

    BROKER_URL: str
    BACKEND_URL: str
    
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str
    POSTGRES_HOST: str
    POSTGRES_PORT: int = 5432

    MAIL_FROM: str
    MAIL_PASSWORD: str
    MAIL_HOST: str = "smtp.gmail.com"
    MAIL_PORT: int = 587

    REDIS_URL: str

    @property
    def url(self):
        return URL.create(
            drivername="postgresql+asyncpg",
            username=self.POSTGRES_USER,
            password=self.POSTGRES_PASSWORD,
            database=self.POSTGRES_DB,
            host=self.POSTGRES_HOST,
            port=self.POSTGRES_PORT
        )

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True)

settings = Settings() 