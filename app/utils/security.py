from passlib.context import CryptContext
from jose import jwt

from datetime import datetime, timedelta, timezone

from app.config.settings import settings

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(
    plain_passwoed: str,
    hash_passwoed: str
) -> bool:
    return pwd_context.verify(
        plain_passwoed,
        hash_passwoed
    )
    
def create_access_token(data: dict) -> str:
    
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.jwt_expire_minutes
    )
    
    to_encode.update({
        "exp": expire
    })
    
    return jwt.encode(
        to_encode,
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm
    )