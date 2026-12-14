# Modelo da Gold

## Modelo em estrela
Dimensões, fatos e pontes da camada Gold.

```mermaid
erDiagram
  dim_categoria ||--o{ ponte_evento_categoria : categoria
  fato_evento ||--o{ ponte_evento_categoria : evento
  dim_fonte ||--o{ ponte_evento_fonte : fonte
  fato_evento ||--o{ ponte_evento_fonte : evento
  fato_evento ||--o{ fato_evento_observacao : evento
  dim_calendario ||--o{ fato_evento_observacao : data
  dim_pais ||--o{ fato_evento : pais
  dim_pais ||--o{ fato_indicador_pais : pais
  dim_calendario ||--o{ fato_clima_ponto_dia : data
```

| Tabela | Grão | Principais colunas |
|---|---|---|
| dim_categoria | 1 linha por categoria EONET | categoria_id, titulo, descricao |
| dim_fonte | 1 linha por fonte EONET | fonte_id, titulo, url |
| dim_pais | 1 linha por país do Natural Earth | pais_ne_id, nome_pt, wb_pais_id, regiao, faixa_renda |
| dim_calendario | 1 linha por dia | data, ano, mes, trimestre |
| fato_evento | 1 linha por evento | evento_id, titulo, data_inicio, data_fim, aberto, duracao_dias, iso3 |
| ponte_evento_categoria | evento x categoria | evento_id, categoria_id |
| ponte_evento_fonte | evento x fonte | evento_id, fonte_id |
| fato_evento_observacao | evento x data da geometria | evento_id, data, longitude, latitude, magnitude_valor, magnitude_unidade |
| fato_clima_ponto_dia | ponto x dia | lat_ponto, lon_ponto, data, temp_max, temp_min, temp_media, chuva_mm, vento, umidade |
| fato_indicador_pais | país x indicador x ano | iso3, indicador, ano, valor |
| agg_eventos_categoria_mes | categoria x mês | eventos_iniciados, eventos_fechados |
| agg_anomalia_clima_evento | evento | temp_max_evento, temp_max_30d_antes, chuva_evento, chuva_30d_antes |
| agg_eventos_pais_ano | país x ano | eventos, populacao, eventos_por_milhao_hab, faixa_renda |

- Implementado no notebook `04_gold` em 10/12/2026; colunas e regras em `docs/04-dados/dicionario-gold.md`.
- O ponto do clima é a coordenada arredondada para a grade usada na extração. O passo de arredondamento é uma regra nossa e fica documentado na Silver.
