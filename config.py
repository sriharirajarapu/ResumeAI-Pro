import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")

    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

    MAX_CONTENT_LENGTH = 5 * 1024 * 1024

    ALLOWED_EXTENSIONS = {"pdf"}

    DATABASE_PATH = os.path.join(
        "instance",
        "resume_analyzer.db"
    )

    UPLOAD_FOLDER = "uploads"

    if not SECRET_KEY:
        raise ValueError(
            "SECRET_KEY is missing from .env"
        )

    if not GEMINI_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY is missing from .env"
        )