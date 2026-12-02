from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from src.data_preprocessing import FEATURE_COLUMNS


def load_pipeline(model_path: str | Path):
    """Load the trusted model artifact produced by src.train."""
    path = Path(model_path)
    if not path.is_file():
        raise FileNotFoundError(f"Model artifact not found: {path}")
    return joblib.load(path)


def predict_cost(model, features: dict[str, object]) -> float:
    row = pd.DataFrame([{name: features[name] for name in FEATURE_COLUMNS}])
    prediction = float(np.asarray(model.predict(row)).reshape(-1)[0])
    if not np.isfinite(prediction):
        raise ValueError("The model returned a non-finite prediction.")
    return prediction
