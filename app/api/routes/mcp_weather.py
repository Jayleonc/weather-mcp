from fastapi import APIRouter, Depends

from app.api.deps import get_auth_context
from app.core.auth.models import AuthContext
from app.mcp.weather_mcp import WeatherCurrentMCP
from app.schemas.weather import WeatherCurrentInput, WeatherCurrentResult

router = APIRouter()


@router.get("/mcp/weather", response_model=WeatherCurrentResult)
async def mcp_weather(
    # 不传参数，此时 FastAPI 会尝试根据类型自动解析依赖（如 Pydantic 模型）。
    q: WeatherCurrentInput = Depends(),
    # 在进入mcp_weather之前，已经通过了auth_client的验证
    ctx: AuthContext = Depends(dependency=get_auth_context),
) -> WeatherCurrentResult:
    mcp = WeatherCurrentMCP()
    return await mcp.execute(input_data=q, ctx=ctx)
