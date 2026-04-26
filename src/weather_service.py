"""天气查询服务 - 调用 wttr.in API"""

import httpx
from typing import Optional

WTTR_IN_URL = "https://wttr.in/{city}?format=j1"

# 天气代码 → 天气图标映射
WEATHER_ICONS = {
    "113": "☀️",   # Sunny/Clear
    "116": "🌤",   # Partly Cloudy
    "119": "☁️",   # Cloudy
    "122": "☁️",   # Overcast
    "143": "🌫",   # Mist
    "176": "🌦",   # Patchy rain nearby
    "179": "🌦",   # Patchy snow nearby
    "182": "🌧",   # Patchy sleet nearby
    "185": "🌧",   # Patchy freezing drizzle nearby
    "200": "⛈",   # Thundery outbreaks
    "227": "🌨",   # Patchy heavy snow
    "230": "🌨",   # Blowing snow
    "248": "🌫",   # Fog
    "260": "🌫",   # Freezing fog
    "263": "🌦",   # Patchy light drizzle
    "266": "🌦",   # Light drizzle
    "281": "🌧",   # Freezing drizzle
    "284": "🌧",   # Heavy freezing drizzle
    "293": "🌦",   # Patchy light rain
    "296": "🌦",   # Light rain
    "299": "🌧",   # Moderate rain at times
    "302": "🌧",   # Moderate rain
    "305": "🌧",   # Heavy rain at times
    "308": "🌧",   # Heavy rain
    "311": "🌧",   # Light freezing rain
    "314": "🌧",   # Moderate/heavy freezing rain
    "317": "🌧",   # Light sleet
    "320": "🌧",   # Moderate/heavy sleet
    "323": "🌨",   # Patchy light snow
    "326": "🌨",   # Light snow
    "329": "🌨",   # Patchy moderate snow
    "332": "🌨",   # Moderate snow
    "335": "🌨",   # Patchy heavy snow
    "338": "🌨",   # Heavy snow
    "350": "🌧",   # Ice pellets
    "353": "🌦",   # Light rain shower
    "356": "🌧",   # Moderate/heavy rain shower
    "359": "🌧",   # Torrential rain shower
    "362": "🌧",   # Light sleet showers
    "365": "🌧",   # Moderate/heavy sleet showers
    "368": "🌨",   # Light snow showers
    "371": "🌨",   # Moderate/heavy snow showers
    "374": "🌧",   # Light showers of ice pellets
    "377": "🌧",   # Moderate/heavy showers of ice pellets
    "386": "⛈",   # Patchy light rain with thunder
    "389": "⛈",   # Moderate/heavy rain with thunder
    "392": "⛈",   # Patchy light snow with thunder
    "395": "⛈",   # Moderate/heavy snow with thunder
}


def get_weather_icon(weather_code: str) -> str:
    """根据天气代码返回对应图标"""
    return WEATHER_ICONS.get(weather_code, "🌡")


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
            "icon": get_weather_icon(current["weatherCode"]),
            "forecast": self._parse_forecast(raw.get("weather", [])),
        }

    def _parse_forecast(self, weather_list: list) -> list:
        """解析 3-5 天天气预报"""
        from datetime import datetime

        weekdays_cn = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        forecast = []

        for day in weather_list:
            date_obj = datetime.strptime(day["date"], "%Y-%m-%d")
            weekday = weekdays_cn[date_obj.weekday()]
            # 使用中午时段的天气数据作为日间代表
            midday = day["hourly"][4] if len(day["hourly"]) > 4 else day["hourly"][0]
            weather_code = midday["weatherCode"]

            forecast.append({
                "date": day["date"],
                "weekday": weekday,
                "max_temp": day["maxtempC"],
                "min_temp": day["mintempC"],
                "desc": midday["weatherDesc"][0]["value"],
                "icon": get_weather_icon(weather_code),
                "humidity": midday["humidity"],
                "wind_speed": midday["windspeedKmph"],
            })

        return forecast
