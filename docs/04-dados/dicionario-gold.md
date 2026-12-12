# Dicionário de dados: Gold

Notebook `04_gold`. Cada tabela é recriada inteira a partir da Silver (`CREATE OR REPLACE TABLE`); a versão anterior fica no histórico do Delta (`DESCRIBE HISTORY`). Todas as colunas têm comentário no Unity Catalog (`DESCRIBE TABLE ft03_final.gold.<tabela>`); a tabela abaixo resume grão, chave e regras.

| Tabela | Grão (chave) | Origem | Regras e observações |
|---|---|---|---|
| dim_calendario | dia (data) | Cálculo | do primeiro dia com dado até hoje |
| dim_categoria | categoria (categoria_id) | Silver EONET | nomes em inglês, como na fonte |
| dim_fonte | fonte (fonte_id) | Silver EONET | |
| dim_pais | país do Natural Earth (pais_ne_id) | Silver referência + World Bank | `wb_pais_id`: par com o World Bank por `WB_A3`, depois `ISO_A3_EH`, depois `ISO_A3` (coluna `par_world_bank_por`, OB-38); nulo quando nenhum casa |
| fato_evento | evento (evento_id) | Silver EONET | `duracao_dias` = fechamento (ou hoje, se aberto) menos início; país da 1ª observação (ADR-012) |
| ponte_evento_categoria | evento x categoria | Silver EONET | |
| ponte_evento_fonte | evento x fonte | Silver EONET | |
| fato_evento_observacao | observação (geometria_id) | Silver EONET | país da própria observação |
| fato_clima_ponto_dia | ponto x dia | Silver POWER | só os pontos do recorte da D-14 |
| fato_indicador_pais | país x ano (wb_pais_id, ano) | Silver World Bank | sem agregados (RQ-07); população e PIB per capita em colunas |
| agg_eventos_categoria_mes | categoria x mês | Cálculo | PN-01; iniciados pela 1ª observação, fechados pelo `closed` |
| agg_anomalia_clima_evento | evento | Cálculo | PN-03; dias do evento = 1ª a última observação; antes = 30 dias anteriores; só eventos com clima nos dois períodos |
| agg_eventos_pais_ano | país x ano | Cálculo | PN-04; população do ano ou do último ano anterior publicado (regra nossa); `eventos_por_milhao_hab` = eventos / (população / 1.000.000) |
