# Cronograma

Prazo final: **30/12/2026, 12h**. Cada fase termina com algo executável no workspace.

| Fase | Datas | Entrega | Papel principal |
|---|---|---|---|
| F0 Decisão e ambiente | 09 a 10/12 | API decidida (ADR-001), conta Databricks conferida, teste de rede dos domínios, catálogo/schemas/volume criados, repositório público criado | Arquiteto, DataOps |
| F1 Ingestão | 11 a 13/12 | `src/ft03` (HTTP, retry, paginação, landing, watermark) + `01_ingestao_api` gravando no volume | Ingestão |
| F2 Bronze | 14/12 | `02_bronze` com metadados de auditoria | Spark/Delta |
| F3 Silver | 15 a 17/12 | `03_silver` com tipagem, explode, dedup e MERGE idempotente | Spark/Delta, QA |
| F4 Gold | 18 a 19/12 | estrela + agregados + comentários no UC | Analytics engineer |
| F5 Delta | 20/12 | `05_manutencao_delta`: history, time travel, OPTIMIZE, VACUUM | Performance |
| F6 Job | 21 a 22/12 | Job multi-tarefa com parâmetros e evidências | DataOps |
| F7 Dashboard (opcional) | 23/12 | AI/BI Dashboard sobre a Gold | BI |
| F8 Documentação | 26 a 27/12 | README técnico, docs, clone limpo validado | Documentador, Segurança |
| F9 Ensaio | 28 a 29/12 | banca simulada e ajustes | Banca |
| Entrega | 30/12 até 12h | link no Learning | Freitas |

Folga: 24, 25 e 31/12 não têm tarefa (feriado e margem).
