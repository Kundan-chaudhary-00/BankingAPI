from fastapi import APIRouter, Depends

from app.database.connection import get_database
from app.schemas.user import UserCreate, UserResponse
from app.utils.security import hash_password
from app.dependencies.auth import get_current_user

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

@router.post("/", response_model=UserResponse)
async def create_user(
    user: UserCreate,
    database=Depends(get_database)
):
    user_data = user.model_dump()
    
    user_data["password"] = hash_password(
        user_data["password"]
    )
    

    result = await database.users.insert_one(user_data)

    created_user = await database.users.find_one(
        {"_id": result.inserted_id}
    )
    return {
        "id": str(created_user["_id"]),
        "name": created_user["name"],
        "email": created_user["email"]
    }
    
@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    current_user=Depends(get_current_user)
):
    return {
        "id": str(current_user["_id"]),
        "name": current_user["name"],
        "email": current_user["email"]
    }