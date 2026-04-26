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


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """首页 - 搜索表单"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/weather", response_class=HTMLResponse)
async def get_weather(request: Request, city: str = Form(...)):
    """查询天气结果页"""
    if not city.strip():
        return templates.TemplateResponse(
            "index.html", {"request": request, "error": "请输入城市名称"}
        )

    service = WeatherService()
    try:
        raw = service.get_weather(city)
        weather = service.parse_weather(raw)
        return templates.TemplateResponse(
            "weather.html", {"request": request, "weather": weather}
        )
    except Exception as e:
        return templates.TemplateResponse(
            "index.html",
            {"request": request, "error": f"查询失败：{str(e)}"},
        )
    finally:
        service.close()
