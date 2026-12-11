# T16 — Avaliação de um modelo fundacional tabular

A T16 foi concluída com o TabICLv2, um modelo fundacional tabular aberto e compatível com a API do scikit-learn. O TabPFN foi testado primeiro, mas a execução local exigiu aceite de licença e retornou erro 403 no fluxo da Prior Labs. O grupo adotou o TabICLv2 como alternativa prevista no plano experimental, sem alterar os dados nem os splits.

## Modelo e ambiente

O TabICL é um modelo fundacional para classificação e regressão que realiza aprendizado *in-context* com um checkpoint pré-treinado. O projeto oficial informa instalação via `pip install tabicl`, compatibilidade com `fit`, `predict` e `predict_proba`, execução em CPU e download automático do checkpoint na primeira utilização [1] [2].

A execução usou o checkpoint padrão `tabicl-classifier-v2-20260212.ckpt`, versão TabICLv2. O checkpoint foi baixado do Hugging Face durante o primeiro teste e permaneceu em cache local. O ambiente foi Python 3.12.3, TabICL 2.2.1, PyTorch 2.15.0, scikit-learn 1.7.2 e CPU, sem GPU NVIDIA disponível.

O código foi executado com `n_estimators=8`, `batch_size=4`, `random_state=0`, `device=cpu` e sem fine-tuning. O uso foi zero-shot/in-context: o conjunto de treino de cada split foi fornecido ao modelo e as probabilidades foram obtidas no conjunto de avaliação correspondente.

## Protocolo de avaliação

O protocolo foi mantido igual ao usado em `run_models.py`:

- uma linha por gravação Holter;
- holdout estratificado de 20% para cada uma das cinco sementes `101, 202, 303, 404, 505`;
- `StratifiedKFold` com cinco folds no conjunto de treino;
- ajuste independente em cada fold, sem usar o holdout durante a validação cruzada;
- métricas: acurácia, *balanced accuracy*, precisão, recall, F1, ROC-AUC e average precision;
- resultados agregados como média e desvio-padrão entre as cinco repetições.

O executor reproduzível está em [`run_tabicl.py`](../run_tabicl.py). A dependência opcional está em [`requirements-t16.txt`](../requirements-t16.txt). Os resultados detalhados estão em [`results/tabicl_results.json`](../results/tabicl_results.json).

Para reproduzir a execução:

```bash
python -m pip install -r requirements.txt
python -m pip install -r requirements-t16.txt
python read_data.py --zip data/raw/rri_data.zip
python run_tabicl.py --data data/data.csv --output results/tabicl_results.json --device cpu
```

## Resultados

| Modelo | CV F1 | CV ROC-AUC | CV AP | Holdout F1 | Holdout ROC-AUC | Holdout AP |
|---|---:|---:|---:|---:|---:|---:|
| Regressão Logística | 0,4753 ± 0,0074 | 0,9536 ± 0,0033 | 0,6956 ± 0,0115 | 0,4751 ± 0,0110 | 0,9565 ± 0,0120 | 0,7106 ± 0,0266 |
| KNN | 0,5415 ± 0,0048 | 0,8725 ± 0,0063 | 0,6211 ± 0,0161 | 0,5795 ± 0,0192 | 0,8892 ± 0,0073 | 0,6482 ± 0,0227 |
| SVC | 0,5358 ± 0,0161 | 0,9525 ± 0,0026 | 0,6933 ± 0,0144 | 0,5563 ± 0,0175 | 0,9660 ± 0,0045 | 0,7508 ± 0,0330 |
| Random Forest | 0,6086 ± 0,0110 | 0,9313 ± 0,0048 | 0,6612 ± 0,0136 | 0,6296 ± 0,0198 | 0,9544 ± 0,0038 | 0,6948 ± 0,0226 |
| **TabICLv2** | **0,7402 ± 0,0110** | **0,9714 ± 0,0015** | **0,8232 ± 0,0063** | **0,7806 ± 0,0281** | **0,9782 ± 0,0040** | **0,8603 ± 0,0153** |

O TabICLv2 obteve os maiores valores de ROC-AUC e average precision tanto na validação cruzada quanto no holdout. Em relação ao melhor baseline em ROC-AUC, a diferença foi de 0,0178 na CV e de 0,0122 no holdout. Em relação ao melhor baseline em average precision, a diferença foi de 0,1276 na CV e de 0,1095 no holdout.

O F1 e o recall dependem do limiar de classificação. Com o limiar padrão de 0,5, o TabICLv2 apresentou F1 superior aos baselines, mas recall menor que a Regressão Logística. A decisão final sobre o modelo não deve usar acurácia ou uma única métrica. A análise comparativa da T17 deve considerar o pareamento entre os mesmos folds e uma avaliação de limiar voltada à classe PAF.

## Limitações e próximos passos

A execução foi feita em CPU e demorou aproximadamente 1 hora e 55 minutos para completar as 30 avaliações do protocolo. Não foi realizado fine-tuning. O resultado mede o comportamento do checkpoint pré-treinado no conjunto agregado de dez atributos, não desempenho clínico.

A T16 deixa de estar bloqueada. A T17 deve consolidar os resultados dos baselines e do TabICLv2, registrar custos computacionais e aplicar comparação estatística pareada. A T18 deve avaliar importância de atributos e sensibilidade ao limiar de decisão, com interpretação associativa e não causal.

## Referências

[1]: https://github.com/soda-inria/tabicl "Soda-Inria — repositório oficial do TabICL"
[2]: https://tabicl.readthedocs.io/ "TabICL — documentação oficial do TabICLv2"
