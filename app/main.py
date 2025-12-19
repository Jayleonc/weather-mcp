from fastapi import FastAPI

from app.api.routes.health import router as health_router
from app.api.routes.mcp_weather import router as mcp_weather_router
from app.api.weather import router as weather_tool_router
from app.api.mcp import router as mcp_router


def create_app() -> FastAPI:
    app = FastAPI(title="weather-mcp", version="0.1.0")

    app.include_router(health_router)
    app.include_router(mcp_weather_router)
    app.include_router(weather_tool_router)
    app.include_router(mcp_router)

    return app


app = create_app()
