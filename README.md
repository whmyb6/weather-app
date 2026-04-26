# 🌤 天气预报 Web 应用

基于 **FastAPI** 的实时天气预报 Web 应用，输入城市名即可查询全球天气。

## 快速开始

```bash
# 1. 进入项目目录
cd weather-app

# 2. 创建并激活虚拟环境
python3 -m venv .venv
source .venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 启动服务
python run.py
```

打开浏览器访问 **http://localhost:8000**

## 功能

- 搜索全球任意城市的实时天气
- 显示温度、体感温度、湿度、风速、风向、能见度、气压、紫外线指数
- 响应式界面，支持移动端
- 无需注册 API Key

## 技术栈

| 组件 | 技术 |
|------|------|
| 后端 | FastAPI + Uvicorn |
| 模板 | Jinja2 |
| API | [wttr.in](https://wttr.in/)（免费，无需 Key） |
| 样式 | 自定义 CSS |
| 测试 | pytest + httpx (ASGI) |

## 运行测试

```bash
pytest tests/ -v
```

## 项目结构

```
weather-app/
├── run.py                 # 启动入口
├── requirements.txt       # 依赖清单
├── src/
│   ├── __init__.py
│   ├── main.py            # FastAPI 应用主文件
│   ├── config.py          # 配置项
│   ├── weather_service.py # 天气查询服务
│   ├── static/
│   │   └── style.css      # 样式文件
│   └── templates/
│       ├── base.html      # 基础模板
│       ├── index.html     # 首页搜索
│       └── weather.html   # 天气结果页
└── tests/
    ├── __init__.py
    ├── test_app.py        # 集成测试
    ├── test_config.py     # 配置测试
    ├── test_weather_service.py  # 天气服务单元测试
    └── fixtures/
        └── weather_response.json  # 测试数据
```

## API 参考

### wttr.in API

本项目使用 wttr.in 的 JSON 接口：
`https://wttr.in/{city}?format=j1`

wttr.in 是一个免费、无需 API Key 的天气服务，支持全球城市。
