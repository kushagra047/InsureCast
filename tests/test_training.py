from pathlib import Path

import numpy as np

from src.data_preprocessing import FEATURE_COLUMNS, TARGET_COLUMN, load_dataset
from src.predict import load_pipeline, predict_cost
from src.train import ROOT


def test_dataset_is_valid_and_deduplicated():
    data = load_dataset(ROOT / "data/raw/insurance.csv")

    assert data.columns.tolist() == FEATURE_COLUMNS + [TARGET_COLUMN]
    assert len(data) == 1337
    assert not data.duplicated().any()


def test_saved_pipeline_predicts_finite_cost():
    model_path = ROOT / "models/insurance_cost_pipeline.joblib"
    pipeline = load_pipeline(model_path)
    prediction = predict_cost(
        pipeline,
        {
            "age": 30,
            "sex": "female",
            "bmi": 25.5,
            "children": 1,
            "smoker": "no",
            "region": "northwest",
        },
    )

    assert np.isfinite(prediction)
