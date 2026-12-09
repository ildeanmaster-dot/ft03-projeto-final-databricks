# Perguntas de negócio (mínimo 4, seção 3.4)

| # | Pergunta | Tabela Gold prevista |
|---|---|---|
| PN-01 | Como evoluiu a PTAX de fechamento por moeda, com variação diária e acumulada no mês? | `fato_cotacao_diaria` |
| PN-02 | Quais moedas tiveram maior volatilidade (desvio padrão da variação diária) no período? | `agg_volatilidade_moeda` |
| PN-03 | Qual o spread médio entre compra e venda por moeda e tipo de boletim? | `fato_cotacao_diaria` |
| PN-04 | Quanto a mediana do Focus para IPCA e Selic do ano se afastou do valor realizado? | `agg_erro_expectativa` |
| PN-05 | As projeções convergiram ao longo do ano (queda do desvio padrão entre instituições)? | `fato_expectativa` |
| PN-06 | O câmbio esperado no Focus para o fim do ano bate com a PTAX realizada? | `agg_erro_expectativa` |
