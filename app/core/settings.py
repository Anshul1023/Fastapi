from pydantic_settings import BaseSettings
class Settings(BaseSettings):
    SECRET_KEY: str = "change_me_in_prod"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
settings = Settings()
