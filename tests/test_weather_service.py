"""测试天气服务"""
import json
import pytest
from pathlib import Path
from src.weather_service import WeatherService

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
