from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_user
from app.api.schemas.profile import ProfileCreate, ProfileUpdate, ProfileRead,NutritionGoal
from app.core.database import get_db
from app.models.user import User
from app.models.profile import UserProfile


router = APIRouter(prefix="/users/me/profile", tags=["Profile"])


@router.post("",response_model=ProfileRead, status_code=status.HTTP_201_CREATED)
def create_profile(
    profile_data: ProfileCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        existing_profile = db.get(UserProfile, current_user.id)
        if existing_profile is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Профиль пользователя уже существует"
            )
        profile = UserProfile(
            user_id=current_user.id,
            **profile_data.model_dump()
        )
        db.add(profile)
        db.commit()
        db.refresh(profile)
        return profile

    except IntegrityError as error:
        db.rollback()
        if getattr(error.orig, "sqlstate", None) == "23505":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Профиль пользователя уже существует"
            ) from error
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Некорректные данные профиля"
        ) from error

    except SQLAlchemyError as error:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка создания профиля"
        ) from error


@router.get("", response_model=ProfileRead)
def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        profile = db.get(UserProfile, current_user.id)
        if profile is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Профиль пользователя не найден"
            )
        return profile

    except SQLAlchemyError as error:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка получения профиля"
        ) from error


@router.patch("", response_model=ProfileRead)
def update_profile(
    profile_data: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        profile = db.scalar(
            select(UserProfile)
            .where(UserProfile.user_id == current_user.id)
            .with_for_update()
        )
        if profile is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Профиль пользователя не найден"
            )
        update_data = profile_data.model_dump(exclude_unset=True)
        current_data = {
            field: getattr(profile, field)
            for field in ProfileCreate.model_fields
        }
        if update_data.get("goal") == NutritionGoal.MAINTENANCE:
            update_data.setdefault("target_weight", None)
            update_data.setdefault("weekly_weight_change", None)
        current_data.update(update_data)
        validated_data = ProfileCreate.model_validate(current_data)
        for field, value in validated_data.model_dump().items():
            setattr(profile, field, value)
        db.commit()
        db.refresh(profile)
        return profile
    except ValidationError as error:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=error.errors(
                include_context=False,
                include_input=False
            )
        ) from error

    except IntegrityError as error:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Некорректные данные профиля"
        ) from error

    except SQLAlchemyError as error:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка обновления профиля"
        ) from error



@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
def delete_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        profile = db.scalar(
            select(UserProfile)
            .where(UserProfile.user_id == current_user.id)
            .with_for_update()
        )
        if profile is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Профиль пользователя не найден"
            )
        db.delete(profile)
        db.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    except SQLAlchemyError as error:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка удаления профиля"
        ) from error