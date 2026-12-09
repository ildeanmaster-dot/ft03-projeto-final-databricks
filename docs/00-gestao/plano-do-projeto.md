# Plano do projeto

Versão 0.1, 09/12/2026.

## 1. Objetivo
Entregar um pipeline end-to-end no Databricks que atenda o escopo **Pleno** do enunciado: ingestão resiliente de API REST com vários endpoints relacionados, medalhão no Unity Catalog, carga incremental idempotente, recursos Delta, Job parametrizado e (opcional) AI/BI Dashboard.

## 2. Escolha da API
Decidido em 09/12/2026 (D-03): **Banco Central do Brasil** (Olinda OData + SGS). Detalhes e comparação em [ADR-001](../02-arquitetura/adr/ADR-001-escolha-da-api.md).

| Opção | Endpoints | Aninhamento | Incremental | Pontos fortes | Pontos fracos |
|---|---|---|---|---|---|
| **A. BCB (recomendada)** | PTAX `Moedas` (dimensão) + `CotacaoMoedaPeriodo` (fato) + Focus `ExpectativasMercadoAnuais` (fato) + SGS (séries realizadas) | OData `value[]`, metadados `@odata.context`; SGS em lista | `$filter` por data, `$top`/`$skip`, janela de datas no SGS | API citada pelo instrutor (caso real na Petrobras), relação dimensão/fato natural, volume alto no Focus, domínio novo para ele | JSON pouco profundo; precisa de chamada por moeda (é justamente a relação) |
| B. IBGE (Localidades + Agregados/SIDRA) | estados, municípios, agregados com séries | muito aninhado (`resultados[].series[].serie{periodo:valor}`) | por período e localidade | skill `ibge-apis-docs` pronta, aninhamento forte | limite real ~50 mil valores (HTTP 500), sem paginação de verdade, incremental fraco (dados anuais/mensais) |
| C. Open-Meteo (várias cidades) | archive + forecast | arrays paralelos | janela de datas | conhecida do projeto anterior | repete o projeto Sismos x Clima; só uma entidade de verdade |

## 3. Entidades (opção A)
| Entidade | Endpoint | Papel | Chave de negócio | Incremental |
|---|---|---|---|---|
| moedas | PTAX `Moedas` | dimensão | `simbolo` | carga completa pequena, MERGE com hash |
| cotacoes_ptax | PTAX `CotacaoMoedaPeriodo(moeda, dataInicial, dataFinalCotacao)` | fato | `moeda` + `dataHoraCotacao` + `tipoBoletim` | janela desde a última `dataHoraCotacao` (watermark) |
| expectativas_focus | Expectativas `ExpectativasMercadoAnuais` | fato | `Indicador` + `IndicadorDetalhe` + `Data` + `DataReferencia` + `baseCalculo` (A validar) | `$filter=Data ge 'watermark'` + paginação `$top/$skip` |
| series_sgs | SGS `bcdata.sgs.{codigo}/dados` (IPCA 433, Selic meta 432, dólar 1; códigos A validar) | fato realizado | `codigo_serie` + `data` | `dataInicial`/`dataFinal` |

Relacionamentos: moeda -> cotações; indicador Focus (ex.: IPCA, Selic, Câmbio) -> série realizada do SGS; a dimensão de calendário liga tudo pela data.

## 4. Desenho das camadas
| Camada | Objeto | Conteúdo |
|---|---|---|
| Landing | volume `ft03_final.landing.raw` | JSON exatamente como veio, em `/{entidade}/ano=AAAA/mes=MM/dia=DD/{entidade}_{timestamp}_{pagina}.json` |
| Bronze | `ft03_final.bronze.<entidade>` | leitura dos JSON com PySpark, estrutura original + `_ingestao_ts`, `_arquivo_origem` (`_metadata.file_path`), `_lote_id`, `_data_extracao` |
| Silver | `ft03_final.silver.<entidade>` | snake_case, tipos corretos, explode do `value[]`, nulos tratados, dedup por chave de negócio, **MERGE** (upsert idempotente) |
| Gold | `ft03_final.gold.*` | estrela: `dim_moeda`, `dim_indicador`, `dim_calendario`, `fato_cotacao_diaria`, `fato_expectativa`; agregados para as perguntas de negócio; comentários em tabelas e colunas |
| Controle | `ft03_final.controle.watermark` e `controle.execucoes` | última data carregada por entidade e log de cada execução (status HTTP, páginas, linhas) |

Mistura PySpark e SQL (pedido do instrutor, com justificativa na apresentação): ingestão e Bronze em Python/PySpark (HTTP e leitura de arquivos), Silver em PySpark (explode, window para dedup, `DeltaTable.merge`), Gold em Spark SQL (modelagem e agregação legíveis), manutenção Delta em SQL. Ver [ADR-006](../02-arquitetura/adr/ADR-006-pyspark-e-sql.md).

## 5. Equipe
Ver [equipe.md](equipe.md).

## 6. Cronograma
Ver [cronograma.md](cronograma.md).

## 7. Primeiro passo técnico (Fase 0)
Antes de qualquer código: no workspace, uma célula com `requests.get` para cada domínio (`olinda.bcb.gov.br`, `api.bcb.gov.br`) com timeout. O enunciado avisa que o serverless restringe portas e protocolos. Se algum domínio falhar, levar ao instrutor (orientação dada na reunião) e decidir o plano B.
