# T20 — confirmação final do SVC com custo 5:1

## Decisão confirmada

O SVC foi confirmado como modelo candidato para a política de prioridade à detecção de PAF. A razão adotada foi:

\[
C_{FN}:C_{FP}=5:1
\]

O limiar foi escolhido separadamente em cada semente usando apenas previsões out-of-fold do treino. O holdout foi usado somente depois do ajuste final para calcular a matriz de confusão e o custo observado.

## Protocolo

- Modelo: SVC com kernel RBF, `C=2.0`, `probability=True` e `class_weight="balanced"`;
- sementes: `101, 202, 303, 404, 505`;
- divisão: holdout estratificado de 20%;
- seleção do limiar: `StratifiedKFold` com cinco folds no treino;
- objetivo: minimizar `5 × FN + FP` no treino out-of-fold;
- avaliação final: holdout intocado de cada semente.

## Resultados por semente

| Semente | Limiar | FP | FN | Custo 5:1 | Recall PAF | F1 | Balanced accuracy |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 101 | 0,19 | 55 | 20 | 155 | 0,800 | 0,681 | 0,886 |
| 202 | 0,16 | 68 | 18 | 158 | 0,820 | 0,656 | 0,892 |
| 303 | 0,17 | 64 | 21 | 169 | 0,790 | 0,650 | 0,878 |
| 404 | 0,19 | 49 | 24 | 169 | 0,760 | 0,676 | 0,867 |
| 505 | 0,16 | 61 | 19 | 156 | 0,810 | 0,669 | 0,889 |

Os valores acima são calculados no holdout, após a seleção do limiar no treino. A soma das cinco matrizes contém 9.203 verdadeiros negativos, 297 falsos positivos, 102 falsos negativos e 398 verdadeiros positivos.

## Médias e comparação com o limiar padrão

| Política | Limiar médio | Balanced accuracy | F1 | Precisão | Recall PAF | Custo médio 5:1 |
|---|---:|---:|---:|---:|---:|---:|
| SVC, limiar 5:1 | 0,174 ± 0,015 | 0,882 | 0,666 | 0,574 | 0,796 | 161,4 |
| SVC, limiar fixo 0,50 | 0,500 | 0,798 | 0,690 | 0,808 | 0,604 | 212,6 |

O limiar 5:1 reduz o custo médio observado de 212,6 para 161,4. A redução é de aproximadamente 24%. O recall médio de PAF aumenta de 0,604 para 0,796. A precisão diminui de 0,808 para 0,574, porque mais gravações NAF são encaminhadas como possíveis PAF.

## Regra operacional registrada

Para a análise interna do projeto, usar o SVC com limiar escolhido por `5 × FN + FP` no conjunto de treino. O valor médio observado foi `0,174`, mas a regra correta é selecionar o limiar dentro de cada conjunto de treino, e não fixar automaticamente 0,174 em qualquer amostra futura.

Essa política prioriza a sensibilidade da triagem. Ela não constitui regra clínica nem validação externa. A T19 continua responsável por solicitar a revisão do especialista internacional.

![Custo por semente](../results/t20_svc_confirmation_cost.png)

## Artefatos

- `run_t20_svc_confirmation.py`: executor da confirmação;
- `results/t20_svc_confirmation.json`: resultados estruturados por semente;
- `results/t20_svc_confirmation.csv`: matriz compacta para análise;
- `results/t20_svc_confirmation_cost.png`: custo observado por semente.
