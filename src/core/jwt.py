from datetime import datetime, timedelta
from typing import Any, Dict, Optional

from jose import jwt

from src.config.environment import settings


class JWTManager:
    """JWT token management."""

    def __init__(self) -> None:
        """Initialize JWT manager with settings."""
        self.secret: str = settings.JWT_SECRET
        self.algorithm: str = settings.JWT_ALGORITHM
        self.refresh_secret: str = settings.JWT_REFRESH_SECRET
        self.access_token_expire_minutes: int = settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES
        self.refresh_token_expire_minutes: int = (
            settings.JWT_REFRESH_TOKEN_EXPIRE_MINUTES
        )

    def create_access_token(
        self, data: Dict[str, Any], expires_delta: Optional[timedelta] = None
    ) -> str:
        """Create access token with expiration."""
        to_encode: Dict[str, Any] = data.copy()
        expire: datetime = datetime.utcnow() + (
            expires_delta or timedelta(minutes=self.access_token_expire_minutes)
        )
        to_encode.update({"exp": expire})
        token: str = jwt.encode(to_encode, self.secret, algorithm=self.algorithm)
        return token

    def create_refresh_token(self, data: Dict[str, Any]) -> str:
        """Create refresh token with longer expiration."""
        to_encode: Dict[str, Any] = data.copy()
        expire: datetime = datetime.utcnow() + timedelta(
            minutes=self.refresh_token_expire_minutes
        )
        to_encode.update({"exp": expire})
        token: str = jwt.encode(
            to_encode, self.refresh_secret, algorithm=self.algorithm
        )
        return token

    def verify_token(self, token: str, secret: Optional[str] = None) -> Dict[str, Any]:
        """Verify and decode JWT token."""
        if secret is None:
            secret = self.secret
        return jwt.decode(token, secret, algorithms=[self.algorithm])

    def verify_refresh_token(self, token: str) -> Dict[str, Any]:
        """Verify and decode refresh token."""
        return jwt.decode(token, self.refresh_secret, algorithms=[self.algorithm])


# Singleton instance
jwt_manager: JWTManager = JWTManager()
