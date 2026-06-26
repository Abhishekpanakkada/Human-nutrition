from functools import lru_cache
from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS: tuple[str, ...] = (
    "Food Name",
    "Calories",
    "Protein",
    "Carbohydrates",
    "Fat",
    "Fiber",
)

NUTRIENT_COLUMNS: tuple[str, ...] = (
    "Calories",
    "Protein",
    "Carbohydrates",
    "Fat",
    "Fiber",
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DATASET_PATH = PROJECT_ROOT / "dataset" / "foods.csv"


@lru_cache(maxsize=1)
def load_food_dataset(dataset_path: str | Path = DEFAULT_DATASET_PATH) -> pd.DataFrame:
    """Load the USDA food dataset and cache the dataframe after the first read."""
    path = Path(dataset_path)
    dataframe = pd.read_csv(path)
    validate_food_dataset(dataframe)

    dataframe = dataframe.copy()
    nutrient_columns = list(NUTRIENT_COLUMNS)
    dataframe[nutrient_columns] = dataframe[nutrient_columns].apply(
        pd.to_numeric,
        errors="coerce",
    )

    return dataframe


def validate_food_dataset(dataframe: pd.DataFrame) -> None:
    """Validate that the dataset contains every column required by the engine."""
    missing_columns = [
        column for column in REQUIRED_COLUMNS if column not in dataframe.columns
    ]
    if missing_columns:
        formatted_columns = ", ".join(missing_columns)
        raise ValueError(f"Food dataset is missing required columns: {formatted_columns}")
