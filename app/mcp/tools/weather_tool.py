from app.core.auth.models import AuthContext
from app.mcp.weather_mcp import (
    AirQualityCurrentMCP,
    WeatherAlertsMCP,
    WeatherCurrentMCP,
    WeatherForecastDailyMCP,
    WeatherForecastHourlyMCP,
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


async def get_current_weather(input_data: WeatherCurrentInput, ctx: AuthContext) -> WeatherCurrentResult:
    tool = WeatherCurrentMCP()
    return await tool.execute(input_data=input_data, ctx=ctx)


async def get_daily_forecast(
    input_data: WeatherForecastDailyInput, ctx: AuthContext
) -> WeatherForecastDailyResult:
    tool = WeatherForecastDailyMCP()
    return await tool.execute(input_data=input_data, ctx=ctx)


async def get_hourly_forecast(
    input_data: WeatherForecastHourlyInput, ctx: AuthContext
) -> WeatherForecastHourlyResult:
    tool = WeatherForecastHourlyMCP()
    return await tool.execute(input_data=input_data, ctx=ctx)


async def get_air_quality(
    input_data: AirQualityCurrentInput, ctx: AuthContext
) -> AirQualityCurrentResult:
    tool = AirQualityCurrentMCP()
    return await tool.execute(input_data=input_data, ctx=ctx)


async def get_weather_alerts(input_data: WeatherAlertsInput, ctx: AuthContext) -> WeatherAlertsResult:
    tool = WeatherAlertsMCP()
    return await tool.execute(input_data=input_data, ctx=ctx)
