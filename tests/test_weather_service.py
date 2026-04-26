"""测试天气服务"""
import json
import pytest
from pathlib import Path
from src.weather_service import WeatherService, get_weather_icon, normalize_city_name, CHINESE_CITIES

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def mock_response():
    with open(FIXTURES_DIR / "weather_response.json") as f:
        return json.load(f)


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
