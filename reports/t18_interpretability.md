# T18 — interpretabilidade e sensibilidade dos atributos

## Conclusão

Os atributos derivados do nível e da dispersão dos intervalos RR concentram a informação usada pelos modelos. A Regressão Logística atribuiu maior importância a `rr_mean_ms` e `rr_std_ms`. O Random Forest priorizou `rr_max_ms` e `rr_std_ms`. `noise_fraction` ocupou a 9ª posição entre os 10 atributos nos dois modelos, com queda média pequena de ROC-AUC.

A análise foi feita no holdout estratificado da semente 101. Ela é exploratória e usa uma única divisão dos dados. Não houve seleção de modelo, atributo ou limiar a partir da importância calculada.

## Método

O código leu o dataset pelo leitor do repositório e reproduziu a divisão usada nos baselines: 80% para treino e 20% para avaliação, com estratificação por classe e `random_state=101`. Foram ajustados dois modelos:

- Regressão Logística com padronização, `class_weight="balanced"` e `max_iter=2000`;
- Random Forest com 300 árvores, `class_weight="balanced"` e semente 101.

A sensibilidade foi medida por importância por permutação. Cada atributo foi permutado cinco vezes no conjunto de avaliação. A importância é a queda de ROC-AUC em relação às observações não permutadas. O desvio-padrão e a fração de permutações com queda positiva também foram registrados.

O TabICLv2 não foi incluído nesta execução. A primeira versão tentou avaliar três modelos, mas as predições repetidas do TabICLv2 em CPU tornaram a análise impraticável. O modelo continua documentado e avaliado nas T16 e T17. A T18, nesta versão, cobre os dois baselines complementares: um modelo linear e um modelo não linear baseado em árvores.

## Desempenho no holdout

| Modelo | ROC-AUC | Average precision | Balanced accuracy | F1 |
|---|---:|---:|---:|---:|
| Regressão Logística | 0,9633 | 0,7020 | 0,8989 | 0,4890 |
| Random Forest | 0,9588 | 0,7126 | 0,6987 | 0,5517 |

As métricas de ROC-AUC e average precision foram calculadas a partir das probabilidades. Balanced accuracy e F1 usaram o limiar fixo de 0,5 apenas para descrição do holdout.

## Importância por permutação

| Atributo | Regressão Logística | Posição | Random Forest | Posição |
|---|---:|---:|---:|---:|
| `rr_mean_ms` | 0,4455 ± 0,0247 | 1 | 0,0530 ± 0,0036 | 3 |
| `rr_std_ms` | 0,3090 ± 0,0207 | 2 | 0,0957 ± 0,0104 | 2 |
| `rr_median_ms` | 0,1521 ± 0,0062 | 3 | 0,0145 ± 0,0058 | 7 |
| `rr_q25_ms` | 0,1468 ± 0,0077 | 4 | 0,0310 ± 0,0040 | 5 |
| `rr_q75_ms` | 0,1226 ± 0,0097 | 5 | 0,0297 ± 0,0040 | 6 |
| `rr_max_ms` | 0,0529 ± 0,0026 | 6 | 0,0992 ± 0,0118 | 1 |
| `rr_min_ms` | 0,0053 ± 0,0047 | 7 | 0,0131 ± 0,0064 | 8 |
| `valid_fraction` | 0,0025 ± 0,0023 | 8 | 0,0064 ± 0,0029 | 10 |
| `noise_fraction` | 0,0025 ± 0,0023 | 9 | 0,0073 ± 0,0023 | 9 |
| `n_intervals` | 0,0007 ± 0,0005 | 10 | 0,0357 ± 0,0073 | 4 |

Os números são queda média de ROC-AUC e desvio-padrão entre cinco permutações. A ordem dos atributos varia entre os modelos, mas os quatro atributos de maior interesse são medidas de nível, dispersão ou extremos dos intervalos RR: `rr_mean_ms`, `rr_std_ms`, `rr_max_ms` e `rr_q25_ms`/`rr_q75_ms`.

A pequena importância de `noise_fraction` indica que essa variável adiciona pouca informação marginal nesta divisão. A conclusão é descritiva. A correlação entre estatísticas RR também pode reduzir a importância individual de atributos redundantes, porque outro atributo pode preservar parte da mesma informação depois da permutação.

![Importância por permutação](../results/t18_permutation_importance.png)

## Reprodutibilidade e arquivos

Execução usada:

```bash
python3 run_t18_interpretability.py \
  --data data/data.csv \
  --output results/t18_interpretability.json \
  --figure results/t18_permutation_importance.png \
  --seed 101 \
  --repeats 5
```

Artefatos gerados:

- `run_t18_interpretability.py`: executor reproduzível;
- `results/t18_interpretability.json`: resultados estruturados e metadados;
- `results/t18_permutation_importance.csv`: tabela longa de importâncias;
- `results/t18_permutation_importance.png`: figura comparativa.

Uma extensão posterior pode repetir a análise nas cinco sementes e usar uma estratégia de predição reduzida para o TabICLv2. Essa extensão não foi usada para produzir a conclusão desta T18.
