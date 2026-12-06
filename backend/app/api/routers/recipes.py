from fastapi import APIRouter
from app.api.schemas.recipe import RecipeCreate
 

router = APIRouter()

@router.post("/recipes")
def create_recipe(recipe: RecipeCreate):
    return recipe

@router.get("/recipes")
def get_recipes():
    recipes = [{"name": "Омлет", "calories": 180}, {"name": "Курица", "calories": 100}]
    return recipes