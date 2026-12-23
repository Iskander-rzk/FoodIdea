from pwdlib import PasswordHash
import jwt
import secrets
import hashlib
from datetime import datetime, timezone, timedelta
from app.core.config import settings
import secrets



password_hasher = PasswordHash.recommended()

def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return password_hasher.verify(password, password_hash)


def create_access_token(user_id: int, expires_delta: timedelta | None = None) -> str:
    to_encode = {"sub": str(user_id)}
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    return encoded_jwt


def create_refresh_token() -> str:
    return secrets.token_hex(32)

def hash_refresh_token(token: str) -> str:
    token = token.encode("utf-8")
    hashed_token = hashlib.sha256(token).hexdigest()
    return hashed_token