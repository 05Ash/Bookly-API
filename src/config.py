from pydantic_settings import BaseSettings, SettingsConfigDict
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(current_dir, ".env")

class Settings(BaseSettings):
    DATABASE_URL: str = ""
    JWT_SECRET: str = ""
    JWT_ALGORITHM: str = ""
    ACCESS_TOKEN_EXPIRY: int = 0
    REFRESH_TOKEN_EXPIRY: int = 0
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    model_config = SettingsConfigDict(
        env_file = env_path,
        env_file_encoding= 'utf-8',
        extra="ignore"
    )

Config = Settings()

# print(f"DEBUG: Loaded Access Expiry: {Config.ACCESS_TOKEN_EXPIRY}")
# print(f"DEBUG: Loaded Refresh Expiry: {Config.REFRESH_TOKEN_EXPIRY}")
