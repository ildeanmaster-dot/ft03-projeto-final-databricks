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
Mesmas colunas de `eonet_geometrias` mais `motivo`: data ausente ou fora do formato, sem ponto (tipo de geometria não tratado) ou coordenada fora de -90..90 / -180..180.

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
