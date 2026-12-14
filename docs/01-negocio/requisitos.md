# Requisitos e matriz de aceite

> Atualizado em 14/12/2026

Fonte: enunciado FT03 Projeto Final (PDF, seções 01 a 05) e reunião de lançamento. Cada status foi conferido em 14/12/2026 no código do repositório e, quando a evidência é de execução, no workspace (catálogo `ft03_final`, que é o ambiente de prod). "Implementado" só com o local no código e a prova de execução.

## Requisitos do enunciado
| ID | Requisito | Seção | Prior. | Status | Evidência |
|---|---|---|---|---|---|
| RF-01 | Pelo menos 2 entidades relacionadas | 02 | Obrigatório | Implementado | 3 APIs e 7 entidades na Bronze: EONET (eventos, categorias, fontes), POWER (clima diário), World Bank (países, indicadores) e a referência de fronteiras; ligação evento x país x indicador (ADR-012) |
| RF-02 | JSON com estruturas aninhadas | 02 | Obrigatório | Implementado | `explode` de `events`, `categories`, `sources` e `geometry` em `src/ft03/silver_eonet.py`; `properties.parameter` do POWER em `silver_power.py`; `registros` e `features` em `silver_world_bank.py` |
| RF-03 | Recorte ou paginação para carga incremental | 02 | Obrigatório | Implementado | janela `start`/`end` do EONET desde a watermark menos 7 dias (`controle.watermark`); paginação `page` até `pages` do World Bank com conferência do total; POWER só pede pontos ainda não pedidos (`src/ft03/fontes.py`, `tests/test_fontes.py`) |
| RF-04 | Extração resiliente (paginação, status HTTP, falhas temporárias, limites) | 3.1 | Obrigatório | Implementado | `src/ft03/http_client.py`: timeout, repetição com backoff exponencial e jitter para 429, 5xx, falha de conexão e 200 sem JSON, `Retry-After`, 4xx falha na hora; `tests/test_http_client.py`; 1.858 chamadas registradas em `controle.execucoes` |
| RF-05 | Landing em volume UC por entidade/ano/mês/dia | 3.1 | Obrigatório | Implementado | volume `ft03_final.landing.raw`, pastas `<entidade>/ano=AAAA/mes=MM/dia=DD/` (listagem conferida em 14/12/2026); `src/ft03/landing.py` grava o JSON como veio |
| RF-06 | Bronze Delta fiel com metadados de auditoria | 3.2 | Obrigatório | Implementado | 7 tabelas Delta gerenciadas em `bronze`, todas com `_ingestao_ts`, `_arquivo_origem`, `_arquivo_nome` e `_lote_id` (`02_bronze`) |
| RF-07 | Silver: tipagem, snake_case, textos normalizados | 3.3 | Obrigatório | Implementado | 15 tabelas em `silver` com tipos de data, timestamp, número e booleano; `docs/04-dados/dicionario-silver.md` |
| RF-08 | Silver: desaninhamento | 3.3 | Obrigatório | Implementado | tabelas ponte `eonet_evento_categoria` e `eonet_evento_fonte`; `eonet_geometrias` com uma linha por observação |
| RF-09 | Silver: nulos, duplicatas e inconsistências | 3.3 | Obrigatório | Implementado | deduplicação por chave com `row_number` pelo lote mais novo; -999 do POWER vira nulo; tabelas `_rejeitadas`; ordem lat/lon dos polígonos corrigida (D-15); regras RQ-01 a RQ-08 em `controle.validacoes`, todas as críticas `ok` |
| RF-10 | Silver: upsert idempotente | 3.3 | Obrigatório | Implementado | `MERGE` por chave em `src/ft03/delta_util.py`; reexecução sem duplicar provada no histórico de `silver.eonet_eventos` (versões 12 e 15: MERGE com 0 inseridas e 271 atualizadas) |
| RF-11 | Gold: 4 ou mais perguntas de negócio | 3.4 | Obrigatório | Implementado | 6 perguntas (PN-01 a PN-06) respondidas pelas tabelas da Gold e pelas últimas células do `04_gold` |
| RF-12 | Gold: cruzamentos, métricas derivadas, rankings, visões temporais | 3.4 | Obrigatório | Implementado | estrela com 5 dimensões e pontes, 4 fatos e 3 agregados (13 tabelas); anomalia de clima contra os 30 dias anteriores, eventos por milhão de habitantes, duração |
| RF-13 | Time Travel e histórico | 3.5 | Obrigatório | Implementado | `05_manutencao_delta`: `DESCRIBE HISTORY` e `VERSION AS OF` na `gold.fato_evento`; `RESTORE` documentado |
| RF-14 | OPTIMIZE e retenção (VACUUM) | 3.5 | Obrigatório | Implementado | `05_manutencao_delta` em todas as tabelas de bronze, silver, gold e controle; VACUUM com 168 horas; operações `OPTIMIZE` e `VACUUM END` no histórico |
| RF-15 | Comentários em tabelas e colunas (Gold no mínimo) | 3.5 | Obrigatório | Implementado | 13 de 13 tabelas e 82 de 82 colunas da Gold comentadas; bronze, silver e controle também com comentário em todas as tabelas (`information_schema`, 14/12/2026) |
| RF-16 | Notebooks com widgets | 3.6 | Obrigatório | Implementado | `dbutils.widgets` em 15 notebooks: `catalogo`, `fonte`, `data_inicio`, `data_fim`, `modo_carga`, `max_pontos_power`, `retencao_horas` |
| RF-17 | Job multi-tarefa com dependências e repasse de parâmetros | 3.6 | Obrigatório | Implementado | `resources/job_radar.yml`: 20 tarefas, `depends_on`, `base_parameters` e task values; execuções com sucesso: prod 14/12/2026 (20 de 20 tarefas, 11 min 19 s; antes, 12/12 com 17 tarefas), QA 13/12/2026 (20 tarefas, 11 min), dev 13/12/2026 (20 tarefas). Prints da execução de prod de 14/12 em `evidencias/` |
| RF-18 | AI/BI Dashboard (opcional) | 3.6 | Opcional | Implementado | painel `dashboards/radar_eventos_naturais.lvdash.json` publicado pelo bundle sobre a Gold de prod, com filtros e Genie Agent |
| RNF-01 | Unity Catalog em 3 níveis | 01 | Obrigatório | Implementado | nomes `catalogo.schema.objeto` em todos os notebooks, catálogo vindo do widget; schemas `landing`, `bronze`, `silver`, `gold`, `controle` |
| RNF-02 | Mistura de PySpark e SQL com justificativa | reunião | Obrigatório | Implementado | ADR-006: ingestão, Bronze e Silver em PySpark; ligação com país, Gold e manutenção em Spark SQL |
| RNF-03 | Modularização e reuso de código (Pleno) | 04 | Obrigatório | Implementado | pacote `src/ft03` (8 módulos) importado pelos notebooks; `01_ingestao_api` único para as 4 fontes; `pytest`: 18 passaram e 3 pulados (os testes da Silver pedem `pyspark`, DT-03) |
| RNF-04 | Sem credenciais no Git | 05 | Obrigatório | Implementado | busca no repositório em 14/12/2026 sem token, e-mail, host do workspace nem caminho pessoal; `.mcp.json` só com variáveis de ambiente; segredos da esteira no GitHub |
| RNF-05 | README técnico completo | 05 | Obrigatório | Implementado | `README.md`: problema, APIs, diagrama medalhão, modelo da Gold, execução, CI/CD e evidências (revisado em 14/12/2026) |
| RNF-06 | CI/CD com ambientes separados (além do enunciado) | extra | Opcional | Implementado | ADR-013, bundle `ft03_radar` com dev, QA e prod; CI e CD no GitHub Actions; 1º CD verde em 13/12/2026 com prod aprovado |

## Entregáveis (seção 05)
| ID | Entregável | Status | Evidência |
|---|---|---|---|
| E-01 | Repositório GitHub público com notebooks por camada, comentados, sem credenciais | Implementado | `ildeanmaster-dot/ft03-projeto-final-databricks`, público; falta só subir as mudanças de documentação de 13 e 14/12 |
| E-02 | README técnico | Implementado | `README.md` |
| E-03 | Evidências do Workflow (DAG e execução com sucesso) | Implementado | `evidencias/`: DAG, linha do tempo e lista da execução de prod de 14/12/2026, 20 de 20 tarefas com sucesso em 11 min 19 s |
| E-04 | Link no Learning até 30/12/2026 12h | Pendente | feito pelo Freitas depois do commit final |