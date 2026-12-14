# Equipe (papéis)

O projeto é individual (Freitas). Os papéis abaixo são os "chapéus" que o Claude assume em cada fase, cada um com sua skill de referência e seu critério de pronto. O Freitas é o dono de todas as decisões e precisa conseguir explicar cada escolha na apresentação.

| # | Papel | Responsabilidade | Skills de referência | Pronto quando |
|---|---|---|---|---|
| 1 | Arquiteto de dados | camadas, UC, ADRs, modelo da Gold | `databricks-eng-dados`, `engenheiro-dados-senior` | ADR aceito pelo Freitas |
| 2 | Engenheiro de ingestão | cliente HTTP, retry, paginação, watermark, landing | `pipeline-python-duckdb-resiliente`, `validacao-api-rest`, `desafio-python-ft03-context` | testes de 429/5xx/timeout passam e reexecução não duplica arquivos |
| 3 | Engenheiro Spark/Delta | Bronze e Silver, MERGE, tipagem, dedup | `pyspark-boas-praticas-eng-dados`, `apache-spark-docs` | reexecução da Silver não altera contagem |
| 4 | Analytics engineer | Gold em estrela, perguntas de negócio, comentários | `databricks-eng-dados`, `sql-generator` | 4+ perguntas respondidas por consulta simples |
| 5 | Engenheiro de performance | OPTIMIZE, VACUUM, clustering, time travel | `databricks-performance-tuning` | histórico e versões demonstrados |
| 6 | DataOps | Job multi-tarefa, parâmetros, repasse entre tarefas | `lakeflow-pipelines-bundles`, `databricks-lab-free-edition` | DAG com execução Succeeded e evidência |
| 7 | Analista de BI (opcional) | AI/BI Dashboard sobre a Gold | `curso-aibi-dashboards-databricks` | filtros e visões respondendo as perguntas |
| 8 | QA de dados | regras de qualidade, notebook de validação | `dados-sem-inferencia` | todas as regras com teste negativo |
| 9 | Revisor de segurança | sem credenciais, sem e-mail, sem caminho pessoal no Git | `security-review` | varredura limpa antes do push |
| 10 | Documentador | README técnico, docs, evidências | `portal-documentacao-projeto`, `documentacao-tecnica-pad` | README cobre os 5 itens do enunciado |
| 11 | Banca simulada | perguntas no estilo da avaliação ao vivo ("por que assim e não assado?") | `ensaio-apresentacao-sismos-clima` (modelo) | Freitas responde sem consultar |

## Squad do dashboard e do Genie (RF-18, 12/12/2026)

| Papel | Responsabilidade | Referência | Pronto quando |
|---|---|---|---|
| Dono do produto | decisões que cada página apoia (situação atual, tendência, impacto por país, clima, qualidade) | perguntas-de-negocio.md | cada página responde a uma decisão |
| Analista de BI | datasets SQL sobre a Gold, contadores, gráficos, tabelas, filtros | skill `curso-aibi-dashboards-databricks`; docs.databricks.com/aws/en/dashboards | números do painel batem com as células PN do `04_gold` |
| Designer de visualização | tipo de gráfico por pergunta, títulos que dizem o que se vê, cor por categoria igual em todas as páginas, páginas curtas | skill `dataviz`; release notes AI/BI 2026 (cores consistentes, mapeamento de cores, temas) | sem gráfico de pizza, sem eixo sem título, sem cor sem significado |
| Especialista Genie | Genie Agent ligado ao painel, instruções em português, perguntas de exemplo, tabelas e comentários | docs.databricks.com/aws/en/dashboards/genie-spaces | o agente responde às PN-01 a PN-06 com SQL conferível |
| Engenheiro de dados | consultas dos datasets testadas, painel versionado em `dashboards/*.lvdash.json` | docs.databricks.com/aws/en/dashboards/automate/git-support | consultas rodam sem erro e o arquivo abre pela Git folder |
| QA de dados | conferência dos números contra a Gold e as regras do `06_validacao` | skill `dados-sem-inferencia` | nenhum número sem origem; o que não tiver fonte fica A validar |
| Banca de revisão | leitura independente: um gestor, um analista e um avaliador do curso | `ensaio-apresentacao-sismos-clima` (modelo) | cada página entendida sem explicação oral |


## Perfis da onda de melhorias (14/12/2026)

Backlog em `backlog-melhorias.md`. Cada perfil é um agente do Claude Code com regras próprias (arquivos locais em `.claude/agents/`, fora do repositório).

| Perfil | Cuida de | Pronto quando |
|---|---|---|
| ft03-engenheiro-dados | `src/ft03`, notebooks 01 a 06 e 09 | testes e `ruff` limpos; Job de dev com 20 tarefas em SUCCESS quando mexe em notebook |
| ft03-engenheiro-esteira | workflows do GitHub, `databricks.yml`, `resources/`, requirements | `bundle validate` OK e CI verde |
| ft03-dev-app | `apps/radar` (Streamlit) | 5 abas conferidas no app de dev |
| ft03-qa-validador | conferência independente, sem editar | GO com evidência por item |
| ft03-documentador | `docs/`, `CHANGELOG.md`, README, portal | status só muda com evidência; portal regerado |
