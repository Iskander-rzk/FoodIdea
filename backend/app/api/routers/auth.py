from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.database import get_db
from app.api.schemas.user import UserCreate, UserLogin, UserRead, TokenResponse
from sqlalchemy import select
from app.models.user import User, RefreshToken
from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token, hash_refresh_token
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timedelta, timezone

router = APIRouter(prefix="/auth", tags=["auth"])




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
            access_token = create_access_token(db_user.id)
            refresh_token = create_refresh_token()
            hashed_token = hash_refresh_token(refresh_token)
            expire = datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_expire_days)
            new_refresh_token = RefreshToken(
                 user_id=db_user.id,
                 token_hash=hashed_token,
                 expires_at=expire
            )
            db.add(new_refresh_token)
            try:
                 db.commit()
            except IntegrityError as exc:
                db.rollback()
                
            return {
                "access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "bearer"
            }
      
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Неверный email или пароль" 
    )



