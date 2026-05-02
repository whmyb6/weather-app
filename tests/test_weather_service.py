"""测试天气服务"""
import json
import pytest
from pathlib import Path
from src.weather_service import WeatherService, get_weather_icon, normalize_city_name, CHINESE_CITIES, WMO_CODES, CITY_PROVINCE, get_city_info

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def mock_response():
    with open(FIXTURES_DIR / "weather_response.json") as f:
        return json.load(f)


@pytest.fixture
def mock_10day_response():
    with open(FIXTURES_DIR / "open_meteo_response.json") as f:
        return f.read()


@pytest.fixture
def mock_30day_response():
    with open(FIXTURES_DIR / "seasonal_response.json") as f:
        return f.read()


@pytest.fixture
def service():
    svc = WeatherService()
    yield svc
    svc.close()


def test_parse_weather_returns_required_fields(mock_response):
    """验证 parse_weather 返回所有必要字段"""
    svc = WeatherService()
    result = svc.parse_weather(mock_response)

    assert "city" in result
    assert "country" in result
    assert "temp_c" in result
    assert "temp_f" in result
    assert "weather_desc" in result
    assert isinstance(result["temp_c"], str)
    assert isinstance(result["weather_desc"], str)


def test_parse_weather_city_and_country(mock_response):
    """验证城市和国名正确提取"""
    svc = WeatherService()
    result = svc.parse_weather(mock_response)
    assert result["city"] == "Beijing"
    assert result["country"] == "China"


def test_parse_weather_numeric_fields(mock_response):
    """验证数字字段能正确提取"""
    svc = WeatherService()
    result = svc.parse_weather(mock_response)

    assert result["humidity"] is not None
    assert result["wind_speed_kmh"] is not None
    assert result["uv_index"] is not None
    assert result["visibility_km"] is not None
    assert result["pressure_mb"] is not None

    # 所有数值字段应该是字符串
    for key in ["temp_c", "temp_f", "humidity", "wind_speed_kmh",
                "visibility_km", "pressure_mb", "uv_index"]:
        assert isinstance(result[key], str), f"{key} should be str, got {type(result[key])}"


def test_parse_weather_has_icon(mock_response):
    """验证天气图标字段存在"""
    svc = WeatherService()
    result = svc.parse_weather(mock_response)
    assert "icon" in result
    assert isinstance(result["icon"], str)


def test_parse_weather_has_forecast(mock_response):
    """验证 5 天预报字段存在"""
    svc = WeatherService()
    result = svc.parse_weather(mock_response)
    assert "forecast" in result
    assert isinstance(result["forecast"], list)


def test_forecast_has_required_fields(mock_response):
    """验证每个预报日包含必要字段"""
    svc = WeatherService()
    result = svc.parse_weather(mock_response)

    for day in result["forecast"]:
        assert "date" in day
        assert "weekday" in day
        assert "max_temp" in day
        assert "min_temp" in day
        assert "desc" in day
        assert "icon" in day
        assert "humidity" in day
        assert "wind_speed" in day


def test_get_weather_icon_known_code():
    """验证已知天气代码返回正确图标"""
    assert get_weather_icon("113") == "☀️"
    assert get_weather_icon("119") == "☁️"
    assert get_weather_icon("200") == "⛈"


def test_get_weather_icon_unknown_code():
    """验证未知天气代码返回默认图标"""
    assert get_weather_icon("999") == "🌡"


def test_parse_weather_icon_not_empty(mock_response):
    """验证天气图标不是空字符串"""
    svc = WeatherService()
    result = svc.parse_weather(mock_response)
    assert result["icon"] != ""
    assert result["forecast"][0]["icon"] != ""


def test_normalize_city_known_chinese():
    """验证已知中文城市正确转换"""
    assert normalize_city_name("北京") == "Beijing,China"
    assert normalize_city_name("常德") == "Changde,China"
    assert normalize_city_name("上海") == "Shanghai,China"


def test_normalize_city_unknown_keeps_original():
    """验证未知城市名原样保留"""
    assert normalize_city_name("Tokyo") == "Tokyo"
    assert normalize_city_name("London,UK") == "London,UK"


def test_normalize_city_strips_whitespace():
    """验证中文城市名前后空格被去除"""
    assert normalize_city_name("  北京  ") == "Beijing,China"


def test_chinese_cities_contains_major_cities():
    """验证映射表包含主要城市"""
    major = ["北京", "上海", "广州", "深圳", "成都", "武汉", "杭州", "南京", "西安", "长沙", "常德"]
    for city in major:
        assert city in CHINESE_CITIES, f"缺少 {city}"
        assert ",China" in CHINESE_CITIES[city] or ",Taiwan" in CHINESE_CITIES[city]


def test_10day_forecast_returns_10_days(mock_10day_response):
    """验证 16 天预报返回正确天数"""
    svc = WeatherService()
    data = json.loads(mock_10day_response)
    result = svc._parse_10day_forecast(data)
    assert len(result) == 10  # fixture 保存的是 10 天数据


def test_10day_forecast_required_fields(mock_10day_response):
    """验证每个预报日包含必要字段"""
    svc = WeatherService()
    data = json.loads(mock_10day_response)
    result = svc._parse_10day_forecast(data)

    for day in result:
        assert "date" in day
        assert "weekday" in day
        assert "max_temp" in day
        assert "min_temp" in day
        assert "desc" in day
        assert "icon" in day
        assert "wind_speed" in day


def test_10day_forecast_returns_empty_for_unknown_city(service):
    """验证未知城市返回空列表"""
    result = service.get_10day_forecast("SomeUnknownCityXYZ")
    assert result == []


def test_wmo_codes_have_icon_and_desc():
    """验证 WMO 代码映射包含图标和描述"""
    for code, (icon, desc) in WMO_CODES.items():
        assert isinstance(code, int)
        assert isinstance(icon, str) and len(icon) > 0
        assert isinstance(desc, str) and len(desc) > 0


def test_jishou_10day_coords():
    """验证吉首的经纬度映射正确"""
    from src.weather_service import CITY_COORDS
    assert "吉首" in CITY_COORDS
    lat, lon = CITY_COORDS["吉首"]
    assert abs(lat - 28.31) < 0.01
    assert abs(lon - 109.73) < 0.01


def test_30day_forecast_returns_30_days(mock_30day_response):
    """验证 30 天预报返回正确天数"""
    svc = WeatherService()
    data = json.loads(mock_30day_response)
    result = svc._parse_30day_forecast(data)
    assert len(result) == 30


def test_30day_forecast_required_fields(mock_30day_response):
    """验证 30 天预报每个预报日包含必要字段"""
    svc = WeatherService()
    data = json.loads(mock_30day_response)
    result = svc._parse_30day_forecast(data)

    for day in result:
        assert "date" in day
        assert "weekday" in day
        assert "max_temp" in day
        assert "min_temp" in day
        assert "desc" in day
        assert "icon" in day
        assert "wind_speed" in day


def test_30day_forecast_returns_empty_for_unknown_city(service):
    """验证未知城市 30 天预报返回空列表"""
    result = service.get_30day_forecast("SomeUnknownCityXYZ")
    assert result == []


def test_seasonal_forecast_90_days(mock_30day_response):
    """验证 seasonal_forecast 支持任意天数，90天"""
    svc = WeatherService()
    data = json.loads(mock_30day_response)
    result = svc._parse_seasonal_forecast(data, 90)
    assert len(result) == 30  # fixture 只有 30 天数据


def test_seasonal_forecast_90_required_fields(mock_30day_response):
    """验证 90 天预报每个条目包含必要字段"""
    svc = WeatherService()
    data = json.loads(mock_30day_response)
    result = svc._parse_seasonal_forecast(data, 5)

    for day in result:
        assert "date" in day
        assert "weekday" in day
        assert "max_temp" in day
        assert "min_temp" in day
        assert "desc" in day
        assert "icon" in day
        assert "wind_speed" in day


def test_seasonal_forecast_days_capped():
    """验证天数上限 183 天"""
    import httpx
    client = httpx.Client(timeout=15.0)
    resp = client.get("https://seasonal-api.open-meteo.com/v1/seasonal", params={
        "latitude": 29.03,
        "longitude": 111.70,
        "daily": "temperature_2m_max,temperature_2m_min,weathercode,windspeed_10m_max,precipitation_probability_max",
        "timezone": "Asia/Shanghai",
    })
    data = resp.json()
    client.close()

    # 验证最多取 183 天
    svc = WeatherService()
    result = svc._parse_seasonal_forecast(data, 999)
    assert len(result) <= 183


def test_get_long_forecast(service):
    """验证 get_long_forecast 接口兼容"""
    result = service.get_long_forecast("SomeUnknownCityXYZ")
    assert result == []


def test_hourly_forecast_returns_dict(service):
    """验证逐小时预报返回今日和明日的dict"""
    result = service.get_hourly_forecast("SomeUnknownCityXYZ")
    assert isinstance(result, dict)
    assert "today" in result
    assert "tomorrow" in result
    assert result["today"] == []
    assert result["tomorrow"] == []


def test_hourly_parse_required_fields():
    """验证 _parse_hourly 返回格式正确"""
    import json
    from pathlib import Path
    fixtures = Path(__file__).parent / "fixtures"
    with open(fixtures / "open_meteo_response.json") as f:
        data = json.load(f)

    # 模拟 hourly 数据
    from datetime import datetime, timedelta
    today = datetime.now().strftime("%Y-%m-%d")
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")

    mock_hourly = {
        "hourly": {
            "time": [f"{today}T{i:02d}:00" for i in range(8, 24)] +
                    [f"{tomorrow}T{i:02d}:00" for i in range(24)],
            "temperature_2m": [float(i) for i in range(8, 24)] +
                              [float(i) for i in range(24)],
            "weathercode": [3]*16 + [2]*24,
            "precipitation_probability": [i*5 for i in range(40)],
            "windspeed_10m": [float(i%20) for i in range(40)],
            "relative_humidity_2m": [60]*40,
            "uv_index": [float(i%9) for i in range(40)],
            "surface_pressure": [1013.0]*40,
        }
    }

    ws = WeatherService()
    result = ws._parse_hourly(mock_hourly)

    assert "today" in result
    assert "tomorrow" in result
    assert len(result["today"]) > 0
    assert len(result["tomorrow"]) == 24

    for h in result["today"]:
        assert "hour" in h
        assert "temp" in h
        assert "icon" in h
        assert "desc" in h


def test_city_info_chinese():
    """验证中文城市返回正确的中文信息"""
    info = get_city_info("常德")
    assert info["city_cn"] == "常德"
    assert info["province"] == "湖南省"
    assert info["country_cn"] == "中国"


def test_city_info_beijing():
    """验证直辖市中文信息"""
    info = get_city_info("北京")
    assert info["city_cn"] == "北京"
    assert info["province"] == ""
    assert info["country_cn"] == "中国"


def test_city_info_jishou():
    """验证吉首中文信息"""
    info = get_city_info("吉首")
    assert info["city_cn"] == "吉首"
    assert info["province"] == "湖南省"
    assert info["country_cn"] == "中国"


def test_city_info_english():
    """验证英文城市名反向查找"""
    info = get_city_info("Changde,China")
    assert info["city_cn"] == "常德"
    assert info["province"] == "湖南省"


def test_city_info_hongkong():
    """验证香港特别行政区信息"""
    info = get_city_info("香港")
    assert info["city_cn"] == "香港"
    assert info["province"] == "香港特别行政区"
    assert info["country_cn"] == "中国"


def test_parse_weather_has_cn_fields(mock_response):
    """验证 parse_weather 包含中文字段"""
    svc = WeatherService()
    result = svc.parse_weather(mock_response, raw_city="北京")
    assert "city_cn" in result
    assert result["city_cn"] == "北京"
    assert "province" in result
    assert "country_cn" in result
    assert result["country_cn"] == "中国"


def test_city_province_has_all_cities():
    """验证所有 CHINESE_CITIES 在 CITY_PROVINCE 中都有映射"""
    for cn in CHINESE_CITIES:
        assert cn in CITY_PROVINCE, f"CITY_PROVINCE 缺少 {cn}"
