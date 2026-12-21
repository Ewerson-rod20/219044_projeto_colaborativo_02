# T15 — Baselines tabulares completos

## Protocolo

Dataset: **10,000 RR Interval Data (9500 NAF & 500 PAF)**, 10000 registros, 10 atributos.

A seleção de hiperparâmetros foi feita por `GridSearchCV` em três folds internos, exclusivamente dentro de cada fold externo. A avaliação externa usou cinco folds estratificados. O holdout estratificado de 20% permaneceu intocado até o ajuste final de cada repetição. A métrica de seleção foi average precision, adequada ao desbalanceamento 95/5.

Sementes: `[101, 202, 303, 404, 505]`.

## Disponibilidade de modelos

| Modelo | Disponível |
|---|---|
| logistic_regression | Sim |
| knn | Sim |
| svc | Sim |
| random_forest | Sim |
| hist_gradient_boosting | Sim |
| mlp | Sim |
| catboost | Não instalado |
| lightgbm | Não instalado |
| xgboost | Não instalado |

## Resultados agregados

| Modelo | Avaliação | ROC-AUC | AP | F1 | Balanced accuracy | Recall | Tempo de ajuste final (s) |
|---|---|---:|---:|---:|---:|---:|---:|
| hist_gradient_boosting | outer_cv | 0.9421 ± 0.0149 | 0.7115 ± 0.0434 | 0.6369 ± 0.0538 | 0.7576 ± 0.0301 | 0.5210 ± 0.0599 | 2.70 |
| hist_gradient_boosting | holdout | 0.9550 ± 0.0049 | 0.7540 ± 0.0197 | 0.6624 ± 0.0303 | 0.7739 ± 0.0175 | 0.5540 ± 0.0351 | 2.81 |
| knn | outer_cv | 0.8949 ± 0.0190 | 0.6398 ± 0.0467 | 0.5049 ± 0.0449 | 0.6758 ± 0.0206 | 0.3540 ± 0.0411 | 0.48 |
| knn | holdout | 0.9173 ± 0.0132 | 0.6642 ± 0.0121 | 0.5455 ± 0.0248 | 0.6966 ± 0.0155 | 0.3960 ± 0.0321 | 0.65 |
| logistic_regression | outer_cv | 0.9538 ± 0.0132 | 0.6934 ± 0.0542 | 0.4765 ± 0.0213 | 0.8922 ± 0.0159 | 0.8800 ± 0.0317 | 0.37 |
| logistic_regression | holdout | 0.9565 ± 0.0120 | 0.7106 ± 0.0266 | 0.4751 ± 0.0110 | 0.8994 ± 0.0105 | 0.8980 ± 0.0249 | 0.41 |
| mlp | outer_cv | 0.9260 ± 0.0307 | 0.6705 ± 0.0756 | 0.5742 ± 0.0817 | 0.7194 ± 0.0453 | 0.4435 ± 0.0911 | 5.48 |
| mlp | holdout | 0.9481 ± 0.0190 | 0.7145 ± 0.0606 | 0.6162 ± 0.0749 | 0.7489 ± 0.0489 | 0.5040 ± 0.1001 | 6.89 |
| random_forest | outer_cv | 0.9307 ± 0.0155 | 0.6570 ± 0.0467 | 0.6083 ± 0.0504 | 0.7656 ± 0.0303 | 0.5440 ± 0.0607 | 3.45 |
| random_forest | holdout | 0.9547 ± 0.0034 | 0.6924 ± 0.0231 | 0.6347 ± 0.0209 | 0.7746 ± 0.0163 | 0.5600 ± 0.0339 | 3.74 |
| svc | outer_cv | 0.9525 ± 0.0124 | 0.6889 ± 0.0425 | 0.5358 ± 0.0268 | 0.8845 ± 0.0172 | 0.8370 ± 0.0338 | 24.13 |
| svc | holdout | 0.9639 ± 0.0060 | 0.7396 ± 0.0255 | 0.5544 ± 0.0153 | 0.8998 ± 0.0135 | 0.8660 ± 0.0305 | 37.74 |

## Limitações e pendências

Modelos opcionais como CatBoost, LightGBM e XGBoost foram detectados sem instalação neste ambiente e, por isso, foram registrados como indisponíveis sem instalar dependências adicionais automaticamente. O holdout não foi usado para seleção. Os custos registrados são relativos à execução deste ambiente e não constituem benchmark universal.

## Artefatos

- `results/t15_baseline_results.json` — resultados detalhados, parâmetros e custos.
- `results/t15_baseline_metrics.csv` — métricas em formato tabular.
- Este relatório.
