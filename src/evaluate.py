import json
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


def create_eda_report(
    source_path: Path, clean_data: pd.DataFrame, report_path: Path, figure_path: Path
) -> dict:
    source_data = pd.read_csv(source_path)
    numeric = clean_data.select_dtypes(include="number")
    target = clean_data["charges"]
    outliers = {}
    for column in numeric.columns:
        lower_quartile, upper_quartile = numeric[column].quantile([0.25, 0.75])
        spread = upper_quartile - lower_quartile
        outliers[column] = int(
            ((numeric[column] < lower_quartile - 1.5 * spread)
             | (numeric[column] > upper_quartile + 1.5 * spread)).sum()
        )

    report = {
        "source_shape": {
            "rows": int(source_data.shape[0]),
            "columns": int(source_data.shape[1]),
        },
        "clean_shape": {
            "rows": int(clean_data.shape[0]),
            "columns": int(clean_data.shape[1]),
        },
        "column_types": {column: str(dtype) for column, dtype in source_data.dtypes.items()},
        "missing_values": {
            column: int(count) for column, count in source_data.isna().sum().items()
        },
        "exact_duplicate_rows": int(source_data.duplicated().sum()),
        "numeric_summary": numeric.describe().round(3).to_dict(),
        "categorical_frequencies": {
            column: {
                str(value): int(count)
                for value, count in source_data[column].value_counts().items()
            }
            for column in ("sex", "smoker", "region")
        },
        "numeric_correlations_with_charges": numeric.corr()["charges"].round(3).to_dict(),
        "iqr_outlier_counts": outliers,
        "target_summary_usd": {
            "minimum": float(target.min()),
            "median": float(target.median()),
            "maximum": float(target.max()),
        },
        "visualizations": [os.path.relpath(figure_path, start=report_path.parent.parent)],
    }

    figure_path.parent.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 3, figsize=(13, 4))
    axes[0].scatter(clean_data["age"], target, alpha=0.35, s=12, color="#2f725d")
    axes[0].set(title="Age and charges", xlabel="Age (years)", ylabel="Charges (USD)")
    axes[1].scatter(clean_data["bmi"], target, alpha=0.35, s=12, color="#5c8f76")
    axes[1].set(title="BMI and charges", xlabel="BMI", ylabel="Charges (USD)")
    clean_data.groupby("smoker", observed=True)["charges"].mean().reindex(["no", "yes"]).plot(
        kind="bar", ax=axes[2], color=["#a8c878", "#2f725d"]
    )
    axes[2].set(title="Mean charges by smoker status", xlabel="Smoker", ylabel="Charges (USD)")
    axes[2].tick_params(axis="x", rotation=0)
    fig.tight_layout()
    fig.savefig(figure_path, dpi=140)
    plt.close(fig)

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return report
