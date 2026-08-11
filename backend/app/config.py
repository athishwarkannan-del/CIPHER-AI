import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

class Settings:
    MISTRAL_API_KEY: str = os.getenv("MISTRAL_API_KEY", "your_mistral_api_key_here")
    MISTRAL_MODEL: str = os.getenv("MISTRAL_MODEL", "mistral-small-latest")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./cipher_ecommerce.db")
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:3000"]

settings = Settings()
