from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class UserInput(BaseModel):
    age: int = Field(..., gt=0)
    gender: Literal["male", "female"]
    height_cm: float = Field(..., gt=0)
    weight_kg: float = Field(..., gt=0)
    activity_level: Literal["sedentary", "light", "moderate", "active", "very_active"]
    goal: Literal["lose_fat", "maintain", "gain_muscle"]
    dietary_preference: Literal["vegetarian", "vegan", "non_vegetarian"]
    allergies: list[str] | None = None
    medical_conditions: list[str] | None = None


class NutritionRecommendation(BaseModel):
    bmi: float
    bmi_category: str
    bmr: float
    tdee: float
    target_calories: float
    protein_grams: float
    carbohydrates_grams: float
    fat_grams: float
    meal_plan: "MealPlan"
    daily_totals: "DailyTotals"


class MealFood(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    food_name: str = Field(alias="Food Name")
    quantity_grams: float = Field(alias="Quantity (grams)")
    calories: float = Field(alias="Calories")
    protein: float = Field(alias="Protein")
    carbohydrates: float = Field(alias="Carbohydrates")
    fat: float = Field(alias="Fat")
    fiber: float = Field(alias="Fiber")


class MealPlan(BaseModel):
    Breakfast: list[MealFood]
    Lunch: list[MealFood]
    Snack: list[MealFood]
    Dinner: list[MealFood]


class DailyTotals(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    calories: float = Field(alias="Calories")
    protein: float = Field(alias="Protein")
    carbohydrates: float = Field(alias="Carbohydrates")
    fat: float = Field(alias="Fat")
    fiber: float = Field(alias="Fiber")


class AINutritionAdvisorInput(BaseModel):
    age: int = Field(..., gt=0)
    gender: Literal["male", "female"]
    height_cm: float = Field(..., gt=0)
    weight_kg: float = Field(..., gt=0)
    activity_level: Literal["sedentary", "light", "moderate", "very_active"]
    goal: Literal["weight_loss", "weight_gain", "muscle_gain", "maintenance"]
    dietary_preference: Literal["vegetarian", "non_vegetarian"]


class RecommendedFood(BaseModel):
    food_name: str
    calories: float
    protein: float
    carbohydrates: float
    fat: float
    fiber: float
    reason: str


class AdvisorMealRecommendations(BaseModel):
    Breakfast: list[RecommendedFood]
    Lunch: list[RecommendedFood]
    Dinner: list[RecommendedFood]


class AINutritionAdvisorRecommendation(BaseModel):
    bmi: float
    bmi_category: str
    daily_calorie_target: float
    daily_protein_target: float
    nutrition_summary: str
    recommended_foods: list[RecommendedFood]
    meal_recommendations: AdvisorMealRecommendations
