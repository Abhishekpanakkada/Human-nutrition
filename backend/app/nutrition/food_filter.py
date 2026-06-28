import re

import pandas as pd

from app.nutrition.food_loader import NUTRIENT_COLUMNS

DIETARY_CATEGORY_VEGAN = "Vegan"
DIETARY_CATEGORY_VEGETARIAN = "Vegetarian"
DIETARY_CATEGORY_NON_VEGETARIAN = "Non-Vegetarian"

DietaryPreference = str

DIETARY_CATEGORY_COLUMN = "Dietary Category"

NON_VEGETARIAN_KEYWORDS: tuple[str, ...] = (
    "anchovy",
    "bacon",
    "beef",
    "bologna",
    "brisket",
    "catfish",
    "chicken",
    "clam",
    "cod",
    "crab",
    "crayfish",
    "crustacean",
    "duck",
    "fish",
    "frank",
    "franks",
    "frankfurter",
    "frankfurters",
    "gelatin",
    "goat",
    "ham",
    "herring",
    "lamb",
    "lard",
    "lobster",
    "mackerel",
    "meat",
    "meatball",
    "meatballs",
    "mollusk",
    "mutton",
    "oyster",
    "pork",
    "poultry",
    "salmon",
    "sardine",
    "sausage",
    "seafood",
    "shellfish",
    "shrimp",
    "steak",
    "subway club",
    "turkey",
    "tuna",
    "veal",
)

VEGETARIAN_ANIMAL_DERIVED_KEYWORDS: tuple[str, ...] = (
    "butter",
    "buttermilk",
    "casein",
    "cheese",
    "cream",
    "curd",
    "egg",
    "ghee",
    "honey",
    "milk",
    "paneer",
    "whey",
    "yogurt",
    "yoghurt",
)

VEGAN_KEYWORDS: tuple[str, ...] = (
    "almond",
    "apple",
    "bean",
    "berry",
    "broccoli",
    "carrot",
    "cashew",
    "chickpea",
    "corn",
    "fruit",
    "grain",
    "lentil",
    "nut",
    "oat",
    "pea",
    "peanut",
    "rice",
    "seed",
    "soy",
    "tofu",
    "vegetable",
)

DIETARY_ALLOWED_CATEGORIES: dict[DietaryPreference, tuple[str, ...]] = {
    "vegan": (DIETARY_CATEGORY_VEGAN,),
    "vegetarian": (DIETARY_CATEGORY_VEGAN, DIETARY_CATEGORY_VEGETARIAN),
    "non_vegetarian": (
        DIETARY_CATEGORY_VEGAN,
        DIETARY_CATEGORY_VEGETARIAN,
        DIETARY_CATEGORY_NON_VEGETARIAN,
    ),
}


class InsufficientDietaryFoodsError(ValueError):
    """Raised when dietary filtering leaves too few foods for meal generation."""


def classify_dietary_category(food_name: str) -> str:
    """Classify one USDA food description by diet compatibility.

    The cleaned dataset only includes USDA food names and nutrient columns, so
    classification uses description keywords. Non-vegetarian terms take
    precedence, then vegetarian animal-derived terms, with remaining foods
    treated as vegan-compatible plant/mineral/processed foods.
    """
    normalized_name = _normalize_food_name(food_name)

    if _contains_keyword(normalized_name, NON_VEGETARIAN_KEYWORDS):
        return DIETARY_CATEGORY_NON_VEGETARIAN
    if _contains_keyword(normalized_name, VEGETARIAN_ANIMAL_DERIVED_KEYWORDS):
        return DIETARY_CATEGORY_VEGETARIAN
    if _contains_keyword(normalized_name, VEGAN_KEYWORDS):
        return DIETARY_CATEGORY_VEGAN

    return DIETARY_CATEGORY_VEGAN


def add_dietary_categories(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Add vegetarian, vegan, or non-vegetarian labels to each food row."""
    foods = dataframe.copy()
    foods[DIETARY_CATEGORY_COLUMN] = foods["Food Name"].apply(
        classify_dietary_category
    )
    return foods


def filter_by_dietary_preference(
    dataframe: pd.DataFrame,
    dietary_preference: DietaryPreference,
) -> pd.DataFrame:
    """Return only foods allowed by the requested dietary preference."""
    if dietary_preference not in DIETARY_ALLOWED_CATEGORIES:
        supported = ", ".join(sorted(DIETARY_ALLOWED_CATEGORIES))
        raise ValueError(
            f"Unsupported dietary preference '{dietary_preference}'. "
            f"Supported values are: {supported}."
        )

    foods = add_dietary_categories(dataframe)
    allowed_categories = DIETARY_ALLOWED_CATEGORIES[dietary_preference]
    filtered_foods = foods[
        foods[DIETARY_CATEGORY_COLUMN].isin(allowed_categories)
    ].copy()

    if filtered_foods.empty:
        raise InsufficientDietaryFoodsError(
            "No USDA foods are available after applying the "
            f"'{dietary_preference}' dietary preference."
        )

    return filtered_foods.reset_index(drop=True)


def _normalize_food_name(food_name: str) -> str:
    normalized_name = re.sub(r"[^a-z0-9]+", " ", str(food_name).casefold())
    return f" {normalized_name} "


def _contains_keyword(food_name: str, keywords: tuple[str, ...]) -> bool:
    return any(f" {keyword} " in food_name for keyword in keywords)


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
