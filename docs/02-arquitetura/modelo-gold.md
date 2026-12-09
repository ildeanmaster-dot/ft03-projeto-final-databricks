# Modelo da Gold (proposta)

```mermaid
erDiagram
  dim_calendario ||--o{ fato_cotacao_diaria : data
  dim_moeda ||--o{ fato_cotacao_diaria : moeda
  dim_calendario ||--o{ fato_expectativa : data
  dim_indicador ||--o{ fato_expectativa : indicador
  dim_indicador ||--o{ fato_realizado : indicador
```

| Tabela | Grão | Principais colunas |
|---|---|---|
| dim_moeda | 1 linha por moeda | simbolo, nome, tipo_moeda |
| dim_indicador | 1 linha por indicador | indicador, unidade, codigo_sgs |
| dim_calendario | 1 linha por dia | data, ano, mes, dia_util |
| fato_cotacao_diaria | moeda x dia (boletim de fechamento) | cotacao_compra, cotacao_venda, spread, variacao_dia_pct, variacao_mes_pct |
| fato_expectativa | indicador x data da pesquisa x ano de referência | mediana, media, desvio_padrao, minimo, maximo, numero_respondentes |
| fato_realizado | indicador x período | valor |
| agg_volatilidade_moeda | moeda x mês | desvio_variacao, ranking |
| agg_erro_expectativa | indicador x ano de referência x data | mediana_focus, valor_realizado, erro_absoluto |

Nomes de colunas da fonte: A validar na F1.
