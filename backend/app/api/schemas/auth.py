from typing import Annotated, Any
import secrets, uuid
from time import time

from fastapi import APIRouter, Depends, HTTPException, status, Header, Response, Cookie
from fastapi.security import HTTPBasic, HTTPBasicCredentials

security = HTTPBasic()










'''
usernames_to_passwords = {
    "admin": "admin",
    "john pork": " pork"
}

static_auth_token_to_username = {
    "7cb1b14859608e365d60acbae15": "admin",
    "1968848429122299f1e807265fed478c41056": " john pork"
}


def get_username_by_static_auth_token(
        static_token: str = Header(alias="x-static-auth-token")
) -> str:
    if username := static_auth_token_to_username.get(static_token):
        return username
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="token invalid"
    )


def get_auth_username(
        credentials: Annotated[HTTPBasicCredentials, Depends(security)]
) -> str:
    unauthed_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid username or password",
        headers={"WWW-Authenticate": "Basic"}
    )
    correct_password = usernames_to_passwords.get(credentials.username)
    if correct_password is None:
        raise unauthed_exception
    
    if not secrets.compare_digest(
        credentials.password.encode("utf-8"),
        correct_password.encode("utf-8")
        ):
        raise unauthed_exception

    return credentials.username


COOKIES: dict[str, dict[str, Any]] = {}
COOKIE_SESSION_ID_KEY = "web-app-session-id"


def genereate_session_id() -> str:
    return uuid.uuid4().hex


def get_session_data(
        session_id: str = Cookie(alias=COOKIE_SESSION_ID_KEY),
):
    if session_id not in COOKIES:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="not authenticated"
        )
    return COOKIES[session_id]

    '''