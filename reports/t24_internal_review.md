# T24 — Revisão interna do manuscrito e padronização

## Resultado da revisão

A revisão interna encontrou consistência nos números centrais entre T21, T22 e T23, e confirmou a presença dos relatórios, tabelas estruturadas e figuras citados. A T24 permanece **em andamento** porque o manuscrito ainda depende da confirmação dos autores, da ordem de autoria, das contribuições CRediT e da revisão final pela equipe.

## Checklist científico

| Item | Resultado | Evidência |
|---|---|---|
| Dataset e distribuição das classes | Consistente | 10.000 gravações; 9.500 NAF e 500 PAF |
| Unidade de independência | Consistente | Uma gravação Holter por linha; separação antes da avaliação |
| Protocolo | Consistente | Holdout estratificado de 20%, cinco folds e cinco sementes |
| Modelos | Consistente | Logistic Regression, KNN, SVC, Random Forest e TabICLv2 |
| Métricas principais | Consistente | ROC-AUC, average precision, F1, balanced accuracy, precisão e recall PAF |
| Inferência estatística | Consistente | Cinco médias pareadas, Wilcoxon bilateral e Holm para 28 comparações |
| Interpretabilidade | Consistente | Permutação no holdout da semente 101 para dois baselines |
| Política de custo | Consistente | `C_FN:C_FP=5:1`, com seleção out-of-fold no treino |
| Resultado TabICLv2 | Consistente | CV ROC-AUC 0,9714; CV AP 0,8232; holdout ROC-AUC 0,9782; holdout AP 0,8603 |
| Resultado SVC | Consistente | Recall PAF 0,796; custo 161,4 contra 212,6 no limiar 0,50 |

## Checklist editorial

- O abstract da T23 contém **232 palavras**, abaixo do limite de 250 palavras indicado pelo periódico-alvo.
- O documento contém sete keywords em inglês, dentro do limite de 1–7 palavras-chave.
- O documento contém cinco highlights, e cada highlight tem menos de 85 caracteres.
- As três figuras referenciadas estão presentes: comparação de validação cruzada, importância por permutação e custo do SVC.
- Os relatórios e tabelas estruturadas citados na T21 estão presentes no repositório.
- A T22 contém referências externas numeradas e uma seção de referências correspondente.
- A T21 contém referências internas para dataset audit, T16, T17, T18 e T20.
- A T23 usa os resultados da T21 e mantém a distinção entre evidência descritiva e significância após correção de Holm.

## Padronizações aplicadas na revisão

A terminologia foi mantida em inglês no material destinado ao manuscrito. Os nomes dos modelos foram padronizados como `Logistic Regression`, `KNN`, `SVC`, `Random Forest` e `TabICLv2`. A variável-alvo positiva é chamada de `PAF`, e a classe negativa é chamada de `NAF`.

Os valores de custo são descritos como observados no conjunto de holdouts agregados. O limiar médio `0.174` é apresentado como resumo dos cinco ajustes, e não como valor fixo para uma amostra futura. Essa distinção permanece consistente na metodologia, nos resultados e na discussão.

As conclusões não apresentam o desempenho como validação clínica. A discussão registra a ausência de validação externa, o uso de uma única fonte de dados, a análise de importância em uma única semente e a baixa potência inferencial com cinco repetições.

## Pendências que impedem a conclusão da T24

1. Substituir os dez placeholders do CRediT pelos nomes reais e pelas contribuições confirmadas.
2. Confirmar a ordem de autoria, o autor correspondente e as afiliações.
3. Fazer a leitura final do inglês pela equipe e aprovar o título, o abstract e as conclusões.
4. Confirmar as declarações de disponibilidade de dados, financiamento, conflitos de interesse e uso de ferramentas de IA.
5. Incorporar eventuais mudanças decorrentes da aprovação docente da T12 e do feedback externo da T19.
6. Converter o conjunto de seções em um manuscrito editável único antes da submissão.

## Critério para concluir a T24

A T24 poderá ser marcada como **Concluída** após a confirmação dos autores e das declarações editoriais, a revisão final do inglês e a incorporação das correções aprovadas pela equipe. A revisão de conteúdo e de artefatos já foi executada; as pendências restantes são de autoria, conformidade e decisão editorial interna.

## Arquivos auditados

- `reports/t21_methodology_results.md`
- `reports/t22_introduction_literature_rq.md`
- `reports/t23_discussion_conclusions_abstract_credit.md`
- `reports/t16_tabicl.md`
- `reports/t17_comparative_analysis.md`
- `reports/t18_interpretability.md`
- `reports/t20_svc_confirmation.md`
- `results/t17_cv_comparison.png`
- `results/t18_permutation_importance.png`
- `results/t20_svc_confirmation_cost.png`
