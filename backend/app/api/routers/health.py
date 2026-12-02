from fastapi import APIRouter


router = APIRouter()


@router.get("/health")
def root():
    return {"message": "FoodIdiea API is running"}