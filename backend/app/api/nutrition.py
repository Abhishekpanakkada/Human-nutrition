from fastapi import APIRouter

from app.schemas.nutrition import (
    AINutritionAdvisorInput,
    AINutritionAdvisorRecommendation,
    NutritionRecommendation,
    UserInput,
)
from app.services.nutrition_service import (
    calculate_ai_nutrition_advisor,
    calculate_nutrition_recommendation,
)

router = APIRouter(prefix="/nutrition", tags=["Nutrition"])


@router.post("/calculate", response_model=NutritionRecommendation)
def calculate_nutrition(user_input: UserInput) -> NutritionRecommendation:
    return calculate_nutrition_recommendation(user_input)


@router.post("/ai-advisor", response_model=AINutritionAdvisorRecommendation)
def calculate_ai_advisor(
    user_input: AINutritionAdvisorInput,
) -> AINutritionAdvisorRecommendation:
    return calculate_ai_nutrition_advisor(user_input)
