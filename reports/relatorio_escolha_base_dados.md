# Relatório de escolha da base de dados

**Projeto:** 219044 — Pesquisa Orientada por Dados
**Grupo:** 02
**Tema:** Classificação de fibrilação atrial a partir de intervalos RR
**Data:** 11 de dezembro de 2026
**Autor:** Grupo 02

A base mais adequada para o projeto é a **10,000 RR Interval Data (9500 NAF & 500 PAF)**, disponibilizada no Figshare. Ela atende aos critérios de escala, proveniência, licença, formato e definição do alvo. Também já está integrada ao pipeline do repositório do grupo, o que reduz o risco de atraso e permite concentrar o trabalho na pergunta científica e na avaliação dos modelos.

## 1. Critérios de escolha

A base escolhida precisa sustentar uma comparação confiável entre modelos de aprendizado de máquina. Para isso, foram considerados os seguintes critérios:

- formato tabular ou possibilidade clara de transformação para uma tabela;
- variável-alvo definida;
- número suficiente de registros independentes;
- documentação da origem e dos atributos;
- DOI ou identificador persistente;
- licença ou regra de reuso identificável;
- acesso compatível com o prazo do projeto;
- possibilidade de separar treinamento e teste sem vazamento de informação;
- adequação às métricas exigidas para classificação desbalanceada.

O documento de requisitos da disciplina também orienta a análise de ausências, duplicações, grupos relacionados, desbalanceamento, vieses e independência entre as amostras. A comparação abaixo segue esses critérios.

## 2. Bases consideradas

| Base | Problema possível | Formato e escala | Situação de acesso | Avaliação para o projeto |
|---|---|---|---|---|
| **10,000 RR Interval Data** | Classificação de NAF e PAF | 10.000 gravações Holter; dados originais em sequências RR e tabela derivada com 10 atributos | Download público no Figshare; DOI e licença CC BY 4.0 informados | **Recomendada** |
| **SKIMS-ECG** | Classificação de doenças cardiovasculares, incluindo arritmia | 24.894 exames; dois CSVs; 19 preditores e um alvo conforme a descrição consultada | Figshare; DOI e licença CC BY 4.0 informados | Alternativa possível, mas exige nova inspeção |
| **Kingston ICU AF Dataset** | Detecção de fibrilação atrial e flutter em UTI | 596 ECGs; principalmente sinais WFDB e metadados | PhysioNet; acesso sujeito a registro e acordo de uso | Não recomendada para o protocolo atual |
| **Heterogeneous Dataset of Arrhythmia** | Classificação de arritmias | Base candidata em repositório de dados | A documentação disponível não confirmou a adequação completa ao protocolo | Não recomendada neste momento |

## 3. Base recomendada: 10,000 RR Interval Data

A base contém gravações Holter de 24 horas usadas para estudar fibrilação atrial. Os rótulos distinguem **NAF**, ausência de fibrilação atrial, e **PAF**, fibrilação atrial paroxística. O registro oficial está no Figshare, com DOI `10.6084/m9.figshare.28000112.v2` [1].

O arquivo original contém sequências de intervalos RR. Cada gravação é representada por uma sequência, e não por uma única linha tabular pronta para modelagem. O pipeline do grupo resolve essa diferença ao resumir cada gravação com estatísticas de posição, dispersão, quantidade de intervalos e frações de valores válidos e ruidosos.

A tabela analítica possui uma linha por gravação. Esse desenho é importante porque impede que intervalos RR da mesma gravação sejam distribuídos simultaneamente entre treinamento e teste. A divisão por gravação é mais adequada do que uma divisão aleatória por batimento.

A base possui 9.500 registros NAF e 500 registros PAF. Essa distribuição cria um desbalanceamento de 19 para 1. Por esse motivo, a acurácia não deve ser usada como principal evidência de qualidade. O protocolo deve destacar PR-AUC, ROC-AUC, F1, MCC, *balanced accuracy* e *recall* da classe PAF.

## 4. Por que não trocar para o SKIMS-ECG agora

O SKIMS-ECG é a alternativa mais próxima. A documentação consultada informa 24.894 exames, seis classes e 19 variáveis preditoras. A base também apresenta DOI e licença CC BY 4.0 [2].

Apesar dessas características, ainda seria necessário confirmar localmente a quantidade de registros em cada classe, a frequência de valores ausentes, a presença de duplicações, o significado dos atributos e a melhor definição do alvo. A classe `cardiac arrhythmia` poderia formar uma tarefa binária, mas essa decisão precisa ser justificada no artigo.

A troca para o SKIMS-ECG também exigiria alterar o leitor de dados, a documentação, os testes, a análise exploratória, os modelos e a interpretação dos resultados. Como o projeto já possui um pipeline funcional para o dataset RR, a mudança não oferece vantagem suficiente neste momento.

O SKIMS-ECG deve ser mantido como plano alternativo. Ele pode ser reconsiderado se o especialista ou o professor entenderem que o desbalanceamento do dataset RR compromete a pergunta científica.

## 5. Por que o Kingston ICU AF não é adequado ao protocolo atual

O Kingston ICU AF possui 596 ECGs e foi criado para estudos de fibrilação atrial em ambiente de terapia intensiva. Seu conteúdo principal é formado por sinais de ECG no formato WFDB, acompanhado de metadados. A base está associada ao DOI `10.13026/47wc-qk15` [3].

Essa estrutura não corresponde diretamente ao requisito de uma base tabular com milhares de registros independentes. O tamanho também é menor do que o recomendado pela disciplina. Além disso, o acesso exige registro e aceitação de acordo de uso.

A utilização dessa base exigiria uma etapa adicional de processamento de sinais. Seria necessário definir janelas, extrair atributos, controlar dependência entre segmentos do mesmo paciente e justificar a divisão por paciente. Esse trabalho é possível, mas não é a opção mais segura para o prazo atual.

## 6. Desenho científico recomendado

A pergunta científica sugerida é:

> **Modelos fundacionais para dados tabulares generalizam melhor do que modelos tradicionais otimizados na classificação de fibrilação atrial paroxística a partir de características agregadas de intervalos RR?**

A hipótese de trabalho é:

> **Modelos tradicionais otimizados podem apresentar desempenho competitivo ou superior aos modelos fundacionais porque a tabela derivada possui apenas dez variáveis e o conjunto de dados apresenta forte desbalanceamento entre as classes.**

Essa pergunta permite um resultado útil mesmo se o modelo fundacional não for o vencedor. O estudo pode comparar desempenho, estabilidade, custo computacional e sensibilidade das variáveis.

O protocolo deve conter as seguintes etapas:

1. descrever o dataset e a transformação das sequências RR em linhas tabulares;
2. medir valores ausentes, valores inválidos, duplicações e distribuição das classes;
3. separar os dados por gravação, sem misturar partes da mesma gravação entre partições;
4. treinar baselines como Regressão Logística, SVC, Random Forest e métodos de boosting;
5. ajustar hiperparâmetros somente dentro dos dados de treinamento;
6. avaliar todos os modelos nos mesmos folds externos;
7. comparar F1, PR-AUC, ROC-AUC, MCC, *balanced accuracy* e recall da classe PAF;
8. calcular dispersão entre repetições e, quando adequado, intervalos de confiança;
9. analisar importância por permutação ou SHAP;
10. realizar testes de sensibilidade em atributos clinicamente plausíveis;
11. registrar tempo de execução, hardware, memória e limitações de cada modelo.

## 7. Riscos e medidas de controle

### Desbalanceamento

O grupo minoritário contém 500 registros. A avaliação deve priorizar métricas que representem a detecção de PAF. Pesos de classe podem ser usados nos modelos que suportarem esse recurso. Qualquer reamostragem deve ocorrer apenas dentro do conjunto de treinamento.

### Vazamento entre observações relacionadas

A unidade original é a gravação Holter. Intervalos da mesma gravação não devem aparecer em partições diferentes. O pipeline atual reduz esse risco ao produzir uma linha por gravação antes da divisão.

### Perda de informação temporal

A agregação resume cada sequência RR em dez atributos. Esse procedimento facilita a modelagem tabular, mas remove a ordem temporal dos intervalos. O artigo deve registrar essa limitação e evitar interpretações sobre episódios curtos que não estejam representados nas variáveis agregadas.

### Validade externa

As gravações podem refletir uma população, instituição ou protocolo específico. O desempenho obtido não deve ser apresentado como evidência de uso clínico geral. A análise deve separar desempenho interno no dataset de capacidade de generalização para outras populações.

### Reprodutibilidade e dados

O ZIP original e os CSVs derivados não devem ser enviados ao GitHub. O repositório deve manter o DOI, a versão da base, as instruções de download, o dicionário de dados, os scripts e as sementes utilizadas. A licença precisa ser consultada novamente antes de qualquer redistribuição de dados derivados.

## 8. Decisão final

A decisão recomendada é:

- **Base principal:** 10,000 RR Interval Data (9500 NAF & 500 PAF).
- **Fonte:** Figshare.
- **DOI:** `10.6084/m9.figshare.28000112.v2`.
- **Tarefa:** classificação binária entre NAF e PAF.
- **Unidade analítica:** uma gravação Holter por linha.
- **Base alternativa:** SKIMS-ECG, condicionada à inspeção local dos arquivos e à aprovação da pergunta científica.

Essa escolha mantém coerência entre a pergunta, os dados, o pipeline já implementado e os critérios da disciplina. A equipe deve apresentar a base ao professor e ao especialista internacional antes de iniciar o protocolo final de experimentos.

## Referências

[1]: https://doi.org/10.6084/m9.figshare.28000112.v2 "Figshare — 10,000 RR Interval Data (9500 NAF & 500 PAF)"

[2]: https://doi.org/10.6084/m9.figshare.30940976 "Figshare — SKIMS-ECG"

[3]: https://doi.org/10.13026/47wc-qk15 "PhysioNet — Kingston ICU AF Dataset"

[4]: https://github.com/Ewerson-rod20/219044_projeto_colaborativo_02 "Repositório do grupo 02"
