from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.schemas.user import UserCreate, UserRead
from sqlalchemy import select
from app.models.user import User
from app.core.security import hash_password, verify_password


router = APIRouter(prefix="/auth", tags=["auth"])

#security = HTTPBasic()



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
    db.commit()
    db.refresh(new_user)
    
    return new_user


    


'''

@router.get("/basic-auth/")
def basic_auth_credentials(
    credentials: Annotated[HTTPBasicCredentials, Depends(security)]
):
    return {
        "messafe": "Hi!",
        "username": credentials.username,
        "password": credentials.password
    }



@router.get("/basic-auth-username/")
def basic_auth_credentials(
    auth_username: str = Depends(get_auth_username)
):
    return {
        "messafe": f"Hi, {auth_username}!",
        "username": auth_username,
    }


@router.get("/some-http-auth/")
def auth_some_http_header(
    username: str = Depends(get_username_by_static_auth_token)
):
    return {
        "messafe": f"Hi, {username}!",
        "username": username,
    }


@router.post("/login-cookie/")
def auth_login_set_cookie(
    response: Response,
    auth_username: str = Depends(get_username_by_static_auth_token)
):
    session_id = genereate_session_id()
    COOKIES[session_id] = {
        "username": auth_username,
        "login_at": int(time())

    }
    response.set_cookie(COOKIE_SESSION_ID_KEY, session_id)
    return {"result": "ok"}


@router.get("/check-cookie/")
def auth_check_cookie(
    user_session_data: dict = Depends(get_session_data)
):
    username = user_session_data["username"]
    return{
        "message": f"Hello {username}!"
        **user_session_data,
    }


@router.get("/logout-cookie/")
def demo_auth_check_cookie(
    response: Response,
    session_id: str = Cookie(alias=COOKIE_SESSION_ID_KEY),
    user_session_data: dict = Depends(get_session_data)
):
    COOKIES.pop(session_id)
    response.delete_cookie(COOKIE_SESSION_ID_KEY)
    username = user_session_data["username"]
    return{
        "message": f"Bye, {username}!"
    }

'''