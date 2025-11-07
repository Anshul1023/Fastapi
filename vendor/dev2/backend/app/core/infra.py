from slowapi import Limiter
from slowapi.util import get_remote_address
from redis import Redis

# Rate limiter (by client IP)
limiter = Limiter(key_func=get_remote_address)

from app.core.config import get_settings
settings = get_settings()
# host/port are now taken from environment variables set in docker‑compose
redis_client = Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    decode_responses=True,
)

