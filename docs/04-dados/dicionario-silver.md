# Dicionário de dados: Silver

Tabelas tipadas e sem duplicata, gravadas com `MERGE`. Coluna **Classe**: Origem (veio da API), Cálculo (fórmula sobre a origem) ou Regra nossa (decisão documentada do projeto). Nenhuma coluna é inferida.

## EONET (notebook `03_silver_eonet`, regras em `src/ft03/silver_eonet.py`)

### silver.eonet_eventos (chave: evento_id)
| Coluna | Tipo | Classe | Descrição |
|---|---|---|---|
| evento_id | STRING | Origem | `events[].id` |
| titulo | STRING | Origem | `events[].title` |
| descricao | STRING | Origem | `events[].description` (muitas vezes nulo na fonte) |
| link | STRING | Origem | `events[].link` |
| status | STRING | Cálculo | `aberto` quando `closed` é nulo, `fechado` caso contrário |
| fechado_em | TIMESTAMP | Origem | `events[].closed` (UTC) |
| data_inicio | DATE | Cálculo | menor `data_observacao` do evento em `eonet_geometrias` |
| data_ultima_observacao | DATE | Cálculo | maior `data_observacao` do evento em `eonet_geometrias` |
| qtd_geometrias | INT | Cálculo | observações válidas do evento |
| _lote_id | STRING | Regra nossa | lote da Bronze que deu a versão atual; o MERGE só atualiza com lote igual ou mais novo |
| _atualizado_em | TIMESTAMP | Cálculo | quando a linha foi gravada |

### silver.eonet_geometrias (chave: geometria_id)
| Coluna | Tipo | Classe | Descrição |
|---|---|---|---|
| geometria_id | STRING | Cálculo | sha256 de evento, data, tipo e coordenadas |
| evento_id | STRING | Origem | evento da observação |
| data_observacao | DATE | Cálculo | dia (UTC) de `geometry[].date` |
| data_hora_observacao | TIMESTAMP | Origem | `geometry[].date` |
| tipo_geometria | STRING | Origem | `geometry[].type` (Point ou Polygon) |
| latitude | DOUBLE | Origem / Regra nossa | Point: `coordinates[1]`. Polygon: média dos vértices do anel externo, sem o vértice de fechamento (aproximação, não é o centroide) |
| longitude | DOUBLE | Origem / Regra nossa | Point: `coordinates[0]`. Polygon: idem |
| coordenadas_json | STRING | Origem | `coordinates` em texto JSON |
| magnitude_valor | DOUBLE | Origem | `geometry[].magnitudeValue` |
| magnitude_unidade | STRING | Origem | `geometry[].magnitudeUnit` |
| _lote_id, _atualizado_em | | | como em eventos |

### silver.eonet_geometrias_rejeitadas
Mesmas colunas de `eonet_geometrias` mais `motivo`: data ausente ou fora do formato, sem ponto (tipo de geometria não tratado) ou coordenada fora de -90..90 / -180..180. O `03_silver_ordem_poligonos` acrescenta `ordem lat/lon não confirmada pelo título` (D-15) e devolve para `eonet_geometrias` os polígonos cuja ordem trocada foi confirmada.

### silver.eonet_poligonos_ordem (chave: geometria_id; notebook `03_silver_ordem_poligonos`, D-15)
Refeita inteira a cada execução. Decide a ordem das coordenadas de cada Polygon e corrige `eonet_geometrias`.

| Coluna | Descrição | Classe |
|---|---|---|
| geometria_id, evento_id, titulo | Polígono e evento | Origem |
| paises_titulo | Texto depois de `Flood in` e antes do id no título | Cálculo (regex sobre a origem) |
| paises_ne | `pais_ne_id` dos países do título achados nos nomes do Natural Earth (NAME, NAME_LONG, ADMIN, NAME_EN, BRK_NAME, GEOUNIT, FORMAL_EN) | Cálculo |
| casa_ordem_fonte, casa_ordem_trocada | O polígono, na ordem da fonte ou com os pares trocados, toca um país do título (`st_intersects`) | Cálculo |
| ordem | `fonte`, `trocada`, `nao_confirmada` (vai para as rejeitadas) ou `sem_titulo` (título fora do padrão: fica como veio) | Cálculo (regra D-15) |
| latitude, longitude | Média dos vértices do anel externo na ordem escolhida | Cálculo |

### silver.eonet_categorias (chave: categoria_id) e silver.eonet_fontes (chave: fonte_id)
| Tabela | Colunas | Classe |
|---|---|---|
| eonet_categorias | categoria_id, titulo, descricao, link | Origem (`/categories`, último lote) |
| eonet_fontes | fonte_id, titulo, site (`source`), link | Origem (`/sources`, último lote) |

### Pontes
| Tabela | Chave | Colunas | Classe |
|---|---|---|---|
| eonet_evento_categoria | evento_id, categoria_id | `events[].categories[].id` | Origem |
| eonet_evento_fonte | evento_id, fonte_id | `events[].sources[].id`, `url` | Origem |

### Watermark
Depois do MERGE, `controle.watermark` (entidade `eonet_eventos`) recebe o maior `data_observacao` da Silver, limitado a hoje (regra nossa). A próxima ingestão começa 7 dias antes.

## World Bank (notebook `03_silver_world_bank`, regras em `src/ft03/silver_world_bank.py`)

### silver.wb_paises (chave: pais_id)
| Coluna | Tipo | Classe | Descrição |
|---|---|---|---|
| pais_id | STRING | Origem | `id` do `/country` (3 letras) |
| iso2, nome | STRING | Origem | `iso2Code`, `name` |
| regiao_id, regiao | STRING | Origem | `region.id`, `region.value` |
| renda_id, faixa_renda | STRING | Origem | `incomeLevel.id`, `incomeLevel.value` |
| tipo_emprestimo | STRING | Origem | `lendingType.value` |
| capital | STRING | Origem | `capitalCity` (vazio vira nulo) |
| latitude, longitude | DOUBLE | Origem | da capital; texto na fonte, convertido |
| eh_agregado | BOOLEAN | Cálculo | `region.value` = `Aggregates` (RQ-07, conferido na Silver) |

### silver.wb_indicadores (chave: pais_id, indicador_id, ano)
| Coluna | Tipo | Classe | Descrição |
|---|---|---|---|
| pais_id | STRING | Origem | `countryiso3code` |
| pais_nome | STRING | Origem | `country.value` |
| indicador_id, indicador_nome | STRING | Origem | `indicator.id`, `indicator.value` |
| ano | INT | Origem | `date` |
| valor | DOUBLE | Origem | `value`; nulo quando a fonte não publicou o ano |
| unidade, status_observacao, casas_decimais | | Origem | `unit`, `obs_status`, `decimal` |

`silver.wb_indicadores_rejeitados`: mesmas colunas e `motivo` (sem ISO3 ou ano fora do formato).

## Referência (notebook `03_silver_referencia`)

### silver.ref_paises_poligonos (chave: pais_ne_id)
| Coluna | Tipo | Classe | Descrição |
|---|---|---|---|
| pais_ne_id | STRING | Origem | `ADM0_A3` |
| iso_a3, iso_a3_eh, wb_a3 | STRING | Origem | `ISO_A3`, `ISO_A3_EH`, `WB_A3` (`-99` quando a fonte não tem código) |
| nome, nome_pt | STRING | Origem | `NAME`, `NAME_PT` |
| continente, regiao_wb, faixa_renda_ne | STRING | Origem | `CONTINENT`, `REGION_WB`, `INCOME_GRP` |
| populacao_estimada_ne | DOUBLE | Origem | `POP_EST` (não usada nas medidas; a população vem do World Bank) |
| tipo_geometria | STRING | Origem | Polygon ou MultiPolygon |
| geometria_geojson | STRING | Origem | geometria remontada em GeoJSON para `st_geomfromgeojson` |

## Ligação evento x país (notebook `03_silver_evento_pais`, ADR-012)

### silver.eonet_geometria_pais (chave: geometria_id)
| Coluna | Tipo | Classe | Descrição |
|---|---|---|---|
| geometria_id, evento_id | STRING | Origem | da `eonet_geometrias` |
| pais_ne_id, iso_a3, wb_a3 | STRING | Cálculo | polígono que contém o ponto (`st_contains`); nulo = sem país |
| paises_encontrados | INT | Cálculo | polígonos que contêm o ponto; mais de 1 é fronteira e fica o menor `pais_ne_id` (regra nossa) |

## POWER (notebooks `03_silver_pontos_power` e `03_silver_power`)

### silver.power_pontos_alvo (chave: lat_ponto, lon_ponto)
Lista de pontos que a ingestão do POWER busca (D-14, regra nossa). Reconstruída a cada execução a partir da Silver do EONET.
| Coluna | Tipo | Classe | Descrição |
|---|---|---|---|
| lat_ponto, lon_ponto | DOUBLE | Regra nossa | 1ª observação do evento arredondada para a grade de 0,5 grau |
| inicio, fim | DATE | Cálculo | 30 dias antes da 1ª observação até a última observação dos eventos do ponto |
| eventos, categorias | | Cálculo | eventos e categorias que usam o ponto |
| recorte | STRING | Regra nossa | categoria completa ou amostra de incêndios (hash do evento, fração 0,017) |

### silver.power_clima_diario (chave: lat_ponto, lon_ponto, data)
| Coluna | Tipo | Classe | Descrição |
|---|---|---|---|
| lat_ponto, lon_ponto | DOUBLE | Regra nossa | ponto pedido, lido do nome do arquivo da Landing |
| data | DATE | Origem | chave AAAAMMDD de `properties.parameter`, em LST |
| temperatura_media_c, temperatura_max_c, temperatura_min_c | DOUBLE | Origem | T2M, T2M_MAX, T2M_MIN (°C) |
| precipitacao_mm_dia | DOUBLE | Origem | PRECTOTCORR (mm/dia) |
| vento_10m_m_s | DOUBLE | Origem | WS10M (m/s) |
| umidade_relativa_pct | DOUBLE | Origem | RH2M (%) |
| padrao_horario | STRING | Origem | `header.time_standard` |

Valor igual a `header.fill_value` (-999.0) vira nulo (RQ-05).

