# Dashboard AI/BI e Genie Agent (RF-18, opcional)

## O que existe
| Item | Onde | Observação |
|---|---|---|
| Painel "Radar de eventos naturais" | `dashboards/radar_eventos_naturais.lvdash.json` | versionado no Git; aparece como painel na Git folder (Git folders para dashboards, GA em 16/07/2026) |
| Genie Agent "Radar de eventos naturais: pergunte aos dados" | criado na interface e ligado ao painel em Settings > General > Link existing Genie Agent | o Git não guarda o agente nem o warehouse do painel |

## Páginas e decisão que cada uma apoia
| Página | Decisão | Visuais |
|---|---|---|
| Visão geral | quanto está acontecendo e em que categorias | 6 contadores, PN-01 iniciados e fechados por mês, PN-06 abertos por categoria |
| Situação atual | o que está aberto agora e há quanto tempo | PN-06 dias abertos (média e máximo) e lista dos eventos abertos com país |
| Clima e países | onde o impacto por habitante é maior e se o clima mudou no evento | PN-02 duração, 10 mais longos, PN-03 diferença de clima, PN-04 países por milhão de habitantes e por faixa de renda |
| Tempestades e qualidade | quais tempestades foram mais fortes e se o dado é confiável | PN-05 e resultado do `06_validacao` |

Todos os datasets leem `ft03_final.gold` e `ft03_final.controle.validacoes`. O dataset `ds_mapa` (primeira observação de cada evento, com latitude e longitude) existe para o mapa de pontos, montado na interface.

## Publicação
1. Abrir o painel pela Git folder (`dashboards/radar_eventos_naturais`).
2. Escolher o SQL warehouse (Serverless Starter Warehouse na Free Edition).
3. Settings > General: Enable Genie ligado; Link existing Genie Agent com a URL do agente abaixo.
4. Publish com credencial embutida (Share data permission).

Fonte: docs.databricks.com/aws/en/dashboards/genie-spaces (atualizada em 23/11/2026) e docs.databricks.com/aws/en/dashboards/automate/git-support.

## Genie Agent
Tabelas: `ft03_final.gold.fato_evento`, `fato_evento_observacao`, `dim_categoria`, `dim_pais`, `dim_calendario`, `fato_clima_ponto_dia`, `fato_indicador_pais`, `agg_eventos_categoria_mes`, `agg_anomalia_clima_evento`, `agg_eventos_pais_ano`, `ponte_evento_categoria`, `ft03_final.controle.validacoes`.

Instruções gerais (colar no campo de instruções do agente):
```
Responda sempre em português do Brasil, de forma curta, com a consulta SQL usada.
Os dados vêm do catálogo ft03_final: eventos naturais do NASA EONET desde 01/01/2025, clima diário do NASA POWER (só para os pontos do recorte do projeto) e população e PIB per capita do World Bank.
Um evento é uma linha de gold.fato_evento. aberto = true significa que o EONET ainda não fechou o evento. duracao_dias é fechamento (ou hoje, se aberto) menos início.
Categorias ficam em gold.dim_categoria; os nomes estão em inglês, como na fonte. Use o campo titulo para mostrar.
O país de um evento é o da primeira observação (pais_ne_id ligado a gold.dim_pais). Evento sem país, em geral, é tempestade no mar ou gelo marinho: diga isso só se perguntarem e chame de "sem país".
Eventos por milhão de habitantes vêm de gold.agg_eventos_pais_ano. Países sem par no World Bank não têm população.
Diferenças de clima (PN-03) vêm de gold.agg_anomalia_clima_evento: dias do evento menos os 30 dias anteriores, no mesmo ponto.
Qualidade: gold não tem erros críticos quando a última execução em ft03_final.controle.validacoes não tem status diferente de ok em regra crítica.
Não acrescente informação que não esteja nas tabelas (geografia, causas, notícias). Se a pergunta não puder ser respondida com estas tabelas, diga isso.
```

Perguntas de exemplo:
1. Quantos eventos foram iniciados por categoria em cada mês de 2026?
2. Quais eventos estão abertos há mais tempo?
3. Qual categoria fica mais tempo aberta, em média?
4. Quais países tiveram mais eventos por milhão de habitantes em 2025?
5. Nos incêndios, a temperatura máxima nos dias do evento foi maior que nos 30 dias anteriores?
6. Quais tempestades tiveram a maior magnitude?
7. A última validação de qualidade teve alguma falha crítica?
