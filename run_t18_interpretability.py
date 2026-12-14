#!/usr/bin/env python3
"""Avalia importância por permutação e sensibilidade de atributos na T18."""

from __future__ import annotations

import argparse
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, balanced_accuracy_score, f1_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.read_data import read_data

FEATURES = [
    "rr_mean_ms",
    "rr_std_ms",
    "rr_min_ms",
    "rr_q25_ms",
    "rr_median_ms",
    "rr_q75_ms",
    "rr_max_ms",
    "n_intervals",
    "valid_fraction",
    "noise_fraction",
]
MODEL_LABELS = {
    "linear": "Regressão Logística",
    "random_forest": "Random Forest",
}


def make_baselines(seed: int) -> dict[str, Any]:
    return {
        "linear": Pipeline([
            ("scaler", StandardScaler()),
            ("model", LogisticRegression(max_iter=2000, class_weight="balanced", random_state=seed)),
        ]),
        "random_forest": RandomForestClassifier(
            n_estimators=300,
            class_weight="balanced",
            random_state=seed,
            n_jobs=-1,
        ),
    }


def probability_score(model: Any, X: np.ndarray) -> np.ndarray:
    return np.asarray(model.predict_proba(X)[:, 1], dtype=float)


def metrics(model: Any, X: np.ndarray, y: np.ndarray) -> dict[str, float]:
    score = probability_score(model, X)
    prediction = (score >= 0.5).astype(int)
    return {
        "roc_auc": float(roc_auc_score(y, score)),
        "average_precision": float(average_precision_score(y, score)),
        "balanced_accuracy": float(balanced_accuracy_score(y, prediction)),
        "f1": float(f1_score(y, prediction, zero_division=0)),
    }


def run(data_path: str, output_path: str, figure_path: str, seed: int, repeats: int) -> dict[str, Any]:
    dataset = read_data(data_path, test_size=0.20, random_state=seed)
    X_train = np.asarray(dataset["X_train"], dtype=float)
    y_train = np.asarray(dataset["y_train"], dtype=int)
    X_test = np.asarray(dataset["X_test"], dtype=float)
    y_test = np.asarray(dataset["y_test"], dtype=int)

    # O TabICLv2 foi deliberadamente excluído desta etapa: cada permutação
    # dispara uma nova predição custosa em CPU. A T18 mantém dois modelos
    # complementares, linear e não linear, como análise exploratória rápida.
    models = make_baselines(seed)
    results: dict[str, Any] = {}
    importance_matrix: dict[str, list[float]] = {}

    for model_name, model in models.items():
        model.fit(X_train, y_train)
        baseline_metrics = metrics(model, X_test, y_test)
        permutation = permutation_importance(
            model,
            X_test,
            y_test,
            scoring="roc_auc",
            n_repeats=repeats,
            random_state=seed,
            n_jobs=1,
        )
        rows = []
        for index, feature in enumerate(FEATURES):
            values = np.asarray(permutation.importances[index], dtype=float)
            rows.append({
                "feature": feature,
                "importance_mean": float(np.mean(values)),
                "importance_std": float(np.std(values, ddof=1)),
                "positive_fraction": float(np.mean(values > 0)),
            })
        rows.sort(key=lambda row: row["importance_mean"], reverse=True)
        results[model_name] = {
            "model": MODEL_LABELS[model_name],
            "seed": seed,
            "n_repeats": repeats,
            "baseline_metrics": baseline_metrics,
            "permutation_importance_roc_auc": rows,
            "noise_fraction_rank": next(i + 1 for i, row in enumerate(rows) if row["feature"] == "noise_fraction"),
        }
        importance_matrix[model_name] = [
            next(row["importance_mean"] for row in rows if row["feature"] == feature)
            for feature in FEATURES
        ]

    figure = Path(figure_path)
    figure.parent.mkdir(parents=True, exist_ok=True)
    top_features = sorted(
        FEATURES,
        key=lambda feature: np.mean([
            importance_matrix[model_name][FEATURES.index(feature)]
            for model_name in models
        ]),
        reverse=True,
    )[:8]
    x = np.arange(len(top_features))
    width = 0.8 / len(models)
    fig, ax = plt.subplots(figsize=(12, 6), constrained_layout=True)
    for offset, model_name in enumerate(models):
        values = [importance_matrix[model_name][FEATURES.index(feature)] for feature in top_features]
        ax.bar(x + (offset - (len(models) - 1) / 2) * width, values, width, label=MODEL_LABELS[model_name])
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_xticks(x, top_features, rotation=35, ha="right")
    ax.set_ylabel("Queda média de ROC-AUC após permutação")
    ax.set_title(f"T18 — importância por permutação no holdout da semente {seed}")
    ax.legend()
    ax.grid(axis="y", alpha=0.25)
    fig.savefig(figure, dpi=180)
    plt.close(fig)

    output = {
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "script": "run_t18_interpretability.py",
            "data_path": data_path,
            "seed": seed,
            "holdout_test_size": 0.20,
            "unit": "Holter recording",
            "importance_method": "permutation_importance",
            "scoring": "roc_auc",
            "permutation_repeats": repeats,
            "models": list(models),
            "python": sys.version,
            "platform": platform.platform(),
            "numpy": np.__version__,
            "scikit_learn": sklearn.__version__,
            "tabicl": "not used in T18 permutation analysis; evaluated in T16/T17",
            "interpretation": "Permutation importance is descriptive and was not used to select a model, feature, or threshold. TabICLv2 was excluded from this CPU-bound sensitivity run because its repeated prediction cost made the initial three-model experiment impractical.",
        },
        "results": results,
    }
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", default="data/data.csv")
    parser.add_argument("--output", default="results/t18_interpretability.json")
    parser.add_argument("--figure", default="results/t18_permutation_importance.png")
    parser.add_argument("--seed", type=int, default=101)
    parser.add_argument("--repeats", type=int, default=5)
    args = parser.parse_args()
    output = run(args.data, args.output, args.figure, args.seed, args.repeats)
    print(f"Resultados salvos em: {args.output}")
    for model_name, result in output["results"].items():
        top = result["permutation_importance_roc_auc"][0]
        print(f"{result['model']}: ROC-AUC={result['baseline_metrics']['roc_auc']:.4f}; top={top['feature']} ({top['importance_mean']:.4f})")


if __name__ == "__main__":
    main()
