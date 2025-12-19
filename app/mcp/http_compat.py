import json
from typing import Any, Dict

from fastapi import APIRouter, HTTPException

from app.core.auth.models import AuthContext
from app.mcp.formatters import (
    format_air_quality,
    format_current_weather,
    format_daily_forecast,
    format_hourly_forecast,
    format_weather_alerts,
)
from app.mcp.tools.weather_tool import (
    get_air_quality,
    get_current_weather,
    get_daily_forecast,
    get_hourly_forecast,
    get_weather_alerts,
)
from app.schemas.mcp import (
    Resource,
    ResourcesListResponse,
    Tool,
    ToolCallContentItem,
    ToolCallRequest,
    ToolCallResponse,
    ToolInputProperty,
    ToolInputSchema,
    ToolsListResponse,
)
from app.schemas.weather import (
    AirQualityCurrentInput,
    WeatherAlertsInput,
    WeatherCurrentInput,
    WeatherForecastDailyInput,
    WeatherForecastHourlyInput,
)

router = APIRouter(prefix="/mcp", tags=["MCP"])

TOOL_NAME_GET_CURRENT_WEATHER = "get_current_weather"
TOOL_NAME_GET_DAILY_FORECAST = "get_daily_forecast"
TOOL_NAME_GET_HOURLY_FORECAST = "get_hourly_forecast"
TOOL_NAME_GET_AIR_QUALITY = "get_air_quality"
TOOL_NAME_GET_WEATHER_ALERTS = "get_weather_alerts"


@router.get("/tools/list", response_model=ToolsListResponse)
async def list_tools():
    tools = [
        Tool(
            name=TOOL_NAME_GET_CURRENT_WEATHER,
            description="获取指定城市的实时天气信息，包括温度、天气状况、湿度、风速等",
            input_schema=ToolInputSchema(
                type="object",
                properties={
                    "location": ToolInputProperty(
                        type="string",
                        description="城市名称（如'北京'、'上海'）或经纬度（格式：'经度,纬度'，如'116.41,39.92'）",
                    ),
                    "lang": ToolInputProperty(
                        type="string",
                        description="语言，可选值：'zh'（中文）、'en'（英文）",
                        enum=["zh", "en"],
                        default="zh",
                    ),
                    "unit": ToolInputProperty(
                        type="string",
                        description="单位，可选值：'m'（摄氏度）、'i'（华氏度）",
                        enum=["m", "i"],
                        default="m",
                    ),
                },
                required=["location"],
            ),
        ),
        Tool(
            name=TOOL_NAME_GET_DAILY_FORECAST,
            description="获取指定城市的未来天气预报（按天），返回未来几天的最高/最低温、白天/夜间天气、湿度、风速等",
            input_schema=ToolInputSchema(
                type="object",
                properties={
                    "location": ToolInputProperty(
                        type="string",
                        description="城市名称（如'北京'、'上海'）或经纬度（格式：'经度,纬度'，如'116.41,39.92'）",
                    ),
                    "days": ToolInputProperty(
                        type="integer",
                        description="预报天数，可选值：3/7/10/15",
                        enum=[3, 7, 10, 15],
                        default=3,
                    ),
                    "lang": ToolInputProperty(
                        type="string",
                        description="语言，可选值：'zh'（中文）、'en'（英文）",
                        enum=["zh", "en"],
                        default="zh",
                    ),
                    "unit": ToolInputProperty(
                        type="string",
                        description="单位，可选值：'m'（摄氏度）、'i'（华氏度）",
                        enum=["m", "i"],
                        default="m",
                    ),
                },
                required=["location"],
            ),
        ),
        Tool(
            name=TOOL_NAME_GET_HOURLY_FORECAST,
            description="获取指定城市的未来逐小时天气预报，返回未来若干小时的温度、天气状况、风速、湿度等",
            input_schema=ToolInputSchema(
                type="object",
                properties={
                    "location": ToolInputProperty(
                        type="string",
                        description="城市名称（如'北京'、'上海'）或经纬度（格式：'经度,纬度'，如'116.41,39.92'）",
                    ),
                    "hours": ToolInputProperty(
                        type="integer",
                        description="预报小时数，可选值：24/72/168",
                        enum=[24, 72, 168],
                        default=24,
                    ),
                    "lang": ToolInputProperty(
                        type="string",
                        description="语言，可选值：'zh'（中文）、'en'（英文）",
                        enum=["zh", "en"],
                        default="zh",
                    ),
                    "unit": ToolInputProperty(
                        type="string",
                        description="单位，可选值：'m'（摄氏度）、'i'（华氏度）",
                        enum=["m", "i"],
                        default="m",
                    ),
                },
                required=["location"],
            ),
        ),
        Tool(
            name=TOOL_NAME_GET_AIR_QUALITY,
            description="获取指定城市的实时空气质量信息（AQI、等级、主要污染物、PM2.5/PM10 等）",
            input_schema=ToolInputSchema(
                type="object",
                properties={
                    "location": ToolInputProperty(
                        type="string",
                        description="城市名称（如'北京'、'上海'）或经纬度（格式：'经度,纬度'，如'116.41,39.92'）",
                    ),
                },
                required=["location"],
            ),
        ),
        Tool(
            name=TOOL_NAME_GET_WEATHER_ALERTS,
            description="获取指定城市的天气预警信息（如台风、暴雨、高温等预警），包含预警类型、等级、标题、详情及起止时间",
            input_schema=ToolInputSchema(
                type="object",
                properties={
                    "location": ToolInputProperty(
                        type="string",
                        description="城市名称（如'北京'、'上海'）或经纬度（格式：'经度,纬度'，如'116.41,39.92'）",
                    ),
                    "lang": ToolInputProperty(
                        type="string",
                        description="语言，可选值：'zh'（中文）、'en'（英文）",
                        enum=["zh", "en"],
                        default="zh",
                    ),
                },
                required=["location"],
            ),
        ),
    ]

    return ToolsListResponse(tools=tools)


@router.post("/tools/call", response_model=ToolCallResponse)
async def call_tool(request: ToolCallRequest):
    try:
        if request.name == TOOL_NAME_GET_CURRENT_WEATHER:
            result = await _call_current_weather(request.arguments)
        elif request.name == TOOL_NAME_GET_DAILY_FORECAST:
            result = await _call_daily_forecast(request.arguments)
        elif request.name == TOOL_NAME_GET_HOURLY_FORECAST:
            result = await _call_hourly_forecast(request.arguments)
        elif request.name == TOOL_NAME_GET_AIR_QUALITY:
            result = await _call_air_quality(request.arguments)
        elif request.name == TOOL_NAME_GET_WEATHER_ALERTS:
            result = await _call_weather_alerts(request.arguments)
        else:
            raise HTTPException(
                status_code=400, detail=f"Unknown tool: {request.name}")

        return result
    except HTTPException:
        raise
    except Exception as e:
        return ToolCallResponse(
            content=[ToolCallContentItem(
                type="text", text=f"Error: {str(e)}")],
            is_error=True,
        )


def _build_dev_auth_context() -> AuthContext:
    return AuthContext(user_id="anonymous", token="", claims={})


def _to_text_response(tool_name: str, payload: Any) -> ToolCallResponse:
    if hasattr(payload, "model_dump"):
        data = payload.model_dump()
    else:
        data = payload

    if tool_name == TOOL_NAME_GET_CURRENT_WEATHER:
        data = format_current_weather(data)
    elif tool_name == TOOL_NAME_GET_DAILY_FORECAST:
        data = format_daily_forecast(data)
    elif tool_name == TOOL_NAME_GET_HOURLY_FORECAST:
        data = format_hourly_forecast(data)
    elif tool_name == TOOL_NAME_GET_AIR_QUALITY:
        data = format_air_quality(data)
    elif tool_name == TOOL_NAME_GET_WEATHER_ALERTS:
        data = format_weather_alerts(data)

    if isinstance(data, str):
        text = data
    else:
        text = json.dumps(data, ensure_ascii=False, default=str)

    return ToolCallResponse(
        content=[ToolCallContentItem(type="text", text=text)],
        is_error=False,
    )


async def _call_current_weather(arguments: Dict[str, Any]) -> ToolCallResponse:
    try:
        payload = WeatherCurrentInput(**arguments)
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Invalid arguments: {str(e)}") from e

    result = await get_current_weather(payload, ctx=_build_dev_auth_context())
    return _to_text_response(TOOL_NAME_GET_CURRENT_WEATHER, result)


async def _call_daily_forecast(arguments: Dict[str, Any]) -> ToolCallResponse:
    try:
        payload = WeatherForecastDailyInput(**arguments)
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Invalid arguments: {str(e)}") from e

    result = await get_daily_forecast(payload, ctx=_build_dev_auth_context())
    return _to_text_response(TOOL_NAME_GET_DAILY_FORECAST, result)


async def _call_hourly_forecast(arguments: Dict[str, Any]) -> ToolCallResponse:
    try:
        payload = WeatherForecastHourlyInput(**arguments)
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Invalid arguments: {str(e)}") from e

    result = await get_hourly_forecast(payload, ctx=_build_dev_auth_context())
    return _to_text_response(TOOL_NAME_GET_HOURLY_FORECAST, result)


async def _call_air_quality(arguments: Dict[str, Any]) -> ToolCallResponse:
    try:
        payload = AirQualityCurrentInput(**arguments)
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Invalid arguments: {str(e)}") from e

    result = await get_air_quality(payload, ctx=_build_dev_auth_context())
    return _to_text_response(TOOL_NAME_GET_AIR_QUALITY, result)


async def _call_weather_alerts(arguments: Dict[str, Any]) -> ToolCallResponse:
    try:
        payload = WeatherAlertsInput(**arguments)
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Invalid arguments: {str(e)}") from e

    result = await get_weather_alerts(payload, ctx=_build_dev_auth_context())
    return _to_text_response(TOOL_NAME_GET_WEATHER_ALERTS, result)


@router.get("/resources/list", response_model=ResourcesListResponse)
async def list_resources():
    resources = [
        Resource(
            uri="weather://docs/api",
            name="Weather API 使用文档",
            description="详细的 API 使用说明和示例",
            mime_type="text/markdown",
        ),
        Resource(
            uri="weather://docs/location-formats",
            name="地点格式说明",
            description="支持的地点输入格式（城市名、经纬度、LocationID）",
            mime_type="text/plain",
        ),
    ]

    return ResourcesListResponse(resources=resources)
