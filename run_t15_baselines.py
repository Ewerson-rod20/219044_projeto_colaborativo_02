#!/usr/bin/env python3
"""Executa baselines tabulares com tuning aninhado e registra custos.

A seleção de hiperparâmetros ocorre somente no treino de cada fold externo,
com uma busca interna de três folds. O holdout estratificado de 20% só é usado
após o ajuste final em todo o treino.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import sklearn
from sklearn.base import clone
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    balanced_accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from src.read_data import read_data

DEFAULT_SEEDS = [101, 202, 303, 404, 505]
METRICS = ["balanced_accuracy", "precision", "recall", "f1", "roc_auc", "average_precision"]


def optional_available(module: str) -> bool:
    return importlib.util.find_spec(module) is not None


def metric_dict(y_true: np.ndarray, y_pred: np.ndarray, score: np.ndarray) -> dict[str, float]:
    return {
        "balanced_accuracy": float(balanced_accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_true, score)),
        "average_precision": float(average_precision_score(y_true, score)),
    }


def score_vector(model: Any, X: np.ndarray) -> np.ndarray:
    if hasattr(model, "predict_proba"):
        return np.asarray(model.predict_proba(X)[:, 1], dtype=float)
    return np.asarray(model.decision_function(X), dtype=float)


def model_specs(seed: int) -> dict[str, tuple[Any, dict[str, list[Any]]]]:
    specs: dict[str, tuple[Any, dict[str, list[Any]]]] = {
        "logistic_regression": (
            Pipeline([("scaler", StandardScaler()), ("model", LogisticRegression(max_iter=2000, class_weight="balanced", random_state=seed))]),
            {"model__C": [0.1, 1.0, 10.0]},
        ),
        "knn": (
            Pipeline([("scaler", StandardScaler()), ("model", KNeighborsClassifier(weights="distance"))]),
            {"model__n_neighbors": [5, 11, 21]},
        ),
        "svc": (
            Pipeline([("scaler", StandardScaler()), ("model", SVC(kernel="rbf", probability=True, class_weight="balanced", random_state=seed))]),
            {"model__C": [0.5, 2.0, 8.0]},
        ),
        "random_forest": (
            RandomForestClassifier(n_estimators=200, class_weight="balanced", n_jobs=-1, random_state=seed),
            {"max_depth": [None, 12], "max_features": ["sqrt"]},
        ),
        "hist_gradient_boosting": (
            HistGradientBoostingClassifier(random_state=seed),
            {"learning_rate": [0.05, 0.1], "max_iter": [100, 200], "max_leaf_nodes": [15]},
        ),
        "mlp": (
            Pipeline([("scaler", StandardScaler()), ("model", MLPClassifier(max_iter=250, early_stopping=True, random_state=seed))]),
            {"model__hidden_layer_sizes": [(32,), (64,)], "model__alpha": [0.0001, 0.001]},
        ),
    }
    if optional_available("catboost"):
        from catboost import CatBoostClassifier
        specs["catboost"] = (CatBoostClassifier(verbose=False, random_seed=seed, thread_count=1, loss_function="Logloss"), {"depth": [4, 6], "learning_rate": [0.05, 0.1]})
    if optional_available("lightgbm"):
        from lightgbm import LGBMClassifier
        specs["lightgbm"] = (LGBMClassifier(random_state=seed, verbosity=-1, n_jobs=-1), {"num_leaves": [15, 31], "learning_rate": [0.05, 0.1]})
    if optional_available("xgboost"):
        from xgboost import XGBClassifier
        specs["xgboost"] = (XGBClassifier(random_state=seed, eval_metric="logloss", n_jobs=-1), {"max_depth": [3, 5], "learning_rate": [0.05, 0.1]})
    return specs


def json_safe(value: Any) -> Any:
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        value = float(value)
    if isinstance(value, float) and not np.isfinite(value):
        return None
    if isinstance(value, dict):
        return {str(k): json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(v) for v in value]
    return value


def run(data_path: str, output_json: str, output_csv: str, output_report: str, seeds: list[int]) -> dict[str, Any]:
    first = read_data(data_path, test_size=0.20, random_state=seeds[0])
    availability = {name: name in model_specs(seeds[0]) for name in ["logistic_regression", "knn", "svc", "random_forest", "hist_gradient_boosting", "mlp", "catboost", "lightgbm", "xgboost"]}
    repetitions: list[dict[str, Any]] = []
    rows: list[dict[str, Any]] = []

    for repetition, seed in enumerate(seeds, 1):
        dataset = read_data(data_path, test_size=0.20, random_state=seed)
        X_train = np.asarray(dataset["X_train"], dtype=float)
        y_train = np.asarray(dataset["y_train"], dtype=int)
        X_holdout = np.asarray(dataset["X_test"], dtype=float)
        y_holdout = np.asarray(dataset["y_test"], dtype=int)
        outer = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
        inner = StratifiedKFold(n_splits=3, shuffle=True, random_state=seed + 1000)
        rep: dict[str, Any] = {"repetition": repetition, "seed": seed, "models": {}}

        for name, (estimator, grid) in model_specs(seed).items():
            outer_folds: list[dict[str, Any]] = []
            start_model = time.perf_counter()
            peak_rss_before = _rss_kb()
            for fold, (fit_idx, eval_idx) in enumerate(outer.split(X_train, y_train), 1):
                search = GridSearchCV(estimator=clone(estimator), param_grid=grid, scoring="average_precision", cv=inner, refit=True, n_jobs=1, return_train_score=False)
                start_fit = time.perf_counter()
                search.fit(X_train[fit_idx], y_train[fit_idx])
                fit_seconds = time.perf_counter() - start_fit
                pred = search.predict(X_train[eval_idx])
                score = score_vector(search, X_train[eval_idx])
                metrics = metric_dict(y_train[eval_idx], pred, score)
                outer_folds.append({"fold": fold, "metrics": metrics, "best_params": search.best_params_, "inner_best_average_precision": float(search.best_score_), "fit_seconds": fit_seconds})
                rows.append({"seed": seed, "repetition": repetition, "model": name, "evaluation": "outer_cv", "fold": fold, **metrics, "fit_seconds": fit_seconds, "best_params": json.dumps(search.best_params_, default=str)})

            final_search = GridSearchCV(estimator=clone(estimator), param_grid=grid, scoring="average_precision", cv=inner, refit=True, n_jobs=1, return_train_score=False)
            start_final = time.perf_counter()
            final_search.fit(X_train, y_train)
            holdout_fit_seconds = time.perf_counter() - start_final
            holdout_pred = final_search.predict(X_holdout)
            holdout_score = score_vector(final_search, X_holdout)
            holdout_metrics = metric_dict(y_holdout, holdout_pred, holdout_score)
            total_seconds = time.perf_counter() - start_model
            peak_rss_after = _rss_kb()
            cv_summary = {metric: {"mean": float(np.mean([f["metrics"][metric] for f in outer_folds])), "std": float(np.std([f["metrics"][metric] for f in outer_folds], ddof=1))} for metric in METRICS}
            rep["models"][name] = {"cv_outer_5_fold": {"folds": outer_folds, "summary": cv_summary}, "holdout": {"metrics": holdout_metrics, "best_params": final_search.best_params_, "inner_best_average_precision": float(final_search.best_score_), "fit_seconds": holdout_fit_seconds}, "cost": {"total_seconds": total_seconds, "peak_rss_delta_kb": max(0, peak_rss_after - peak_rss_before)}}
            rows.append({"seed": seed, "repetition": repetition, "model": name, "evaluation": "holdout", "fold": "", **holdout_metrics, "fit_seconds": holdout_fit_seconds, "best_params": json.dumps(final_search.best_params_, default=str)})
        repetitions.append(rep)

    frame = pd.DataFrame(rows)
    frame.to_csv(output_csv, index=False)
    aggregate: dict[str, Any] = {}
    for name in sorted(frame["model"].unique()):
        aggregate[name] = {}
        for evaluation in ["outer_cv", "holdout"]:
            sub = frame[(frame.model == name) & (frame.evaluation == evaluation)]
            aggregate[name][evaluation] = {metric: {"mean": float(sub[metric].mean()), "std": float(sub[metric].std(ddof=1))} for metric in METRICS}

    output = {"metadata": {"generated_at_utc": datetime.now(timezone.utc).isoformat(), "script": "run_t15_baselines.py", "data_path": data_path, "dataset_name": first["name"], "n_records": first["n_complete_rows"], "features": list(first["feature_names"]), "class_distribution": first["class_distribution"], "seeds": seeds, "outer_cv": "StratifiedKFold(n_splits=5)", "inner_cv": "GridSearchCV with StratifiedKFold(n_splits=3)", "selection_metric": "average_precision", "holdout": "stratified 20%, untouched until final fit", "model_availability": availability, "python": sys.version, "platform": platform.platform(), "scikit_learn": sklearn.__version__}, "aggregate": aggregate, "repetitions": repetitions}
    output = json_safe(output)
    Path(output_json).write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    _write_report(output, output_csv, output_report)
    return output


def _rss_kb() -> int:
    try:
        import resource
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    except Exception:
        return 0


def _write_report(result: dict[str, Any], csv_path: str, path: str) -> None:
    meta = result["metadata"]
    lines = ["# T15 — Baselines tabulares completos", "", "## Protocolo", "", f"Dataset: **{meta['dataset_name']}**, {meta['n_records']} registros, {len(meta['features'])} atributos.", "", "A seleção de hiperparâmetros foi feita por `GridSearchCV` em três folds internos, exclusivamente dentro de cada fold externo. A avaliação externa usou cinco folds estratificados. O holdout estratificado de 20% permaneceu intocado até o ajuste final de cada repetição. A métrica de seleção foi average precision, adequada ao desbalanceamento 95/5.", "", f"Sementes: `{meta['seeds']}`.", ""]
    lines += ["## Disponibilidade de modelos", "", "| Modelo | Disponível |", "|---|---|"]
    for name, ok in meta["model_availability"].items(): lines.append(f"| {name} | {'Sim' if ok else 'Não instalado'} |")
    lines += ["", "## Resultados agregados", "", "| Modelo | Avaliação | ROC-AUC | AP | F1 | Balanced accuracy | Recall | Tempo de ajuste final (s) |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    frame = pd.read_csv(csv_path)
    for name in sorted(frame.model.unique()):
        for evaluation in ["outer_cv", "holdout"]:
            sub = frame[(frame.model == name) & (frame.evaluation == evaluation)]
            if sub.empty: continue
            lines.append(f"| {name} | {evaluation} | {sub.roc_auc.mean():.4f} ± {sub.roc_auc.std(ddof=1):.4f} | {sub.average_precision.mean():.4f} ± {sub.average_precision.std(ddof=1):.4f} | {sub.f1.mean():.4f} ± {sub.f1.std(ddof=1):.4f} | {sub.balanced_accuracy.mean():.4f} ± {sub.balanced_accuracy.std(ddof=1):.4f} | {sub.recall.mean():.4f} ± {sub.recall.std(ddof=1):.4f} | {sub.fit_seconds.mean():.2f} |")
    lines += ["", "## Limitações e pendências", "", "Modelos opcionais como CatBoost, LightGBM e XGBoost foram detectados sem instalação neste ambiente e, por isso, foram registrados como indisponíveis sem instalar dependências adicionais automaticamente. O holdout não foi usado para seleção. Os custos registrados são relativos à execução deste ambiente e não constituem benchmark universal.", "", "## Artefatos", "", "- `results/t15_baseline_results.json` — resultados detalhados, parâmetros e custos.", "- `results/t15_baseline_metrics.csv` — métricas em formato tabular.", "- Este relatório."]
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", default="data/data.csv")
    parser.add_argument("--output-json", default="results/t15_baseline_results.json")
    parser.add_argument("--output-csv", default="results/t15_baseline_metrics.csv")
    parser.add_argument("--output-report", default="reports/t15_baselines.md")
    parser.add_argument("--seeds", nargs="+", type=int, default=DEFAULT_SEEDS)
    args = parser.parse_args()
    if len(args.seeds) != 5 or len(set(args.seeds)) != 5:
        parser.error("forneça exatamente 5 sementes distintas")
    run(args.data, args.output_json, args.output_csv, args.output_report, args.seeds)
    print(f"Resultados salvos em: {args.output_json}")


if __name__ == "__main__":
    main()
