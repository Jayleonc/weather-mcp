# app/mcp/server.py
import asyncio
from mcp.server.fastmcp import FastMCP
from typing import Literal

# 引入你现有的业务逻辑和 Schema
from app.mcp.weather_mcp import (
    WeatherCurrentMCP,
    WeatherForecastDailyMCP,
    WeatherForecastHourlyMCP,
    AirQualityCurrentMCP,
    WeatherAlertsMCP
)
from app.schemas.weather import (
    WeatherCurrentInput,
    WeatherForecastDailyInput,
    WeatherForecastHourlyInput,
    AirQualityCurrentInput,
    WeatherAlertsInput
)
from app.core.auth.models import AuthContext


# 初始化 FastMCP 服务 (这是官方推荐的最简写法)
# 它自动处理了 list_tools 和 call_tool 的底层逻辑
mcp = FastMCP("weather-mcp")

# 辅助函数：构建一个临时的 AuthContext
# TODO: 后续在 SSE 中从 Request 获取真实用户信息


def _get_dev_context() -> AuthContext:
    return AuthContext(user_id="mcp-user", token="", claims={})


# ==========================================
# 工具 1: 实时天气
# ==========================================
@mcp.tool(name="get_current_weather")
async def get_current_weather(
    location: str,
    lang: Literal["zh", "en"] = "zh",
    unit: Literal["m", "i"] = "m"
) -> str:
    """
    获取指定城市的实时天气信息。

    Args:
        location: 城市名称（如'北京'）或经纬度（如'116.41,39.92'）
        lang: 语言 (zh=中文, en=英文)
        unit: 单位 (m=公制/摄氏度, i=英制/华氏度)
    """
    # 1. 组装参数 (胶水层的作用)
    input_data = WeatherCurrentInput(location=location, lang=lang, unit=unit)

    # 2. 调用核心业务逻辑
    tool = WeatherCurrentMCP()
    result = await tool.execute(input_data, ctx=_get_dev_context())

    # 3. 返回结果 (胶水层的作用)
    return str(result)


# ==========================================
# 工具 2: 未来天气预报（按天）
# ==========================================
@mcp.tool(name="get_daily_forecast")
async def get_daily_forecast(
    location: str,
    days: int = 3,
    lang: Literal["zh", "en"] = "zh",
    unit: Literal["m", "i"] = "m"
) -> str:
    """
    获取指定城市的未来天气预报（按天）。

    Args:
        location: 城市名称（如'北京'）或经纬度（如'116.41,39.92'）
        days: 预报天数 (3/7/10/15)
        lang: 语言 (zh=中文, en=英文)
        unit: 单位 (m=公制/摄氏度, i=英制/华氏度)
    """
    # 1. 组装参数 (胶水层的作用)
    input_data = WeatherForecastDailyInput(
        location=location, days=days, lang=lang, unit=unit)

    # 2. 调用核心业务逻辑
    tool = WeatherForecastDailyMCP()
    result = await tool.execute(input_data, ctx=_get_dev_context())

    # 3. 返回结果 (胶水层的作用)
    return str(result)


# ==========================================
# 工具 3: 逐小时天气预报
# ==========================================
@mcp.tool(name="get_hourly_forecast")
async def get_hourly_forecast(
    location: str,
    hours: int = 24,
    lang: Literal["zh", "en"] = "zh",
    unit: Literal["m", "i"] = "m"
) -> str:
    """
    获取指定城市的未来逐小时天气预报。

    Args:
        location: 城市名称（如'北京'）或经纬度（如'116.41,39.92'）
        hours: 预报小时数 (24/72/168)
        lang: 语言 (zh=中文, en=英文)
        unit: 单位 (m=公制/摄氏度, i=英制/华氏度)
    """
    input_data = WeatherForecastHourlyInput(
        location=location, hours=hours, lang=lang, unit=unit)
    tool = WeatherForecastHourlyMCP()
    result = await tool.execute(input_data, ctx=_get_dev_context())
    return str(result)


# ==========================================
# 工具 4: 空气质量查询
# ==========================================
@mcp.tool(name="get_air_quality")
async def get_air_quality(location: str) -> str:
    """
    获取指定城市的实时空气质量信息。

    Args:
        location: 城市名称（如'北京'）或经纬度（如'116.41,39.92'）
    """
    input_data = AirQualityCurrentInput(location=location)
    tool = AirQualityCurrentMCP()
    result = await tool.execute(input_data, ctx=_get_dev_context())
    return str(result)


# ==========================================
# 工具 5: 天气预警
# ==========================================
@mcp.tool(name="get_weather_alerts")
async def get_weather_alerts(
    location: str,
    lang: Literal["zh", "en"] = "zh"
) -> str:
    """
    获取指定城市的天气预警信息。

    Args:
        location: 城市名称（如'北京'）或经纬度（如'116.41,39.92'）
        lang: 语言 (zh=中文, en=英文)
    """
    input_data = WeatherAlertsInput(location=location, lang=lang)
    tool = WeatherAlertsMCP()
    result = await tool.execute(input_data, ctx=_get_dev_context())
    return str(result)
