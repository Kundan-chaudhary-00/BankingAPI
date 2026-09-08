from fastapi import FastAPI
from app.config.settings import settings
from app.database.connection import database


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
    
@app.get("/database_test")
async def database_test():
    await database.command("ping")

    return {
        "database": "connected"
    }