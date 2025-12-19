from typing import Protocol

from app.core.auth.models import AuthContext


class AuthVerifier(Protocol):
    async def verify(self, token: str) -> AuthContext:  # pragma: no cover
        ...
