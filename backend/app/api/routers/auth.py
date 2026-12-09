from typing import Annotated, Any
import secrets, uuid
from time import time

from fastapi import APIRouter, Depends, HTTPException, status, Header, Response, Cookie
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from app.api.schemas.auth import get_username_by_static_auth_token, get_auth_username, genereate_session_id, get_session_data, COOKIE_SESSION_ID_KEY, COOKIES



router = APIRouter(prefix="/auth", tags=["auth"])

security = HTTPBasic()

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

