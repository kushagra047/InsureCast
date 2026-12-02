import math
from typing import Any

from src.data_preprocessing import (
    FEATURE_COLUMNS,
    NUMERIC_RANGES,
    SUPPORTED_CATEGORIES,
)


def validate_prediction_input(payload: Any) -> tuple[dict | None, dict[str, str]]:
    if not isinstance(payload, dict):
        return None, {"body": "Request body must be a JSON object."}

    errors: dict[str, str] = {}
    expected = set(FEATURE_COLUMNS)
    for field in sorted(expected - payload.keys()):
        errors[field] = "This field is required."
    for field in sorted(payload.keys() - expected):
        errors[str(field)] = "This field is not supported."

    values = {}
    for field in ("age", "children"):
        if field not in payload:
            continue
        value = payload[field]
        if isinstance(value, bool) or not isinstance(value, int):
            errors[field] = "Enter a whole number."
            continue
        low, high = NUMERIC_RANGES[field]
        if not low <= value <= high:
            errors[field] = f"Enter a value between {low} and {high}."
            continue
        values[field] = value

    if "bmi" in payload:
        bmi = payload["bmi"]
        if isinstance(bmi, bool) or not isinstance(bmi, (int, float)):
            errors["bmi"] = "Enter a number."
        elif not math.isfinite(bmi):
            errors["bmi"] = "Enter a finite number."
        elif not NUMERIC_RANGES["bmi"][0] <= bmi <= NUMERIC_RANGES["bmi"][1]:
            low, high = NUMERIC_RANGES["bmi"]
            errors["bmi"] = f"Enter a value between {low} and {high}."
        else:
            values["bmi"] = float(bmi)

    for field, categories in SUPPORTED_CATEGORIES.items():
        if field not in payload:
            continue
        value = payload[field]
        if not isinstance(value, str) or value not in categories:
            errors[field] = f"Choose one of: {', '.join(sorted(categories))}."
        else:
            values[field] = value

    if errors:
        return None, errors
    return {field: values[field] for field in FEATURE_COLUMNS}, {}
