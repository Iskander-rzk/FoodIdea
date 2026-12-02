from fastapi import APIRouter
from app.api.schemas.recipe import RecipeCreate
 

router = APIRouter()

@router.post("/recipes")
def create_recipe(recipe: RecipeCreate):
    return recipe