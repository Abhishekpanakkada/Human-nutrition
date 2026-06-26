from typing import Literal

Gender = Literal["male", "female"]
ActivityLevel = Literal["sedentary", "light", "moderate", "active", "very_active"]
Goal = Literal["lose_fat", "maintain", "gain_muscle"]

CM_PER_METER = 100

BMI_UNDERWEIGHT_THRESHOLD = 18.5
BMI_NORMAL_THRESHOLD = 25.0
BMI_OVERWEIGHT_THRESHOLD = 30.0

BMI_CATEGORY_UNDERWEIGHT = "Underweight"
BMI_CATEGORY_NORMAL = "Normal"
BMI_CATEGORY_OVERWEIGHT = "Overweight"
BMI_CATEGORY_OBESE = "Obese"

BMR_WEIGHT_COEFFICIENT = 10.0
BMR_HEIGHT_COEFFICIENT = 6.25
BMR_AGE_COEFFICIENT = 5.0
BMR_MALE_ADJUSTMENT = 5.0
BMR_FEMALE_ADJUSTMENT = -161.0

ACTIVITY_MULTIPLIERS: dict[ActivityLevel, float] = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "active": 1.725,
    "very_active": 1.9,
}

TARGET_CALORIE_ADJUSTMENTS: dict[Goal, float] = {
    "lose_fat": -500.0,
    "maintain": 0.0,
    "gain_muscle": 300.0,
}

PROTEIN_GRAMS_PER_KG: dict[Goal, float] = {
    "lose_fat": 2.2,
    "maintain": 1.8,
    "gain_muscle": 2.0,
}

FAT_GRAMS_PER_KG = 0.8
PROTEIN_CALORIES_PER_GRAM = 4.0
CARBOHYDRATE_CALORIES_PER_GRAM = 4.0
FAT_CALORIES_PER_GRAM = 9.0


def calculate_bmi(weight_kg: float, height_cm: float) -> tuple[float, str]:
    """Calculate body mass index and return it with its standard category."""
    height_m = height_cm / CM_PER_METER
    bmi = weight_kg / (height_m**2)

    return bmi, get_bmi_category(bmi)


def get_bmi_category(bmi: float) -> str:
    """Return the BMI category for a calculated BMI value."""
    if bmi < BMI_UNDERWEIGHT_THRESHOLD:
        return BMI_CATEGORY_UNDERWEIGHT
    if bmi < BMI_NORMAL_THRESHOLD:
        return BMI_CATEGORY_NORMAL
    if bmi < BMI_OVERWEIGHT_THRESHOLD:
        return BMI_CATEGORY_OVERWEIGHT

    return BMI_CATEGORY_OBESE


def calculate_bmr(
    age: int,
    gender: Gender,
    height_cm: float,
    weight_kg: float,
) -> float:
    """Calculate basal metabolic rate using the Mifflin-St Jeor equation."""
    gender_adjustment = (
        BMR_MALE_ADJUSTMENT if gender == "male" else BMR_FEMALE_ADJUSTMENT
    )

    return (
        (BMR_WEIGHT_COEFFICIENT * weight_kg)
        + (BMR_HEIGHT_COEFFICIENT * height_cm)
        - (BMR_AGE_COEFFICIENT * age)
        + gender_adjustment
    )


def calculate_tdee(bmr: float, activity_level: ActivityLevel) -> float:
    """Calculate total daily energy expenditure from BMR and activity level."""
    return bmr * ACTIVITY_MULTIPLIERS[activity_level]


def calculate_target_calories(tdee: float, goal: Goal) -> float:
    """Adjust TDEE according to the user's nutrition goal."""
    return tdee + TARGET_CALORIE_ADJUSTMENTS[goal]


def calculate_macronutrients(
    weight_kg: float,
    goal: Goal,
    target_calories: float,
) -> tuple[float, float, float]:
    """Calculate protein, carbohydrate, and fat targets in grams."""
    protein_grams = weight_kg * PROTEIN_GRAMS_PER_KG[goal]
    fat_grams = weight_kg * FAT_GRAMS_PER_KG

    protein_calories = protein_grams * PROTEIN_CALORIES_PER_GRAM
    fat_calories = fat_grams * FAT_CALORIES_PER_GRAM
    remaining_calories = target_calories - protein_calories - fat_calories
    carbohydrates_grams = remaining_calories / CARBOHYDRATE_CALORIES_PER_GRAM

    return protein_grams, carbohydrates_grams, fat_grams
