"""测试应用配置"""
from src.config import APP_HOST, APP_PORT, APP_DEBUG


def test_config_host():
    assert APP_HOST == "0.0.0.0"


def test_config_port():
    assert APP_PORT == 8000


def test_config_debug():
    assert APP_DEBUG is True
