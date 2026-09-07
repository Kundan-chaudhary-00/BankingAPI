from fastapi import FastAPI
from app.config.settings import settings


app = FastAPI(
    title=settings.app_name,
    debug=settings.debug
)

@app.get("/")
def home():
    return {
        "message": "Banking Simulator API is running"
    }
    
@app.get("/health")
def health():
    return {
        "status": "healthy"
    }