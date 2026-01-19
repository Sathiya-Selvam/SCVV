"""
Application Settings (Pydantic Settings)

Why we do this BEFORE writing features:
- Academic: demonstrates proper configuration management.
- Industry: avoids hardcoding paths/URLs inside code.

Reads environment variables (later we will use a `.env` file locally).
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # Database
    mongodb_url: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "certificate_verification"

    # OCR
    tesseract_path: str = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

    # Paths
    upload_dir: str = "./uploads"
    model_path: str = "./ml_colab/models"

    # Limits
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    allowed_extensions: str = "jpg,jpeg,png,pdf"

    # CORS
    cors_origins: str = "http://localhost:5173,http://localhost:3000"


settings = Settings()

