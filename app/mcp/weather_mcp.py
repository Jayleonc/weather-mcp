from __future__ import annotations

from dataclasses import dataclass

from app.clients.qweather_client import QWeatherAPIError, QWeatherClient, QWeatherNetworkError
from app.core.auth.models import AuthContext
from app.core.config import Settings, settings
from app.mcp.base import BaseMCP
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
    map_qweather_air_to_result,
    map_qweather_daily_to_result,
    map_qweather_hourly_to_result,
    map_qweather_now_to_result,
    map_qweather_warning_to_result,
)


class WeatherMCPError(Exception):
    """Base error for weather MCP execution."""


class WeatherMisconfiguredError(WeatherMCPError):
    """Raised when upstream credentials (API host/key) are missing."""


@dataclass(frozen=True)
class WeatherUpstreamError(WeatherMCPError):
    """Raised when QWeather returns an error (including rate limit)."""

    code: str
    message: str


class WeatherUpstreamNetworkError(WeatherMCPError):
    """Raised when the upstream network is unavailable."""


def build_qweather_client(
    cfg: Settings,
    *,
    transport=None,
) -> QWeatherClient:
    if not cfg.qweather_api_host or not cfg.qweather_api_key:
        raise WeatherMisconfiguredError("qweather api host/key missing")

    return QWeatherClient(
        api_host=cfg.qweather_api_host,
        api_key=cfg.qweather_api_key,
        timeout_seconds=cfg.qweather_timeout_seconds,
        transport=transport,
    )


class WeatherCurrentMCP(BaseMCP[WeatherCurrentInput, WeatherCurrentResult]):
    """MCP wrapper for real-time weather.

    This module is responsible for:
    - Orchestrating upstream calls (QWeather GeoAPI + Weather API)
    - Converting upstream errors into MCP-level exceptions
    - Returning a stable, structured result model for the API layer
    """

    async def execute(self, input_data: WeatherCurrentInput, ctx: AuthContext) -> WeatherCurrentResult:
        # `ctx` is reserved for future auditing / per-user quota. We don't need it yet.
        _ = ctx

        try:
            async with build_qweather_client(settings) as client:
                display_location, raw = await client.get_weather_now(
                    location=input_data.location,
                    lang=input_data.lang,
                    geo_lang="en",
                    unit=input_data.unit,
                    resolve_city_name=True,
                )
        except QWeatherNetworkError as e:
            raise WeatherUpstreamNetworkError(str(e)) from e
        except QWeatherAPIError as e:
            raise WeatherUpstreamError(code=e.code, message=e.message) from e

        return map_qweather_now_to_result(location=display_location, raw=raw)


class WeatherForecastDailyMCP(BaseMCP[WeatherForecastDailyInput, WeatherForecastDailyResult]):
    async def execute(
        self, input_data: WeatherForecastDailyInput, ctx: AuthContext
    ) -> WeatherForecastDailyResult:
        _ = ctx

        try:
            async with build_qweather_client(settings) as client:
                display_location, raw = await client.get_forecast_daily(
                    location=input_data.location,
                    days=int(input_data.days),
                    lang=input_data.lang,
                    geo_lang="en",
                    unit=input_data.unit,
                    resolve_city_name=True,
                )
        except QWeatherNetworkError as e:
            raise WeatherUpstreamNetworkError(str(e)) from e
        except QWeatherAPIError as e:
            raise WeatherUpstreamError(code=e.code, message=e.message) from e

        return map_qweather_daily_to_result(location=display_location, raw=raw)


class WeatherForecastHourlyMCP(BaseMCP[WeatherForecastHourlyInput, WeatherForecastHourlyResult]):
    async def execute(
        self, input_data: WeatherForecastHourlyInput, ctx: AuthContext
    ) -> WeatherForecastHourlyResult:
        _ = ctx

        try:
            async with build_qweather_client(settings) as client:
                display_location, raw = await client.get_forecast_hourly(
                    location=input_data.location,
                    hours=int(input_data.hours),
                    lang=input_data.lang,
                    geo_lang="en",
                    unit=input_data.unit,
                    resolve_city_name=True,
                )
        except QWeatherNetworkError as e:
            raise WeatherUpstreamNetworkError(str(e)) from e
        except QWeatherAPIError as e:
            raise WeatherUpstreamError(code=e.code, message=e.message) from e

        return map_qweather_hourly_to_result(location=display_location, raw=raw)


class AirQualityCurrentMCP(BaseMCP[AirQualityCurrentInput, AirQualityCurrentResult]):
    async def execute(self, input_data: AirQualityCurrentInput, ctx: AuthContext) -> AirQualityCurrentResult:
        _ = ctx

        try:
            async with build_qweather_client(settings) as client:
                display_location, raw = await client.get_air_quality_current(
                    location=input_data.location,
                    geo_lang="en",
                    resolve_city_name=True,
                )
        except QWeatherNetworkError as e:
            raise WeatherUpstreamNetworkError(str(e)) from e
        except QWeatherAPIError as e:
            raise WeatherUpstreamError(code=e.code, message=e.message) from e

        return map_qweather_air_to_result(location=display_location, raw=raw)


class WeatherAlertsMCP(BaseMCP[WeatherAlertsInput, WeatherAlertsResult]):
    async def execute(self, input_data: WeatherAlertsInput, ctx: AuthContext) -> WeatherAlertsResult:
        _ = ctx

        try:
            async with build_qweather_client(settings) as client:
                display_location, raw = await client.get_weather_alerts(
                    location=input_data.location,
                    lang=input_data.lang,
                    geo_lang="en",
                    resolve_city_name=True,
                )
        except QWeatherNetworkError as e:
            raise WeatherUpstreamNetworkError(str(e)) from e
        except QWeatherAPIError as e:
            raise WeatherUpstreamError(code=e.code, message=e.message) from e

        return map_qweather_warning_to_result(location=display_location, raw=raw)
