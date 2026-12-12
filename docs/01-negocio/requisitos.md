# Requisitos e matriz de aceite

Fonte: enunciado FT03 Projeto Final (PDF) e reunião de lançamento.

| ID | Requisito | Seção | Evidência prevista | Status |
|---|---|---|---|---|
| RF-01 | Pelo menos 2 entidades relacionadas | 02 | EONET (eventos, categorias, fontes), POWER, World Bank (países, indicadores) | Planejado |
| RF-02 | JSON com estruturas aninhadas | 02 | explode de `categories[]`, `sources[]` e `geometry[]` do EONET | Planejado |
| RF-03 | Recorte/paginação para incremental | 02 | janela `start`/`end` no EONET, `page`/`pages` no World Bank, watermark | Planejado |
| RF-04 | Extração resiliente (paginação, status HTTP, falhas temporárias, limites) | 3.1 | `src/ft03/http_client.py` + testes | Planejado |
| RF-05 | Landing em volume UC, entidade/ano/mês/dia | 3.1 | listagem do volume | Planejado |
| RF-06 | Bronze Delta fiel + metadados de auditoria | 3.2 | colunas `_ingestao_ts`, `_arquivo_origem`, `_lote_id` | Planejado |
| RF-07 | Silver: tipagem, snake_case, textos normalizados | 3.3 | `DESCRIBE` das tabelas | Planejado |
| RF-08 | Silver: desaninhamento | 3.3 | explode documentado | Planejado |
| RF-09 | Silver: nulos, duplicatas, inconsistências | 3.3 | regras RQ-xx | Planejado |
| RF-10 | Silver: upsert idempotente | 3.3 | MERGE + reexecução sem duplicar | Planejado |
| RF-11 | Gold: 4+ perguntas de negócio | 3.4 | PN-01 a PN-06 | Planejado |
| RF-12 | Gold: cruzamentos, métricas derivadas, rankings, visões temporais | 3.4 | modelo estrela | Planejado |
| RF-13 | Time Travel e histórico | 3.5 | `DESCRIBE HISTORY` + `VERSION AS OF` | Planejado |
| RF-14 | OPTIMIZE e retenção (VACUUM) | 3.5 | notebook 05 | Planejado |
| RF-15 | Comentários em tabelas e colunas (Gold no mínimo) | 3.5 | Catalog Explorer | Planejado |
| RF-16 | Notebooks com widgets | 3.6 | `catalogo`, `fonte`, `data_inicio`, `data_fim`, `modo_carga`, `max_pontos_power` | Planejado |
| RF-17 | Job multi-tarefa com dependências e repasse de parâmetros | 3.6 | DAG + execução Succeeded | Planejado |
| RF-18 | AI/BI Dashboard (opcional) | 3.6 | painel `dashboards/radar_eventos_naturais` publicado, com Genie Agent ligado | Feito em 12/12/2026 |
| RNF-01 | UC em 3 níveis (catálogo.esquema.tabela) | 01 | nomes totalmente qualificados | Planejado |
| RNF-02 | Mistura de PySpark e SQL com justificativa | reunião | ADR-006 | Planejado |
| RNF-03 | Modularização e reuso de código (Pleno) | 04 | `src/ft03` importado pelos notebooks | Planejado |
| RNF-04 | Sem credenciais no Git | 05 | revisão de segurança | Planejado |
| RNF-05 | README técnico completo | 05 | README | Planejado |
