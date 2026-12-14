# T11 — Checkpoint 1 de validação do escopo

## Estado do checkpoint

O material do Checkpoint 1 está preparado para envio ao especialista internacional. O envio e o parecer ainda dependem da confirmação do canal de contato e do endosso do professor.

Este checkpoint deve validar a coerência do dataset, da pergunta de pesquisa e do protocolo antes da consolidação final do artigo.

## Dataset

O projeto usa o dataset **10,000 RR Interval Data (9500 NAF & 500 PAF)**, associado a gravações Holter de 24 horas.

| Item | Descrição |
|---|---|
| Unidade analítica | Uma gravação Holter por linha |
| Registros | 10.000 |
| NAF | 9.500 registros, classe 0 |
| PAF | 500 registros, classe 1 |
| Preditores | 10 estatísticas agregadas de intervalos RR |
| Desbalanceamento | 95% NAF e 5% PAF |
| Fonte | Figshare, DOI `10.6084/m9.figshare.28000112.v2` |

Os dez atributos são `rr_mean_ms`, `rr_std_ms`, `rr_min_ms`, `rr_q25_ms`, `rr_median_ms`, `rr_q75_ms`, `rr_max_ms`, `n_intervals`, `valid_fraction` e `noise_fraction`.

A auditoria encontrou 10.000 arquivos CSV válidos, sem valores ausentes, sem schema divergente e sem identificadores de gravação duplicados. A análise mantém a gravação como unidade de independência. Intervalos RR da mesma gravação não são distribuídos entre partições diferentes.

## Pergunta de pesquisa

> Modelos fundacionais para dados tabulares generalizam melhor do que modelos tradicionais otimizados na classificação de fibrilação atrial paroxística a partir de características agregadas de intervalos RR?

## Hipótese

> Modelos tradicionais otimizados podem apresentar desempenho competitivo ou superior aos modelos fundacionais porque a tabela possui apenas dez variáveis e forte desbalanceamento entre as classes.

## Protocolo experimental

O protocolo usa:

- holdout estratificado de 20%;
- `StratifiedKFold` com cinco folds no conjunto de treino;
- cinco sementes: `101, 202, 303, 404, 505`;
- Regressão Logística, KNN, SVC e Random Forest como baselines;
- TabICLv2 como modelo fundacional tabular aberto;
- ROC-AUC, average precision, F1, balanced accuracy, precisão e recall de PAF;
- comparação estatística pareada nas cinco médias por repetição;
- importância por permutação e análise de limiar sem uso do holdout para seleção.

A prioridade operacional adotada para a triagem é detectar PAF. A política de custo interna é `C_FN:C_FP=5:1`, em que um falso negativo recebe peso cinco e um falso positivo recebe peso um. Essa política ainda deve ser revisada pelo especialista.

## Perguntas para o especialista

1. O uso de estatísticas agregadas de intervalos RR por gravação é coerente com a pergunta clínica e fisiológica?
2. A pergunta de pesquisa diferencia adequadamente generalização preditiva de validade clínica?
3. O desbalanceamento de 95% NAF contra 5% PAF exige alguma métrica adicional ou uma estratégia de amostragem diferente?
4. `n_intervals` pode introduzir efeito de duração ou qualidade de aquisição que deva ser controlado?
5. `valid_fraction` e `noise_fraction` devem ser mantidos como preditores, analisados apenas como variáveis de qualidade ou avaliados em subgrupos?
6. A política `C_FN:C_FP=5:1` é compatível com uma aplicação de triagem? Qual relação seria mais adequada?
7. Há alguma restrição física plausível para as faixas de `rr_mean_ms`, `rr_std_ms`, `rr_min_ms`, `rr_max_ms` ou `n_intervals`?
8. O protocolo deve incluir análise temporal, subgrupos clínicos ou validação externa antes da redação do artigo?

## Mensagem sugerida em inglês

> Subject: Checkpoint 1 — validation of an RR-interval classification study
>
> Dear Professor,
>
> We are Group 02 from course 219044 and are preparing a study on classifying non-atrial-fibrillation recordings (NAF) versus paroxysmal atrial fibrillation recordings (PAF) using aggregated RR-interval statistics from Holter recordings.
>
> The dataset contains 10,000 recordings: 9,500 NAF and 500 PAF. Each recording is represented by one analytical row with ten features describing the level, dispersion, quantiles, extrema, number of valid intervals, and valid/noisy fractions. The split unit is the Holter recording, so intervals from the same recording are not distributed across training and test partitions.
>
> Our research question is whether tabular foundation models generalize better than optimized traditional models for this task. We use a stratified 20% holdout, five-fold stratified cross-validation on the training data, and five repeated seeds. We report ROC-AUC, average precision, F1, balanced accuracy, precision, and PAF recall. We also perform permutation importance and threshold analysis without selecting thresholds from the final holdouts.
>
> We would appreciate your assessment of the dataset representation, the research question, the validation design, the interpretation of `noise_fraction` and `n_intervals`, and the proposed cost ratio of 5:1 for false negatives versus false positives in a screening-oriented setting.
>
> Could you also indicate whether any physically plausible feature ranges, subgroup analyses, or temporal analyses should be added before the final paper is written?
>
> Best regards,
> Group 02 — Course 219044

## Evidências relacionadas

- [Proposta executiva](https://github.com/Ewerson-rod20/219044_projeto_colaborativo_02/blob/main/reports/proposta_executiva.md)
- [Auditoria do dataset](https://github.com/Ewerson-rod20/219044_projeto_colaborativo_02/blob/main/reports/dataset_audit.md)
- [Relatório comparativo da T17](https://github.com/Ewerson-rod20/219044_projeto_colaborativo_02/blob/main/reports/t17_comparative_analysis.md)
- [Confirmação final do SVC na T20](https://github.com/Ewerson-rod20/219044_projeto_colaborativo_02/blob/main/reports/t20_svc_confirmation.md)

## Próximo passo

Enviar esta mensagem ao especialista com cópia ou endosso do Prof. Leonardo. Após o retorno, registrar cada recomendação, sua decisão de incorporação e eventual experimento na T19 ou T20.
