import os

from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("BASE_URL", "http://localhost:8000/")

POSTGRES_USER = os.getenv("POSTGRES_USER", "shortener")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "shortener")
POSTGRES_DB = os.getenv("POSTGRES_DB", "shortener")
POSTGRES_ENV = os.getenv("POSTGRES_ENV", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")


def get_postgres_url() -> str:
    return f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_ENV}:{POSTGRES_PORT}/{POSTGRES_DB}"
