from pydantic import BaseModel, Field


class RecipeCreate(BaseModel):
    name: str = Field(min_length=1)
    calories: float = Field(ge=0)
    proteins: float = Field(ge=0)
    fats: float = Field(ge=0)
    carbohydrates: float = Field(ge=0)