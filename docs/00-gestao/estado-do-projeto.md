# Estado do projeto

> Atualizado em 14/12/2026

Resumo: todo o obrigatório do enunciado está implementado e provado no workspace (ver [requisitos.md](../01-negocio/requisitos.md)). Prints do Job de 20 tarefas trocados em 14/12 (DT-01 resolvido). Para enviar falta: subir a documentação (DT-02), ensaiar (F9) e registrar o link no Learning até 30/12/2026 12h.

## Etapas
| Etapa | Situação | O que falta |
|---|---|---|
| F0 Decisão e ambiente (09 e 10/12) | Concluída (10/12/2026) | tema Radar de eventos naturais (D-10), rede testada nos notebooks 00 a 00e |
| F1 Ingestão (11 a 13/12) | Concluída (10/12/2026) | `src/ft03` e `01_ingestao_api` com as 4 fontes |
| F2 Bronze (14/12) | Concluída (10/12/2026) | `02_bronze` com metadados de auditoria |
| F3 Silver com MERGE (15 a 17/12) | Concluída (10 a 12/12/2026) | 7 notebooks `03_silver_*`, MERGE idempotente, rejeitadas, ordem dos polígonos (D-15) |
| F4 Gold (18 e 19/12) | Concluída (10 a 12/12/2026) | 13 tabelas comentadas, PN-01 a PN-06 |
| F5 Delta (20/12) | Concluída (10/12/2026) | `05_manutencao_delta` com OPTIMIZE, VACUUM e Time Travel |
| F6 Job (21 e 22/12) | Concluída (12/12/2026) | nada (prints de 20 tarefas em 14/12) |
| F7 Painel AI/BI opcional (23/12) | Concluída (12/12/2026) | painel v4.1 com Genie Agent; App Radar em dev |
| CI/CD (extra) | Concluída (13/12/2026) | opcionais P-14 a P-21 |
| F8 Documentação (26 e 27/12) | Em andamento (14/12/2026) | commit das docs de 13 e 14/12 (DT-02) |
| F9 Ensaio (28 e 29/12) | Pendente | banca simulada com o roteiro técnico |
| Entrega (30/12 até 12h) | Pendente | link do GitHub no Learning (Freitas) |

## Componentes
| Componente | Situação | Evidência |
|---|---|---|
| Ingestão resiliente (`src/ft03`, `01_ingestao_api`) | Implementado | 1.858 chamadas em `controle.execucoes`, nenhuma precisou de 2ª tentativa; testes do cliente HTTP |
| Landing (volume `landing.raw`) | Implementado | pastas `<entidade>/ano=/mes=/dia=` conferidas em 14/12/2026 |
| Bronze (7 tabelas) | Implementado | colunas `_ingestao_ts`, `_arquivo_origem`, `_arquivo_nome`, `_lote_id` |
| Silver (15 tabelas) | Implementado | MERGE reexecutado com 0 inseridas (histórico de `silver.eonet_eventos`) |
| Gold (13 tabelas) | Implementado | 18.912 eventos, 23.841 observações, 139.314 dias de clima (1.351 pontos), 2.387 indicadores, 177 países (14/12/2026) |
| Qualidade (`06_validacao`) | Implementado | 13 regras; críticas todas `ok` na última execução (12/12/2026) |
| Manutenção Delta (`05_manutencao_delta`) | Implementado | OPTIMIZE e VACUUM no histórico das tabelas |
| Job `ft03_radar_eventos_naturais` (20 tarefas) | Implementado | prod 14/12 com 20 de 20 tarefas `SUCCESS` (11 min 19 s); QA e dev 13/12 com 20 tarefas `SUCCESS`; agenda de prod pausada |
| Painel AI/BI e Genie Agent | Implementado | publicado pelo bundle sobre `ft03_final` |
| CI/CD (bundle, GitHub Actions) | Implementado | CD de 13/12/2026 verde (QA rodou, prod aprovado) |
| Testes `pytest` | Implementado | 18 passaram e 3 pulados (Silver pede `pyspark`, DT-03) em 14/12/2026 |
| Evidências do Job (`evidencias/`) | Implementado | DAG, linha do tempo e lista da execução de prod de 14/12/2026 (20 de 20 tarefas) |
| Portal de gestão (`portal/index.html`) | Implementado | gerado dos documentos com `python portal/gerar_portal.py` |

## Próximos passos
| # | Ação | Quem |
|---|---|---|
| 1 | Revisar e fazer o merge do pull request da branch `docs/entrega` (DT-02); o merge dispara o CD | Freitas |
| 2 | Aprovar o deploy de prod no GitHub quando o CD pedir | Freitas |
| 3 | Ensaio da apresentação com o roteiro técnico (F9) | Freitas e Claude |
| 4 | Aquecer o compute e conferir o catálogo antes da apresentação | Freitas |
| 5 | Registrar o link do GitHub no Learning até 30/12/2026 12h | Freitas |

## Histórico
| Data | Fase | Situação |
|---|---|---|
| 09/12/2026 | F0 | Enunciado lido; plano e documentação criados; API do Banco Central aceita (D-03) |
| 09/12/2026 | F0 | Repositório criado e Git folder no workspace; DNS da Free Edition bloqueia .gov.br (OB-07 a OB-10) |
| 09/12/2026 | F1 | Extração do BCB no PC com landing pelo Git (D-08, D-09) |
| 10/12/2026 | F0 | Rumo novo: API livre, ingestão dentro do Databricks (D-11). Testes 00c e 00d com cerca de 50 endpoints (OB-18, OB-19) |
| 10/12/2026 | F0 | Tema escolhido: Radar de eventos naturais (D-10). Documentação refeita; D-08 e D-09 revogadas |
| 10/12/2026 | F1 | 00e com 200 em todas as fontes (OB-20). `src/ft03` refeito para EONET, POWER e World Bank; `00_setup` com controle novo; `01_ingestao_api` escrito |
| 12/12/2026 | F6 | Job com 17 tarefas executado com sucesso (13 min 51 s na 2ª execução); D-15 (ordem dos polígonos de enchente) |
| 12/12/2026 | F7 | Painel AI/BI v4 e Genie Agent; integrações MCP (Genie, SQL, funções da Gold); Databricks App Radar em dev |
| 12/12/2026 | CI/CD | ADR-013 aceita: ambientes dev, QA e prod por catálogo (D-16, D-17) |
| 13/12/2026 | CI/CD | Bundle `ft03_radar` com Job de 20 tarefas e painel; Job e painel de prod vinculados (D-18); dev e QA com 20 de 20 tarefas; 1º CD no GitHub com QA verde e prod aprovado pelo Freitas. Detalhe em `docs/05-operacao/cicd.md` |
| 14/12/2026 | F8 | Auditoria de entrega: cada requisito conferido no código e no workspace; requisitos, README, cronograma e checklist atualizados; débito técnico e portal de gestão criados; revisão de boas práticas do código |
| 14/12/2026 | F6 | Job de prod com 20 de 20 tarefas `SUCCESS` (10h04 às 10h15, 11 min 19 s); regras críticas do `06_validacao` todas `ok` |
| 14/12/2026 | Melhorias | Onda 1 do `backlog-melhorias.md` no PC e em dev (app, `delta_util`, CI com `ruff` e pyspark, actions fixas, catálogo validado); Job de dev com 20 de 20 tarefas `SUCCESS`; prod não foi tocado |
| 14/12/2026 | Melhorias | Pull request 2 mergeado: CI com 36 testes passados (Silver incluída); CD com QA e prod `success`; App Radar de prod `ft03-radar` criado e ativo, com GRANTs em `ft03_final` |
| 14/12/2026 | Melhorias | Onda 3 em dev (branch `melhorias/onda-3`): Silver de eventos pelo `delta_util` (MLH-14), valores por marcador de parâmetro (MLH-12) e `src/ft03` como wheel instalada pelo Job (MLH-11); Job de dev com 20 de 20 tarefas `SUCCESS`; prod não foi tocado |
| 14/12/2026 | Melhorias | Pull request 3 (onda 3) mergeado: CI verde, CD com QA e prod `success`; Job de prod com a wheel 20 de 20 `SUCCESS` (13h22 às 13h37, 14 min 40 s), validações iguais à execução anterior; D-22 aprovada (booleanos mantêm `aberto`) |