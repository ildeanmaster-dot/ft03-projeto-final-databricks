# Dicionário de dados: Landing

Volume `ft03_final.landing.raw`. Cada arquivo tem o conteúdo da resposta da API sem alteração de campo ou valor; o JSON é regravado com `json.dumps`, por isso o tamanho em bytes difere do original (OB-23). Pastas por data de extração (`ano=AAAA/mes=MM/dia=DD`).

| Entidade (pasta) | Origem | Um arquivo por | Estrutura (00e, 10/12/2026) |
|---|---|---|---|
| eonet_categorias | `/api/v3/categories` | execução | `{title, description, link, categories[]}` |
| eonet_fontes | `/api/v3/sources` | execução | `{title, description, link, sources[]}` |
| eonet_eventos | `/api/v3/events` | janela de 31 dias (`_AAAAMMDD_AAAAMMDD`) e `_abertos` | `{title, description, link, events[{id, title, description, link, closed, categories[{id, title}], sources[{id, url}], geometry[{date, type, coordinates, magnitudeValue, magnitudeUnit}]}]}` |
| power_clima_diario | `/api/temporal/daily/point` | ponto e período | `{type, geometry, properties{parameter{T2M{AAAAMMDD: valor}, ...}}, header, messages, parameters, times}` |
| wb_paises | `/v2/country` | página | `[cabeçalho{page, pages, per_page, total}, [ {id, iso2Code, name, region, incomeLevel, ...} ]]` |
| wb_indicadores | `/v2/country/all/indicator/{codigo}` | indicador e página | `[cabeçalho{..., sourceid, lastupdated}, [ {indicator, country, countryiso3code, date, value, unit, obs_status, decimal} ]]` |
| referencia_paises | Natural Earth 110m | carga única | GeoJSON `FeatureCollection` com 177 países |

Controle: `controle.arquivos` (um registro por arquivo, com sha256) e `controle.execucoes` (um registro por chamada HTTP).
