from slowapi import Limiter
from slowapi.util import get_remote_address

from src.config.environment import settings

limiter = Limiter(
    key_func=get_remote_address,
    default_limits=[
        f"{settings.RATE_LIMIT_MAX_REQUESTS}/{settings.RATE_LIMIT_WINDOW_SECONDS}seconds"
    ],
)
