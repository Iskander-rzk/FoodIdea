from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.schemas.user import UserCreate, UserLogin, UserRead, TokenResponse
from sqlalchemy import select
from app.models.user import User
from app.core.security import hash_password, verify_password, create_access_token
from sqlalchemy.exc import IntegrityError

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
            token = create_access_token(db_user.id)
            return {
                "access_token": token,
                "token_type": "bearer"
            }
      
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Неверный email или пароль" 
    )



