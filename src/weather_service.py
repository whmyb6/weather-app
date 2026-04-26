"""天气查询服务 - 调用 wttr.in API"""

import httpx
from typing import Optional

WTTR_IN_URL = "https://wttr.in/{city}?format=j1"


class WeatherService:
    """封装 wttr.in API 调用"""

    def __init__(self, client: Optional[httpx.Client] = None):
        self._client = client or httpx.Client(timeout=10.0)

    def close(self):
        self._client.close()

    def get_weather(self, city: str) -> dict:
        """获取指定城市的实时天气数据"""
        url = WTTR_IN_URL.format(city=city.strip())
        resp = self._client.get(url)
        resp.raise_for_status()
        return resp.json()

    def parse_weather(self, raw: dict) -> dict:
        """从原始 API 响应中提取关键天气信息"""
        current = raw["current_condition"][0]
        location = raw["nearest_area"][0]

        return {
            "city": location["areaName"][0]["value"],
            "country": location["country"][0]["value"],
            "temp_c": current["temp_C"],
            "temp_f": current["temp_F"],
            "feels_like_c": current["FeelsLikeC"],
            "feels_like_f": current["FeelsLikeF"],
            "humidity": current["humidity"],
            "wind_speed_kmh": current["windspeedKmph"],
            "wind_dir": current["winddir16Point"],
            "visibility_km": current["visibility"],
            "pressure_mb": current["pressure"],
            "uv_index": current.get("uv_index", "N/A"),
            "weather_desc": current["weatherDesc"][0]["value"],
            "weather_code": current["weatherCode"],
            "observation_time": current["observation_time"],
        }
