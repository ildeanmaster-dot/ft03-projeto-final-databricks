# Débito técnico

> Atualizado em 14/12/2026. Melhorias em `backlog-melhorias.md`.

O que ficou para trás ou foi aceito conscientemente. Prioridade pensando na entrega de 30/12/2026.

| ID | Débito | Impacto | Tipo | Prioridade | Ação | Depende de | Status |
|---|---|---|---|---|---|---|---|
| DT-01 | Prints de `evidencias/` mostram o Job de 17 tarefas (12/12/2026); o Job do bundle tem 20 | a evidência do Workflow (entregável 3) não bate com `resources/job_radar.yml` | Entrega | Alta | rodar o Job de prod uma vez e trocar `job_dag.png`, `job_execucao_timeline.png` e `job_execucao_lista.png` | OK do Freitas para rodar o Job de prod | Resolvido (14/12/2026) |
| DT-02 | Documentação de 13 e 14/12/2026 sem commit (CI/CD, requisitos, estado, README, portal) | o repositório público não mostra o estado real | Entrega | Alta | branch `docs/entrega`, pull request e merge (só docs: roda o CI, não dispara o CD) | Freitas | Resolvido (14/12/2026, pull request 1) |
| DT-03 | Testes da Silver (`tests/test_silver_*.py`) são pulados sem `pyspark` e `delta-spark`, inclusive no CI | regra da Silver sem rede de segurança automática | Qualidade | Baixa | instalar `pyspark` e `delta-spark` no job `testes` do CI ou aceitar e explicar | decisão do Freitas | Em andamento: MLH-04 (onda 1), falta conferir no CI |
| DT-04 | `actions/checkout@v4` com aviso de Node 20 e `databricks/setup-cli@main` sem versão fixa (P-18) | esteira pode quebrar com mudança externa | Esteira | Baixa | subir o checkout e fixar a versão do setup-cli | nenhum | Em andamento: MLH-05 (onda 1), falta conferir no CI |
| DT-05 | Painéis de dev e QA abrem o Genie Agent de prod (`overrideId` fixo, P-15) | pergunta no painel de QA responde com dado de prod | Esteira | Baixa | Genie por ambiente ou aceitar (só prod é apresentado) | Freitas | Aceito |
| DT-06 | PAT do segredo `DATABRICKS_TOKEN` vale 30 dias (P-17) | CI e CD param por volta de 12/01/2027 | Esteira | Baixa | renovar ou trocar por service principal (P-20) | depois da entrega | Aberto |
| DT-07 | Aviso de `/Workspace/Shared` gravável por todos no deploy de QA e prod (P-19) | qualquer usuário do workspace poderia mexer nos arquivos publicados | Segurança | Baixa | aceitar na Free Edition (workspace de uma pessoa) | nenhum | Aceito |
| DT-08 | Notebooks legados no repositório: `07_criar_job`, `07a_criar_job_executar` (Job hoje é do bundle) e `08b_diagnostico_painel` | avaliador pode rodar o que não deve | Clareza | Média | resumo de cada um já diz "legado"; citar no README a lista do que não rodar | nenhum | Mitigado (14/12/2026) |
| DT-09 | Itens A validar das OB-37 e OB-38 (polígonos que passaram a confirmar, territórios sem par no World Bank) | número exato fica sem prova | Dados | Baixa | conferir numa execução e registrar | nenhum | Aceito |

## Resumo
- Nada aberto bloqueia a entrega: DT-01 e DT-02 resolvidos em 14/12/2026 (prints de 20 tarefas e pull request 1).
- O resto é melhoria da esteira ou do teste e pode ser explicado na apresentação como próximo passo.