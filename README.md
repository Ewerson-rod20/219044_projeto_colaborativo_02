# 219044 — Fluxo automatizado de classificação de fibrilação atrial

Projeto colaborativo da disciplina 219044 para comparar modelos de classificação de registros Holter agregados por estatísticas de intervalos RR. O objetivo é distinguir **NAF** (ausência de fibrilação atrial) de **PAF** (fibrilação atrial paroxística).

O código deste repositório é distribuído sob a licença [MIT](LICENSE). Para citar o software, consulte [`CITATION.cff`](CITATION.cff). A licença do dataset é independente e está documentada na seção Dataset.

## Integrantes

- Matheus Reis Ribeiro
- Ewerson dos Santos Rodrigues
- Victor Kingma

A ordem de autoria e as contribuições individuais CRediT informadas pela equipe foram registradas no relatório T23. A aprovação final do manuscrito e eventuais funções adicionais ainda dependem da equipe.

Não inclua CPF, e-mail pessoal, telefone ou outros dados pessoais no repositório.

## Estrutura do repositório

```text
219044_projeto_colaborativo_02/
├── README.md
├── requirements.txt
├── read_data.py
├── run_models.py
├── analyze_results.py
├── prepare_rr_dataset.py
├── generate_report.py
├── data/
│   ├── raw/          # dados originais locais; não versionar
│   └── processed/    # dados derivados opcionais
├── notebooks/        # exploração e experimentos
├── src/              # módulos reutilizáveis
├── results/
│   ├── figures/      # gráficos gerados
│   └── tables/       # tabelas geradas
├── reports/          # relatório Markdown e análises estatísticas
└── tests/            # testes automatizados
```

Os três scripts obrigatórios ficam na raiz e mantêm as finalidades solicitadas: carregar/validar dados, executar os modelos e analisar os resultados.

## Dataset

O dataset utilizado é o [10,000 RR Interval Data (9500 NAF & 500 PAF)](https://figshare.com/articles/dataset/RR_Interval_Data_9500NAF_500PAF_/28000112), disponível também pelo DOI [10.6084/m9.figshare.28000112.v2](https://doi.org/10.6084/m9.figshare.28000112.v2).

O arquivo bruto `data/raw/rri_data.zip` está armazenado no GitHub usando **Git LFS**, pois tem aproximadamente 833 MB. O GitHub não mostra o conteúdo do ZIP no navegador, mas exibe a indicação `Stored with Git LFS`. Para clonar o arquivo completo, instale o Git LFS e execute:

```bash
git lfs install
git clone https://github.com/Ewerson-rod20/219044_projeto_colaborativo_02.git
cd 219044_projeto_colaborativo_02
git lfs pull
```

O arquivo contém dados derivados de registros clínicos e deve ser usado apenas para a reprodução acadêmica deste projeto. A tabela processada `data/data.csv` continua fora do Git e é gerada localmente pelo script. Para reproduzir a preparação sem clonar o repositório, coloque o ZIP em `data/raw/rri_data.zip` ou informe outro caminho com `--zip`.

## Instalação

Recomenda-se Python 3.10 ou superior:

```bash
python -m venv .venv
source .venv/bin/activate       # Linux/macOS
# .venv\\Scripts\\activate    # Windows
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Para reproduzir o ambiente auditado com versões fixas, use:

```bash
python -m pip install -r requirements-lock.txt
```

O arquivo `requirements-lock.txt` registra as versões usadas no ambiente limpo da auditoria T25. O pacote opcional do TabICLv2 permanece separado em `requirements-t16.txt`.

## Execução principal

A sequência solicitada pelo professor é:

```bash
python read_data.py
python run_models.py
python analyze_results.py
```

Se `data/data.csv` ainda não existir, `read_data.py` pode gerá-lo a partir de um ZIP local:

```bash
python read_data.py --zip data/raw/rri_data.zip
```

Opções completas podem ser consultadas com `--help`:

```bash
python read_data.py --help
python run_models.py --help
python analyze_results.py --help
```

O `run_models.py` executa Regressão Logística, KNN, SVC e Random Forest com holdout estratificado de 20% e validação cruzada estratificada de cinco folds em cinco repetições. O resultado detalhado é salvo em `results/model_results.json`.

O `analyze_results.py` gera o relatório em `reports/model_performance_report.md`, gráficos em `reports/figures/` e tabelas estatísticas em `reports/`.

## T15 — baselines tabulares completos

A T15 amplia os quatro baselines clássicos com HistGradientBoosting e MLP, além de busca interna de hiperparâmetros para todos os modelos disponíveis. A seleção usa `GridSearchCV` com `StratifiedKFold(n_splits=3)` dentro de cada fold da avaliação externa, que usa `StratifiedKFold(n_splits=5)`. O holdout estratificado de 20% permanece separado até o ajuste final de cada repetição. A métrica de seleção é `average_precision`, apropriada ao desbalanceamento 95/5, e o protocolo é repetido com as sementes `101, 202, 303, 404, 505`.

```bash
python run_t15_baselines.py --data data/data.csv
```

A execução auditada produziu `results/t15_baseline_results.json`, `results/t15_baseline_metrics.csv` e [`reports/t15_baselines.md`](reports/t15_baselines.md). Foram executados Regressão Logística, KNN, SVC, Random Forest, HistGradientBoosting e MLP. CatBoost, LightGBM e XGBoost foram verificados, mas não estavam instalados e não foram adicionados automaticamente. O relatório registra métricas de balanced accuracy, precision, recall, F1, ROC-AUC e average precision, além de tempo de ajuste e variação aproximada de RSS.

## T16 — modelo fundacional tabular

A etapa T16 foi executada com o **TabICLv2**, um modelo fundacional tabular aberto e compatível com scikit-learn. O TabPFN foi testado, mas o download local do checkpoint exigiu aceite de licença e retornou erro 403 no fluxo da Prior Labs. O TabICLv2 foi adotado como alternativa prevista no plano, sem alterar os dados ou o protocolo de validação.

Instale a dependência opcional e execute o mesmo holdout estratificado de 20%, cinco sementes e `StratifiedKFold` de cinco folds usados nos baselines:

```bash
pip install -r requirements-t16.txt
python run_tabicl.py --data data/data.csv --output results/tabicl_results.json --device cpu
```

O relatório da etapa está em [`reports/t16_tabicl.md`](reports/t16_tabicl.md), e os resultados detalhados estão em `results/tabicl_results.json`.

## T17 — comparação estatística e custo computacional

A T17 compara os quatro baselines com o TabICLv2. A unidade inferencial é a média dos cinco folds dentro de cada repetição, totalizando cinco pares por métrica. O analisador aplica Wilcoxon pareado bilateral e correção de Holm para as 28 comparações entre modelos e métricas.

```bash
python run_t17_analysis.py --baselines results/model_results.json --tabicl results/tabicl_results.json --output-dir results
```

O relatório está em [`reports/t17_comparative_analysis.md`](reports/t17_comparative_analysis.md). Os testes completos estão em `results/t17_paired_tests.csv` e `results/t17_statistical_results.json`. A figura comparativa está em `results/t17_cv_comparison.png`.

## Testes

Execute:

```bash
pytest -q
```

Os testes verificam a leitura/validação do CSV e o cálculo das métricas principais.

Em uma instalação limpa, a auditoria T25 também executou os comandos `--help` dos scripts principais e reconstruiu a tabela derivada a partir do ZIP bruto fora do repositório. O resultado esperado dos testes é `2 passed`.

## Reprodutibilidade e limitações

A unidade analítica é a gravação Holter, e não cada batimento, reduzindo o risco de vazamento entre treino e teste. Ainda assim, o dataset é desbalanceado, possui dependência temporal e pode conter ruído. Os resultados são experimentais e não constituem diagnóstico médico.

### Dados, redistribuição e arquivamento

O código, os relatórios e os metadados do projeto são separados do dataset bruto. O arquivo bruto permanece sob as condições de uso indicadas pela fonte oficial Figshare e é mantido no GitHub por Git LFS para reprodução acadêmica. Antes de arquivar uma versão em serviço com DOI, verifique se a redistribuição do arquivo bruto é permitida e, se necessário, arquive apenas código, metadados e resultados não sensíveis.

O projeto ainda não possui DOI próprio de arquivamento. Quando a equipe decidir realizar esse depósito, o DOI e a versão arquivada deverão ser acrescentados ao README e ao `CITATION.cff`.
