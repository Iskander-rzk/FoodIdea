from typing import Annotated
import secrets

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials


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


usernames_to_passwords = {
    "admin": "admin",
    "john pork": "pork"
}


def get_auth_username(
        credentials: Annotated[HTTPBasicCredentials, Depends(security)]
):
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




@router.get("/basic-auth-username/")
def basic_auth_credentials(
    auth_username: str = Depends(get_auth_username)
):
    return {
        "messafe": f"Hi, {auth_username}!",
        "username": auth_username,
    }
