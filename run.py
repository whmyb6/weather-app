"""运行入口"""
import uvicorn
from src.main import app
from src.config import APP_HOST, APP_PORT

if __name__ == "__main__":
    uvicorn.run(
        app,
        host=APP_HOST,
        port=APP_PORT,
        reload=False,
    )
