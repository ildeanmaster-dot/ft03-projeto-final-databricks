# Plano do projeto

Versão 0.2, 10/12/2026. A versão 0.1 (Banco Central) foi substituída: ver ADR-010 e ADR-011.

## 1. Objetivo
Entregar um pipeline end-to-end no Databricks que atenda o escopo **Pleno** do enunciado:
- ingestão resiliente de API REST com vários endpoints relacionados, rodando dentro do Databricks;
- medalhão no Unity Catalog;
- carga incremental idempotente;
- recursos Delta (Time Travel, OPTIMIZE, VACUUM);
- Job parametrizado;
- AI/BI Dashboard (opcional).

## 2. Tema e APIs
Decidido em 10/12/2026 (D-10): **Radar de eventos naturais**. Comparação em [ADR-010](../02-arquitetura/adr/ADR-010-radar-de-eventos-naturais.md).

| API | Papel | Host (200 no serverless em 10/12/2026) |
|---|---|---|
| NASA EONET v3 | eventos naturais (incêndios, tempestades, vulcões, gelo) e suas dimensões | eonet.gsfc.nasa.gov |
| NASA POWER (Daily) | clima diário no ponto e no período de cada evento | power.larc.nasa.gov |
| World Bank Indicators v2 | países e indicadores (população, PIB per capita) | api.worldbank.org |
| Natural Earth (arquivo de referência) | polígonos de países para ligar evento e país (ADR-012, aceita em 10/12/2026) | raw.githubusercontent.com |

## 3. Entidades
Nomes de campos marcados (A validar) dependem do notebook 00e.

| Entidade | Endpoint | Papel | Chave de negócio | Incremental |
|---|---|---|---|---|
| eonet_categorias | `/api/v3/categories` | dimensão | `id` | carga completa pequena, MERGE |
| eonet_fontes | `/api/v3/sources` | dimensão | `id` | carga completa pequena, MERGE |
| eonet_eventos | `/api/v3/events?status=all&start=&end=` | fato (aninhado: `categories[]`, `sources[]`, `geometry[]`) | `id` do evento | janela de datas desde a watermark menos sobreposição, MERGE por `id` |
| eonet_eventos_abertos | `/api/v3/events?status=open` | atualização dos eventos ainda abertos | `id` | toda execução, MERGE por `id` (evento ganha geometria nova ou fecha) |
| power_clima_diario | `/api/temporal/daily/point` | fato | ponto (lat, lon arredondados) + data | só pontos e dias de eventos novos ou abertos, lidos da Silver de eventos |
| wb_paises | `/v2/country` | dimensão | `id` (ISO 3 letras, A validar) | carga completa, MERGE |
| wb_indicadores | `/v2/country/all/indicator/{codigo}` | fato | país + indicador + ano | recorte por `date`, MERGE (valores antigos podem ser revisados) |
| ref_paises_poligonos | arquivo GeoJSON do Natural Earth | referência | código ISO (A validar) | carga única, só repete se o arquivo mudar |

Relacionamentos:
- evento -> categoria e evento -> fonte (muitos para muitos, tabelas ponte);
- evento -> geometrias (1 para muitos, por data);
- geometria -> clima do ponto e do dia;
- evento -> país (ADR-012) -> indicadores do país.

## 4. Camadas
| Camada | Objeto | Conteúdo |
|---|---|---|
| Landing | volume `ft03_final.landing.raw` | JSON como veio, em `/{fonte}_{entidade}/ano=AAAA/mes=MM/dia=DD/{entidade}_{timestamp}_{parte}.json` |
| Bronze | `ft03_final.bronze.<fonte>_<entidade>` | JSON lido com PySpark, estrutura original + `_ingestao_ts`, `_arquivo_origem` (`_metadata.file_path`), `_lote_id` |
| Silver | `ft03_final.silver.*` | snake_case, tipos, explode das listas, nulos tratados, dedup, **MERGE** |
| Gold | `ft03_final.gold.*` | estrela com dimensões e fatos, agregados das perguntas de negócio, comentários |
| Controle | `ft03_final.controle.watermark` e `controle.execucoes` | watermark por entidade e log de cada execução (status HTTP, tentativas, linhas) |

PySpark e SQL (ADR-006):
- ingestão e Bronze em Python (HTTP e leitura de arquivos);
- Silver em PySpark (explode, janela para dedup, `DeltaTable.merge`);
- ligação com país e Gold em Spark SQL (funções ST e modelagem legível);
- manutenção Delta em SQL.

## 5. Equipe e cronograma
Ver [equipe.md](equipe.md) e [cronograma.md](cronograma.md).

## 6. Próximo passo técnico
Rodar o notebook `00e_descoberta_formato_apis` para confirmar os nomes de campos, o formato do POWER, o arquivo de fronteiras e as funções ST. Depois disso: `00_setup` e `01_ingestao_api`.
