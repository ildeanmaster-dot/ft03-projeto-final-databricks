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

## Testes
| Data | Notebook | Resultado |
|---|---|---|
| 10/12/2026 | 00c | `/country` 200; indicador com ReadTimeout (30 s) |
| 10/12/2026 | 00d | indicador com `mrv=3` 200 em 0,2 s; cabeçalho traz também `sourceid` e `lastupdated` |
