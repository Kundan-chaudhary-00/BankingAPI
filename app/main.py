from fastapi import FastAPI

from app.config.settings import settings
from app.database.connection import database

from app.routers.user import router as user_router
from app.routers.auth import router as auth_router
from app.routers.account import router as account_router
from app.routers.transfer import router as transfer_router



app = FastAPI(
    title=settings.app_name,
    debug=settings.debug
)
app.include_router(user_router)
app.include_router(auth_router)
app.include_router(account_router)
app.include_router(transfer_router)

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