from app.nutrition.calculator import (
    calculate_bmi,
    calculate_bmr,
    calculate_macronutrients,
    calculate_target_calories,
    calculate_tdee,
)
from app.nutrition.meal_generator import generate_meal_plan
from app.schemas.nutrition import NutritionRecommendation, UserInput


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
