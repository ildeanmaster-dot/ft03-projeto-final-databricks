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
