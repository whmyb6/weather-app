"""天气预报 Web 应用主入口"""

from pathlib import Path
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from src.weather_service import WeatherService

BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="天气预报", description="查询全球城市实时天气")

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


def render(name: str, request: Request, **context):
    """渲染模板（兼容新版 starlette 签名）"""
    return templates.TemplateResponse(request, name, context)


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """首页 - 搜索表单"""
    return render("index.html", request=request)


@app.post("/weather", response_class=HTMLResponse)
async def get_weather(request: Request, city: str = Form(default=""), days: int = Form(default=30)):
    """查询天气结果页"""
    if not city.strip():
        return render("index.html", request=request, error="请输入城市名称")

    service = WeatherService()
    try:
        # 修复中文乱码：python-multipart 可能将 UTF-8 字节错误解码为 latin-1
        try:
            fixed_city = city.encode("latin-1").decode("utf-8")
            # 检查修复后是否包含有效中文（基本汉字区）
            if any("\u4e00" <= c <= "\u9fff" for c in fixed_city):
                city = fixed_city
        except (UnicodeEncodeError, UnicodeDecodeError):
            pass  # 不是乱码，原样使用

        raw = service.get_weather(city)
        weather = service.parse_weather(raw, raw_city=city)

        # 获取逐小时预报（今日+明日）
        try:
            hourly = service.get_hourly_forecast(city)
        except Exception:
            hourly = {"today": [], "tomorrow": []}
        weather["hourly_today"] = hourly["today"]
        weather["hourly_tomorrow"] = hourly["tomorrow"]

        # 获取 10 天预报（Open-Meteo）
        try:
            forecast_10day = service.get_10day_forecast(city)
        except Exception:
            forecast_10day = []
        weather["forecast_10day"] = forecast_10day

        # 获取长期预报（Open-Meteo Seasonal）
        try:
            forecast_long = service.get_seasonal_forecast(city, days)
        except Exception:
            forecast_long = []
        weather["forecast_long"] = forecast_long
        weather["forecast_days"] = min(days, 183)

        return render("weather.html", request=request, weather=weather)
    except Exception as e:
        return render("index.html", request=request, error=f"查询失败：{str(e)}")
    finally:
        service.close()
