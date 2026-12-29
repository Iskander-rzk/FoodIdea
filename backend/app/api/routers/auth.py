from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.database import get_db
from app.api.schemas.user import UserCreate, UserLogin, UserRead, TokenResponse
from sqlalchemy import select, update
from app.models.user import User, RefreshToken
from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token, hash_refresh_token
from sqlalchemy.exc import IntegrityError
from app.api.dependencies import get_current_user
from datetime import datetime, timedelta, timezone
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.api.schemas.user import UserCreate, UserLogin, UserRead, TokenResponse, RefreshTokenRequest
router = APIRouter(prefix="/auth", tags=["auth"])


def create_token_pair(user_id: int, db: Session) -> TokenResponse:
    access_token = create_access_token(user_id)
    refresh_token = create_refresh_token()
    hashed_token = hash_refresh_token(refresh_token)

    expires_at = datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_expire_days)
    new_refresh_token = RefreshToken(
        user_id=user_id,
        token_hash=hashed_token,
        expires_at=expires_at
    )
    db.add(new_refresh_token)

    return TokenResponse(access_token=access_token, refresh_token=refresh_token)

@router.post("/register", response_model=UserRead, status_code=201)
def register_user(
    user: UserCreate,
    db: Session = Depends(get_db)
): 
    if db.scalar(select(User).where(User.email == user.email)):
        raise HTTPException(
           status_code=status.HTTP_409_CONFLICT,
           detail="Пользователь с таким email уже существует" 
        )
    if db.scalar(select(User).where(User.username == user.username)):
            raise HTTPException(
               status_code=status.HTTP_409_CONFLICT,
               detail="Пользователь с таким никнеймом уже существует" 
            )
    
    hashed_password = hash_password(user.password)
    new_user = User(
        username=user.username,
        email=user.email,
        password_hash=hashed_password
    )
    db.add(new_user)
    try:
        db.commit()
    except IntegrityError as exc:
         db.rollback()
         if getattr(exc.orig, "sqlstate", None) == "23505":
              raise HTTPException(
                   status_code=status.HTTP_409_CONFLICT,
                   detail="Пользователь с таким email или никнеймом уже существует"
                   )
         else:
              raise
    db.refresh(new_user)
    
    return new_user


@router.post("/login", response_model=TokenResponse)
def login_user(
    user: UserLogin,
    db: Session = Depends(get_db)
): 
    db_user = db.scalar(select(User).where(User.email == user.email))
    if db_user and verify_password(user.password, db_user.password_hash):
        try:
            tokens = create_token_pair(db_user.id, db)
            db.commit()

        except SQLAlchemyError:
            db.rollback()
            raise

        return tokens
      
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Неверный email или пароль" 
    )


@router.post("/refresh",response_model=TokenResponse)
def refresh_tokns(
    data: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    hashed_token = hash_refresh_token(data.refresh_token)
    try:
        db_token = db.scalar(
            select(RefreshToken)
            .where(RefreshToken.token_hash == hashed_token)
            .with_for_update()
        )

        now = datetime.now(timezone.utc)
        if db_token is None or db_token.expires_at <= now or db_token.nullify_at is not None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Недействительный или просроченный токен"
            )
        db_token.nullify_at = now
        tokens = create_token_pair(db_token.user_id, db)
        db.commit()

    except (SQLAlchemyError,  HTTPException):
        db.rollback()
        raise

    return tokens


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout_user(
    data: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    hashed_token = hash_refresh_token(data.refresh_token)
    try:
        db.execute(update(RefreshToken).where(
                RefreshToken.token_hash == hashed_token,
                RefreshToken.nullify_at.is_(None)
            ).values(nullify_at=datetime.now(timezone.utc))
        )
        db.commit()

    except SQLAlchemyError:
        db.rollback()
        raise


@router.post("/logout-all", status_code=status.HTTP_204_NO_CONTENT)
def logout_all(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        db.execute(update(RefreshToken).where(
                RefreshToken.user_id == current_user.id,
                RefreshToken.nullify_at.is_(None)
            ).values(nullify_at=datetime.now(timezone.utc))
        )
        db.commit()

    except SQLAlchemyError:
        db.rollback()
        raise