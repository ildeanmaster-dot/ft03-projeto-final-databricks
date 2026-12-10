# FT03 Projeto Final: Pipeline End-to-End no Databricks

> Status: **planejamento** (10/12/2026). Tema: **Radar de eventos naturais**, com NASA EONET, NASA POWER e World Bank (ver [ADR-010](docs/02-arquitetura/adr/ADR-010-radar-de-eventos-naturais.md)). A ingestão roda dentro do Databricks.

Pipeline de dados ponta a ponta no Databricks: ingestão resiliente via API REST, arquitetura medalhão (Landing, Bronze, Silver, Gold) no Unity Catalog, Delta Lake e orquestração por Lakeflow Jobs.

| Item | Valor |
|---|---|
| Trilha | Fast Track 03, Engenharia de Dados |
| Nível alvo | Pleno (resiliência, incremental, modularização) |
| Ambiente | Databricks Free Edition (serverless) |
| Prazo | 30/12/2026, 12h (link do GitHub no Learning) |
| Apresentação | Ao vivo, dentro do Databricks |

## Onde está cada coisa
- Documentação completa: [docs/README.md](docs/README.md)
- Plano do projeto: [docs/00-gestao/plano-do-projeto.md](docs/00-gestao/plano-do-projeto.md)
- Arquitetura: [docs/02-arquitetura/arquitetura.md](docs/02-arquitetura/arquitetura.md)

## Estrutura prevista do repositório
```
.
├── README.md                  # README técnico (problema, API, diagrama, modelo Gold, execução)
├── docs/                      # documentação organizada por assunto
├── src/ft03/                  # código Python reaproveitado pelos notebooks
│   ├── config.py              # catálogo, schemas, caminhos do volume
│   ├── http_client.py         # sessão HTTP, retry com backoff, timeout, status
│   ├── fontes.py              # endpoints e recortes de EONET, POWER e World Bank
│   ├── landing.py             # grava JSON bruto em entidade/ano/mes/dia
│   └── controle.py            # watermark (última data carregada por entidade)
├── notebooks/
│   ├── 00_setup.sql           # catálogo, schemas, volume, tabela de controle
│   ├── 01_ingestao_api.py     # API -> Landing (widgets: fonte, data_inicio, data_fim, modo_carga)
│   ├── 02_bronze.py           # Landing -> Bronze (metadados de auditoria)
│   ├── 03_silver_*.py         # Bronze -> Silver por fonte (tipagem, explode, dedup, MERGE)
│   ├── 04_gold.sql            # Silver -> Gold (estrela + agregados)
│   ├── 05_manutencao_delta.sql# OPTIMIZE, VACUUM, DESCRIBE HISTORY, time travel
│   └── 06_validacao.py        # conferência de cada camada (só leitura)
├── jobs/                      # definição do Job (JSON) sem caminhos pessoais
├── dashboards/                # export do AI/BI Dashboard (opcional)
├── evidencias/                # prints do DAG e da execução concluída
└── tests/                     # testes do cliente HTTP e da paginação
```
