# Roteiro técnico da demonstração

Tudo dentro do Databricks, sem slides. A coluna "Requisito" liga cada parada à matriz de [requisitos.md](../01-negocio/requisitos.md). Tempo total da apresentação: A validar com os instrutores; a ordem abaixo cabe em cerca de 15 minutos.

## Antes de começar
- Compute serverless aquecido: rodar `SELECT 1` num rascunho fora da Git folder.
- Abas abertas: Catalog Explorer em `ft03_final`, Job `ft03_radar_eventos_naturais` (última execução), notebooks `01_ingestao_api`, `03_silver_eonet`, `03_silver_ordem_poligonos`, `04_gold`, `05_manutencao_delta`, `06_validacao`, painel publicado `dashboards/radar_eventos_naturais`.
- Git folder sem alterações pendentes (OB-35).

## Ordem
| # | Onde | O que mostrar | Requisito |
|---|---|---|---|
| 1 | README no GitHub | problema, PN-01 a PN-06, diagrama medalhão | RNF-05 |
| 2 | Catalog Explorer | catálogo `ft03_final`, 5 schemas, volume `landing.raw` com pastas entidade/ano/mes/dia, comentário de tabela e coluna na Gold | RF-05, RF-15, RNF-01 |
| 3 | Job | DAG de 20 tarefas (bundle `resources/job_radar.yml`), dependências, `base_parameters` de uma tarefa, execução Succeeded | RF-17 |
| 4 | `src/ft03/http_client.py` | `STATUS_REPETIVEIS`, espera exponencial com variação, 4xx falha na hora, registro em `controle.execucoes` | RF-04 |
| 5 | `src/ft03/config.py` e `01_ingestao_api` | janela de 31 dias, sobreposição de 7 dias, watermark, widgets | RF-03, RF-16 |
| 6 | `02_bronze` | schema explícito, `_lote_id`, `_arquivo_origem`, `_ingestao_ts`, só arquivos novos | RF-06 |
| 7 | `03_silver_eonet` | `explode` de `categories`, `sources` e `geometry`, deduplicação pelo lote mais recente, MERGE, tabela `_rejeitadas` | RF-02, RF-07 a RF-10 |
| 8 | `03_silver_ordem_poligonos` | caso real de qualidade: polígonos com latitude e longitude trocadas, confirmados pelo país do título (D-15) | RF-09 |
| 9 | `04_gold` | modelo em estrela e as células de resposta PN-01 a PN-06 | RF-11, RF-12 |
| 10 | `05_manutencao_delta` | `OPTIMIZE`, `VACUUM` 168 h, `DESCRIBE HISTORY`, `VERSION AS OF` | RF-13, RF-14 |
| 11 | `06_validacao` | regras críticas e reconciliação entre camadas, tabela `controle.validacoes` | RF-09 |
| 12 | Idempotência | rodar `03_silver_eonet` de novo: mesma contagem, nova versão no histórico | RF-10 |
| 13 | Painel AI/BI | as 4 páginas, filtro de categoria, mapa, e uma pergunta ao Genie (ex.: quantos eventos estão abertos agora) | RF-18 |

## Onde está a justificativa de cada escolha
| Escolha | Documento |
|---|---|
| APIs e tema | ADR-010, ADR-011 |
| Landing em volume | ADR-002 |
| Bronze append com metadados | ADR-003 |
| MERGE na Silver | ADR-004 |
| Watermark | ADR-005 |
| PySpark e SQL | ADR-006 |
| Job com notebooks | ADR-007 |
| Ligação evento x país | ADR-012 |
| Recorte do POWER | D-14 em decisoes-e-pendencias.md |
| Ordem lat/lon dos polígonos | D-15 em decisoes-e-pendencias.md |
| Painel e Genie | dashboard-e-genie.md, OB-39, OB-40 |
