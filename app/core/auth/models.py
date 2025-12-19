from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class AuthContext:
    user_id: str
    token: str
    claims: dict[str, Any]
