from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

FEATURE_COLUMNS = ["age", "sex", "bmi", "children", "smoker", "region"]
NUMERIC_FEATURES = ["age", "bmi", "children"]
CATEGORICAL_FEATURES = ["sex", "smoker", "region"]
TARGET_COLUMN = "charges"
REQUIRED_COLUMNS = FEATURE_COLUMNS + [TARGET_COLUMN]
NUMERIC_RANGES = {
    "age": (18, 64),
    "bmi": (15.96, 53.13),
    "children": (0, 5),
}
SUPPORTED_CATEGORIES = {
    "sex": {"female", "male"},
    "smoker": {"no", "yes"},
    "region": {"northeast", "northwest", "southeast", "southwest"},
}


def load_dataset(path: str | Path) -> pd.DataFrame:
    """Load and validate the source dataset, removing exact duplicates."""
    data = pd.read_csv(path)
    missing_columns = sorted(set(REQUIRED_COLUMNS) - set(data.columns))
    if missing_columns:
        raise ValueError(f"Dataset is missing required columns: {missing_columns}")

    data = data.loc[:, REQUIRED_COLUMNS].copy()
    for column in NUMERIC_FEATURES + [TARGET_COLUMN]:
        data[column] = pd.to_numeric(data[column], errors="raise")

    if data.empty:
        raise ValueError("Dataset must contain at least one row.")
    if data[REQUIRED_COLUMNS].isnull().any().any():
        raise ValueError("Dataset contains missing values.")
    if not np.isfinite(data[NUMERIC_FEATURES + [TARGET_COLUMN]].to_numpy()).all():
        raise ValueError("Dataset contains non-finite numeric values.")
    if not (data[TARGET_COLUMN] > 0).all():
        raise ValueError("The target column must contain positive charges.")
    if not (data[["age", "children"]] % 1 == 0).all().all():
        raise ValueError("Age and children values must be integers.")

    for column, expected_range in NUMERIC_RANGES.items():
        if (data[column].min(), data[column].max()) != expected_range:
            raise ValueError(
                f"Dataset range for {column} differs from the documented API range."
            )
    for column, supported_values in SUPPORTED_CATEGORIES.items():
        if set(data[column].unique()) != supported_values:
            raise ValueError(
                f"Dataset categories for {column} differ from the documented API values."
            )

    return data.drop_duplicates().reset_index(drop=True)


def build_preprocessor() -> ColumnTransformer:
    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("numeric", numeric_pipeline, NUMERIC_FEATURES),
            ("categorical", categorical_pipeline, CATEGORICAL_FEATURES),
        ]
    )
