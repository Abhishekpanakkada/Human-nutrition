import pandas as pd

PROTEIN_CALORIES_PER_GRAM = 4.0
CARBOHYDRATE_CALORIES_PER_GRAM = 4.0
FAT_CALORIES_PER_GRAM = 9.0

HIGH_PROTEIN_MIN_GRAMS = 10.0
HIGH_PROTEIN_MIN_CALORIE_RATIO = 0.20

HIGH_CARBOHYDRATE_MIN_CALORIE_RATIO = 0.50

HEALTHY_FAT_MIN_GRAMS = 8.0
HEALTHY_FAT_MIN_CALORIE_RATIO = 0.25
HEALTHY_FAT_MAX_CALORIE_RATIO = 0.55

HIGH_FIBER_MIN_GRAMS = 5.0

BALANCED_PROTEIN_MIN_RATIO = 0.10
BALANCED_PROTEIN_MAX_RATIO = 0.35
BALANCED_CARBOHYDRATE_MIN_RATIO = 0.35
BALANCED_CARBOHYDRATE_MAX_RATIO = 0.65
BALANCED_FAT_MIN_RATIO = 0.15
BALANCED_FAT_MAX_RATIO = 0.35

CATEGORY_HIGH_PROTEIN = "High Protein"
CATEGORY_HIGH_CARBOHYDRATE = "High Carbohydrate"
CATEGORY_HEALTHY_FAT = "Healthy Fat"
CATEGORY_HIGH_FIBER = "High Fiber"
CATEGORY_BALANCED = "Balanced Foods"


def calculate_macro_ratios(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Add protein, carbohydrate, and fat calorie-ratio columns to foods."""
    foods = dataframe.copy()
    foods["protein_ratio"] = (
        foods["Protein"] * PROTEIN_CALORIES_PER_GRAM / foods["Calories"]
    )
    foods["carbohydrate_ratio"] = (
        foods["Carbohydrates"] * CARBOHYDRATE_CALORIES_PER_GRAM / foods["Calories"]
    )
    foods["fat_ratio"] = foods["Fat"] * FAT_CALORIES_PER_GRAM / foods["Calories"]
    return foods


def get_high_protein_foods(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Return foods whose calories contain a meaningful protein share."""
    foods = calculate_macro_ratios(dataframe)
    return foods[
        (foods["Protein"] >= HIGH_PROTEIN_MIN_GRAMS)
        & (foods["protein_ratio"] >= HIGH_PROTEIN_MIN_CALORIE_RATIO)
    ].copy()


def get_high_carbohydrate_foods(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Return foods primarily composed of carbohydrate calories."""
    foods = calculate_macro_ratios(dataframe)
    return foods[
        foods["carbohydrate_ratio"] >= HIGH_CARBOHYDRATE_MIN_CALORIE_RATIO
    ].copy()


def get_healthy_fat_foods(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Return foods with a moderate-to-high fat calorie share."""
    foods = calculate_macro_ratios(dataframe)
    return foods[
        (foods["Fat"] >= HEALTHY_FAT_MIN_GRAMS)
        & (foods["fat_ratio"] >= HEALTHY_FAT_MIN_CALORIE_RATIO)
        & (foods["fat_ratio"] <= HEALTHY_FAT_MAX_CALORIE_RATIO)
    ].copy()


def get_high_fiber_foods(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Return foods with a high dietary fiber amount."""
    return dataframe[dataframe["Fiber"] >= HIGH_FIBER_MIN_GRAMS].copy()


def get_balanced_foods(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Return foods with protein, carbohydrate, and fat in balanced ranges."""
    foods = calculate_macro_ratios(dataframe)
    return foods[
        foods["protein_ratio"].between(
            BALANCED_PROTEIN_MIN_RATIO,
            BALANCED_PROTEIN_MAX_RATIO,
        )
        & foods["carbohydrate_ratio"].between(
            BALANCED_CARBOHYDRATE_MIN_RATIO,
            BALANCED_CARBOHYDRATE_MAX_RATIO,
        )
        & foods["fat_ratio"].between(BALANCED_FAT_MIN_RATIO, BALANCED_FAT_MAX_RATIO)
    ].copy()


def classify_foods(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Classify foods into nutrition categories based on nutrient composition."""
    foods = calculate_macro_ratios(dataframe)
    foods["Category"] = CATEGORY_BALANCED

    foods.loc[foods["Fiber"] >= HIGH_FIBER_MIN_GRAMS, "Category"] = (
        CATEGORY_HIGH_FIBER
    )
    foods.loc[
        foods["carbohydrate_ratio"] >= HIGH_CARBOHYDRATE_MIN_CALORIE_RATIO,
        "Category",
    ] = CATEGORY_HIGH_CARBOHYDRATE
    foods.loc[
        (foods["Fat"] >= HEALTHY_FAT_MIN_GRAMS)
        & (foods["fat_ratio"] >= HEALTHY_FAT_MIN_CALORIE_RATIO)
        & (foods["fat_ratio"] <= HEALTHY_FAT_MAX_CALORIE_RATIO),
        "Category",
    ] = CATEGORY_HEALTHY_FAT
    foods.loc[
        (foods["Protein"] >= HIGH_PROTEIN_MIN_GRAMS)
        & (foods["protein_ratio"] >= HIGH_PROTEIN_MIN_CALORIE_RATIO),
        "Category",
    ] = CATEGORY_HIGH_PROTEIN

    return foods
