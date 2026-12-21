# T25 — Auditoria final de reprodutibilidade e pacote FAIR

## Resultado da auditoria

A reprodução técnica básica do projeto foi validada em ambiente virtual limpo. O repositório passou pelos testes automatizados, os scripts principais respondem ao `--help`, o objeto Git LFS foi validado e o ZIP oficial foi processado integralmente para reconstruir a tabela analítica.

A T25 permanece **em andamento** porque o projeto ainda não possui DOI próprio de arquivamento e ainda faltam confirmações administrativas da equipe, como afiliações, contribuições, versão final e decisão sobre o depósito em serviço como Zenodo. A licença do código, os metadados básicos de citação e o lockfile de dependências foram adicionados nesta atualização.

## Reprodutibilidade executada

### Ambiente limpo

Foi criado um ambiente virtual temporário com Python 3.12.3. As dependências de `requirements.txt` foram instaladas nesse ambiente sem usar o ambiente global. O resultado foi:

```text
2 passed in 1.47s
CLEAN_ENV_OK
```

Também foram executados com sucesso os comandos `--help` de `read_data.py`, `run_models.py`, `analyze_results.py` e `prepare_rr_dataset.py`.

### Reconstrução do dataset

O processamento integral foi executado sem usar a tabela derivada versionada localmente:

```bash
python read_data.py \
  --zip data/raw/rri_data.zip \
  --data /tmp/t25-clean-data/data.csv
```

O resultado foi:

- 10.000 arquivos CSV processados;
- 10.000 linhas analíticas reconstruídas;
- 9.500 registros NAF;
- 500 registros PAF;
- dez atributos derivados de intervalos RR;
- validação do leitor concluída com sucesso.

O arquivo temporário foi criado fora do repositório, portanto a auditoria não alterou `data/data.csv` nem os resultados publicados.

### Testes e estado do repositório

O comando `python3 -m pytest -q` produziu:

```text
2 passed
```

O repositório estava limpo após as verificações. Os principais artefatos de resultados, relatórios e figuras referenciados no manuscrito estavam presentes.

## Dados, Git LFS e proveniência

O arquivo bruto `data/raw/rri_data.zip` está rastreado por Git LFS. A verificação retornou:

```text
git lfs fsck OK
```

O arquivo tem 873.495.066 bytes no checkout local. O README documenta o DOI do dataset, o comando de clonagem, a necessidade de `git lfs pull`, o formato do dado bruto e o comando para reconstrução da tabela.

A fonte externa do dataset está registrada no DOI `10.6084/m9.figshare.28000112.v2`, com indicação de licença CC BY 4.0 para o dataset. O repositório também mantém `data/raw/README.md` com instruções auxiliares.

## Código, dependências e rastreabilidade

A estrutura contém scripts para leitura, preparação, modelagem, análise estatística, interpretabilidade e refinamento de limiar. Os resultados estruturados estão em JSON e CSV, e os gráficos principais estão em PNG.

O arquivo `requirements.txt` declara as bibliotecas principais, `requirements-lock.txt` fixa as versões do ambiente limpo auditado e `requirements-t16.txt` separa a dependência opcional do TabICLv2. A execução em ambiente limpo confirma que as versões registradas são suficientes para os testes e para a reconstrução do dataset.

O arquivo `requirements.txt` continua usando intervalos mínimos para facilitar a instalação geral, o que permite atualizações futuras que podem alterar resultados. Para reprodução estrita, deve ser usado o `requirements-lock.txt` gerado no ambiente limpo da auditoria.

## Checklist FAIR

| Princípio | Situação | Evidência ou pendência |
|---|---|---|
| Findable | Parcialmente atendido | Repositório público, DOI do dataset, `CITATION.cff` e relatórios publicados; falta DOI da versão final do projeto |
| Accessible | Atendido para código e dados permitidos | Código no GitHub; ZIP bruto via Git LFS; instruções de clone e `git lfs pull` |
| Interoperable | Parcialmente atendido | CSV, JSON, Markdown, PNG, `CITATION.cff` e `requirements-lock.txt`; ainda falta DOI de arquivamento |
| Reusable | Parcialmente atendido | README, scripts, auditoria, licença MIT do código e licença do dataset; faltam confirmações administrativas e DOI de arquivamento |

## Pendências para concluir a T25

1. Confirmar as afiliações e contribuições dos integrantes no `CITATION.cff` e no manuscrito.
2. Confirmar a versão final do projeto e dos resultados permitidos.
3. Arquivar o código, os metadados e os resultados permitidos em um serviço apropriado, gerando DOI.
4. Conferir se o pacote arquivado respeita as condições de uso e redistribuição do dataset bruto.
5. Atualizar o README e o `CITATION.cff` com a versão arquivada e o DOI quando o depósito for realizado.

## Critério para concluir a T25

A auditoria técnica e a documentação local estão concluídas nesta etapa. A T25 poderá ser marcada como **Concluída** após a confirmação administrativa dos autores e a inclusão do registro de arquivamento com DOI, se a equipe decidir realizar esse depósito.

## Evidências relacionadas

- [README do projeto](../README.md)
- [Licença MIT do código](../LICENSE)
- [Metadados de citação](../CITATION.cff)
- [Dependências fixadas](../requirements-lock.txt)
- [Auditoria do dataset](dataset_audit.md)
- [T20 — confirmação final do SVC](t20_svc_confirmation.md)
- [Repositório GitHub](https://github.com/Ewerson-rod20/219044_projeto_colaborativo_02)
