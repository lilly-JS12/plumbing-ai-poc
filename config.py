from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    GEMINI_API_KEY: str
    GEMINI_API_URL: str
    GEMINI_MODEL: str

    LANGCHAIN_MODE: str

    APP_HOST: str
    APP_PORT: int
    LOG_LEVEL: str

    UPLOAD_DIR: str
    TORCH_DEVICE: str

    class Config:
        env_file = ".env"

settings = Settings()
