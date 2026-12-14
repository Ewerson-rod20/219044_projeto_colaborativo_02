# T12 — Aprovação formal da Proposta Executiva pelo docente

## Estado da tarefa

O pacote de submissão para aprovação docente está preparado e publicado junto com a Proposta Executiva e as evidências técnicas já produzidas. A T12 permanece **em andamento** porque a aprovação formal, o parecer do Prof. Leonardo e eventuais ajustes ainda dependem de uma manifestação externa.

A execução dos experimentos já realizada não deve ser interpretada como substituta da aprovação formal. Este registro documenta o material que deve ser submetido ao docente e delimita as decisões que precisam ser confirmadas.

## Pacote para submissão

- [Proposta Executiva](proposta_executiva.md): problema, relevância, dataset, pergunta, hipótese, protocolo, especialista sugerido, limitações e entregas.
- [Auditoria do dataset](dataset_audit.md): validação da estrutura e da qualidade dos 10.000 registros.
- [Checkpoint 1](t11_checkpoint1_scope_validation.md): resumo para validação do escopo, perguntas técnicas e mensagem em inglês.
- [README do repositório](../README.md): instruções de reprodução, dependências, origem dos dados e limitações.
- [Comparação estatística da T17](t17_comparative_analysis.md): resultados comparativos entre os modelos.
- [Interpretabilidade da T18](t18_interpretability.md): importância por permutação e análise das variáveis.
- [Confirmação do SVC da T20](t20_svc_confirmation.md): refinamento de limiar com custo relativo `C_FN:C_FP=5:1`.

## Resumo executivo para o docente

O Grupo 02 investiga a classificação de registros NAF e PAF usando dez estatísticas agregadas de intervalos RR derivados de gravações Holter. O dataset contém 10.000 gravações, sendo 9.500 NAF e 500 PAF. Cada gravação é mantida como uma única unidade analítica, evitando distribuir intervalos da mesma gravação entre treinamento e teste.

A pergunta de pesquisa é:

> Modelos fundacionais para dados tabulares generalizam melhor do que modelos tradicionais otimizados na classificação de fibrilação atrial paroxística a partir de características agregadas de intervalos RR?

A hipótese é que modelos tradicionais otimizados podem ser competitivos ou superiores aos modelos fundacionais, porque a tabela possui apenas dez variáveis e forte desbalanceamento entre as classes.

O protocolo utiliza holdout estratificado de 20%, validação cruzada estratificada de cinco folds no conjunto de treinamento e cinco sementes (`101, 202, 303, 404, 505`). Foram avaliados Regressão Logística, KNN, SVC, Random Forest e TabICLv2. As métricas incluem ROC-AUC, average precision, F1, balanced accuracy, precisão e recall da classe PAF. A análise também inclui comparação estatística pareada, importância por permutação e seleção de limiar sem utilizar os holdouts finais para ajuste.

Para a triagem, a equipe adotou provisoriamente a política de custo `C_FN:C_FP=5:1`, atribuindo peso cinco a falsos negativos e peso um a falsos positivos. Essa política é uma hipótese operacional e deve ser considerada revisável pelo docente e pelo especialista.

## Solicitação de decisão

Solicita-se ao Prof. Leonardo:

1. aprovar o escopo, a pergunta de pesquisa e a representação dos dados;
2. aprovar o protocolo de validação e as métricas principais;
3. confirmar se a política de custo `5:1` é aceitável como análise de triagem ou se deve ser tratada apenas como análise de sensibilidade;
4. indicar correções obrigatórias antes da redação final do artigo;
5. autorizar a continuidade da redação técnica e a submissão do pacote ao especialista internacional, preferencialmente com cópia ou endosso docente.

## Mensagem curta sugerida ao docente

> Prezado Prof. Leonardo,
>
> O Grupo 02 preparou a Proposta Executiva e o pacote de validação do escopo do projeto de classificação NAF/PAF em registros Holter agregados por estatísticas de intervalos RR. O material consolida o dataset, a pergunta de pesquisa, a hipótese, o protocolo de validação, as métricas, as limitações e a política provisória de custo `C_FN:C_FP=5:1` para priorizar a detecção de PAF.
>
> Gostaríamos de solicitar sua aprovação formal do escopo e do protocolo, bem como suas correções antes de avançarmos para a redação final e para o contato com o especialista internacional. Os resultados experimentais já documentados são apresentados como evidência preliminar e não substituem sua aprovação.
>
> Atenciosamente,
> Grupo 02 — Disciplina 219044

## Critério de conclusão da T12

A tarefa poderá ser marcada como **Concluída** somente após haver registro de envio ao docente e de uma decisão explícita: aprovação, aprovação com ajustes ou rejeição/reformulação. Se houver ajustes, eles devem ser incorporados na Proposta Executiva e registrados neste relatório antes da mudança de status.

Até esse retorno, a situação correta é **Em andamento**.
