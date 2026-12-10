# Fonte: World Bank Indicators API v2

Fontes oficiais (lidas em 10/12/2026):
- https://datahelpdesk.worldbank.org/knowledgebase/articles/898581
- https://datahelpdesk.worldbank.org/knowledgebase/articles/898599-indicator-api-queries

Sem chave.

## Endpoints usados
| Endpoint | Uso |
|---|---|
| `/v2/country?format=json&per_page=400` | dimensão de países (inclui agregados regionais, que são filtrados na Silver) |
| `/v2/country/all/indicator/SP.POP.TOTL?format=json&date=AAAA:AAAA` | população |
| `/v2/country/all/indicator/NY.GDP.PCAP.CD?format=json&date=AAAA:AAAA` | PIB per capita (US$ correntes) |

## Regras da fonte
- Sem `format=json` a resposta vem em XML.
- `per_page` padrão 50. A resposta é `[cabeçalho, registros]`; o cabeçalho traz `page`, `pages`, `per_page` e `total`. Paginar de 1 até `pages`.
- No máximo 60 indicadores por chamada e 4.000 caracteres na URL.
- Sem ordenação controlável e sem limite de taxa publicado.

## Campos confirmados no 00e (10/12/2026)
- `/country`: `id` (3 letras, ex.: ABW), `iso2Code`, `name`, `region{id, iso2code, value}`, `adminregion`, `incomeLevel{id, iso2code, value}`, `lendingType`, `capitalCity`, `latitude`, `longitude`. 296 registros, incluindo agregados regionais.
- No `/country` o cabeçalho trouxe `per_page` como texto (`'400'`); nos indicadores, como número. O código converte com `int()`.
- Linha de indicador: `indicator{id, value}`, `country{id, value}`, `countryiso3code`, `date` (texto, ex.: `'2023'`), `value`, `unit`, `obs_status`, `decimal`.
- Os indicadores com `country/all` também trazem agregados (ex.: `AFE`, Africa Eastern and Southern). Como separar país de agregado: A validar na Silver (RQ-07).

## Testes
| Data | Notebook | Resultado |
|---|---|---|
| 10/12/2026 | 00c | `/country` 200; indicador com ReadTimeout (30 s) |
| 10/12/2026 | 00d | indicador com `mrv=3` 200 em 0,2 s; cabeçalho traz também `sourceid` e `lastupdated` |
| 10/12/2026 | 00e | `/country` 296 registros em 0,16 s; população 2023 de todos: 266 registros em 0,18 s |
