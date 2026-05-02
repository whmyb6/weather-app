#!/bin/bash
# 天气预报服务启动脚本 - 带完整日志
cd /home/whm/weather-app
source .venv/bin/activate
exec python run.py >> /tmp/weather8000.log 2>&1
