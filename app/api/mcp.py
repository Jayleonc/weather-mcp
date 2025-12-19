"""
MCP (Model Context Protocol) API 路由

这个文件实现了 MCP 协议的核心接口：
1. GET /mcp/tools/list - 列出所有可用工具
2. POST /mcp/tools/call - 调用指定工具
3. GET /mcp/resources/list - 列出可用资源（可选）

注意：为了学习方便，这里暂时禁用了鉴权
TODO: 学习完成后，添加 Depends(get_auth_context) 恢复鉴权
"""

from app.mcp.formatters import (
    format_current_weather,
    format_daily_forecast,
    format_hourly_forecast,
    format_air_quality,
    format_weather_alerts
)
import json

from fastapi import APIRouter, HTTPException
from typing import Dict, Any


from app.schemas.mcp import (
    ToolsListResponse,
    Tool,
    ToolInputSchema,
    ToolInputProperty,
    ToolCallRequest,
    ToolCallResponse,
    ToolCallContentItem,
    ResourcesListResponse,
    Resource,
)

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
    WeatherAlertsInput,
    WeatherCurrentInput,
    WeatherForecastDailyInput,
    WeatherForecastHourlyInput,
)

router = APIRouter(prefix="/mcp", tags=["MCP"])

# 定义工具的名称常量
TOOL_NAME_GET_CURRENT_WEATHER = "get_current_weather"  # 实时天气查询
TOOL_NAME_GET_DAILY_FORECAST = "get_daily_forecast"  # 未来天气预报（按天）
TOOL_NAME_GET_HOURLY_FORECAST = "get_hourly_forecast"  # 逐小时天气预报
TOOL_NAME_GET_AIR_QUALITY = "get_air_quality"  # 空气质量查询
TOOL_NAME_GET_WEATHER_ALERTS = "get_weather_alerts"  # 天气预警


# ============================================
# 1. GET /mcp/tools/list - 列出所有工具
# ============================================
@router.get("/tools/list", response_model=ToolsListResponse)
async def list_tools():
    """
    列出所有可用的 MCP 工具

    这个接口告诉 AI：
    - 有哪些工具可以用
    - 每个工具是做什么的
    - 每个工具需要什么参数

    AI 会先调用这个接口来"发现"工具
    """

    # 定义所有工具
    tools = [
        # 工具 1: 实时天气查询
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
                    )
                },
                required=["location"],
            )
        ),

        # 工具 2: 未来天气预报（按天）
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

        # 工具 3: 逐小时天气预报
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

        # 工具 4: 空气质量查询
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

        # 工具 5: 天气预警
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


# ============================================
# 2. POST /mcp/tools/call - 调用工具
# ============================================
@router.post("/tools/call", response_model=ToolCallResponse)
async def call_tool(request: ToolCallRequest):
    """
    调用指定的 MCP 工具

    这个接口接受：
    - name: 工具名称
    - arguments: 工具输入参数

    然后执行工具并返回结果
    """

    try:
        # 根据工具名称路由到不同的处理函数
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
            # 未知工具
            raise HTTPException(
                status_code=400,
                detail=f"Unknown tool: {request.name}"
            )

        return result
    except HTTPException as e:
        raise
    except Exception as e:
        return ToolCallResponse(
            content=[ToolCallContentItem(
                type="text", text=f"Error: {str(e)}")],
            is_error=True,
        )


# ============================================
# 工具实现函数（调用现有的 MCP 类）
# ============================================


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
        content=[
            ToolCallContentItem(
                type="text",
                text=text,
            )
        ],
        is_error=False,
    )


async def _call_current_weather(arguments: Dict[str, Any]) -> ToolCallResponse:
    """
    调用实时天气查询

    这里复用现有的 WeatherMCP 类
    """
    try:
        payload = WeatherCurrentInput(**arguments)
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Invalid arguments: {str(e)}") from e

    mcp = WeatherCurrentMCP()
    result = await mcp.execute(input_data=payload, ctx=_build_dev_auth_context())
    return _to_text_response(TOOL_NAME_GET_CURRENT_WEATHER, result)


async def _call_daily_forecast(arguments: Dict[str, Any]) -> ToolCallResponse:
    """调用每日天气预报"""
    try:
        payload = WeatherForecastDailyInput(**arguments)
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Invalid arguments: {str(e)}") from e

    mcp = WeatherForecastDailyMCP()
    result = await mcp.execute(input_data=payload, ctx=_build_dev_auth_context())
    return _to_text_response(TOOL_NAME_GET_DAILY_FORECAST, result)


async def _call_hourly_forecast(arguments: Dict[str, Any]) -> ToolCallResponse:
    """调用每小时天气预报"""
    try:
        payload = WeatherForecastHourlyInput(**arguments)
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Invalid arguments: {str(e)}") from e

    mcp = WeatherForecastHourlyMCP()
    result = await mcp.execute(input_data=payload, ctx=_build_dev_auth_context())
    return _to_text_response(TOOL_NAME_GET_HOURLY_FORECAST, result)


async def _call_air_quality(arguments: Dict[str, Any]) -> ToolCallResponse:
    """调用空气质量查询"""
    try:
        payload = AirQualityCurrentInput(**arguments)
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Invalid arguments: {str(e)}") from e

    mcp = AirQualityCurrentMCP()
    result = await mcp.execute(input_data=payload, ctx=_build_dev_auth_context())
    return _to_text_response(TOOL_NAME_GET_AIR_QUALITY, result)


async def _call_weather_alerts(arguments: Dict[str, Any]) -> ToolCallResponse:
    """调用极端天气预警"""
    try:
        payload = WeatherAlertsInput(**arguments)
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Invalid arguments: {str(e)}") from e

    mcp = WeatherAlertsMCP()
    result = await mcp.execute(input_data=payload, ctx=_build_dev_auth_context())
    return _to_text_response(TOOL_NAME_GET_WEATHER_ALERTS, result)


# ============================================
# 3. GET /mcp/resources/list - 列出资源（可选）
# ============================================

@router.get("/resources/list", response_model=ResourcesListResponse)
async def list_resources():
    """
    列出可用的参考资源

    这个接口可以提供文档、使用说明等给 AI
    让 AI 更好地理解如何使用工具
    """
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
