# T19 — Checkpoint 2 de validação preliminar

## Estado do checkpoint

O pacote técnico está preparado para envio ao especialista internacional. O envio e o recebimento de feedback ainda dependem da identificação do canal ou endereço do especialista nesta sessão.

O objetivo do checkpoint é verificar se os padrões encontrados nos atributos de intervalos RR são coerentes com a interpretação física e clínica esperada para a distinção entre NAF e PAF. O pacote não solicita aprovação estatística definitiva. Ele solicita uma revisão técnica dos padrões, das limitações e das próximas análises.

## Resumo dos resultados

A validação cruzada estratificada foi feita em cinco repetições. Cada repetição usou cinco folds. A unidade é a gravação Holter. O conjunto contém 9.500 registros NAF e 500 registros PAF.

| Modelo | F1 | ROC-AUC | Average precision | Balanced accuracy |
|---|---:|---:|---:|---:|
| Regressão Logística | 0,4753 ± 0,0074 | 0,9536 ± 0,0033 | 0,6956 ± 0,0115 | 0,8913 ± 0,0038 |
| KNN | 0,5415 ± 0,0048 | 0,8725 ± 0,0063 | 0,6211 ± 0,0161 | 0,6953 ± 0,0034 |
| SVC | 0,5358 ± 0,0161 | 0,9525 ± 0,0026 | 0,6933 ± 0,0144 | 0,8815 ± 0,0074 |
| Random Forest | 0,6086 ± 0,0110 | 0,9313 ± 0,0048 | 0,6612 ± 0,0136 | 0,7617 ± 0,0073 |
| TabICLv2 | 0,7402 ± 0,0110 | 0,9714 ± 0,0015 | 0,8232 ± 0,0063 | 0,8257 ± 0,0073 |

O TabICLv2 teve a maior média de ROC-AUC, average precision e F1. A Regressão Logística teve a maior balanced accuracy média. Essa diferença ocorre porque as métricas dependentes de limiar usam a decisão em 0,5, enquanto ROC-AUC e average precision usam as probabilidades ordenadas.

A comparação estatística da T17 usou cinco médias pareadas por métrica e correção de Holm para 28 comparações. Nenhum teste foi significativo após a correção. O resultado é apresentado como evidência preliminar, não como equivalência entre os modelos.

## Padrões de interpretabilidade

A T18 usou importância por permutação no holdout estratificado da semente 101. Os dois modelos analisados foram Regressão Logística e Random Forest.

- Na Regressão Logística, `rr_mean_ms` e `rr_std_ms` foram os dois atributos mais importantes.
- No Random Forest, `rr_max_ms` e `rr_std_ms` foram os dois atributos mais importantes.
- `noise_fraction` ficou em 9º lugar entre 10 atributos nos dois modelos.
- As estatísticas de nível, dispersão e extremos dos intervalos RR concentraram a maior parte da perda de ROC-AUC após permutação.

A análise de permutação é descritiva. A correlação entre estatísticas RR pode fazer com que atributos redundantes compartilhem a informação e pareçam menos importantes quando avaliados individualmente.

## Perguntas para a revisão técnica

1. A maior importância de medidas de nível e dispersão dos intervalos RR é compatível com a fisiologia esperada para a distinção entre NAF e PAF?
2. A baixa importância de `noise_fraction` e `valid_fraction` é plausível para este conjunto ou pode indicar que os atributos de qualidade foram pouco informativos?
3. O uso de `n_intervals` como atributo preditivo pode introduzir efeito de duração, qualidade de aquisição ou protocolo de gravação que deve ser controlado?
4. A diferença entre ROC-AUC/AP e as métricas no limiar 0,5 exige uma análise específica de limiar para priorizar recall de PAF?
5. Quais faixas ou transformações dos atributos RR seriam fisicamente plausíveis para uma análise de sensibilidade adicional?
6. Há algum atributo que deva ser removido, agrupado ou interpretado em conjunto por representar a mesma propriedade fisiológica?

## Figuras enviadas no pacote

### Comparação de métricas na validação cruzada

![Comparação de métricas](../results/t19_metric_comparison.png)

### Comparação pareada da T17

![Comparação pareada](../results/t17_cv_comparison.png)

### Importância por permutação da T18

![Importância por permutação](../results/t18_permutation_importance.png)

## Mensagem sugerida ao especialista

> Dear colleague,
>
> We are sharing a preliminary validation package for a binary classification study of NAF versus PAF using ten features derived from aggregated RR-interval statistics in 10,000 Holter recordings. The dataset contains 9,500 NAF and 500 PAF recordings.
>
> We evaluated four classical baselines and TabICLv2 using five repeated stratified evaluations with five cross-validation folds per repetition. TabICLv2 reached the highest mean ROC-AUC (0.9714), average precision (0.8232), and F1 (0.7402). The statistical comparison remains preliminary because only five repetition-level paired units were available, and no comparison remained significant after Holm correction.
>
> Permutation analysis on one stratified holdout showed that RR-level, dispersion, and extreme-value statistics were more influential than `noise_fraction` and `valid_fraction`. We would appreciate your assessment of whether these patterns are physically and technically coherent, whether `n_intervals` may introduce an acquisition-duration effect, and which attribute ranges or transformations should be tested in the next sensitivity analysis.
>
> Best regards,
> Group 02 — Course 219044

## Arquivos do pacote

- `results/t19_metric_comparison.csv`: tabela longa com média e desvio-padrão das quatro métricas de CV;
- `results/t19_metric_comparison.png`: figura comparativa consolidada;
- `results/t17_cv_comparison.png`: figura da comparação entre modelos da T17;
- `results/t18_permutation_importance.png`: figura da sensibilidade por permutação da T18;
- `reports/t17_comparative_analysis.md`: relatório estatístico completo;
- `reports/t18_interpretability.md`: relatório de interpretabilidade completo.

## Próximo passo após o feedback

Registrar as respostas do especialista em um relatório de checkpoint. Cada recomendação deve ser classificada como: alteração de atributo, nova faixa de sensibilidade, ajuste de limiar, análise de subgrupo ou nenhuma alteração. As mudanças aprovadas serão executadas na T20.
