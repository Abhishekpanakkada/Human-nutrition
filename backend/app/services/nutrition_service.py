from app.nutrition.calculator import (
    calculate_bmi,
    calculate_bmr,
    calculate_macronutrients,
    calculate_target_calories,
    calculate_tdee,
)
from app.ml.recommendation_engine import recommend_foods_for_goal
from app.nutrition.meal_generator import generate_meal_plan
from app.schemas.nutrition import (
    AINutritionAdvisorInput,
    AINutritionAdvisorRecommendation,
    NutritionRecommendation,
    UserInput,
)

AI_GOAL_TO_EXISTING_GOAL = {
    "weight_loss": "lose_fat",
    "weight_gain": "gain_muscle",
    "muscle_gain": "gain_muscle",
    "maintenance": "maintain",
}

AI_PROTEIN_GRAMS_PER_KG = {
    "weight_loss": 1.8,
    "weight_gain": 1.6,
    "muscle_gain": 2.0,
    "maintenance": 1.4,
}

AI_GOAL_LABELS = {
    "weight_loss": "weight loss",
    "weight_gain": "weight gain",
    "muscle_gain": "muscle gain",
    "maintenance": "maintenance",
}

AI_ACTIVITY_LABELS = {
    "sedentary": "sedentary",
    "light": "lightly active",
    "moderate": "moderately active",
    "very_active": "very active",
}


def calculate_nutrition_recommendation(user_input: UserInput) -> NutritionRecommendation:
    """Build a nutrition recommendation from validated user input."""
    bmi, bmi_category = calculate_bmi(
        weight_kg=user_input.weight_kg,
        height_cm=user_input.height_cm,
    )
    bmr = calculate_bmr(
        age=user_input.age,
        gender=user_input.gender,
        height_cm=user_input.height_cm,
        weight_kg=user_input.weight_kg,
    )
    tdee = calculate_tdee(bmr=bmr, activity_level=user_input.activity_level)
    target_calories = calculate_target_calories(tdee=tdee, goal=user_input.goal)
    protein_grams, carbohydrates_grams, fat_grams = calculate_macronutrients(
        weight_kg=user_input.weight_kg,
        goal=user_input.goal,
        target_calories=target_calories,
    )
    generated_plan = generate_meal_plan(
        target_calories=target_calories,
        protein_target=protein_grams,
        carbohydrate_target=carbohydrates_grams,
        fat_target=fat_grams,
        dietary_preference=user_input.dietary_preference,
    )
    daily_totals = _format_daily_totals(generated_plan["daily_totals"])

    return NutritionRecommendation(
        bmi=round(bmi, 2),
        bmi_category=bmi_category,
        bmr=round(bmr, 2),
        tdee=round(tdee, 2),
        target_calories=round(target_calories, 2),
        protein_grams=round(protein_grams, 2),
        carbohydrates_grams=round(carbohydrates_grams, 2),
        fat_grams=round(fat_grams, 2),
        meal_plan=generated_plan["meals"],
        daily_totals=daily_totals,
    )


def _format_daily_totals(generator_totals: dict[str, float]) -> dict[str, float]:
    """Map meal-generator total labels into the public API response shape."""
    return {
        "Calories": generator_totals["Total Calories"],
        "Protein": generator_totals["Total Protein"],
        "Carbohydrates": generator_totals["Total Carbohydrates"],
        "Fat": generator_totals["Total Fat"],
        "Fiber": generator_totals["Total Fiber"],
    }


def calculate_ai_nutrition_advisor(
    user_input: AINutritionAdvisorInput,
) -> AINutritionAdvisorRecommendation:
    """Build a focused AI advisor response with similarity-ranked foods."""
    bmi, bmi_category = calculate_bmi(
        weight_kg=user_input.weight_kg,
        height_cm=user_input.height_cm,
    )
    bmr = calculate_bmr(
        age=user_input.age,
        gender=user_input.gender,
        height_cm=user_input.height_cm,
        weight_kg=user_input.weight_kg,
    )
    tdee = calculate_tdee(
        bmr=bmr,
        activity_level=user_input.activity_level,
    )
    daily_calorie_target = calculate_target_calories(
        tdee=tdee,
        goal=AI_GOAL_TO_EXISTING_GOAL[user_input.goal],
    )
    daily_protein_target = (
        user_input.weight_kg * AI_PROTEIN_GRAMS_PER_KG[user_input.goal]
    )
    recommended_foods = recommend_foods_for_goal(
        goal=user_input.goal,
        daily_calorie_target=daily_calorie_target,
        daily_protein_target=daily_protein_target,
        dietary_preference=user_input.dietary_preference,
    )

    return AINutritionAdvisorRecommendation(
        bmi=round(bmi, 2),
        bmi_category=bmi_category,
        daily_calorie_target=round(daily_calorie_target, 2),
        daily_protein_target=round(daily_protein_target, 2),
        nutrition_summary=_build_ai_nutrition_summary(
            bmi_category=bmi_category,
            activity_level=user_input.activity_level,
            goal=user_input.goal,
            daily_calorie_target=daily_calorie_target,
            daily_protein_target=daily_protein_target,
        ),
        recommended_foods=recommended_foods,
        meal_recommendations=_build_advisor_meal_recommendations(recommended_foods),
    )


def _build_advisor_meal_recommendations(
    recommended_foods: list[dict[str, object]],
) -> dict[str, list[dict[str, object]]]:
    return {
        "Breakfast": recommended_foods[0:2],
        "Lunch": recommended_foods[2:4],
        "Dinner": recommended_foods[4:6],
    }


def _build_ai_nutrition_summary(
    *,
    bmi_category: str,
    activity_level: str,
    goal: str,
    daily_calorie_target: float,
    daily_protein_target: float,
) -> str:
    goal_label = AI_GOAL_LABELS[goal]
    activity_label = AI_ACTIVITY_LABELS[activity_level]
    focus_message = {
        "weight_loss": (
            "Focus on lean protein, fiber-rich carbohydrates, consistent meal timing, "
            "and a sustainable calorie deficit."
        ),
        "weight_gain": (
            "Focus on calorie-dense whole foods, regular meals, strength training, "
            "and enough recovery to support gradual weight gain."
        ),
        "muscle_gain": (
            "Focus on lean protein sources, progressive overload in training, "
            "adequate carbohydrates, and sufficient sleep."
        ),
        "maintenance": (
            "Focus on balanced meals, steady protein intake, fiber-rich foods, "
            "and consistent activity habits."
        ),
    }[goal]

    return (
        f"Based on your {bmi_category.lower()} BMI category, {activity_label} "
        f"activity level, and {goal_label} goal, your estimated calorie target is "
        f"{daily_calorie_target:.0f} kcal and your protein target is "
        f"{daily_protein_target:.0f}g/day. {focus_message} The foods below were "
        "selected because they are common meal-friendly options that help match "
        "your goal while maintaining a practical nutrient profile."
    )
