from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Banking Simulator API"
    debug: bool = False
    mongodb_url: str = ""
    mongodb_database: str = "bankingapi"
    
    JWT_SECRET: str = ""
    JWT_ALGORITHM: str ="HS256"
    JWT_EXPIRE_MINUTES: int =30

    model_config = SettingsConfigDict(
        env_file=".env"
    )


settings = Settings() 