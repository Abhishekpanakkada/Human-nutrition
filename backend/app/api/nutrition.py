from fastapi import APIRouter

from app.schemas.nutrition import NutritionRecommendation, UserInput
from app.services.nutrition_service import calculate_nutrition_recommendation

router = APIRouter(prefix="/nutrition", tags=["Nutrition"])


@router.post("/calculate", response_model=NutritionRecommendation)
def calculate_nutrition(user_input: UserInput) -> NutritionRecommendation:
    return calculate_nutrition_recommendation(user_input)
