from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import get_auth_context
from app.core.auth.models import AuthContext
from app.mcp.weather_mcp import (
    AirQualityCurrentMCP,
    WeatherCurrentMCP,
    WeatherAlertsMCP,
    WeatherForecastDailyMCP,
    WeatherForecastHourlyMCP,
    WeatherMisconfiguredError,
    WeatherUpstreamError,
    WeatherUpstreamNetworkError,
)
from app.schemas.weather import (
    AirQualityCurrentInput,
    AirQualityCurrentResult,
    WeatherAlertsInput,
    WeatherAlertsResult,
    WeatherCurrentInput,
    WeatherCurrentResult,
    WeatherForecastDailyInput,
    WeatherForecastDailyResult,
    WeatherForecastHourlyInput,
    WeatherForecastHourlyResult,
)

router = APIRouter()


def _raise_as_http(e: Exception) -> None:
    if isinstance(e, WeatherMisconfiguredError):
        raise HTTPException(status_code=500, detail=str(e)) from e

    if isinstance(e, WeatherUpstreamNetworkError):
        raise HTTPException(
            status_code=502, detail="qweather network error") from e

    if isinstance(e, WeatherUpstreamError):
        if e.code == "429":
            raise HTTPException(
                status_code=429, detail="qweather rate limit") from e
        if e.code in {"400", "404"}:
            raise HTTPException(
                status_code=400, detail="invalid location") from e
        if e.code in {"401", "403"}:
            raise HTTPException(
                status_code=502, detail="qweather auth/permission error") from e
        raise HTTPException(
            status_code=502, detail=f"qweather error: {e.code}") from e

    raise e


# Weather Current
@router.post("/tools/weather.current", response_model=WeatherCurrentResult)
async def weather_current(
    payload: WeatherCurrentInput,
    ctx: AuthContext = Depends(dependency=get_auth_context),
) -> WeatherCurrentResult:
    """Tool endpoint: get current weather.

    Auth:
    - JWT verification is handled by get_auth_context (existing middleware/dependency).

    Error handling rationale:
    - Upstream errors are mapped into sensible HTTP errors for callers.
    - We avoid leaking secrets (API key) in any error message.
    """

    mcp = WeatherCurrentMCP()

    try:
        return await mcp.execute(input_data=payload, ctx=ctx)
    except (WeatherMisconfiguredError, WeatherUpstreamNetworkError, WeatherUpstreamError) as e:
        _raise_as_http(e)


# Weather Forecast Daily
@router.post("/tools/weather.forecast.daily", response_model=WeatherForecastDailyResult)
async def weather_forecast_daily(
    payload: WeatherForecastDailyInput,
    ctx: AuthContext = Depends(dependency=get_auth_context),
) -> WeatherForecastDailyResult:
    mcp = WeatherForecastDailyMCP()
    try:
        return await mcp.execute(input_data=payload, ctx=ctx)
    except (WeatherMisconfiguredError, WeatherUpstreamNetworkError, WeatherUpstreamError) as e:
        _raise_as_http(e)


# Weather Forecast Hourly
@router.post("/tools/weather.forecast.hourly", response_model=WeatherForecastHourlyResult)
async def weather_forecast_hourly(
    payload: WeatherForecastHourlyInput,
    ctx: AuthContext = Depends(dependency=get_auth_context),
) -> WeatherForecastHourlyResult:
    mcp = WeatherForecastHourlyMCP()
    try:
        return await mcp.execute(input_data=payload, ctx=ctx)
    except (WeatherMisconfiguredError, WeatherUpstreamNetworkError, WeatherUpstreamError) as e:
        _raise_as_http(e)


# Air Quality Current
@router.post("/tools/air_quality.current", response_model=AirQualityCurrentResult)
async def air_quality_current(
    payload: AirQualityCurrentInput,
    ctx: AuthContext = Depends(dependency=get_auth_context),
) -> AirQualityCurrentResult:
    mcp = AirQualityCurrentMCP()
    try:
        return await mcp.execute(input_data=payload, ctx=ctx)
    except (WeatherMisconfiguredError, WeatherUpstreamNetworkError, WeatherUpstreamError) as e:
        _raise_as_http(e)


# Weather Alerts
@router.post("/tools/weather.alerts", response_model=WeatherAlertsResult)
async def weather_alerts(
    payload: WeatherAlertsInput,
    ctx: AuthContext = Depends(dependency=get_auth_context),
) -> WeatherAlertsResult:
    mcp = WeatherAlertsMCP()
    try:
        return await mcp.execute(input_data=payload, ctx=ctx)
    except (WeatherMisconfiguredError, WeatherUpstreamNetworkError, WeatherUpstreamError) as e:
        _raise_as_http(e)
