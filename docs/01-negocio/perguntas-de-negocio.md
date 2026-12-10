# Perguntas de negócio (mínimo 4, seção 3.4)

| # | Pergunta | Tabela Gold prevista | Depende de |
|---|---|---|---|
| PN-01 | Quantos eventos começam por categoria e por mês, e qual a tendência? | `fato_evento`, `agg_eventos_categoria_mes` | EONET |
| PN-02 | Quanto tempo cada categoria de evento fica ativa (duração média e mediana) e quais eventos duraram mais (ranking)? | `fato_evento` | EONET |
| PN-03 | Nos dias de evento, o clima no local foi diferente dos 30 dias anteriores no mesmo ponto (temperatura máxima, chuva, vento)? | `fato_clima_ponto_dia`, `agg_anomalia_clima_evento` | EONET + POWER |
| PN-04 | Quais países concentram mais eventos por milhão de habitantes, e como isso varia por faixa de renda? | `agg_eventos_pais`, `dim_pais` | EONET + World Bank + ADR-012 |
| PN-05 | Quais tempestades tiveram maior magnitude registrada e como a magnitude evoluiu ao longo do evento? | `fato_evento_observacao` | EONET (magnitude, A validar) |
| PN-06 | Quais eventos estão abertos agora e há quantos dias? | `fato_evento` | EONET |

A PN-04 depende da ADR-012. Se a ligação com país não for possível, ela é trocada por uma visão por região geográfica definida pela própria consulta (`bbox`), sem atribuir país.
