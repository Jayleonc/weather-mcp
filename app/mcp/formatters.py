"""
格式化工具函数
将结构化的天气数据转换成人类可读的文本
"""

import json
from typing import Dict, Any


def format_current_weather(data: Dict[str, Any]) -> str:
    """
    格式化实时天气数据

    输入：WeatherMCP 返回的结构化数据
    输出：自然语言描述
    """
    try:
        location = data.get("location", "未知地点")
        temperature = data.get("temperature")
        condition = data.get("condition", "未知")
        humidity = data.get("humidity")
        wind_speed = data.get("wind_speed")
        wind_dir = data.get("wind_dir", "")
        observed_at = data.get("observed_at", "")

       # 构建自然语言描述
        text = f"📍 {location} 当前天气：\n\n"
        text += f"🌡️ 温度：{temperature}°C\n"
        text += f"☁️ 天气：{condition}\n"
        text += f"💧 湿度：{humidity}%\n"
        text += f"🌬️ 风速：{wind_speed} m/s（{wind_dir}）\n"

        if observed_at:
            text += f"\n⏰ 观测时间：{observed_at}"

        return text
    except Exception as e:
        return f"天气数据：\n{json.dumps(data, ensure_ascii=False, indent=2)}"


def format_daily_forecast(data: Dict[str, Any]) -> str:
    """格式化按天预报数据"""
    try:
        location = data.get("location", "未知地点")
        forecasts = data.get("forecasts") or []

        text = f"📍 {location} 未来天气预报（按天）：\n\n"

        if not forecasts:
            return text + "暂无预报数据"

        for item in forecasts:
            date = item.get("date", "")
            temp_min = item.get("temp_min")
            temp_max = item.get("temp_max")
            condition_day = item.get("condition_day", "")
            condition_night = item.get("condition_night", "")
            humidity = item.get("humidity")
            wind_speed = item.get("wind_speed")
            wind_dir = item.get("wind_dir", "")

            text += f"🗓️ {date}\n"
            text += f"🌡️ {temp_min}°C ~ {temp_max}°C\n"
            if condition_day or condition_night:
                text += f"☀️/🌙 {condition_day} / {condition_night}\n"
            if humidity is not None:
                text += f"💧 湿度：{humidity}%\n"
            if wind_speed is not None:
                text += f"🌬️ 风速：{wind_speed} m/s（{wind_dir}）\n"
            text += "\n"

        return text.rstrip()
    except Exception:
        return f"天气数据：\n{json.dumps(data, ensure_ascii=False, indent=2)}"


def format_hourly_forecast(data: Dict[str, Any]) -> str:
    """格式化逐小时预报数据"""
    try:
        location = data.get("location", "未知地点")
        hourly = data.get("hourly") or []

        text = f"📍 {location} 未来天气预报（逐小时）：\n\n"

        if not hourly:
            return text + "暂无逐小时预报数据"

        for item in hourly:
            time = item.get("time", "")
            temperature = item.get("temperature")
            condition = item.get("condition", "")
            humidity = item.get("humidity")
            wind_speed = item.get("wind_speed")
            wind_dir = item.get("wind_dir", "")

            text += f"⏰ {time}\n"
            text += f"🌡️ 温度：{temperature}°C\n"
            if condition:
                text += f"☁️ 天气：{condition}\n"
            if humidity is not None:
                text += f"💧 湿度：{humidity}%\n"
            if wind_speed is not None:
                text += f"🌬️ 风速：{wind_speed} m/s（{wind_dir}）\n"
            text += "\n"

        return text.rstrip()
    except Exception:
        return f"天气数据：\n{json.dumps(data, ensure_ascii=False, indent=2)}"


def format_air_quality(data: Dict[str, Any]) -> str:
    """格式化空气质量数据"""
    try:
        location = data.get("location", "未知地点")
        aqi = data.get("aqi")
        category = data.get("category")
        primary = data.get("primary_pollutant")
        pm2p5 = data.get("pm2p5")
        pm10 = data.get("pm10")
        o3 = data.get("o3")
        no2 = data.get("no2")
        so2 = data.get("so2")
        co = data.get("co")

        text = f"📍 {location} 空气质量：\n\n"
        if aqi is not None:
            text += f"🧪 AQI：{aqi}\n"
        if category:
            text += f"🏷️ 等级：{category}\n"
        if primary:
            text += f"🎯 主要污染物：{primary}\n"

        pollutants = []
        if pm2p5 is not None:
            pollutants.append(f"PM2.5={pm2p5}")
        if pm10 is not None:
            pollutants.append(f"PM10={pm10}")
        if o3 is not None:
            pollutants.append(f"O₃={o3}")
        if no2 is not None:
            pollutants.append(f"NO₂={no2}")
        if so2 is not None:
            pollutants.append(f"SO₂={so2}")
        if co is not None:
            pollutants.append(f"CO={co}")

        if pollutants:
            text += "\n📊 污染物浓度：\n"
            for p in pollutants:
                text += f"- {p}\n"

        return text.rstrip()
    except Exception:
        return f"天气数据：\n{json.dumps(data, ensure_ascii=False, indent=2)}"


def format_weather_alerts(data: Dict[str, Any]) -> str:
    """格式化天气预警数据"""
    try:
        location = data.get("location", "未知地点")
        alerts = data.get("alerts") or []

        text = f"📍 {location} 天气预警：\n\n"

        if not alerts:
            return text + "当前无天气预警"

        for item in alerts:
            a_type = item.get("type", "未知类型")
            level = item.get("level")
            title = item.get("title", "")
            desc = item.get("description", "")
            start = item.get("start")
            end = item.get("end")

            text += f"⚠️ {a_type}"
            if level:
                text += f"（{level}）"
            text += "\n"

            if title:
                text += f"🧾 标题：{title}\n"
            if start:
                text += f"🟢 开始：{start}\n"
            if end:
                text += f"🔴 结束：{end}\n"
            if desc:
                text += f"\n{desc}\n"

            text += "\n---\n\n"

        return text.rstrip()
    except Exception:
        return f"天气数据：\n{json.dumps(data, ensure_ascii=False, indent=2)}"
