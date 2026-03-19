"""
config.py — Markaziy konfiguratsiya

Railway da environment variable lar orqali boshqariladi.
Local da .env fayl orqali (python-dotenv).
"""

import os
import logging
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

# Local .env ni yuklash (Railway da ignored — u env var ishlatadi)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


@dataclass(frozen=True)
class Config:
    BOT_TOKEN: str
    ADMIN_IDS: tuple          # immutable list
    ADMIN_USERNAME: str
    ADMIN_PASSWORD: str

    DB_PATH: str
    PORT: int

    RATE_LIMIT_REQUESTS: int
    RATE_LIMIT_WINDOW: float
    REFERRAL_VIP_THRESHOLD: int

    # Runtime
    ENV: str                  # "production" | "development"


def load_config() -> Config:
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        token = "8569171010:AAHTH6tNkVV-PZ1VU2F7xPZrBX0odRB-YaI"
        logger.warning("BOT_TOKEN env yo'q — default token ishlatilmoqda")

    raw = os.getenv("ADMIN_IDS", "").strip()
    admin_ids = tuple(
        int(x.strip()) for x in raw.split(",") if x.strip().isdigit()
    )

    # Railway da /data persistent volume, local da ./data
    default_db = "/data/bot.db" if os.path.exists("/data") else "data/bot.db"

    return Config(
        BOT_TOKEN=token,
        ADMIN_IDS=admin_ids,
        ADMIN_USERNAME=os.getenv("ADMIN_USERNAME", "milliarderlar_admin").strip(),
        ADMIN_PASSWORD=os.getenv("ADMIN_PASSWORD", "klub2026").strip(),
        DB_PATH=os.getenv("DB_PATH", default_db),
        PORT=int(os.getenv("PORT", "8080")),
        RATE_LIMIT_REQUESTS=int(os.getenv("RATE_LIMIT_REQUESTS", "3")),
        RATE_LIMIT_WINDOW=float(os.getenv("RATE_LIMIT_WINDOW", "2.0")),
        REFERRAL_VIP_THRESHOLD=int(os.getenv("REFERRAL_VIP_THRESHOLD", "10")),
        ENV=os.getenv("RAILWAY_ENVIRONMENT", os.getenv("ENV", "development")),
    )


cfg = load_config()
