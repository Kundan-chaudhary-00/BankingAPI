from bson import ObjectId
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from app.config.settings import settings
from app.database.connection import get_database


security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    database=Depends(get_database)
):
    token = credentials.credentials

    print("TOKEN RECEIVED:", token[:20], "...")

    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm]
        )

        print("JWT PAYLOAD:", payload)

        user_id = payload.get("sub")

        if not user_id:
            raise HTTPException(
                status_code=401,
                detail="JWT does not contain user ID"
            )

    except JWTError as e:
        print("JWT ERROR:", str(e))

        raise HTTPException(
            status_code=401,
            detail=f"JWT error: {str(e)}"
        )

    try:
        object_id = ObjectId(user_id)
    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid user ID in JWT"
        )

    user = await database.users.find_one(
        {"_id": object_id}
    )

    if not user:
        raise HTTPException(
            status_code=401,
            detail="User from JWT was not found in database"
        )

    return user