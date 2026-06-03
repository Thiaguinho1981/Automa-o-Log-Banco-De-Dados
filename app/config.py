import os
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = BASE_DIR / "logs"

DATABASES = [
    "CTVoicer",
    "inlog",
    "Inlog_Teste",
]

DB_SERVER = os.getenv("DB_SERVER")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_DRIVER = os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server")
TARGET_SIZE_MB = int(os.getenv("TARGET_SIZE_MB", "64"))

TEAMS_WEBHOOK_URL = os.getenv("TEAMS_WEBHOOK_URL")
