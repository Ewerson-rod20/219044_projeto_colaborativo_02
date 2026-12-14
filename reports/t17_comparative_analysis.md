# T17 — Comparação estatística e custo computacional

O TabICLv2 apresentou os maiores valores médios de ROC-AUC e average precision na comparação com os quatro baselines. A comparação inferencial foi feita nas cinco médias de repetição, com teste de Wilcoxon pareado e correção de Holm para 28 comparações.

## Desenho da comparação

A unidade pareada foi a média dos cinco folds dentro de cada repetição e semente. Foram comparados TabICLv2, Regressão Logística, KNN, SVC e Random Forest nas sete métricas registradas na T15 e T16. Os 25 folds continuam disponíveis nos artefatos, mas não são tratados como observações independentes.

A hipótese bilateral testada em cada comparação foi igualdade de desempenho entre o TabICLv2 e o baseline. O ajuste de Holm foi aplicado conjuntamente às quatro comparações de baseline e às sete métricas. O limiar exploratório foi 0,05 após a correção.

## Médias na validação cruzada

| Modelo | F1 | ROC-AUC | Average precision | Balanced accuracy |
|---|---:|---:|---:|---:|
| Regressão Logística | 0.4753 ± 0.0074 | 0.9536 ± 0.0033 | 0.6956 ± 0.0115 | 0.8913 ± 0.0038 |
| KNN | 0.5415 ± 0.0048 | 0.8725 ± 0.0063 | 0.6211 ± 0.0161 | 0.6953 ± 0.0034 |
| SVC | 0.5358 ± 0.0161 | 0.9525 ± 0.0026 | 0.6933 ± 0.0144 | 0.8815 ± 0.0074 |
| Random Forest | 0.6086 ± 0.0110 | 0.9313 ± 0.0048 | 0.6612 ± 0.0136 | 0.7617 ± 0.0073 |
| TabICLv2 | 0.7402 ± 0.0110 | 0.9714 ± 0.0015 | 0.8232 ± 0.0063 | 0.8257 ± 0.0073 |

O TabICLv2 atingiu ROC-AUC médio de 0.9714. O melhor baseline atingiu 0.9536. A diferença média foi de 0.0178.

O TabICLv2 atingiu average precision média de 0.8232. O melhor baseline atingiu 0.6956. A diferença média foi de 0.1276.

## Testes pareados com correção de Holm

As linhas abaixo mostram a diferença TabICLv2 menos baseline. A coluna `p_holm` já inclui a correção para os 28 testes.

| Comparação | Métrica | Diferença média | Fração de vitórias do TabICLv2 | p de Holm | Significativo |
|---|---|---:|---:|---:|---|
| Regressão Logística | Acurácia | 0.0743 | 1.00 | 1 | Não |
| Regressão Logística | Balanced accuracy | -0.0656 | 0.00 | 1 | Não |
| Regressão Logística | Precisão | 0.5241 | 1.00 | 1 | Não |
| Regressão Logística | Recall | -0.2210 | 0.00 | 1 | Não |
| Regressão Logística | F1 | 0.2649 | 1.00 | 1 | Não |
| Regressão Logística | ROC-AUC | 0.0178 | 1.00 | 1 | Não |
| Regressão Logística | Average precision | 0.1276 | 1.00 | 1 | Não |
| KNN | Acurácia | 0.0102 | 1.00 | 1 | Não |
| KNN | Balanced accuracy | 0.1304 | 1.00 | 1 | Não |
| KNN | Precisão | -0.0265 | 0.00 | 1 | Não |
| KNN | Recall | 0.2640 | 1.00 | 1 | Não |
| KNN | F1 | 0.1987 | 1.00 | 1 | Não |
| KNN | ROC-AUC | 0.0989 | 1.00 | 1 | Não |
| KNN | Average precision | 0.2021 | 1.00 | 1 | Não |
| SVC | Acurácia | 0.0492 | 1.00 | 1 | Não |
| SVC | Balanced accuracy | -0.0558 | 0.00 | 1 | Não |
| SVC | Precisão | 0.4541 | 1.00 | 1 | Não |
| SVC | Recall | -0.1725 | 0.00 | 1 | Não |
| SVC | F1 | 0.2044 | 1.00 | 1 | Não |
| SVC | ROC-AUC | 0.0189 | 1.00 | 1 | Não |
| SVC | Average precision | 0.1299 | 1.00 | 1 | Não |
| Random Forest | Acurácia | 0.0114 | 1.00 | 1 | Não |
| Random Forest | Balanced accuracy | 0.0640 | 1.00 | 1 | Não |
| Random Forest | Precisão | 0.1418 | 1.00 | 1 | Não |
| Random Forest | Recall | 0.1225 | 1.00 | 1 | Não |
| Random Forest | F1 | 0.1316 | 1.00 | 1 | Não |
| Random Forest | ROC-AUC | 0.0401 | 1.00 | 1 | Não |
| Random Forest | Average precision | 0.1620 | 1.00 | 1 | Não |

Nenhuma comparação foi significativa após a correção de Holm. O resultado decorre do número de unidades inferenciais: há apenas cinco médias pareadas por métrica, e o teste exato não tem potência suficiente para distinguir diferenças com esse tamanho amostral após 28 comparações. A ausência de significância não demonstra equivalência entre os modelos.

A tabela completa está em [`t17_paired_tests.csv`](../results/t17_paired_tests.csv). A figura de comparação está em [`t17_cv_comparison.png`](../results/t17_cv_comparison.png).

## Holdout e limiar de classificação

No holdout, o TabICLv2 teve ROC-AUC médio de 0.9782 e average precision média de 0.8603. Esses valores são descritivos porque há apenas cinco pares por comparação.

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
