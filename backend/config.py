import os
import hashlib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
APP_ENV = os.getenv("APP_ENV", "development")
APP_HOST = os.getenv("APP_HOST", "0.0.0.0")
APP_PORT = int(os.getenv("APP_PORT", "8000"))

SITE_URL = os.getenv("SITE_URL", "https://ipldynasty2.com").rstrip("/")
SITE_NAME = "IPL Franchise Dynasty Simulator 2"

IS_VERCEL = os.getenv("VERCEL") == "1"
DEFAULT_DB = "/tmp/ipl_dynasty_2.db" if IS_VERCEL else str(BASE_DIR / "data" / "ipl_dynasty_2.db")
DATABASE_PATH = os.getenv("DATABASE_PATH", DEFAULT_DB)

# Ephemeral secure fallback for dev/test if SECRET_KEY is unset
_FALLBACK_SEED = os.getenv("VERCEL_PROJECT_ID") or os.getenv("VERCEL_URL") or str(BASE_DIR)
SECRET_KEY = os.getenv("SECRET_KEY") or hashlib.sha256(f"ipl2-dev-{_FALLBACK_SEED}".encode()).hexdigest()
TOKEN_EXPIRE_HOURS = int(os.getenv("TOKEN_EXPIRE_HOURS", "720"))
RATE_LIMIT_PER_MINUTE = int(os.getenv("RATE_LIMIT_PER_MINUTE", "180"))
CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "*").split(",") if o.strip()]
