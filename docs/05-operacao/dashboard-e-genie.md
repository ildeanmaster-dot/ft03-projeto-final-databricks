# Dashboard AI/BI e Genie Agent (RF-18, opcional)

## O que existe
| Item | Onde | Observação |
|---|---|---|
| Painel "Radar de eventos naturais" | `dashboards/radar_eventos_naturais.lvdash.json` | versionado no Git; aparece como painel na Git folder (Git folders para dashboards, GA em 16/07/2026) |
| Genie Agent "Radar de eventos naturais: pergunte aos dados" | criado na interface e ligado ao painel em Settings > General > Link existing Genie Agent | o Git não guarda o agente nem o warehouse do painel |

## Páginas, filtros e decisão que cada uma apoia (versão 4, 12/12/2026)
Grade de 12 colunas (`GRID_V1`), tema escuro próprio (`uiSettings.theme`), uma cor fixa por categoria (paleta Okabe-Ito, segura para daltonismo), Genie ligado no arquivo (`uiSettings.genieSpace.overrideId`). A versão 4 replica o mockup de filtros aprovado pela banca (8 perfis, rodada 6, média 9,2, menor nota 9,0) e pelo Freitas.

**Filtros globais (7):** Categoria, Ano, Mês do ano, País, Continente, Situação (aberto ou fechado) e Período (data de início do evento). Para valerem em todas as páginas, todos os datasets de evento têm as mesmas colunas de recorte, tiradas de `fato_evento` e `dim_pais` (país e continente do Natural Earth; sem país = "Sem país atribuído", eventos no mar e no gelo). A página Qualidade não recebe filtros globais (regras não têm data nem país) e a Situação atual ignora o filtro Situação (só tem abertos).

| Página | Pergunta | Filtros da página | Visuais |
|---|---|---|---|
| Panorama | onde e quando a natureza mais agiu | só os globais | 4 contadores, área mensal desde jan/2025 (PN-01), total por categoria (drill-through para o Detalhe), mapa da primeira observação em 12 meses, fontes |
| Situação atual | o que está aberto agora e há quanto tempo | tempo aberto, observado nos últimos 30 dias | 4 contadores, abertos por categoria (PN-06), mapa, lista; clique filtra a página |
| Impacto por país | onde o impacto por habitante é maior | porte do país pela população, faixa de renda | mapa e ranking de eventos por milhão recalculados depois do filtro (PN-04), eventos por faixa de renda e por porte, detalhe por país |
| Clima no evento | o clima muda quando o evento acontece | só os globais | diferenças de temperatura máxima, chuva e vento contra os 30 dias anteriores (PN-03), tabela com o n |
| Intensidade e duração | quais eventos foram mais fortes e mais longos | faixa de duração | tempestades por magnitude (PN-05), duração média dos fechados e fechados do mais longo ao mais curto (PN-02) |
| Qualidade dos dados | posso confiar nestes números | status, regra crítica | 4 contadores e regras da última execução do `06_validacao` |
| Detalhe da categoria | lista exata para investigar | categoria, fonte, busca por nome | eventos por fonte (um evento com duas fontes aparece em duas linhas) |

Os rankings não usam mais LIMIT no SQL, porque o LIMIT cortava antes do filtro: as listas vêm ordenadas e o filtro age sobre todas as linhas. Os 13 datasets e as consultas de cada widget foram executados sem erro num Spark local com o esquema da Gold. Conferido no painel publicado em 13/12/2026: eventos por milhão recalculado depois do filtro (Continente = South America: Brasil 1.227 eventos ÷ 212,8 milhões = 5,77), busca por nome com regra "contém" (`filter-text-entry`), Mês do ano em ordem de janeiro a dezembro, tabela do Clima com o n (Enchentes 881, Incêndios 626). Eventos sem data de início aparecem como "Sem data" nos filtros de Ano e Mês.

## Publicação
Desde 13/12/2026 o painel é publicado pela esteira de CI/CD: o recurso `dashboards` do bundle (`resources/painel_radar.yml`) lê `dashboards/radar_eventos_naturais.lvdash.json` e publica um painel por ambiente (dev, QA e prod, este com aprovação). Os datasets usam nomes de 2 níveis (`gold.tabela`, `controle.tabela`) e o catálogo vem do target (`dataset_catalog`: ft03_dev, ft03_qa, ft03_final). O arquivo é gerado por script; não editar o rascunho do painel na Git folder, porque o editor regrava o arquivo e o Pull dá conflito.

1. Pull na Git folder.
2. Rodar `notebooks/08a_painel_e_genie_executar`: cria ou atualiza o Genie Agent pela API (`/api/2.0/genie/spaces`). Rodar de novo atualiza o mesmo agente (procura pelo título). O painel só é publicado por aqui com o widget `publicar_painel` = `sim` no `08_painel_e_genie` (uso manual, fora da esteira).
3. No painel publicado pelo bundle: Settings > General, Enable Genie ligado e Link existing Genie Agent com o link que o `08a` imprime.

O `08_painel_e_genie` sozinho (widget `acao` = `mostrar`) só mostra o warehouse, o painel e a definição do agente.

Fonte: docs.databricks.com/aws/en/dashboards/genie-spaces (atualizada em 23/11/2026), docs.databricks.com/api/genie/v1/create-space e docs.databricks.com/aws/en/dashboards/automate/git-support.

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
Totais e contagens sempre com uma consulta de agregação (count, sum) na tabela inteira. Nunca conte as linhas de um resultado listado: o resultado mostrado é limitado a 5.000 linhas. Exemplo: total de eventos abertos = SELECT count(*) FROM ft03_final.gold.fato_evento WHERE aberto.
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
