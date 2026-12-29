from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.models.user import User
from app.core.database import get_db
from sqlalchemy.orm import Session
import jwt
from app.core.config import settings
from jwt.exceptions import InvalidTokenError


bearer_scheme = HTTPBearer()


def get_current_user(
        credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
        db: Session = Depends(get_db)
        ):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        decode_token = jwt.decode(
            credentials.credentials, 
            settings.jwt_secret_key, 
            algorithms=[settings.jwt_algorithm],
            options={"require":["sub", 'exp']}
            )
        if decode_token.get("sub") is None or decode_token.get("exp") is None:
            raise credentials_exception
        id = int(decode_token.get("sub"))

    except (InvalidTokenError, ValueError, TypeError):
        raise credentials_exception

    db_user = db.get(User, id)
    if db_user:
        return db_user
    raise credentials_exception
    