from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from pydantic import BaseModel, Field, ConfigDict, model_validator, field_validator


class Sex(str, Enum):
    MALE = "male"
    FEMALE = "female"

class ActivityLevel(str, Enum):
    SEDENTARY = "sedentary"
    LIGHT = "light"
    MODERATE = "moderate"
    HIGH = "high"
    VERY_HIGH = "very_high"


class NutritionGoal(str, Enum):
    WEIGHT_LOSS = "weight_loss"
    MAINTENANCE = "maintenance"
    WEIGHT_GAIN = "weight_gain"


class ProfileCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    sex: Sex
    birth_date: date
    height: Decimal = Field(gt=0, max_digits=5, decimal_places=2)
    weight: Decimal = Field(gt=0, max_digits=5, decimal_places=2)
    activity_level: ActivityLevel
    goal: NutritionGoal
    target_weight: Decimal | None = Field(
        default=None, gt=0, max_digits=5, decimal_places=2
    )
    weekly_weight_change: Decimal | None = Field(
        default=None, gt=0, max_digits=4, decimal_places=2
    )
    custom_calories: int | None = Field(default=None, gt=0, le=2147483647)
    custom_protein: int | None = Field(default=None, ge=0, le=2147483647)
    custom_fat: int | None = Field(default=None, ge=0, le=2147483647)
    custom_carbs: int | None = Field(default=None, ge=0, le=2147483647)

    @field_validator("birth_date")
    @classmethod
    def validate_birth_date(cls, value: date) -> date:
        if value >= date.today():
            raise ValueError("Дата рождения должна быть в прошлом")
        return value

    @model_validator(mode="after")
    def validate_goal(self):
        if self.goal == NutritionGoal.MAINTENANCE:
            if self.target_weight is not None or self.weekly_weight_change is not None:
                raise ValueError(
                    "При поддержании веса целевой вес и скорость изменения "
                    "должны быть пустыми"
                )
            return self
        if self.target_weight is None:
            raise ValueError("Необходимо указать желаемый вес")
        if self.weekly_weight_change is None:
            raise ValueError("Необходимо указать скорость изменения веса")
        if self.goal == NutritionGoal.WEIGHT_LOSS:
            if self.target_weight >= self.weight:
                raise ValueError(
                    "При снижении веса желаемый вес должен быть меньше текущего"
                )
        if self.goal == NutritionGoal.WEIGHT_GAIN:
            if self.target_weight <= self.weight:
                raise ValueError(
                    "При наборе веса желаемый вес должен быть больше текущего"
                )
        return self


class ProfileUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    sex: Sex | None = None
    birth_date: date | None = None
    height: Decimal | None = Field(
        default=None, gt=0, max_digits=5, decimal_places=2
    )
    weight: Decimal | None = Field(
        default=None, gt=0, max_digits=5, decimal_places=2
    )
    activity_level: ActivityLevel | None = None
    goal: NutritionGoal | None = None
    target_weight: Decimal | None = Field(
        default=None, gt=0, max_digits=5, decimal_places=2
    )
    weekly_weight_change: Decimal | None = Field(
        default=None, gt=0, max_digits=4, decimal_places=2
    )
    custom_calories: int | None = Field(default=None, gt=0, le=2147483647)
    custom_protein: int | None = Field(default=None, ge=0, le=2147483647)
    custom_fat: int | None = Field(default=None, ge=0, le=2147483647)
    custom_carbs: int | None = Field(default=None, ge=0, le=2147483647)
    @model_validator(mode="after")
    def validate_update(self):
        if not self.model_fields_set:
            raise ValueError("Необходимо передать хотя бы одно поле")

        required_fields = {
            "sex",
            "birth_date",
            "height",
            "weight",
            "activity_level",
            "goal"
        }

        for field in required_fields & self.model_fields_set:
            if getattr(self, field) is None:
                raise ValueError(f"Поле {field} не может быть пустым")

        return self



class ProfileRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    user_id: int
    sex: Sex
    birth_date: date
    height: Decimal
    weight: Decimal
    activity_level: ActivityLevel
    goal: NutritionGoal
    target_weight: Decimal | None
    weekly_weight_change: Decimal | None
    custom_calories: int | None
    custom_protein: int | None
    custom_fat: int | None
    custom_carbs: int | None
    created_at: datetime
    updated_at: datetime