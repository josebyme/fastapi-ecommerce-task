from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = (
        'postgresql+psycopg://username:password@localhost:5432/db_name'
    )
    jwt_secret: str = Field(min_length=32)
    jwt_algorithm: str = 'HS256'
    jwt_expiration_minutes: int = Field(default=60, gt=0)

    model_config = SettingsConfigDict(env_file='.env', extra='ignore')


settings = Settings()
