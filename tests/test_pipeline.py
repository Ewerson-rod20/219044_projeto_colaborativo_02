from pathlib import Path

import numpy as np
import pandas as pd

from run_models import calculate_metrics
from src.read_data import read_data


def make_csv(path: Path) -> None:
    rows = []
    for label in (0, 1):
        for index in range(5):
            rows.append(
                {
                    "rr_mean_ms": 800 + label * 100 + index,
                    "rr_std_ms": 20 + index,
                    "rr_min_ms": 700 + label * 50,
                    "rr_q25_ms": 760 + label * 50,
                    "rr_median_ms": 800 + label * 100,
                    "rr_q75_ms": 840 + label * 100,
                    "rr_max_ms": 900 + label * 100,
                    "n_intervals": 1000 + index,
                    "valid_fraction": 0.99,
                    "noise_fraction": 0.01,
                    "label": label,
                }
            )
    pd.DataFrame(rows).to_csv(path, index=False)


def test_read_data_returns_two_stratified_classes(tmp_path: Path) -> None:
    csv_path = tmp_path / "data.csv"
    make_csv(csv_path)
    dataset = read_data(csv_path, test_size=0.2, random_state=7)

    assert dataset["n_complete_rows"] == 10
    assert dataset["X_train"].shape == (8, 10)
    assert dataset["X_test"].shape == (2, 10)
    assert dataset["class_distribution"] == {"0": 5, "1": 5}


def test_calculate_metrics_has_expected_values() -> None:
    actual = np.array([0, 0, 1, 1])
    predicted = np.array([0, 1, 1, 1])
    scores = np.array([0.1, 0.7, 0.8, 0.9])
    metrics = calculate_metrics(actual, predicted, scores)

    assert metrics["accuracy"] == 0.75
    assert metrics["recall"] == 1.0
    assert metrics["confusion_matrix"] == [[1, 1], [0, 2]]
