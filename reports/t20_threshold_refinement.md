# T20 — refinamento de limiar com prioridade à detecção

## Decisão adotada

A equipe adotou a prioridade à detecção de PAF com a razão de custos:

\[
C_{FN}:C_{FP}=5:1
\]

Um falso negativo, em que uma gravação PAF é classificada como NAF, recebe peso cinco. Um falso positivo recebe peso um. Essa é uma política operacional do projeto para priorizar a triagem de possíveis casos PAF. Ela não é uma recomendação clínica.

## Método sem vazamento

Foram avaliados Regressão Logística, KNN, SVC e Random Forest nas cinco sementes `101, 202, 303, 404, 505`. Cada semente usou holdout estratificado de 20%.

Para cada modelo, os scores out-of-fold foram produzidos somente no conjunto de treino usando `StratifiedKFold` com cinco folds. O limiar foi escolhido na grade de 0,05 a 0,95 para minimizar:

\[
C=5\times FN+1\times FP
\]

A função de custo foi calculada no treino out-of-fold. Depois, o modelo foi ajustado no treino completo e o limiar escolhido foi aplicado uma única vez ao holdout intocado.

## Resultado médio no holdout

| Modelo | Limiar médio 5:1 | Balanced accuracy | F1 | Precisão | Recall PAF |
|---|---:|---:|---:|---:|---:|
| Regressão Logística | 0,758 | 0,881 | 0,641 | 0,538 | 0,798 |
| KNN | 0,186 | 0,819 | 0,585 | 0,520 | 0,670 |
| SVC | 0,174 | 0,882 | 0,666 | 0,574 | 0,796 |
| Random Forest | 0,168 | 0,833 | 0,600 | 0,525 | 0,700 |

A política reduz o limiar médio dos modelos não lineares e aumenta a cobertura da classe PAF em relação ao limiar padrão de 0,50. No SVC, por exemplo, o recall médio passa de 0,604 no limiar padrão para 0,796 sob a política 5:1. A precisão média passa de 0,808 para 0,574.

A escolha 5:1 produz um compromisso diferente da política que maximiza F1. O limiar de máximo F1 do SVC foi aproximadamente 0,342 e gerou recall médio de 0,700 e F1 médio de 0,710. A política 5:1 usa aproximadamente 0,174, eleva o recall para 0,796 e reduz o F1 para 0,666.

## Interpretação

O modelo passa a atuar como uma ferramenta de priorização sensível. Mais gravações são encaminhadas para revisão porque a perda associada a deixar passar um caso PAF foi definida como maior que o custo de uma revisão adicional.

ROC-AUC e average precision não mudam com o limiar. Elas medem a ordenação dos scores. Balanced accuracy, F1, precisão e recall mudam porque dependem da decisão binária.

A política 5:1 deve ser preservada como análise de cenário. O valor não representa um custo monetário ou clínico medido. Caso o especialista ou o professor forneça uma função de custo diferente, o mesmo executor pode recalcular os limiares sem usar o holdout para seleção.

## Arquivos

- `run_t20_threshold_refinement.py`: executor reproduzível;
- `results/t20_threshold_refinement.json`: resultados estruturados, metadados e seleção out-of-fold;
- `results/t20_threshold_metrics.csv`: resultados por semente, modelo e política;
- `results/t20_threshold_comparison.png`: comparação visual de recall e F1.

![Efeito dos limiares](../results/t20_threshold_comparison.png)

## Relação com T19

A T19 continua aguardando o envio e o feedback do especialista. A decisão 5:1 foi adotada explicitamente pela equipe para permitir este refinamento interno. O feedback externo poderá confirmar essa prioridade ou propor outra razão de custos.
