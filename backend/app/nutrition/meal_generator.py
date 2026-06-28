from typing import Any

import numpy as np
import pandas as pd

from app.nutrition.food_filter import (
    InsufficientDietaryFoodsError,
    clean_foods,
    filter_by_dietary_preference,
)
from app.nutrition.food_loader import load_food_dataset
from app.nutrition.recommender import (
    CATEGORY_BALANCED,
    CATEGORY_HEALTHY_FAT,
    CATEGORY_HIGH_CARBOHYDRATE,
    CATEGORY_HIGH_FIBER,
    CATEGORY_HIGH_PROTEIN,
    classify_foods,
)

MEAL_TARGET_SPLITS: dict[str, float] = {
    "Breakfast": 0.25,
    "Lunch": 0.35,
    "Snack": 0.15,
    "Dinner": 0.25,
}

MEAL_CATEGORY_PREFERENCES: dict[str, tuple[str, ...]] = {
    "Breakfast": (CATEGORY_BALANCED, CATEGORY_HIGH_CARBOHYDRATE, CATEGORY_HIGH_FIBER),
    "Lunch": (CATEGORY_HIGH_PROTEIN, CATEGORY_BALANCED, CATEGORY_HIGH_FIBER),
    "Snack": (CATEGORY_HIGH_FIBER, CATEGORY_HEALTHY_FAT, CATEGORY_HIGH_PROTEIN),
    "Dinner": (CATEGORY_HIGH_PROTEIN, CATEGORY_BALANCED, CATEGORY_HEALTHY_FAT),
}

OPTIMIZATION_NUTRIENTS: tuple[str, ...] = (
    "Calories",
    "Protein",
    "Carbohydrates",
    "Fat",
)
OUTPUT_NUTRIENTS: tuple[str, ...] = (
    "Calories",
    "Protein",
    "Carbohydrates",
    "Fat",
    "Fiber",
)

FOODS_PER_MAIN_MEAL = 4
FOODS_PER_SNACK = 3
TOP_CANDIDATES_PER_CATEGORY = 20
OPTIMIZATION_ITERATIONS = 1_000
EPSILON = 1e-9


def generate_meal_plan(
    target_calories: float,
    protein_target: float,
    carbohydrate_target: float,
    fat_target: float,
    dietary_preference: str,
) -> dict[str, Any]:
    """Generate an optimized meal plan with calculated serving quantities.

    The engine splits daily targets across meals, selects nutrient-diverse foods,
    and solves serving quantities in grams for each meal. It does not use machine
    learning or fixed serving sizes.
    """
    dataframe = filter_by_dietary_preference(
        clean_foods(load_food_dataset()),
        dietary_preference=dietary_preference,
    )
    classified_foods = classify_foods(dataframe)

    selected_food_names: set[str] = set()
    meals: dict[str, list[dict[str, Any]]] = {}

    daily_targets = {
        "Calories": target_calories,
        "Protein": protein_target,
        "Carbohydrates": carbohydrate_target,
        "Fat": fat_target,
    }

    for meal_name, target_split in MEAL_TARGET_SPLITS.items():
        meal_targets = _split_targets(daily_targets, target_split)
        foods_per_meal = FOODS_PER_SNACK if meal_name == "Snack" else FOODS_PER_MAIN_MEAL
        selected_foods = _select_food_candidates(
            foods=classified_foods,
            meal_name=meal_name,
            meal_targets=meal_targets,
            foods_per_meal=foods_per_meal,
            selected_food_names=selected_food_names,
        )
        meals[meal_name] = _build_optimized_meal(selected_foods, meal_targets)

    return {
        "meals": meals,
        "daily_totals": _calculate_daily_totals(meals),
    }


def _split_targets(
    daily_targets: dict[str, float],
    target_split: float,
) -> dict[str, float]:
    """Split daily calorie and macro targets by the requested meal percentage."""
    return {
        nutrient: value * target_split for nutrient, value in daily_targets.items()
    }


def _select_food_candidates(
    foods: pd.DataFrame,
    meal_name: str,
    meal_targets: dict[str, float],
    foods_per_meal: int,
    selected_food_names: set[str],
) -> pd.DataFrame:
    """Select nutrient-diverse candidate foods before quantity optimization."""
    candidates = foods[~foods["Food Name"].isin(selected_food_names)].copy()
    selected_rows: list[pd.Series] = []

    for category in MEAL_CATEGORY_PREFERENCES[meal_name]:
        if len(selected_rows) >= foods_per_meal:
            break

        category_candidates = candidates[candidates["Category"] == category]
        if category_candidates.empty:
            continue

        ranked_candidates = _rank_foods_by_macro_fit(
            category_candidates,
            meal_targets,
            foods_per_meal,
        )
        selected_row = ranked_candidates.iloc[0]
        selected_rows.append(selected_row)
        selected_food_names.add(str(selected_row["Food Name"]))

    if len(selected_rows) < foods_per_meal:
        fallback_candidates = candidates[
            ~candidates["Food Name"].isin(selected_food_names)
        ]
        ranked_fallbacks = _rank_foods_by_macro_fit(
            fallback_candidates,
            meal_targets,
            foods_per_meal,
        )
        for _, row in ranked_fallbacks.head(foods_per_meal - len(selected_rows)).iterrows():
            selected_rows.append(row)
            selected_food_names.add(str(row["Food Name"]))

    if len(selected_rows) < foods_per_meal:
        raise InsufficientDietaryFoodsError(
            f"Insufficient foods are available for {meal_name} after applying "
            "the selected dietary preference. Try a less restrictive dietary "
            "preference or expand the USDA food dataset."
        )

    return pd.DataFrame(selected_rows)


def _rank_foods_by_macro_fit(
    foods: pd.DataFrame,
    meal_targets: dict[str, float],
    foods_per_meal: int,
) -> pd.DataFrame:
    """Rank foods by closeness to a per-food share of the meal targets."""
    ranked_foods = foods.copy()
    per_food_targets = {
        nutrient: target / foods_per_meal
        for nutrient, target in meal_targets.items()
    }
    ranked_foods["target_distance"] = sum(
        (
            ranked_foods[nutrient] - per_food_targets[nutrient]
        ).abs()
        / max(per_food_targets[nutrient], EPSILON)
        for nutrient in OPTIMIZATION_NUTRIENTS
    )
    return ranked_foods.sort_values(["target_distance", "Food Name"]).head(
        TOP_CANDIDATES_PER_CATEGORY
    )


def _build_optimized_meal(
    selected_foods: pd.DataFrame,
    meal_targets: dict[str, float],
) -> list[dict[str, Any]]:
    """Calculate serving grams for selected foods and serialize meal entries."""
    quantities = _optimize_serving_quantities(selected_foods, meal_targets)

    meal_items: list[dict[str, Any]] = []
    for (_, food), quantity_grams in zip(selected_foods.iterrows(), quantities):
        if quantity_grams <= EPSILON:
            continue
        meal_items.append(_serialize_food_serving(food, float(quantity_grams)))

    return meal_items


def _optimize_serving_quantities(
    foods: pd.DataFrame,
    meal_targets: dict[str, float],
) -> np.ndarray:
    """Solve non-negative serving quantities that best fit meal targets.

    Strategy:
    - USDA nutrient values are treated as per-100g values, so each food column is
      converted into nutrient contribution per gram.
    - The objective minimizes normalized squared error across calories, protein,
      carbohydrates, and fat so calories do not dominate smaller macro numbers.
    - Projected gradient descent keeps quantities non-negative. The upper bound
      is derived from the meal calorie target and each food's calorie density, so
      serving sizes are calculated from nutrition data rather than hardcoded.
    - If an exact match is impossible for the selected foods, the final projected
      solution is the closest practical fit under those constraints.
    """
    if foods.empty:
        return np.array([], dtype=float)

    nutrient_matrix = (
        foods.loc[:, OPTIMIZATION_NUTRIENTS].to_numpy(dtype=float).T / 100.0
    )
    target_vector = np.array(
        [meal_targets[nutrient] for nutrient in OPTIMIZATION_NUTRIENTS],
        dtype=float,
    )
    normalized_matrix = nutrient_matrix / np.maximum(target_vector[:, None], EPSILON)
    normalized_target = np.ones(len(OPTIMIZATION_NUTRIENTS), dtype=float)

    calories_per_gram = np.maximum(
        foods["Calories"].to_numpy(dtype=float) / 100.0,
        EPSILON,
    )
    upper_bounds = meal_targets["Calories"] / calories_per_gram

    quantity_count = len(foods)
    quantities = np.full(
        quantity_count,
        meal_targets["Calories"] / quantity_count,
        dtype=float,
    ) / calories_per_gram
    quantities = np.clip(quantities, 0.0, upper_bounds)

    spectral_norm = np.linalg.norm(normalized_matrix, ord=2)
    learning_rate = 1.0 / max(2.0 * spectral_norm**2, EPSILON)

    for _ in range(OPTIMIZATION_ITERATIONS):
        residual = normalized_matrix @ quantities - normalized_target
        gradient = 2.0 * normalized_matrix.T @ residual
        quantities = np.clip(
            quantities - learning_rate * gradient,
            0.0,
            upper_bounds,
        )

    return quantities


def _serialize_food_serving(food: pd.Series, quantity_grams: float) -> dict[str, Any]:
    """Convert one optimized serving into response-ready meal item data."""
    quantity_multiplier = quantity_grams / 100.0
    return {
        "Food Name": food["Food Name"],
        "Quantity (grams)": round(quantity_grams, 2),
        "Calories": round(float(food["Calories"]) * quantity_multiplier, 2),
        "Protein": round(float(food["Protein"]) * quantity_multiplier, 2),
        "Carbohydrates": round(
            float(food["Carbohydrates"]) * quantity_multiplier,
            2,
        ),
        "Fat": round(float(food["Fat"]) * quantity_multiplier, 2),
        "Fiber": round(float(food["Fiber"]) * quantity_multiplier, 2),
    }


def _calculate_daily_totals(
    meals: dict[str, list[dict[str, Any]]],
) -> dict[str, float]:
    """Calculate daily nutrient totals across all optimized meals."""
    return {
        f"Total {nutrient}": round(
            sum(
                float(food[nutrient])
                for meal_foods in meals.values()
                for food in meal_foods
            ),
            2,
        )
        for nutrient in OUTPUT_NUTRIENTS
    }
