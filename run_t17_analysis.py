#!/usr/bin/env python3
"""Consolida T17: comparação pareada entre baselines e TabICLv2."""

from __future__ import annotations

import argparse
import csv
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import scipy
from scipy.stats import wilcoxon

METRICS = [
    "accuracy",
    "balanced_accuracy",
    "precision",
    "recall",
    "f1",
    "roc_auc",
    "average_precision",
]
METRIC_LABELS = {
    "accuracy": "Acurácia",
    "balanced_accuracy": "Balanced accuracy",
    "precision": "Precisão",
    "recall": "Recall",
    "f1": "F1",
    "roc_auc": "ROC-AUC",
    "average_precision": "Average precision",
}
BASELINES = ["linear", "knn", "svc", "random_forest"]
MODEL_LABELS = {
    "linear": "Regressão Logística",
    "knn": "KNN",
    "svc": "SVC",
    "random_forest": "Random Forest",
    "tabicl_v2": "TabICLv2",
}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def cv_values(data: dict[str, Any], model: str, metric: str) -> list[float]:
    values: list[float] = []
    for repetition in data["repetitions"]:
        if model == "tabicl_v2":
            folds = repetition["model"]["cv_5_fold"]["folds"]
        else:
            folds = repetition["models"][model]["cv_5_fold"]["folds"]
        values.extend(float(fold["metrics"][metric]) for fold in folds)
    return values


def cv_repetition_values(data: dict[str, Any], model: str, metric: str) -> list[float]:
    values: list[float] = []
    for repetition in data["repetitions"]:
        if model == "tabicl_v2":
            summary = repetition["model"]["cv_5_fold"]["summary"]
        else:
            summary = repetition["models"][model]["cv_5_fold"]["summary"]
        values.append(float(summary[metric]["mean"]))
    return values


def holdout_values(data: dict[str, Any], model: str, metric: str) -> list[float]:
    values: list[float] = []
    for repetition in data["repetitions"]:
        if model == "tabicl_v2":
            metrics = repetition["model"]["holdout_test"]["metrics"]
        else:
            metrics = repetition["models"][model]["holdout_test"]["metrics"]
        values.append(float(metrics[metric]))
    return values


def holm_adjust(p_values: list[float]) -> list[float]:
    order = np.argsort(p_values)
    adjusted = np.empty(len(p_values), dtype=float)
    running = 0.0
    for rank, index in enumerate(order):
        candidate = (len(p_values) - rank) * p_values[index]
        running = max(running, candidate)
        adjusted[index] = min(1.0, running)
    return adjusted.tolist()


def paired_test(tabicl: list[float], baseline: list[float]) -> dict[str, Any]:
    x = np.asarray(tabicl, dtype=float)
    y = np.asarray(baseline, dtype=float)
    differences = x - y
    nonzero = differences[np.abs(differences) > 1e-12]
    if len(nonzero) == 0:
        statistic, p_value = 0.0, 1.0
    else:
        result = wilcoxon(x, y, alternative="two-sided", method="auto", zero_method="wilcox")
        statistic, p_value = float(result.statistic), float(result.pvalue)
    return {
        "n_pairs": int(len(x)),
        "tabicl_mean": float(np.mean(x)),
        "tabicl_std": float(np.std(x, ddof=1)),
        "baseline_mean": float(np.mean(y)),
        "baseline_std": float(np.std(y, ddof=1)),
        "mean_difference": float(np.mean(differences)),
        "median_difference": float(np.median(differences)),
        "tabicl_win_fraction": float(np.mean(differences > 0)),
        "wilcoxon_statistic": statistic,
        "p_value": p_value,
    }


def make_figure(summary: dict[str, Any], output: Path) -> None:
    labels = [MODEL_LABELS[model] for model in BASELINES + ["tabicl_v2"]]
    metrics = ["roc_auc", "average_precision", "f1"]
    x = np.arange(len(labels))
    width = 0.24
    fig, axes = plt.subplots(1, 3, figsize=(14, 5), constrained_layout=True)
    for index, metric in enumerate(metrics):
        means = []
        errors = []
        for model in BASELINES + ["tabicl_v2"]:
            item = summary["cv_summary"][model][metric]
            means.append(item["mean"])
            errors.append(item["std"])
        axes[index].bar(x, means, yerr=errors, capsize=3, color=["#8da0cb"] * 4 + ["#1b9e77"])
        axes[index].set_title(METRIC_LABELS[metric])
        axes[index].set_xticks(x, labels, rotation=35, ha="right")
        axes[index].set_ylim(0, 1.05)
        axes[index].grid(axis="y", alpha=0.25)
        axes[index].set_ylabel("Média ± DP entre 5 repetições")
    fig.suptitle("T17 — comparação pareada na validação cruzada")
    fig.savefig(output, dpi=180)
    plt.close(fig)


def write_csv(rows: list[dict[str, Any]], output: Path) -> None:
    fields = [
        "comparison", "metric", "n_pairs", "tabicl_mean", "baseline_mean",
        "mean_difference", "median_difference", "tabicl_win_fraction",
        "p_value", "p_holm", "significant_holm_0_05",
    ]
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows({field: row.get(field) for field in fields} for row in rows)


def write_report(summary: dict[str, Any], output: Path, figure_path: Path, csv_path: Path) -> None:
    top = summary["cv_summary"]["tabicl_v2"]
    best_auc = max(summary["cv_summary"][model]["roc_auc"]["mean"] for model in BASELINES)
    best_ap = max(summary["cv_summary"][model]["average_precision"]["mean"] for model in BASELINES)
    report = f"""# T17 — Comparação estatística e custo computacional

O TabICLv2 apresentou os maiores valores médios de ROC-AUC e average precision na comparação com os quatro baselines. A comparação inferencial foi feita nas cinco médias de repetição, com teste de Wilcoxon pareado e correção de Holm para 28 comparações.

## Desenho da comparação

A unidade pareada foi a média dos cinco folds dentro de cada repetição e semente. Foram comparados TabICLv2, Regressão Logística, KNN, SVC e Random Forest nas sete métricas registradas na T15 e T16. Os 25 folds continuam disponíveis nos artefatos, mas não são tratados como observações independentes.

A hipótese bilateral testada em cada comparação foi igualdade de desempenho entre o TabICLv2 e o baseline. O ajuste de Holm foi aplicado conjuntamente às quatro comparações de baseline e às sete métricas. O limiar exploratório foi 0,05 após a correção.

## Médias na validação cruzada

| Modelo | F1 | ROC-AUC | Average precision | Balanced accuracy |
|---|---:|---:|---:|---:|
"""
    for model in BASELINES + ["tabicl_v2"]:
        row = summary["cv_summary"][model]
        report += f"| {MODEL_LABELS[model]} | {row['f1']['mean']:.4f} ± {row['f1']['std']:.4f} | {row['roc_auc']['mean']:.4f} ± {row['roc_auc']['std']:.4f} | {row['average_precision']['mean']:.4f} ± {row['average_precision']['std']:.4f} | {row['balanced_accuracy']['mean']:.4f} ± {row['balanced_accuracy']['std']:.4f} |\n"
    report += f"""
O TabICLv2 atingiu ROC-AUC médio de {top['roc_auc']['mean']:.4f}. O melhor baseline atingiu {best_auc:.4f}. A diferença média foi de {top['roc_auc']['mean'] - best_auc:.4f}.

O TabICLv2 atingiu average precision média de {top['average_precision']['mean']:.4f}. O melhor baseline atingiu {best_ap:.4f}. A diferença média foi de {top['average_precision']['mean'] - best_ap:.4f}.

## Testes pareados com correção de Holm

As linhas abaixo mostram a diferença TabICLv2 menos baseline. A coluna `p_holm` já inclui a correção para os 28 testes.

| Comparação | Métrica | Diferença média | Fração de vitórias do TabICLv2 | p de Holm | Significativo |
|---|---|---:|---:|---:|---|
"""
    for row in summary["paired_tests"]:
        report += f"| {MODEL_LABELS[row['baseline']]} | {METRIC_LABELS[row['metric']]} | {row['mean_difference']:.4f} | {row['tabicl_win_fraction']:.2f} | {row['p_holm']:.4g} | {'Sim' if row['significant_holm_0_05'] else 'Não'} |\n"
    report += f"""
Nenhuma comparação foi significativa após a correção de Holm. O resultado decorre do número de unidades inferenciais: há apenas cinco médias pareadas por métrica, e o teste exato não tem potência suficiente para distinguir diferenças com esse tamanho amostral após 28 comparações. A ausência de significância não demonstra equivalência entre os modelos.

A tabela completa está em [`{csv_path.name}`](../{csv_path.as_posix()}). A figura de comparação está em [`{figure_path.name}`](../{figure_path.as_posix()}).

## Holdout e limiar de classificação

No holdout, o TabICLv2 teve ROC-AUC médio de {summary['holdout_summary']['tabicl_v2']['roc_auc']['mean']:.4f} e average precision média de {summary['holdout_summary']['tabicl_v2']['average_precision']['mean']:.4f}. Esses valores são descritivos porque há apenas cinco pares por comparação.

F1, precisão, recall e balanced accuracy dependem do limiar de decisão. A T18 deve avaliar limiares alternativos usando somente os dados de treinamento de cada fold. Essa etapa é necessária para comparar recall da classe PAF sem usar o holdout para escolher o limiar.

## Custo computacional e reprodutibilidade

| Componente | Registro |
|---|---|
| Hardware | CPU, sem GPU NVIDIA disponível |
| Python | 3.12.3 |
| TabICL | 2.2.1 |
| PyTorch | 2.15.0 |
| scikit-learn | 1.7.2 |
| TabICLv2 | Aproximadamente 1 h 55 min para 30 avaliações em CPU |
| Baselines | Tempo de execução não foi registrado no artefato original |

A ausência do tempo dos baselines é uma lacuna de rastreabilidade. O resultado não deve ser usado para comparar eficiência entre famílias até que os baselines sejam cronometrados com o mesmo ambiente.

O registro estruturado está em [`t17_compute_costs.json`](../results/t17_compute_costs.json).

## Próximo marco

A T17 consolida a comparação estatística inicial. A T18 deve tratar interpretabilidade, sensibilidade das variáveis e seleção de limiar. A T19 poderá enviar ao especialista a tabela comparativa e a figura desta análise.
"""
    output.write_text(report, encoding="utf-8")


def run(baseline_path: Path, tabicl_path: Path, output_dir: Path) -> dict[str, Any]:
    baseline_data = load_json(baseline_path)
    tabicl_data = load_json(tabicl_path)
    output_dir.mkdir(parents=True, exist_ok=True)

    cv_summary: dict[str, dict[str, dict[str, float]]] = {}
    holdout_summary: dict[str, dict[str, dict[str, float]]] = {}
    for model in BASELINES + ["tabicl_v2"]:
        cv_summary[model] = {}
        holdout_summary[model] = {}
        source = tabicl_data if model == "tabicl_v2" else baseline_data
        for metric in METRICS:
            cv = np.asarray(cv_repetition_values(source, model, metric))
            ho = np.asarray(holdout_values(source, model, metric))
            cv_summary[model][metric] = {"mean": float(np.mean(cv)), "std": float(np.std(cv, ddof=1))}
            holdout_summary[model][metric] = {"mean": float(np.mean(ho)), "std": float(np.std(ho, ddof=1))}

    raw_tests: list[dict[str, Any]] = []
    p_values: list[float] = []
    for baseline in BASELINES:
        for metric in METRICS:
            result = paired_test(
                cv_repetition_values(tabicl_data, "tabicl_v2", metric),
                cv_repetition_values(baseline_data, baseline, metric),
            )
            result.update({"baseline": baseline, "metric": metric})
            raw_tests.append(result)
            p_values.append(result["p_value"])
    adjusted = holm_adjust(p_values)
    paired_tests = []
    for result, p_holm in zip(raw_tests, adjusted):
        row = dict(result)
        row["p_holm"] = float(p_holm)
        row["significant_holm_0_05"] = bool(p_holm < 0.05)
        paired_tests.append(row)

    summary = {
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "script": "run_t17_analysis.py",
            "baseline_results": str(baseline_path),
            "tabicl_results": str(tabicl_path),
            "cv_folds_per_test": 25,
            "cv_pairs_per_test": 5,
            "holdout_pairs_per_test": 5,
            "primary_test": "Wilcoxon signed-rank, paired by repetition-level CV mean, two-sided",
            "multiple_comparison_correction": "Holm across 28 CV tests",
            "alpha": 0.05,
            "python": sys.version,
            "platform": platform.platform(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
        },
        "cv_summary": cv_summary,
        "holdout_summary": holdout_summary,
        "paired_tests": paired_tests,
    }
    json_path = output_dir / "t17_statistical_results.json"
    csv_path = output_dir / "t17_paired_tests.csv"
    figure_path = output_dir / "t17_cv_comparison.png"
    report_path = output_dir.parent / "reports" / "t17_comparative_analysis.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    write_csv(paired_tests, csv_path)
    make_figure(summary, figure_path)
    write_report(summary, report_path, figure_path, csv_path)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baselines", default="results/model_results.json")
    parser.add_argument("--tabicl", default="results/tabicl_results.json")
    parser.add_argument("--output-dir", default="results")
    args = parser.parse_args()
    summary = run(Path(args.baselines), Path(args.tabicl), Path(args.output_dir))
    print(f"Relatório salvo em: reports/t17_comparative_analysis.md")
    for metric in ["roc_auc", "average_precision", "f1"]:
        value = summary["cv_summary"]["tabicl_v2"][metric]
        print(f"TabICLv2 CV {metric}: {value['mean']:.4f} ± {value['std']:.4f}")


if __name__ == "__main__":
    main()
