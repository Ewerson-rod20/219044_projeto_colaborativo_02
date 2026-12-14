# T20 — refinamento interno de limiar e decisão

## Estado da tarefa

Foi executado um refinamento interno antes do feedback do especialista da T19. O experimento testa limiares de decisão sem vazamento de informação. Ele não substitui o refinamento final que poderá ser solicitado pelo especialista.

## Método

Foram avaliados os quatro baselines do protocolo original: Regressão Logística, KNN, SVC e Random Forest. A análise repetiu as cinco sementes `101, 202, 303, 404, 505`, com holdout estratificado de 20% em cada semente.

Para cada semente e modelo, o limiar foi selecionado em uma grade de 0,05 a 0,95. A seleção usou apenas previsões out-of-fold produzidas no conjunto de treino por `StratifiedKFold` com cinco folds. O modelo final foi então ajustado em todo o conjunto de treino e avaliado uma única vez no holdout intocado.

Foram comparadas três políticas:

- `fixed_0.50`: limiar padrão usado nos resultados anteriores;
- `train_oof_max_f1`: limiar que maximiza F1 nas previsões out-of-fold do treino;
- `train_oof_max_balanced_accuracy`: limiar que maximiza balanced accuracy nas previsões out-of-fold do treino.

ROC-AUC e average precision não mudam com o limiar. As métricas afetadas pela decisão são balanced accuracy, F1, precisão e recall de PAF.

## Resultado médio nos cinco holdouts

| Modelo | Política | Limiar médio | Balanced accuracy | F1 | Precisão | Recall PAF |
|---|---|---:|---:|---:|---:|---:|
| Regressão Logística | Fixo 0,50 | 0,500 | 0,899 | 0,475 | 0,323 | 0,898 |
| Regressão Logística | OOF máximo F1 | 0,902 | 0,811 | 0,672 | 0,714 | 0,636 |
| Regressão Logística | OOF máxima balanced accuracy | 0,532 | 0,899 | 0,497 | 0,346 | 0,888 |
| KNN | Fixo 0,50 | 0,500 | 0,716 | 0,580 | 0,870 | 0,436 |
| KNN | OOF máximo F1 | 0,288 | 0,767 | 0,608 | 0,684 | 0,548 |
| KNN | OOF máxima balanced accuracy | 0,084 | 0,839 | 0,418 | 0,290 | 0,786 |
| SVC | Fixo 0,50 | 0,500 | 0,798 | 0,690 | 0,808 | 0,604 |
| SVC | OOF máximo F1 | 0,342 | 0,843 | 0,710 | 0,723 | 0,700 |
| SVC | OOF máxima balanced accuracy | 0,062 | 0,902 | 0,504 | 0,352 | 0,892 |
| Random Forest | Fixo 0,50 | 0,500 | 0,703 | 0,558 | 0,880 | 0,410 |
| Random Forest | OOF máximo F1 | 0,278 | 0,789 | 0,631 | 0,676 | 0,594 |
| Random Forest | OOF máxima balanced accuracy | 0,052 | 0,888 | 0,419 | 0,273 | 0,904 |

## Interpretação operacional

A escolha do limiar muda a finalidade do classificador sem mudar sua capacidade de ordenar os casos. Para o SVC, o limiar selecionado por F1 aumentou o F1 médio de 0,690 para 0,710, o recall de PAF de 0,604 para 0,700 e manteve a precisão média em 0,723.

Os limiares que maximizam balanced accuracy ficaram muito baixos no KNN, SVC e Random Forest. Eles aumentaram o recall, mas reduziram F1 e precisão. Esse comportamento mostra o custo de priorizar a detecção da classe PAF em uma base com 5% de positivos.

A Regressão Logística já apresentou recall alto no limiar 0,5. A política de máximo F1 elevou o F1 e a precisão, mas reduziu o recall. A escolha entre esses pontos deve ser orientada pelo objetivo clínico ou operacional definido com o especialista.

O SVC com limiar selecionado por F1 é um candidato interno para a próxima comparação, mas não foi declarado modelo final. A decisão final depende da função de custo do projeto e do feedback da T19.

## Arquivos

- `run_t20_threshold_refinement.py`: executor reproduzível;
- `results/t20_threshold_refinement.json`: resultados estruturados e metadados;
- `results/t20_threshold_metrics.csv`: tabela longa por semente, modelo e política;
- `results/t20_threshold_comparison.png`: figura de recall e F1 no holdout.

![Efeito dos limiares](../results/t20_threshold_comparison.png)

## Limitações e próximo passo

Este é um refinamento interno. Ainda não há feedback do especialista internacional sobre o custo relativo de falsos negativos e falsos positivos. Por isso, não foi fixado um limiar definitivo nem alterado o modelo oficial das T17/T18.

Depois do feedback da T19, a equipe deve escolher a política de limiar com base em uma prioridade explícita: maximizar recall de PAF, maximizar F1 ou equilibrar recall e especificidade. A política escolhida deve ser registrada antes da avaliação final e aplicada sem recalibrar o holdout.
