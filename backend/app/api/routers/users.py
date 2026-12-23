from fastapi import APIRouter, Depends
from app.api.schemas.user import UserRead
from app.models.user import User
from app.api.dependencies import get_current_user

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserRead)
def check_current_user(
    current_user: User = Depends(get_current_user)
):
    return current_user