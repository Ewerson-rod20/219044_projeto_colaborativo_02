# Proposta executiva — classificação de fibrilação atrial com modelos tabulares

**Disciplina:** 219044 — Pesquisa Orientada por Dados
**Equipe:** Grupo 02
**Eixo temático:** Health
**Tema:** Detecção de fibrilação atrial paroxística a partir de intervalos RR
**Status:** Proposta preliminar para validação do professor e do especialista

## Problema e relevância

A fibrilação atrial paroxística (PAF) pode ocorrer em episódios curtos e intermitentes. Esse padrão dificulta sua identificação em avaliações clínicas que dependem de longos registros eletrocardiográficos. Modelos de aprendizado de máquina podem auxiliar a priorizar gravações com maior probabilidade de PAF, mas seu desempenho precisa ser comparado com um protocolo que controle o desbalanceamento das classes e a dependência entre intervalos da mesma gravação.

O projeto investigará se modelos fundacionais para dados tabulares oferecem vantagem sobre modelos tradicionais ajustados para esse problema. O resultado será útil mesmo se o modelo mais recente não vencer, porque a comparação poderá mostrar quais métodos oferecem melhor combinação de desempenho, estabilidade, interpretabilidade e custo computacional em uma tabela compacta derivada de registros Holter.

## Dados e auditoria

Será utilizado o dataset **10,000 RR Interval Data (9500 NAF & 500 PAF)**, disponibilizado no Figshare sob o DOI `10.6084/m9.figshare.28000112.v2` [1]. A descrição oficial informa que os dados são derivados de 10.000 casos de monitoramento Holter de 24 horas. O conjunto contém 9.500 gravações NAF e 500 gravações PAF.

O arquivo original possui 10.000 CSVs. Todos foram lidos com o mesmo esquema, contendo as colunas `rr_interval` e `label`. A tabela analítica criada pelo grupo possui uma linha por gravação e dez variáveis preditoras: média, desvio-padrão, mínimo, quartis, máximo, número de intervalos válidos, fração válida e fração de ruído. A auditoria encontrou 10.000 linhas completas, zero valores ausentes, zero linhas duplicadas e zero identificadores de gravação duplicados [3].

O alvo é binário: `0` representa NAF e `1` representa PAF. A classe PAF corresponde a 5% dos registros. Por isso, acurácia não será usada como critério principal. As métricas centrais serão PR-AUC, ROC-AUC, F1, MCC, *balanced accuracy* e recall da classe PAF.

O arquivo bruto é distribuído no repositório do grupo por Git LFS. A tabela processada é gerada localmente e não é versionada separadamente. O dataset possui licença CC BY 4.0 na página do Figshare. O uso será restrito à reprodução acadêmica do projeto, com citação da fonte e do artigo associado.

## Pergunta de pesquisa e hipótese

**Pergunta de pesquisa:**

> Modelos fundacionais para dados tabulares generalizam melhor do que modelos tradicionais otimizados na classificação de fibrilação atrial paroxística a partir de características agregadas de intervalos RR?

**Hipótese:**

> Modelos tradicionais otimizados podem apresentar desempenho competitivo ou superior aos modelos fundacionais porque a tabela possui apenas dez variáveis e forte desbalanceamento entre as classes.

## Protocolo experimental preliminar

A unidade de independência será a gravação Holter. Os intervalos RR de uma mesma gravação não serão distribuídos entre treinamento e teste. Cada gravação será convertida em uma única linha antes da divisão dos dados.

O protocolo inicial utilizará um holdout estratificado de 20% e validação cruzada `StratifiedKFold` com cinco folds no conjunto de treinamento. Todos os modelos usarão as mesmas divisões externas. Escalonamento, seleção de atributos, imputação e qualquer ajuste de hiperparâmetros serão realizados somente nos dados de treinamento de cada fold.

Os baselines incluirão Regressão Logística, SVC, Random Forest e métodos de boosting compatíveis com a escala da tabela, como HistGradientBoosting, CatBoost, LightGBM ou equivalente. O modelo fundacional será escolhido entre TabPFN, TabICL, CARTE ou outra alternativa tabular compatível com a licença, o número de registros e os recursos computacionais disponíveis.

Serão registrados as sementes, o hardware, o tempo de execução, o consumo de memória, o número de tentativas e as configurações de cada modelo. Os resultados serão apresentados como médias e dispersões entre repetições. Comparações estatísticas respeitarão o pareamento entre os mesmos folds e sementes.

A interpretação será feita por importância por permutação ou SHAP, quando aplicável. Também será realizada análise de sensibilidade sobre as variáveis agregadas e sobre a influência de `noise_fraction`. A importância preditiva será interpretada como associação com o desempenho do modelo, e não como evidência de causalidade clínica.

## Especialista internacional sugerido

O primeiro candidato é **Peng Zhang**, autor correspondente do artigo associado à base e pesquisador vinculado à Huazhong University of Science and Technology. Sua indicação se justifica pela contribuição no estudo de colaboração entre clínicos e inteligência artificial para detecção de fibrilação atrial [2].

O grupo pretende solicitar uma avaliação em três momentos: validação inicial da pergunta e da base, análise dos resultados preliminares e revisão crítica do manuscrito em inglês. A indicação será submetida ao professor antes do convite formal.

## Limitações previstas

A base é fortemente desbalanceada e contém ruído em grande parte das gravações. A agregação dos intervalos RR reduz o risco de vazamento, mas remove a ordem temporal do sinal. O dataset representa uma fonte clínica e uma população específicas, portanto os resultados não serão apresentados como evidência de generalização clínica universal. O estudo avaliará desempenho preditivo em dados tabulares derivados, não diagnóstico médico.

## Entregas previstas

A equipe entregará um repositório reproduzível com código, dependências, metadados, instruções de download, seeds e resultados. O artigo será redigido em inglês e apresentará a origem dos dados, o protocolo de validação, as métricas, a comparação entre modelos, a análise de sensibilidade e as limitações. O Checkpoint 1 será solicitado após a avaliação desta proposta pelo professor e pelo especialista.

## Referências

[1]: https://doi.org/10.6084/m9.figshare.28000112.v2 "Figshare — 10,000 RR Interval Data (9500 NAF & 500 PAF)"

[2]: https://doi.org/10.1016/j.medj.2025.100668 "Clinician-artificial intelligence collaboration: A win-win solution for efficiency and reliability in atrial fibrillation diagnosis"

[3]: https://github.com/Ewerson-rod20/219044_projeto_colaborativo_02/blob/main/reports/dataset_audit.md "Auditoria técnica do dataset — Grupo 02"
