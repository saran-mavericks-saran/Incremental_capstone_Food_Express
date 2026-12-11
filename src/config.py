import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")


@dataclass(frozen=True)
class DatabaseConfig:
    driver : str = os.getenv("DB_DRIVER")
    username : str = os.getenv("DB_USERNAME")
    password : str = os.getenv("DB_PASSWORD")
    host : str = os.getenv("DB_HOST")
    port : int = os.getenv("DB_PORT")
    database : str = os.getenv("DB_NAME")
    trusted_connection : bool = os.getenv("DB_TRUSTED_CONNECTION").lower() in ("yes", "true", "1")

settings = DatabaseConfig()
