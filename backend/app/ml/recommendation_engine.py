import re
from typing import Any

import numpy as np
import pandas as pd

from app.nutrition.food_filter import clean_foods, filter_by_dietary_preference
from app.nutrition.food_loader import NUTRIENT_COLUMNS, load_food_dataset

RECOMMENDATION_FEATURES: tuple[str, ...] = NUTRIENT_COLUMNS
TOP_RECOMMENDATION_COUNT = 6
EPSILON = 1e-9

BEVERAGE_KEYWORDS: tuple[str, ...] = (
    "beverage",
    "beverages",
    "drink",
    "soft drink",
    "soda",
    "cola",
    "coffee",
    "tea",
    "energy drink",
    "sports drink",
    "fruit drink",
    "juice drink",
    "carbonated",
)

LOW_VALUE_FOOD_KEYWORDS: tuple[str, ...] = (
    "candies",
    "candy",
    "syrup",
    "sugar",
    "sweetener",
    "gelatin dessert",
    "water",
)

INGREDIENT_OR_SUPPLEMENT_KEYWORDS: tuple[str, ...] = (
    "active dry",
    "alaska native",
    "applebee",
    "arby",
    "baker s",
    "barbecue flavored",
    "bran crude",
    "breaded",
    "burrito",
    "chick fil a",
    "chosen roaster",
    "concentrate",
    "crude",
    "cured",
    "defatted",
    "denny s",
    "digiorno",
    "dried",
    "dry powder",
    "dry mix",
    "extract",
    "fast foods",
    "flour",
    "formulated bar",
    "food distribution program",
    "fried",
    "frozen",
    "freeze dried",
    "friday",
    "gelatin",
    "gelatins",
    "gluten",
    "isolate",
    "instant",
    "leavening",
    "mars snackfood",
    "meat extender",
    "milk dry",
    "mother s",
    "on the border",
    "pasteurized process",
    "pastrami",
    "pepperoni",
    "popeyes",
    "powder",
    "protein isolate",
    "protein powder",
    "quaker",
    "raw",
    "reheated",
    "schiff",
    "school lunch",
    "taco bell",
    "t g i",
    "snackfood",
    "snacks",
    "spices",
    "spirulina",
    "soup",
    "seaweed",
    "skin",
    "skin only",
    "sticks",
    "sun country",
    "tenders",
    "strips",
    "turnover",
    "unprepared",
    "imported",
    "whale",
    "wheat germ",
    "yeast",
)

UNCOMMON_FOOD_KEYWORDS: tuple[str, ...] = (
    "babyfood",
    "beluga",
    "blood",
    "brain",
    "burger king",
    "emu",
    "grouse",
    "heart",
    "hard red spring",
    "kidney",
    "kfc",
    "liver",
    "mollusk",
    "mollusks",
    "ostrich",
    "pizza",
    "popcorn chicken",
    "restaurant",
    "sausage",
    "seal",
    "salami",
    "spleen",
    "turtle",
    "variety meats",
    "whelk",
)

MAX_RECOMMENDATIONS_PER_CATEGORY = 2

COMMON_MEAL_FOOD_KEYWORDS: tuple[str, ...] = (
    "almond",
    "bean",
    "beans",
    "beef",
    "bread",
    "cashew",
    "cheese",
    "chicken",
    "chickpea",
    "egg",
    "eggs",
    "fish tuna",
    "fish salmon",
    "garbanzo",
    "lentil",
    "milk",
    "nuts",
    "oat",
    "oatmeal",
    "paneer",
    "pasta",
    "peanut",
    "peas",
    "potato",
    "rice",
    "salmon",
    "soybeans",
    "tofu",
    "tuna",
    "turkey",
    "wheat",
    "whole wheat",
    "yogurt",
    "yoghurt",
)

MIN_MEAL_FOOD_CALORIES = 50.0


def recommend_foods_for_goal(
    *,
    goal: str,
    daily_calorie_target: float,
    daily_protein_target: float,
    dietary_preference: str,
) -> list[dict[str, Any]]:
    """Recommend realistic meal foods using goal filters and weighted scoring."""
    foods = filter_by_dietary_preference(
        clean_foods(load_food_dataset()),
        dietary_preference=dietary_preference,
    )
    foods = foods.copy()
    foods[list(RECOMMENDATION_FEATURES)] = foods[list(RECOMMENDATION_FEATURES)].apply(
        pd.to_numeric,
        errors="coerce",
    )
    foods = foods.dropna(subset=list(RECOMMENDATION_FEATURES))
    foods = _filter_realistic_foods(foods, goal)

    if foods.empty:
        return []

    target_vector = _build_goal_target_vector(
        goal=goal,
        daily_calorie_target=daily_calorie_target,
        daily_protein_target=daily_protein_target,
    )
    feature_matrix = foods.loc[:, RECOMMENDATION_FEATURES].to_numpy(dtype=float)
    similarities = _cosine_similarity(feature_matrix, target_vector)
    scored_foods = foods.assign(
        similarity=similarities,
        protein_score=_calculate_protein_scores(foods, goal),
        goal_match_score=_calculate_goal_match_scores(foods, goal),
        fiber_score=_calculate_fiber_scores(foods, goal),
    )
    scored_foods["final_score"] = (
        (0.40 * scored_foods["protein_score"])
        + (0.25 * scored_foods["goal_match_score"])
        + (0.20 * scored_foods["fiber_score"])
        + (0.15 * scored_foods["similarity"])
    )
    scored_foods["common_food_category"] = scored_foods["Food Name"].map(
        _assign_common_food_category
    )

    ranked_foods = scored_foods.sort_values(
        ["final_score", "Protein", "Fiber", "Calories", "Food Name"],
        ascending=[False, False, False, False, True],
    )
    selected_foods = _select_diverse_recommendations(ranked_foods)

    recommendations: list[dict[str, Any]] = []
    for _, food in selected_foods.iterrows():
        recommendations.append(
            {
                "food_name": str(food["Food Name"]),
                "calories": round(float(food["Calories"]), 2),
                "protein": round(float(food["Protein"]), 2),
                "carbohydrates": round(float(food["Carbohydrates"]), 2),
                "fat": round(float(food["Fat"]), 2),
                "fiber": round(float(food["Fiber"]), 2),
                "reason": _build_recommendation_reason(food, goal),
            }
        )

    return recommendations


def _filter_realistic_foods(foods: pd.DataFrame, goal: str) -> pd.DataFrame:
    """Remove beverages and low-value rows before scoring food recommendations."""
    filtered_foods = foods.copy()
    normalized_names = filtered_foods["Food Name"].map(_normalize_food_name)
    beverage_mask = normalized_names.map(_contains_beverage_keyword)
    low_value_mask = normalized_names.map(_contains_low_value_keyword)
    ingredient_mask = normalized_names.map(_contains_ingredient_or_supplement_keyword)
    uncommon_mask = normalized_names.map(_contains_uncommon_food_keyword)
    common_food_mask = normalized_names.map(_contains_common_meal_food_keyword)

    filtered_foods = filtered_foods[
        common_food_mask
        & ~beverage_mask
        & ~low_value_mask
        & ~ingredient_mask
        & ~uncommon_mask
        & (filtered_foods["Calories"] >= MIN_MEAL_FOOD_CALORIES)
    ].copy()

    if goal == "muscle_gain":
        filtered_foods = filtered_foods[filtered_foods["Protein"] >= 10.0].copy()
    elif goal == "weight_gain":
        filtered_foods = filtered_foods[filtered_foods["Calories"] >= 100.0].copy()
    elif goal == "weight_loss":
        filtered_foods = filtered_foods[
            (filtered_foods["Protein"] >= 5.0) & (filtered_foods["Fiber"] >= 3.0)
            & (filtered_foods["Calories"] <= 350.0)
        ].copy()
    else:
        filtered_foods = filtered_foods[
            (filtered_foods["Protein"] >= 5.0)
            | (filtered_foods["Fiber"] >= 3.0)
            | (filtered_foods["Calories"].between(100.0, 450.0))
        ].copy()

    return filtered_foods.reset_index(drop=True)


def _calculate_protein_scores(foods: pd.DataFrame, goal: str) -> pd.Series:
    protein_density = foods["Protein"] / foods["Calories"].clip(lower=EPSILON)

    if goal in {"muscle_gain", "weight_loss"}:
        density_score = _normalize_series(protein_density)
        absolute_score = _normalize_series(foods["Protein"])
        return (0.65 * density_score) + (0.35 * absolute_score)
    if goal == "weight_gain":
        return _target_closeness_score(foods["Protein"], target=18.0)
    return _target_closeness_score(foods["Protein"], target=22.0)


def _calculate_goal_match_scores(foods: pd.DataFrame, goal: str) -> pd.Series:
    protein_density = foods["Protein"] / foods["Calories"].clip(lower=EPSILON)

    if goal == "muscle_gain":
        return (0.70 * _normalize_series(protein_density)) + (
            0.30 * _normalize_series(foods["Protein"])
        )
    if goal == "weight_gain":
        calorie_density = _normalize_series(foods["Calories"])
        fat_energy = foods["Fat"] * 9.0
        fat_ratio = fat_energy / foods["Calories"].clip(lower=EPSILON)
        return (0.75 * calorie_density) + (0.25 * _normalize_series(fat_ratio))
    if goal == "weight_loss":
        lower_calories = 1.0 - _normalize_series(foods["Calories"])
        protein_fiber = _normalize_series(foods["Protein"] + foods["Fiber"])
        return (0.55 * protein_fiber) + (0.45 * lower_calories)

    protein_ratio = (foods["Protein"] * 4.0) / foods["Calories"].clip(lower=EPSILON)
    carbohydrate_ratio = (foods["Carbohydrates"] * 4.0) / foods["Calories"].clip(
        lower=EPSILON
    )
    fat_ratio = (foods["Fat"] * 9.0) / foods["Calories"].clip(lower=EPSILON)
    balanced_distance = (
        (protein_ratio - 0.20).abs()
        + (carbohydrate_ratio - 0.50).abs()
        + (fat_ratio - 0.30).abs()
    )
    return 1.0 - _normalize_series(balanced_distance)


def _calculate_fiber_scores(foods: pd.DataFrame, goal: str) -> pd.Series:
    fiber_score = _normalize_series(foods["Fiber"])
    if goal == "weight_gain":
        return 0.5 + (0.5 * fiber_score)
    return fiber_score


def _normalize_series(values: pd.Series) -> pd.Series:
    minimum = float(values.min())
    maximum = float(values.max())
    if maximum - minimum <= EPSILON:
        return pd.Series(1.0, index=values.index)
    return (values - minimum) / (maximum - minimum)


def _target_closeness_score(values: pd.Series, target: float) -> pd.Series:
    distance = (values - target).abs()
    return 1.0 - _normalize_series(distance)


def _select_diverse_recommendations(ranked_foods: pd.DataFrame) -> pd.DataFrame:
    selected_rows: list[pd.Series] = []
    category_counts: dict[str, int] = {}
    selected_families: set[str] = set()

    for _, food in ranked_foods.iterrows():
        category = str(food["common_food_category"])
        family_key = _build_food_family_key(str(food["Food Name"]))
        if category_counts.get(category, 0) >= MAX_RECOMMENDATIONS_PER_CATEGORY:
            continue
        if family_key in selected_families:
            continue

        selected_rows.append(food)
        category_counts[category] = category_counts.get(category, 0) + 1
        selected_families.add(family_key)

        if len(selected_rows) == TOP_RECOMMENDATION_COUNT:
            break

    if len(selected_rows) < TOP_RECOMMENDATION_COUNT:
        selected_names = {str(food["Food Name"]) for food in selected_rows}
        selected_families = {
            _build_food_family_key(str(food["Food Name"])) for food in selected_rows
        }
        for _, food in ranked_foods.iterrows():
            family_key = _build_food_family_key(str(food["Food Name"]))
            if str(food["Food Name"]) in selected_names or family_key in selected_families:
                continue
            selected_rows.append(food)
            selected_families.add(family_key)
            if len(selected_rows) == TOP_RECOMMENDATION_COUNT:
                break

    return pd.DataFrame(selected_rows)


def _build_food_family_key(food_name: str) -> str:
    normalized_name = _normalize_food_name(food_name).strip()
    normalized_name = re.sub(
        r"\b(with|without|no|added|salt|salted|unsalted)\b",
        " ",
        normalized_name,
    )
    normalized_name = re.sub(
        r"\b(fortified|vitamin|fresh|cooked|roasted|boiled|mature|seeds|seed|dry)\b",
        " ",
        normalized_name,
    )
    normalized_name = re.sub(r"\s+", " ", normalized_name).strip()
    return " ".join(normalized_name.split()[:5])


def _build_goal_target_vector(
    *,
    goal: str,
    daily_calorie_target: float,
    daily_protein_target: float,
) -> np.ndarray:
    """Create a per-food nutrient profile that reflects the user's daily goal."""
    per_food_calories = daily_calorie_target / 5.0
    per_food_protein = daily_protein_target / 5.0

    if goal == "weight_loss":
        return np.array(
            [per_food_calories * 0.75, per_food_protein, 25.0, 7.0, 8.0],
            dtype=float,
        )
    if goal == "weight_gain":
        return np.array(
            [per_food_calories * 1.15, per_food_protein * 0.9, 55.0, 18.0, 5.0],
            dtype=float,
        )
    if goal == "muscle_gain":
        return np.array(
            [per_food_calories, per_food_protein * 1.25, 35.0, 10.0, 5.0],
            dtype=float,
        )

    return np.array(
        [per_food_calories, per_food_protein, 40.0, 12.0, 6.0],
        dtype=float,
    )


def _cosine_similarity(feature_matrix: np.ndarray, target_vector: np.ndarray) -> np.ndarray:
    feature_norms = np.linalg.norm(feature_matrix, axis=1)
    target_norm = np.linalg.norm(target_vector)
    denominator = np.maximum(feature_norms * target_norm, EPSILON)
    return (feature_matrix @ target_vector) / denominator


def _build_recommendation_reason(food: pd.Series, goal: str) -> str:
    protein = float(food["Protein"])
    calories = float(food["Calories"])
    fiber = float(food["Fiber"])

    if goal == "weight_loss":
        return (
            f"At {calories:.0f} kcal with {protein:.1f}g protein and "
            f"{fiber:.1f}g fiber, this supports fullness and lean protein while "
            "staying useful for a calorie-controlled weight-loss plan."
        )
    if goal == "weight_gain":
        return (
            f"At {calories:.0f} kcal with {protein:.1f}g protein and "
            f"{fiber:.1f}g fiber, this adds meaningful energy and nutrients for "
            "weight gain without relying on low-value drinks."
        )
    if goal == "muscle_gain":
        return (
            f"At {calories:.0f} kcal with {protein:.1f}g protein and "
            f"{fiber:.1f}g fiber, this is a high-protein food that helps support "
            "muscle-building targets."
        )

    return (
        f"At {calories:.0f} kcal with {protein:.1f}g protein and {fiber:.1f}g "
        "fiber, this offers meaningful nutrition for maintaining a balanced diet."
    )


def _normalize_food_name(food_name: str) -> str:
    normalized_name = re.sub(r"[^a-z0-9]+", " ", str(food_name).casefold())
    normalized_name = " ".join(normalized_name.split())
    return f" {normalized_name} "


def _assign_common_food_category(food_name: str) -> str:
    normalized_name = _normalize_food_name(food_name)
    if any(keyword in normalized_name for keyword in (" chicken ", " turkey ", " tuna ", " salmon ", " fish ", " beef ")):
        return "lean_protein"
    if any(keyword in normalized_name for keyword in (" egg ", " eggs ")):
        return "eggs"
    if any(keyword in normalized_name for keyword in (" milk ", " yogurt ", " yoghurt ", " cheese ", " paneer ")):
        return "dairy"
    if any(keyword in normalized_name for keyword in (" lentil ", " chickpea ", " garbanzo ", " bean ", " beans ", " soybeans ", " tofu ", " peas ")):
        return "legumes"
    if any(keyword in normalized_name for keyword in (" almond ", " peanut ", " cashew ", " nuts ", " seeds ")):
        return "nuts_seeds"
    if any(keyword in normalized_name for keyword in (" rice ", " oat ", " oatmeal ", " wheat ", " bread ", " pasta ")):
        return "grains"
    if " potato " in normalized_name:
        return "starchy_vegetables"
    return "common_food"


def _contains_beverage_keyword(food_name: str) -> bool:
    return any(f" {keyword} " in food_name for keyword in BEVERAGE_KEYWORDS)


def _contains_low_value_keyword(food_name: str) -> bool:
    return any(f" {keyword} " in food_name for keyword in LOW_VALUE_FOOD_KEYWORDS)


def _contains_ingredient_or_supplement_keyword(food_name: str) -> bool:
    return any(
        f" {keyword} " in food_name
        for keyword in INGREDIENT_OR_SUPPLEMENT_KEYWORDS
    )


def _contains_uncommon_food_keyword(food_name: str) -> bool:
    return any(f" {keyword} " in food_name for keyword in UNCOMMON_FOOD_KEYWORDS)


def _contains_common_meal_food_keyword(food_name: str) -> bool:
    return any(f" {keyword} " in food_name for keyword in COMMON_MEAL_FOOD_KEYWORDS)
