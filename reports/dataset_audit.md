# Auditoria técnica do dataset

**Dataset:** 10,000 RR Interval Data (9500 NAF & 500 PAF)
**Fonte:** Figshare, DOI `10.6084/m9.figshare.28000112.v2`
**Data da auditoria:** 11 de dezembro de 2026
**Arquivo analisado:** `data/raw/rri_data.zip`
**Tabela derivada:** `data/data.csv`

A auditoria confirmou que o ZIP contém 10.000 arquivos CSV válidos. Todos os arquivos apresentam as colunas `rr_interval` e `label`. A tabela derivada contém uma linha por gravação Holter, sem valores ausentes ou identificadores duplicados.

## 1. Estrutura e proveniência

| Item | Resultado |
|---|---:|
| Arquivos CSV no ZIP | 10.000 |
| Arquivos NAF | 9.500 |
| Arquivos PAF | 500 |
| Arquivos com schema diferente | 0 |
| Arquivos com erro de leitura | 0 |
| Colunas no arquivo bruto | `rr_interval`, `label` |
| Tamanho do ZIP | 873.495.066 bytes |
| MD5 do ZIP | `76974e26ea95c2a013aae9409e36e272` |

O arquivo bruto está armazenado no GitHub usando Git LFS. A tabela derivada não é versionada e é gerada pelo comando `python read_data.py`.

## 2. Tabela analítica

A tabela derivada possui 10.000 linhas e 12 colunas. São 10 variáveis preditoras, um identificador de gravação e o alvo.

| Grupo | Variáveis |
|---|---|
| Identificador | `record_id` |
| Preditoras | `rr_mean_ms`, `rr_std_ms`, `rr_min_ms`, `rr_q25_ms`, `rr_median_ms`, `rr_q75_ms`, `rr_max_ms`, `n_intervals`, `valid_fraction`, `noise_fraction` |
| Alvo | `label` |

Tipos observados:

- `record_id`: texto;
- sete estatísticas RR: ponto flutuante;
- `n_intervals`: inteiro;
- `valid_fraction` e `noise_fraction`: ponto flutuante;
- `label`: inteiro.

Não foram encontrados valores ausentes. Também não foram encontradas linhas duplicadas ou valores duplicados em `record_id`.

## 3. Distribuição do alvo

| Código | Classe | Registros | Proporção |
|---:|---|---:|---:|
| 0 | NAF | 9.500 | 95,0% |
| 1 | PAF | 500 | 5,0% |

A razão entre a classe majoritária e a minoritária é de 19 para 1. A acurácia não deve ser a métrica principal. O protocolo deve destacar PR-AUC, ROC-AUC, F1, MCC, *balanced accuracy* e *recall* da classe PAF.

## 4. Qualidade dos intervalos RR

A variável `valid_fraction` mede a fração de intervalos positivos e com rótulo válido. A média foi 0,9764 e o intervalo observado foi de 0,1198 a 1,0.

A variável `noise_fraction` mede a fração de rótulos `-1` ou associados a ruído. A média foi 0,0236, a mediana foi 0,0087 e o máximo foi 0,8802.

Foram identificadas 9.955 gravações com alguma fração de ruído. Apenas 45 gravações não apresentaram ruído segundo essa medida. O ruído não foi removido como uma linha independente; ele foi representado pela variável `noise_fraction`, enquanto as estatísticas RR foram calculadas com intervalos válidos.

| Classe | Registros | Média de `valid_fraction` | Média de `noise_fraction` | Mediana de `n_intervals` |
|---|---:|---:|---:|---:|
| NAF | 9.500 | 0,9760 | 0,0240 | 94.380 |
| PAF | 500 | 0,9836 | 0,0164 | 105.631 |

## 5. Faixas observadas das variáveis

| Variável | Mínimo | Máximo | Média | Desvio-padrão |
|---|---:|---:|---:|---:|
| `rr_mean_ms` | 381,838 | 1.590,993 | 841,881 | 119,667 |
| `rr_std_ms` | 9,792 | 405,640 | 120,777 | 42,226 |
| `rr_min_ms` | 203,000 | 617,000 | 273,856 | 79,699 |
| `rr_q25_ms` | 328,000 | 1.484,000 | 756,076 | 117,509 |
| `rr_median_ms` | 359,000 | 1.602,000 | 840,177 | 125,061 |
| `rr_q75_ms` | 368,000 | 1.727,000 | 930,671 | 136,036 |
| `rr_max_ms` | 578,000 | 2.000,000 | 1.487,475 | 272,754 |
| `n_intervals` | 1.958 | 220.318 | 95.821 | 16.121 |
| `valid_fraction` | 0,120 | 1,000 | 0,976 | 0,046 |
| `noise_fraction` | 0,000 | 0,880 | 0,024 | 0,046 |

As faixas são descritivas. A auditoria não transforma esses limites em critérios clínicos de exclusão. Outliers devem ser avaliados dentro do protocolo de treinamento e documentados antes de qualquer remoção.

## 6. Unidade de independência e validação

A unidade de independência adotada é a **gravação Holter**. O arquivo bruto contém várias observações de intervalo RR dentro de cada gravação. Esses intervalos não devem ser divididos individualmente entre treinamento e teste.

O pipeline transforma cada gravação em uma única linha antes da divisão. O protocolo inicial usa holdout estratificado de 20% e `StratifiedKFold` com cinco folds. O pré-processamento dos modelos deve permanecer dentro do pipeline de treinamento.

## 7. Decisões para o protocolo

1. Manter `record_id` apenas como identificador e não como preditor.
2. Usar `label` como alvo binário, com 0 = NAF e 1 = PAF.
3. Não usar acurácia isoladamente para selecionar o modelo.
4. Preservar a separação por gravação em todas as comparações.
5. Documentar o desbalanceamento de 95% contra 5%.
6. Relatar o ruído por meio de `noise_fraction` e avaliar sua influência por sensibilidade.
7. Não remover outliers automaticamente antes da divisão entre treino e teste.
8. Registrar todas as transformações e sementes para permitir reprodução.

## Conclusão da auditoria

A base atende aos requisitos de escala, alvo definido, formato tabular derivável e separação por unidade de gravação. A principal restrição metodológica é o desbalanceamento entre NAF e PAF, seguido pela presença de ruído em quase todas as gravações. Esses pontos devem orientar as métricas, a validação e a interpretação dos resultados.

## Referências

[1]: https://doi.org/10.6084/m9.figshare.28000112.v2 "Figshare — 10,000 RR Interval Data (9500 NAF & 500 PAF)"

[2]: https://doi.org/10.1016/j.medj.2025.100668 "Clinician-artificial intelligence collaboration: A win-win solution for efficiency and reliability in atrial fibrillation diagnosis"

[3]: https://github.com/Ewerson-rod20/219044_projeto_colaborativo_02 "Repositório do grupo 02"
