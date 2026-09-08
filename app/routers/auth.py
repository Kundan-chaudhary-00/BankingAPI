from fastapi import APIRouter, Depends, HTTPException, status

from app.database.connection import get_database
from app.schemas.user import UserResponse
from app.utils.security import (
    create_access_token,
    verify_password
)

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

@router.post("/login")
async def login(
    email: str,
    password: str,
    database=Depends(get_database)
):
    user = await database.users.find_one(
        {"email": email}
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
        
    password_valid = verify_password(
        password,
        user["password"]
    )
    
    if not password_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid password or email"
        )
    
    access_token = create_access_token({
        "sud": str(user["_id"])
    })
    
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }