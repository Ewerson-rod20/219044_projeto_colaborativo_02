#!/usr/bin/env python3
"""Avalia o TabICLv2 nos mesmos holdouts e folds dos baselines."""

from __future__ import annotations

import argparse
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import sklearn
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold

from src.read_data import read_data

DEFAULT_SEEDS = [101, 202, 303, 404, 505]
METRICS = [
    "accuracy",
    "balanced_accuracy",
    "precision",
    "recall",
    "f1",
    "roc_auc",
    "average_precision",
]


def calculate_metrics(y_true: np.ndarray, y_pred: np.ndarray, y_score: np.ndarray) -> dict[str, float | int | list[list[int]]]:
    actual = np.asarray(y_true, dtype=int).reshape(-1)
    predicted = np.asarray(y_pred, dtype=int).reshape(-1)
    score = np.asarray(y_score, dtype=float).reshape(-1)
    matrix = confusion_matrix(actual, predicted, labels=[0, 1])
    return {
        "accuracy": float(accuracy_score(actual, predicted)),
        "balanced_accuracy": float(balanced_accuracy_score(actual, predicted)),
        "precision": float(precision_score(actual, predicted, zero_division=0)),
        "recall": float(recall_score(actual, predicted, zero_division=0)),
        "f1": float(f1_score(actual, predicted, zero_division=0)),
        "roc_auc": float(roc_auc_score(actual, score)),
        "average_precision": float(average_precision_score(actual, score)),
        "n_samples": int(actual.size),
        "confusion_matrix": matrix.tolist(),
        "positive_samples": int(actual.sum()),
    }


def json_safe(value: Any) -> Any:
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.floating):
        value = float(value)
    if isinstance(value, float) and not np.isfinite(value):
        return None
    if isinstance(value, dict):
        return {str(k): json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(v) for v in value]
    return value


def make_classifier(device: str = "cpu") -> Any:
    try:
        from tabicl import TabICLClassifier
    except ImportError as exc:
        raise RuntimeError(
            "TabICL não está instalado. Instale com `python -m pip install tabicl`."
        ) from exc
    # O checkpoint é baixado na primeira utilização. O argumento random_state
    # mantém a interface compatível quando disponível, sem alterar os splits.
    try:
        return TabICLClassifier(device=device, random_state=0, n_estimators=8, batch_size=4, verbose=False)
    except TypeError:
        return TabICLClassifier(device=device, random_state=0, n_estimators=8, batch_size=4, verbose=False)


def positive_scores(model: Any, X: np.ndarray) -> np.ndarray:
    return np.asarray(model.predict_proba(X)[:, 1], dtype=float)


def summarize(fold_results: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {
        metric: {
            "mean": float(np.mean([f["metrics"][metric] for f in fold_results])),
            "std": float(np.std([f["metrics"][metric] for f in fold_results], ddof=1)),
            "min": float(np.min([f["metrics"][metric] for f in fold_results])),
            "max": float(np.max([f["metrics"][metric] for f in fold_results])),
        }
        for metric in METRICS
    }


def run_experiment(data_path: str, output_path: str, seeds: list[int], device: str) -> dict[str, Any]:
    first_dataset = read_data(data_path, test_size=0.20, random_state=seeds[0])
    repetitions: list[dict[str, Any]] = []
    aggregate: dict[str, list[float]] = {f"cv_{m}": [] for m in METRICS}
    aggregate.update({f"holdout_{m}": [] for m in METRICS})

    for repetition, seed in enumerate(seeds, start=1):
        dataset = read_data(data_path, test_size=0.20, random_state=seed)
        X_train = np.asarray(dataset["X_train"], dtype=float)
        y_train = np.asarray(dataset["y_train"], dtype=int)
        X_test = np.asarray(dataset["X_test"], dtype=float)
        y_test = np.asarray(dataset["y_test"], dtype=int)
        splitter = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
        fold_results: list[dict[str, Any]] = []

        for fold, (fit_idx, test_idx) in enumerate(splitter.split(X_train, y_train), start=1):
            model = make_classifier(device=device)
            model.fit(X_train[fit_idx], y_train[fit_idx])
            predictions = model.predict(X_train[test_idx])
            scores = positive_scores(model, X_train[test_idx])
            fold_results.append({
                "fold": fold,
                "train_samples": int(len(fit_idx)),
                "test_samples": int(len(test_idx)),
                "metrics": calculate_metrics(y_train[test_idx], predictions, scores),
            })

        final_model = make_classifier(device=device)
        final_model.fit(X_train, y_train)
        holdout_predictions = final_model.predict(X_test)
        holdout_scores = positive_scores(final_model, X_test)
        holdout_metrics = calculate_metrics(y_test, holdout_predictions, holdout_scores)
        cv_summary = summarize(fold_results)
        for metric in METRICS:
            aggregate[f"cv_{metric}"].append(cv_summary[metric]["mean"])
            aggregate[f"holdout_{metric}"].append(holdout_metrics[metric])
        repetitions.append({
            "repetition": repetition,
            "seed": seed,
            "split": {
                "test_size": 0.20,
                "train_samples": int(len(y_train)),
                "holdout_samples": int(len(y_test)),
                "features": list(dataset["feature_names"]),
            },
            "model": {
                "model_type": "TabICLClassifier",
                "device": device,
                "cv_5_fold": {"folds": fold_results, "summary": cv_summary},
                "holdout_test": {
                    "metrics": holdout_metrics,
                    "predictions": [int(x) for x in holdout_predictions],
                    "positive_scores": [float(x) for x in holdout_scores],
                    "actual": [int(x) for x in y_test],
                },
            },
        })

    aggregate_summary = {
        metric: {
            "mean": float(np.mean(values)),
            "std": float(np.std(values, ddof=1)),
            "values_by_repetition": values,
        }
        for metric, values in aggregate.items()
    }
    output = {
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "script": "run_tabicl.py",
            "dataset_name": first_dataset["name"],
            "data_path": str(data_path),
            "task": first_dataset["task"],
            "target": first_dataset["target_names"][0],
            "class_names": first_dataset["class_names"],
            "class_distribution": first_dataset["class_distribution"],
            "features": list(first_dataset["feature_names"]),
            "complete_rows": first_dataset["n_complete_rows"],
            "cross_validation": {"method": "StratifiedKFold", "n_splits": 5, "shuffle": True, "split_unit": "Holter recording"},
            "holdout": {"test_size": 0.20, "stratified": True},
            "n_repetitions": len(seeds),
            "seeds": seeds,
            "metrics": METRICS,
            "model": "TabICLClassifier",
            "device": device,
            "python": sys.version,
            "platform": platform.platform(),
            "numpy": np.__version__,
            "scikit_learn": sklearn.__version__,
        },
        "aggregate_summary": {"tabicl_v2": aggregate_summary},
        "repetitions": repetitions,
    }
    output = json_safe(output)
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", default="data/data.csv")
    parser.add_argument("--output", default="results/tabicl_results.json")
    parser.add_argument("--device", default="cpu", choices=["cpu", "cuda", "mps"])
    parser.add_argument("--seeds", nargs="+", type=int, default=DEFAULT_SEEDS)
    args = parser.parse_args()
    if len(args.seeds) != 5 or len(set(args.seeds)) != 5:
        parser.error("forneça exatamente 5 sementes distintas")
    try:
        result = run_experiment(args.data, args.output, args.seeds, args.device)
    except Exception as exc:
        raise SystemExit(f"T16 não executada: {exc}") from exc
    values = result["aggregate_summary"]["tabicl_v2"]
    print(
        f"Resultados salvos em: {args.output}\n"
        f"TabICLv2: CV F1={values['cv_f1']['mean']:.4f}, CV ROC-AUC={values['cv_roc_auc']['mean']:.4f}, "
        f"CV AP={values['cv_average_precision']['mean']:.4f} | "
        f"holdout F1={values['holdout_f1']['mean']:.4f}, holdout ROC-AUC={values['holdout_roc_auc']['mean']:.4f}, "
        f"holdout AP={values['holdout_average_precision']['mean']:.4f}"
    )


if __name__ == "__main__":
    main()
