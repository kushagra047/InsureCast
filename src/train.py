import argparse
import json
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from src.data_preprocessing import (
    FEATURE_COLUMNS,
    TARGET_COLUMN,
    build_preprocessor,
    load_dataset,
)
from src.evaluate import create_eda_report

ROOT = Path(__file__).resolve().parents[1]
RANDOM_SEED = 42
TEST_SIZE = 0.2
DATASET_SOURCE = (
    "https://github.com/stedy/Machine-Learning-with-R-datasets/blob/master/insurance.csv"
)


def build_models() -> dict[str, object]:
    return {
        "LinearRegression": LinearRegression(),
        "RandomForestRegressor": RandomForestRegressor(
            n_estimators=200, min_samples_leaf=2, random_state=RANDOM_SEED, n_jobs=-1
        ),
        "GradientBoostingRegressor": GradientBoostingRegressor(
            n_estimators=100, learning_rate=0.05, max_depth=2, random_state=RANDOM_SEED
        ),
    }


def train_and_evaluate(
    dataset_path: Path,
    model_path: Path,
    report_path: Path,
    processed_path: Path,
) -> dict:
    data = load_dataset(dataset_path)
    processed_path.parent.mkdir(parents=True, exist_ok=True)
    data.to_csv(processed_path, index=False)
    create_eda_report(
        dataset_path,
        data,
        ROOT / "reports/exploratory_analysis.json",
        ROOT / "reports/figures/eda_overview.png",
    )
    features = data[FEATURE_COLUMNS]
    target = data[TARGET_COLUMN]
    x_train, x_test, y_train, y_test = train_test_split(
        features, target, test_size=TEST_SIZE, random_state=RANDOM_SEED
    )

    cv = KFold(n_splits=5, shuffle=True, random_state=RANDOM_SEED)
    candidates = {}
    for name, estimator in build_models().items():
        pipeline = Pipeline(
            steps=[("preprocessor", build_preprocessor()), ("model", estimator)]
        )
        scores = cross_val_score(
            pipeline,
            x_train,
            y_train,
            cv=cv,
            scoring="neg_mean_absolute_error",
            n_jobs=1,
        )
        candidates[name] = {
            "estimator": estimator,
            "cv_mae": float(-scores.mean()),
            "cv_mae_std": float(scores.std()),
        }

    selected_name = min(candidates, key=lambda name: candidates[name]["cv_mae"])
    selected_model = candidates[selected_name]["estimator"]
    pipeline = Pipeline(
        steps=[("preprocessor", build_preprocessor()), ("model", selected_model)]
    )
    pipeline.fit(x_train, y_train)
    predictions = pipeline.predict(x_test)

    metrics = {
        "mae": float(mean_absolute_error(y_test, predictions)),
        "rmse": float(np.sqrt(mean_squared_error(y_test, predictions))),
        "r2": float(r2_score(y_test, predictions)),
    }
    model_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, model_path)

    report = {
        "dataset_source": DATASET_SOURCE,
        "dataset_accessed": "2026-11-17",
        "target_column": TARGET_COLUMN,
        "feature_columns": FEATURE_COLUMNS,
        "source_row_count": int(pd.read_csv(dataset_path).shape[0]),
        "training_row_count_after_deduplication": int(len(data)),
        "test_size": TEST_SIZE,
        "random_seed": RANDOM_SEED,
        "cross_validation": {
            "method": "5-fold shuffled KFold on the training partition",
            "selection_metric": "MAE",
            "candidate_cv_mae": {
                name: {
                    "mean": details["cv_mae"],
                    "standard_deviation": details["cv_mae_std"],
                }
                for name, details in candidates.items()
            },
        },
        "selected_model": {
            "name": selected_name,
            "configuration": selected_model.get_params(),
        },
        "evaluation": metrics,
        "training_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "package_versions": {
            "python": __import__("platform").python_version(),
            "flask": version("Flask"),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scikit_learn": sklearn.__version__,
            "joblib": joblib.__version__,
        },
    }
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Train and evaluate InsureCast.")
    parser.add_argument("--dataset", type=Path, default=ROOT / "data/raw/insurance.csv")
    parser.add_argument(
        "--model", type=Path, default=ROOT / "models/insurance_cost_pipeline.joblib"
    )
    parser.add_argument(
        "--report", type=Path, default=ROOT / "reports/model_metrics.json"
    )
    parser.add_argument(
        "--processed", type=Path, default=ROOT / "data/processed/insurance_clean.csv"
    )
    args = parser.parse_args()
    report = train_and_evaluate(args.dataset, args.model, args.report, args.processed)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
