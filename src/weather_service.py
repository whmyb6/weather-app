"""天气查询服务 - 调用 wttr.in API"""

import httpx
from typing import Optional

WTTR_IN_URL = "https://wttr.in/{city}?format=j1"
OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
SEASONAL_URL = "https://seasonal-api.open-meteo.com/v1/seasonal"

# WMO 天气代码 → 中文描述 + 图标
WMO_CODES = {
    0: ("☀️", "晴天"), 1: ("🌤", "大部晴朗"), 2: ("⛅", "多云"), 3: ("☁️", "阴天"),
    45: ("🌫", "雾"), 48: ("🌫", "雾霭"),
    51: ("🌦", "小毛毛雨"), 53: ("🌦", "毛毛雨"), 55: ("🌧", "大毛毛雨"),
    56: ("🌧", "冻雨"), 57: ("🌧", "冻雨"),
    61: ("🌧", "小雨"), 63: ("🌧", "中雨"), 65: ("🌧", "大雨"),
    66: ("🌧", "冻雨"), 67: ("🌧", "冻雨"),
    71: ("🌨", "小雪"), 73: ("🌨", "中雪"), 75: ("🌨", "大雪"),
    77: ("🌨", "雪粒"),
    80: ("🌦", "阵雨"), 81: ("🌧", "中阵雨"), 82: ("🌧", "大阵雨"),
    85: ("🌨", "小阵雪"), 86: ("🌨", "大阵雪"),
    95: ("⛈", "雷暴"), 96: ("⛈", "雷暴+冰雹"), 99: ("⛈", "强雷暴+冰雹"),
    # wttr.in 自定义代码 → 中文描述 + 图标
    113: ("☀️", "晴天"), 116: ("🌤", "大部晴朗"), 119: ("☁️", "阴天"),
    122: ("☁️", "阴天"), 143: ("🌫", "雾"),
    176: ("🌦", "小雨"), 179: ("🌨", "小雪"),
    182: ("🌧", "冻雨"), 185: ("🌧", "毛毛雨"),
    200: ("⛈", "雷暴"), 227: ("🌨", "大雪"), 230: ("🌨", "暴雪"),
    248: ("🌫", "浓雾"), 260: ("🌫", "冻雾"),
    263: ("🌦", "小雨"), 266: ("🌦", "毛毛雨"),
    281: ("🌧", "冻毛毛雨"), 284: ("🌧", "冻毛毛雨"),
    293: ("🌦", "小雨"), 296: ("🌦", "小雨"),
    299: ("🌧", "中雨"), 302: ("🌧", "中雨"),
    305: ("🌧", "大雨"), 308: ("🌧", "大雨"),
    311: ("🌧", "冻雨"), 314: ("🌧", "冻雨"),
    317: ("🌧", "冻雨"), 320: ("🌧", "冻雨"),
    323: ("🌨", "小雪"), 326: ("🌨", "小雪"),
    329: ("🌨", "中雪"), 332: ("🌨", "中雪"),
    335: ("🌨", "大雪"), 338: ("🌨", "大雪"),
    350: ("🌧", "冰雹"),
    353: ("🌦", "小阵雨"), 356: ("🌧", "大阵雨"), 359: ("🌧", "大暴雨"),
    362: ("🌧", "冻雨"), 365: ("🌧", "冻雨"),
    368: ("🌨", "小阵雪"), 371: ("🌨", "大阵雪"),
    374: ("🌧", "冰雹"), 377: ("🌧", "冰雹"),
    386: ("⛈", "雷阵雨"), 389: ("⛈", "雷阵雨"),
    392: ("⛈", "雷阵雪"), 395: ("⛈", "雷阵雪"),
}

# 中文城市名 → wttr.in 可识别的英文名
# wttr.in 对部分中文城市名返回 500，需要预先转换
CHINESE_CITIES = {
    # 直辖市
    "北京": "Beijing,China",
    "上海": "Shanghai,China",
    "天津": "Tianjin,China",
    "重庆": "Chongqing,China",
    # 省会城市
    "石家庄": "Shijiazhuang,China",
    "太原": "Taiyuan,China",
    "呼和浩特": "Hohhot,China",
    "沈阳": "Shenyang,China",
    "长春": "Changchun,China",
    "哈尔滨": "Harbin,China",
    "南京": "Nanjing,China",
    "杭州": "Hangzhou,China",
    "合肥": "Hefei,China",
    "福州": "Fuzhou,China",
    "南昌": "Nanchang,China",
    "济南": "Jinan,China",
    "郑州": "Zhengzhou,China",
    "武汉": "Wuhan,China",
    "长沙": "Changsha,China",
    "广州": "Guangzhou,China",
    "南宁": "Nanning,China",
    "海口": "Haikou,China",
    "成都": "Chengdu,China",
    "贵阳": "Guiyang,China",
    "昆明": "Kunming,China",
    "拉萨": "Lhasa,China",
    "西安": "Xian,China",
    "兰州": "Lanzhou,China",
    "西宁": "Xining,China",
    "银川": "Yinchuan,China",
    "乌鲁木齐": "Urumqi,China",
    "台北": "Taipei,Taiwan",
    "香港": "Hongkong,China",
    "澳门": "Macau,China",
    # 计划单列市
    "深圳": "Shenzhen,China",
    "厦门": "Xiamen,China",
    "宁波": "Ningbo,China",
    "青岛": "Qingdao,China",
    "大连": "Dalian,China",
    # 地级市
    "常德": "Changde,China",
    "苏州": "Suzhou,China",
    "东莞": "Dongguan,China",
    "佛山": "Foshan,China",
    "温州": "Wenzhou,China",
    "无锡": "Wuxi,China",
    "珠海": "Zhuhai,China",
    "中山": "Zhongshan,China",
    "惠州": "Huizhou,China",
    "泉州": "Quanzhou,China",
    "南通": "Nantong,China",
    "徐州": "Xuzhou,China",
    "烟台": "Yantai,China",
    "洛阳": "Luoyang,China",
    "唐山": "Tangshan,China",
    "芜湖": "Wuhu,China",
    "桂林": "Guilin,China",
    "绍兴": "Shaoxing,China",
    "嘉兴": "Jiaxing,China",
    "扬州": "Yangzhou,China",
    "岳阳": "Yueyang,China",
    "襄阳": "Xiangyang,China",
    "宜昌": "Yichang,China",
    "九江": "Jiujiang,China",
    "赣州": "Ganzhou,China",
    "遵义": "Zunyi,China",
    "柳州": "Liuzhou,China",
    "邯郸": "Handan,China",
    "湘西": "Jishou,China",
}

# 中文城市名 → 省份（用于中文展示）
# 覆盖 CHINESE_CITIES 中的所有城市
CITY_PROVINCE = {
    # 直辖市
    "北京": "北京市",
    "上海": "上海市",
    "天津": "天津市",
    "重庆": "重庆市",
    # 省会
    "石家庄": "河北省",
    "太原": "山西省",
    "呼和浩特": "内蒙古自治区",
    "沈阳": "辽宁省",
    "长春": "吉林省",
    "哈尔滨": "黑龙江省",
    "南京": "江苏省",
    "杭州": "浙江省",
    "合肥": "安徽省",
    "福州": "福建省",
    "南昌": "江西省",
    "济南": "山东省",
    "郑州": "河南省",
    "武汉": "湖北省",
    "长沙": "湖南省",
    "广州": "广东省",
    "南宁": "广西壮族自治区",
    "海口": "海南省",
    "成都": "四川省",
    "贵阳": "贵州省",
    "昆明": "云南省",
    "拉萨": "西藏自治区",
    "西安": "陕西省",
    "兰州": "甘肃省",
    "西宁": "青海省",
    "银川": "宁夏回族自治区",
    "乌鲁木齐": "新疆维吾尔自治区",
    "台北": "台湾省",
    "香港": "香港特别行政区",
    "澳门": "澳门特别行政区",
    # 计划单列市
    "深圳": "广东省",
    "厦门": "福建省",
    "宁波": "浙江省",
    "青岛": "山东省",
    "大连": "辽宁省",
    # 地级市
    "常德": "湖南省",
    "吉首": "湖南省",
    "苏州": "江苏省",
    "东莞": "广东省",
    "佛山": "广东省",
    "温州": "浙江省",
    "无锡": "江苏省",
    "珠海": "广东省",
    "中山": "广东省",
    "惠州": "广东省",
    "泉州": "福建省",
    "南通": "江苏省",
    "徐州": "江苏省",
    "烟台": "山东省",
    "洛阳": "河南省",
    "唐山": "河北省",
    "芜湖": "安徽省",
    "桂林": "广西壮族自治区",
    "绍兴": "浙江省",
    "嘉兴": "浙江省",
    "扬州": "江苏省",
    "岳阳": "湖南省",
    "襄阳": "湖北省",
    "宜昌": "湖北省",
    "九江": "江西省",
    "赣州": "江西省",
    "遵义": "贵州省",
    "柳州": "广西壮族自治区",
    "邯郸": "河北省",
    "湘西": "湖南省",
}

# 中文城市名 → 经纬度（用于 Open-Meteo 10天预报 API）
CITY_COORDS = {
    # 直辖市
    "北京": (39.90, 116.41),
    "上海": (31.23, 121.47),
    "天津": (39.13, 117.19),
    "重庆": (29.53, 106.50),
    # 省会
    "石家庄": (38.04, 114.51),
    "太原": (37.87, 112.55),
    "呼和浩特": (40.82, 111.75),
    "沈阳": (41.80, 123.43),
    "长春": (43.88, 125.32),
    "哈尔滨": (45.80, 126.54),
    "南京": (32.06, 118.80),
    "杭州": (30.27, 120.16),
    "合肥": (31.82, 117.23),
    "福州": (26.07, 119.30),
    "南昌": (28.68, 115.86),
    "济南": (36.65, 117.12),
    "郑州": (34.75, 113.63),
    "武汉": (30.59, 114.30),
    "长沙": (28.23, 112.94),
    "广州": (23.13, 113.26),
    "南宁": (22.82, 108.37),
    "海口": (20.02, 110.35),
    "成都": (30.57, 104.07),
    "贵阳": (26.65, 106.63),
    "昆明": (25.04, 102.68),
    "拉萨": (29.65, 91.17),
    "西安": (34.26, 108.94),
    "兰州": (36.06, 103.83),
    "西宁": (36.62, 101.78),
    "银川": (38.47, 106.23),
    "乌鲁木齐": (43.82, 87.60),
    "台北": (25.03, 121.56),
    "香港": (22.32, 114.17),
    "澳门": (22.20, 113.55),
    # 计划单列市
    "深圳": (22.54, 114.06),
    "厦门": (24.48, 118.09),
    "宁波": (29.87, 121.55),
    "青岛": (36.07, 120.38),
    "大连": (38.91, 121.62),
    # 地级市
    "常德": (29.03, 111.70),
    "吉首": (28.31, 109.73),
    "苏州": (31.30, 120.59),
    "东莞": (22.82, 113.75),
    "佛山": (23.03, 113.12),
    "温州": (28.00, 120.70),
    "无锡": (31.49, 120.31),
    "珠海": (22.27, 113.57),
    "中山": (22.52, 113.38),
    "惠州": (23.11, 114.42),
    "泉州": (24.88, 118.59),
    "南通": (32.00, 120.90),
    "徐州": (34.27, 117.19),
    "烟台": (37.46, 121.45),
    "洛阳": (34.62, 112.45),
    "唐山": (39.63, 118.18),
    "芜湖": (31.35, 118.43),
    "桂林": (25.27, 110.29),
    "绍兴": (30.00, 120.58),
    "嘉兴": (30.77, 120.76),
    "扬州": (32.39, 119.42),
    "岳阳": (29.37, 113.13),
    "襄阳": (32.01, 112.12),
    "宜昌": (30.70, 111.29),
    "九江": (29.71, 116.00),
    "赣州": (25.85, 114.93),
    "遵义": (27.73, 106.92),
    "柳州": (24.33, 109.41),
    "邯郸": (36.62, 114.54),
    "湘西": (28.31, 109.73),
}


def normalize_city_name(city: str) -> str:
    """将中文城市名转换为 wttr.in 可识别的英文名"""
    city = city.strip()
    # 如果在映射表中，直接返回
    if city in CHINESE_CITIES:
        return CHINESE_CITIES[city]
    # 否则原样返回，让 wttr.in 自己处理
    return city


# 英文城市名（小写）→ 中文城市名（反向映射）
def _build_cn_city_map() -> dict:
    """根据 CHINESE_CITIES 构建 英文→中文 反向映射"""
    mapping = {}
    for cn_name, en_name in CHINESE_CITIES.items():
        en_city = en_name.split(",")[0].strip().lower()
        mapping[en_city] = cn_name
    return mapping


EN_TO_CN_CITY = _build_cn_city_map()


def get_city_info(city: str) -> dict:
    """获取城市的中文展示信息，支持中文/英文输入"""
    city = city.strip()
    # 如果输入是中文名
    if city in CHINESE_CITIES:
        cn_name = city
        province = CITY_PROVINCE.get(city, "")
    else:
        # 尝试英文名反查
        en_key = city.split(",")[0].strip().lower()
        cn_name = EN_TO_CN_CITY.get(en_key, city)
        province = CITY_PROVINCE.get(cn_name, "")
    
    # 直辖市/特别行政区直接显示
    if province in ("北京市", "上海市", "天津市", "重庆市",
                    "香港特别行政区", "澳门特别行政区"):
        country_cn = "中国"
        display_province = province if province in ("香港特别行政区", "澳门特别行政区") else ""
        # 但 province 值不变，country_cn 始终是"中国"
    elif province in ("台湾省",):
        country_cn = "中国"
        display_province = province
    else:
        country_cn = "中国"
        display_province = province
    
    return {
        "city_cn": cn_name,
        "province": display_province,
        "country_cn": country_cn,
    }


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


# 风向英文 → 中文映射（16方位）
WIND_DIR_CN = {
    "N": "北风", "NNE": "北东北风", "NE": "东北风", "ENE": "东东北风",
    "E": "东风", "ESE": "东东南风", "SE": "东南风", "SSE": "南东南风",
    "S": "南风", "SSW": "南西南风", "SW": "西南风", "WSW": "西西南风",
    "W": "西风", "WNW": "西西北风", "NW": "西北风", "NNW": "北西北风",
}


class WeatherService:
    """封装 wttr.in API 调用"""

    def __init__(self):
        self._client = httpx.Client(timeout=15)
        self._last_geo_name = ""
        self._last_geo_name_en = ""

    def close(self):
        self._client.close()

    def get_weather(self, city: str) -> dict:
        """获取指定城市的实时天气数据"""
        city_name = normalize_city_name(city)
        url = WTTR_IN_URL.format(city=city_name)
        resp = self._client.get(url)
        resp.raise_for_status()
        return resp.json()

    def parse_weather(self, raw: dict, raw_city: str = "") -> dict:
        """从原始 API 响应中提取关键天气信息"""
        current = raw["current_condition"][0]
        location = raw["nearest_area"][0]

        # 中文字段
        city_info = get_city_info(raw_city) if raw_city else {}

        return {
            "city": location["areaName"][0]["value"],
            "country": location["country"][0]["value"],
            "city_cn": city_info.get("city_cn", location["areaName"][0]["value"]),
            "province": city_info.get("province", ""),
            "country_cn": city_info.get("country_cn", location["country"][0]["value"]),
            "temp_c": current["temp_C"],
            "temp_f": current["temp_F"],
            "feels_like_c": current["FeelsLikeC"],
            "feels_like_f": current["FeelsLikeF"],
            "humidity": current["humidity"],
            "wind_speed_kmh": current["windspeedKmph"],
            "wind_dir": current["winddir16Point"],
            "wind_dir_cn": WIND_DIR_CN.get(current["winddir16Point"], current["winddir16Point"]),
            "visibility_km": current["visibility"],
            "pressure_mb": current["pressure"],
            "uv_index": current.get("uv_index", "N/A"),
            "weather_desc": WMO_CODES.get(int(current["weatherCode"]), (current["weatherDesc"][0]["value"], current["weatherDesc"][0]["value"]))[1],
            "weather_code": current["weatherCode"],
            "observation_time": current["observation_time"],
            "icon": get_weather_icon(current["weatherCode"]),
            "forecast": self._parse_forecast(raw.get("weather", [])),
        }

    def get_city_coords(self, city: str):
        """获取 10 天预报所需经纬度"""
        city = city.strip()
        if city in CITY_COORDS:
            return CITY_COORDS[city]
        # 在线查询（支持英文/中文城市名）
        import httpx as _httpx
        import urllib.parse as _urlparse
        try:
            # 先用英文查，拿英文城市名做匹配
            en_url = "https://geocoding-api.open-meteo.com/v1/search?name={}&count=1&language=en&format=json".format(_urlparse.quote(city))
            en_resp = _httpx.get(en_url, timeout=10)
            if en_resp.status_code == 200:
                en_data = en_resp.json()
                if en_data.get('results'):
                    r = en_data['results'][0]
                    self._last_geo_name = r.get('name', '')
                    self._last_geo_name_en = r.get('name', '')
                    return (r['latitude'], r['longitude'])
        except Exception:
            pass
        return None

    def get_10day_forecast(self, city: str) -> list:
        """获取未来 16 天天气预报（Open-Meteo 免费 API）"""
        coords = self.get_city_coords(city)
        if not coords:
            return []

        params = {
            "latitude": coords[0],
            "longitude": coords[1],
            "daily": (
                "temperature_2m_max,temperature_2m_min,"
                "weathercode,windspeed_10m_max,precipitation_probability_max"
            ),
            "timezone": "Asia/Shanghai",
            "forecast_days": 16,
        }
        resp = self._client.get(OPEN_METEO_URL, params=params)
        resp.raise_for_status()
        data = resp.json()
        return self._parse_10day_forecast(data)

    def _parse_10day_forecast(self, data: dict) -> list:
        """解析 Open-Meteo 10 天预报数据"""
        from datetime import datetime

        weekdays_cn = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        daily = data["daily"]
        forecast = []

        for i in range(len(daily["time"])):
            dt = datetime.strptime(daily["time"][i], "%Y-%m-%d")
            weekday = weekdays_cn[dt.weekday()]
            wc = daily["weathercode"][i]
            icon, desc = WMO_CODES.get(wc, ("🌡", f"未知({wc})"))

            forecast.append({
                "date": daily["time"][i],
                "weekday": weekday,
                "max_temp": daily["temperature_2m_max"][i],
                "min_temp": daily["temperature_2m_min"][i],
                "icon": icon,
                "desc": desc,
                "wind_speed": daily["windspeed_10m_max"][i],
                "precip_prob": daily.get("precipitation_probability_max", [None])[i],
            })

        return forecast

    def get_seasonal_forecast(self, city: str, days: int = 30) -> list:
        """获取未来 N 天天气预报（Open-Meteo Seasonal API，最多 183 天）"""
        coords = self.get_city_coords(city)
        if not coords:
            return []

        days = min(days, 183)

        params = {
            "latitude": coords[0],
            "longitude": coords[1],
            "daily": (
                "temperature_2m_max,temperature_2m_min,"
                "weathercode,precipitation_probability_max,windspeed_10m_max"
            ),
            "timezone": "Asia/Shanghai",
        }
        resp = self._client.get(SEASONAL_URL, params=params)
        resp.raise_for_status()
        data = resp.json()
        return self._parse_seasonal_forecast(data, days)

    def get_hourly_forecast(self, city: str) -> dict:
        """获取今日和明日的逐小时预报"""
        coords = self.get_city_coords(city)
        if not coords:
            return {"today": [], "tomorrow": []}

        params = {
            "latitude": coords[0],
            "longitude": coords[1],
            "hourly": (
                "temperature_2m,weathercode,"
                "precipitation_probability,windspeed_10m,"
                "relative_humidity_2m,uv_index,surface_pressure"
            ),
            "timezone": "Asia/Shanghai",
            "forecast_days": 2,
        }
        resp = self._client.get(OPEN_METEO_URL, params=params)
        resp.raise_for_status()
        data = resp.json()
        return self._parse_hourly(data)

    def _parse_hourly(self, data: dict) -> dict:
        """解析逐小时预报，按天分组"""
        from datetime import datetime

        hourly = data["hourly"]
        times = hourly["time"]
        temps = hourly["temperature_2m"]
        codes = hourly["weathercode"]
        probs = hourly["precipitation_probability"]
        winds = hourly["windspeed_10m"]
        humids = hourly["relative_humidity_2m"]
        uvs = hourly["uv_index"]
        pressures = hourly["surface_pressure"]

        today_date = datetime.now().strftime("%Y-%m-%d")
        tomorrow_date = (
            datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            .isoformat()[:10]
        )
        # 计算明天日期
        from datetime import timedelta
        tomorrow_date = (
            datetime.strptime(today_date, "%Y-%m-%d") + timedelta(days=1)
        ).strftime("%Y-%m-%d")

        today = []
        tomorrow = []
        current_hour = datetime.now().hour

        for i in range(len(times)):
            dt = datetime.strptime(times[i], "%Y-%m-%dT%H:%M")
            date_str = times[i][:10]
            hour = dt.hour
            wc = codes[i]
            icon, desc = WMO_CODES.get(wc, ("🌡", f"未知({wc})"))

            item = {
                "hour": f"{hour:02d}:00",
                "temp": temps[i],
                "icon": icon,
                "desc": desc,
                "precip_prob": probs[i],
                "wind_speed": winds[i],
                "humidity": humids[i],
                "uv_index": uvs[i],
                "pressure": pressures[i],
            }

            if date_str == today_date and hour >= current_hour:
                today.append(item)
            elif date_str == tomorrow_date:
                tomorrow.append(item)

        return {"today": today, "tomorrow": tomorrow}

    def get_30day_forecast(self, city: str) -> list:
        """获取未来 30 天天气预报（兼容旧接口）"""
        return self.get_seasonal_forecast(city, 30)

    def get_long_forecast(self, city: str, days: int = 90) -> list:
        """获取未来 N 天长期预报（Open-Meteo Seasonal API）"""
        return self.get_seasonal_forecast(city, days)

    def _parse_seasonal_forecast(self, data: dict, days: int = 30) -> list:
        """解析 Open-Meteo Seasonal 预报数据（通用）"""
        from datetime import datetime

        weekdays_cn = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        daily = data["daily"]
        forecast = []

        for i in range(min(days, len(daily["time"]))):
            dt = datetime.strptime(daily["time"][i], "%Y-%m-%d")
            weekday = weekdays_cn[dt.weekday()]
            wc = daily["weathercode"][i]
            icon, desc = WMO_CODES.get(wc, ("🌡", f"未知({wc})"))

            forecast.append({
                "date": daily["time"][i],
                "weekday": weekday,
                "max_temp": daily["temperature_2m_max"][i],
                "min_temp": daily["temperature_2m_min"][i],
                "icon": icon,
                "desc": desc,
                "wind_speed": daily["windspeed_10m_max"][i],
                "precip_prob": daily.get("precipitation_probability_max", [None])[i],
            })

        return forecast

    def _parse_30day_forecast(self, data: dict) -> list:
        """解析 Open-Meteo Seasonal 30 天预报数据"""
        from datetime import datetime

        weekdays_cn = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        daily = data["daily"]
        forecast = []

        for i in range(min(30, len(daily["time"]))):
            dt = datetime.strptime(daily["time"][i], "%Y-%m-%d")
            weekday = weekdays_cn[dt.weekday()]
            wc = daily["weathercode"][i]
            icon, desc = WMO_CODES.get(wc, ("🌡", f"未知({wc})"))

            forecast.append({
                "date": daily["time"][i],
                "weekday": weekday,
                "max_temp": daily["temperature_2m_max"][i],
                "min_temp": daily["temperature_2m_min"][i],
                "icon": icon,
                "desc": desc,
                "wind_speed": daily["windspeed_10m_max"][i],
                "precip_prob": daily.get("precipitation_probability_max", [None])[i],
            })

        return forecast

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
                "desc": WMO_CODES.get(int(weather_code), (midday["weatherDesc"][0]["value"], midday["weatherDesc"][0]["value"]))[1],
                "icon": get_weather_icon(weather_code),
                "humidity": midday["humidity"],
                "wind_speed": midday["windspeedKmph"],
            })

        return forecast
