# Cronograma

> Atualizado em 14/12/2026

Prazo final: **30/12/2026, 12h**. Cada fase termina com algo executável no workspace. A construção terminou antes do previsto (F1 a F7 entre 10 e 12/12, CI/CD em 13/12); as datas abaixo são as do plano, e a coluna Situação mostra o real.

| Fase | Datas | Entrega | Papel principal | Situação |
|---|---|---|---|---|
| F0 Decisão e ambiente | 09 a 10/12 | API decidida (ADR-001), conta Databricks conferida, teste de rede dos domínios, catálogo/schemas/volume criados, repositório público criado | Arquiteto, DataOps | Concluída em 10/12 (tema trocado para o Radar, ADR-010) |
| F1 Ingestão | 11 a 13/12 | `src/ft03` (HTTP, retry, paginação, landing, watermark) + `01_ingestao_api` gravando no volume | Ingestão | Concluída em 10/12 |
| F2 Bronze | 14/12 | `02_bronze` com metadados de auditoria | Spark/Delta | Concluída em 10/12 |
| F3 Silver | 15 a 17/12 | `03_silver` com tipagem, explode, dedup e MERGE idempotente | Spark/Delta, QA | Concluída entre 10 e 12/12 |
| F4 Gold | 18 a 19/12 | estrela + agregados + comentários no UC | Analytics engineer | Concluída entre 10 e 12/12 |
| F5 Delta | 20/12 | `05_manutencao_delta`: history, time travel, OPTIMIZE, VACUUM | Performance | Concluída em 10/12 |
| F6 Job | 21 a 22/12 | Job multi-tarefa com parâmetros e evidências | DataOps | Concluída em 12/12; prints da versão de 20 tarefas pendentes (DT-01) |
| F7 Dashboard (opcional) | 23/12 | AI/BI Dashboard sobre a Gold | BI | Concluída em 12/12 (com Genie Agent) |
| CI/CD (extra, ADR-013) | 12 e 13/12 | bundle com dev, QA e prod; CI e CD no GitHub Actions | DataOps | Concluída em 13/12 |
| F8 Documentação | 26 a 27/12 | README técnico, docs, clone limpo validado | Documentador, Segurança | Em andamento (auditoria de 14/12) |
| F9 Ensaio | 28 a 29/12 | banca simulada e ajustes | Banca | Pendente |
| Entrega | 30/12 até 12h | link no Learning | Freitas | Pendente |

Folga: 24, 25 e 31/12 não têm tarefa (feriado e margem).
