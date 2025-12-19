from typing import Generic, Protocol, TypeVar

from app.core.auth.models import AuthContext

InputT = TypeVar("InputT")
OutputT = TypeVar("OutputT")


class BaseMCP(Protocol, Generic[InputT, OutputT]):
    async def execute(self, input_data: InputT, ctx: AuthContext) -> OutputT:  # pragma: no cover
        ...
