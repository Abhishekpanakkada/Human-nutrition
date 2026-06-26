import pandas as pd

from app.nutrition.food_loader import NUTRIENT_COLUMNS


def remove_missing_nutrients(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Remove foods that have missing values in any required nutrient column."""
    return dataframe.dropna(subset=list(NUTRIENT_COLUMNS)).copy()


def remove_zero_calorie_foods(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Remove foods with zero or negative calories."""
    return dataframe[dataframe["Calories"] > 0].copy()


def remove_duplicate_foods(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Remove duplicate foods by normalized food name."""
    normalized_names = dataframe["Food Name"].str.strip().str.casefold()
    return dataframe.loc[~normalized_names.duplicated()].copy()


def filter_by_minimum_protein(
    dataframe: pd.DataFrame,
    minimum_protein: float,
) -> pd.DataFrame:
    """Return foods with at least the requested amount of protein in grams."""
    return dataframe[dataframe["Protein"] >= minimum_protein].copy()


def filter_by_maximum_fat(
    dataframe: pd.DataFrame,
    maximum_fat: float,
) -> pd.DataFrame:
    """Return foods with no more than the requested amount of fat in grams."""
    return dataframe[dataframe["Fat"] <= maximum_fat].copy()


def filter_by_maximum_calories(
    dataframe: pd.DataFrame,
    maximum_calories: float,
) -> pd.DataFrame:
    """Return foods with no more than the requested number of calories."""
    return dataframe[dataframe["Calories"] <= maximum_calories].copy()


def clean_foods(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Apply standard quality filters used by the recommendation engine."""
    cleaned = remove_missing_nutrients(dataframe)
    cleaned = remove_zero_calorie_foods(cleaned)
    cleaned = remove_duplicate_foods(cleaned)
    return cleaned.reset_index(drop=True)
