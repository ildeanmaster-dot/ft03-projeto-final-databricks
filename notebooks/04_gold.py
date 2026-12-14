# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 04 Gold: modelo em estrela e respostas às perguntas de negócio
# MAGIC **O que faz:** monta as dimensões, os fatos e os agregados da Gold a partir da Silver e responde às PN-01 a PN-06.
# MAGIC **Por quê:** a Silver é organizada por fonte; a Gold é organizada para a pergunta (ADR-006). Cada tabela é recriada inteira a partir da Silver: é pequena, o resultado é sempre o mesmo para a mesma Silver e o histórico fica no Time Travel do Delta.
# MAGIC **Resultado esperado:** 13 tabelas em `gold`, todas com comentário de tabela e de coluna, e uma tabela de resposta por pergunta no fim.
# MAGIC
# MAGIC | Tabela | Grão | Pergunta |
# MAGIC |---|---|---|
# MAGIC | dim_calendario | dia | todas |
# MAGIC | dim_categoria, dim_fonte | categoria, fonte | PN-01, PN-02 |
# MAGIC | dim_pais | país do Natural Earth, com o par do World Bank | PN-04 |
# MAGIC | fato_evento | evento | PN-01, PN-02, PN-06 |
# MAGIC | ponte_evento_categoria, ponte_evento_fonte | evento x categoria, evento x fonte | PN-01 |
# MAGIC | fato_evento_observacao | observação do evento | PN-05 |
# MAGIC | fato_clima_ponto_dia | ponto x dia | PN-03 |
# MAGIC | fato_indicador_pais | país x indicador x ano | PN-04 |
# MAGIC | agg_eventos_categoria_mes | categoria x mês | PN-01 |
# MAGIC | agg_anomalia_clima_evento | evento com clima carregado | PN-03 |
# MAGIC | agg_eventos_pais_ano | país x ano | PN-04 |

# COMMAND ----------

# DBTITLE 1,Parâmetros (widgets)
dbutils.widgets.text("catalogo", "ft03_final")  # catálogo do projeto
CATALOGO = dbutils.widgets.get("catalogo").strip()  # lido uma vez
import re  # validação do nome do catálogo
assert re.fullmatch(r"[a-z][a-z0-9_]*", CATALOGO), f"Catálogo inválido: {CATALOGO!r}"  # BP-04: o widget vira nome no SQL; só minúsculas, números e _
S, G = f"{CATALOGO}.silver", f"{CATALOGO}.gold"  # prefixos
print(CATALOGO)  # conferência

# COMMAND ----------

# DBTITLE 1,Função que recria uma tabela da Gold com comentário na tabela e em cada coluna
def literal(texto):  # texto entre aspas para SQL, com barra invertida e apóstrofo escapados (MLH-12; mesma regra do delta_util.literal_sql)
    return "'" + texto.replace("\\", "\\\\").replace("'", "\\'") + "'"

def gold(nome, comentario, consulta, colunas, cluster=None):  # CREATE OR REPLACE guarda a versão anterior no histórico do Delta
    agrupar = f"CLUSTER BY ({cluster})" if cluster else ""  # liquid clustering nas tabelas maiores
    spark.sql(f"CREATE OR REPLACE TABLE {G}.{nome} USING DELTA {agrupar} COMMENT {literal(comentario)} AS {consulta}")  # tabela inteira a partir da Silver
    for coluna, texto in colunas.items():
        spark.sql(f"ALTER TABLE {G}.{nome} ALTER COLUMN {coluna} COMMENT {literal(texto)}")  # documentação de cada coluna no Unity Catalog
    return (nome, spark.table(f"{G}.{nome}").count())  # para o resumo

resumo = []  # (tabela, linhas)

# COMMAND ----------

# DBTITLE 1,Dimensões: calendário, categoria, fonte e país
resumo.append(gold("dim_calendario", "Gold: um dia por linha, do primeiro dia com dado até hoje", f"""
    SELECT d AS data, year(d) AS ano, month(d) AS mes, quarter(d) AS trimestre, date_format(d, 'yyyy-MM') AS ano_mes,
           dayofweek(d) AS dia_semana
    FROM (SELECT explode(sequence(least((SELECT min(data_observacao) FROM {S}.eonet_geometrias),
                                        coalesce((SELECT min(data) FROM {S}.power_clima_diario), current_date())),
                                  current_date(), INTERVAL 1 DAY)) AS d)""",
    {"data": "Dia (chave)", "ano": "Ano", "mes": "Mês (1 a 12)", "trimestre": "Trimestre", "ano_mes": "Ano e mês (AAAA-MM)",
     "dia_semana": "Dia da semana (1 = domingo, padrão do Spark)"}))
resumo.append(gold("dim_categoria", "Gold: categorias de evento do NASA EONET", f"SELECT categoria_id, titulo, descricao FROM {S}.eonet_categorias",
    {"categoria_id": "Id da categoria no EONET (chave)", "titulo": "Nome da categoria (inglês, como na fonte)", "descricao": "Descrição da fonte"}))
resumo.append(gold("dim_fonte", "Gold: fontes que informam os eventos ao EONET", f"SELECT fonte_id, titulo, site FROM {S}.eonet_fontes",
    {"fonte_id": "Id da fonte (chave)", "titulo": "Nome da fonte", "site": "Página da fonte"}))
resumo.append(gold("dim_pais", "Gold: países do Natural Earth com o par do World Bank (ADR-012)", f"""
    WITH pares AS (
        SELECT r.pais_ne_id, r.nome_pt, r.nome, r.continente, w.pais_id, w.regiao, w.faixa_renda,
               CASE WHEN w.pais_id = r.wb_a3 THEN 1 WHEN w.pais_id = r.iso_a3_eh THEN 2 WHEN w.pais_id = r.iso_a3 THEN 3 END AS prioridade
        FROM {S}.ref_paises_poligonos r
        LEFT JOIN {S}.wb_paises w ON w.pais_id IN (r.wb_a3, r.iso_a3_eh, r.iso_a3) AND NOT w.eh_agregado)
    SELECT pais_ne_id, nome_pt, nome, continente, min_by(pais_id, prioridade) AS wb_pais_id,
           min_by(regiao, prioridade) AS regiao, min_by(faixa_renda, prioridade) AS faixa_renda,
           CASE min(prioridade) WHEN 1 THEN 'WB_A3' WHEN 2 THEN 'ISO_A3_EH' WHEN 3 THEN 'ISO_A3' END AS par_world_bank_por
    FROM pares GROUP BY pais_ne_id, nome_pt, nome, continente""",
    {"pais_ne_id": "ADM0_A3 do Natural Earth (chave)", "nome_pt": "Nome em português (NAME_PT)", "nome": "Nome em inglês (NAME)",
     "continente": "CONTINENT do Natural Earth", "wb_pais_id": "Código do país no World Bank (nulo: sem par por WB_A3, ISO_A3_EH nem ISO_A3)",
     "regiao": "Região do World Bank", "faixa_renda": "Faixa de renda do World Bank",
     "par_world_bank_por": "Campo do Natural Earth que casou com o World Bank (OB-38): WB_A3, depois ISO_A3_EH, depois ISO_A3"}))

# COMMAND ----------

# DBTITLE 1,Fatos de evento: evento, pontes e observações
resumo.append(gold("fato_evento", "Gold: um evento natural por linha, com duração e país", f"""
    WITH primeira AS (
        SELECT g.evento_id, p.pais_ne_id,
               row_number() OVER (PARTITION BY g.evento_id ORDER BY g.data_hora_observacao, g.geometria_id) AS n
        FROM {S}.eonet_geometrias g JOIN {S}.eonet_geometria_pais p USING (geometria_id))
    SELECT e.evento_id, e.titulo, c.categoria_id, e.status, e.status = 'aberto' AS aberto,
           e.data_inicio, to_date(e.fechado_em) AS data_fechamento, e.data_ultima_observacao,
           datediff(coalesce(to_date(e.fechado_em), current_date()), e.data_inicio) AS duracao_dias,
           e.qtd_geometrias, p.pais_ne_id
    FROM {S}.eonet_eventos e
    LEFT JOIN (SELECT evento_id, min(categoria_id) AS categoria_id FROM {S}.eonet_evento_categoria GROUP BY evento_id) c USING (evento_id)
    LEFT JOIN primeira p ON p.evento_id = e.evento_id AND p.n = 1""",
    {"evento_id": "Id do evento no EONET (chave)", "titulo": "Título do evento", "categoria_id": "Categoria (em 10/12/2026 todo evento tinha uma só; a ponte guarda todas)",
     "status": "aberto ou fechado", "aberto": "Verdadeiro quando closed é nulo na fonte", "data_inicio": "Primeira observação do evento",
     "data_fechamento": "Dia de closed (nulo se aberto)", "data_ultima_observacao": "Última observação do evento",
     "duracao_dias": "Dias entre o início e o fechamento, ou até hoje se aberto (cálculo)", "qtd_geometrias": "Observações válidas",
     "pais_ne_id": "País da 1ª observação (ADR-012); nulo = sem país"}, cluster="categoria_id, data_inicio"))
resumo.append(gold("ponte_evento_categoria", "Gold: ponte evento x categoria", f"SELECT evento_id, categoria_id FROM {S}.eonet_evento_categoria",
    {"evento_id": "Evento", "categoria_id": "Categoria"}))
resumo.append(gold("ponte_evento_fonte", "Gold: ponte evento x fonte", f"SELECT evento_id, fonte_id, url FROM {S}.eonet_evento_fonte",
    {"evento_id": "Evento", "fonte_id": "Fonte", "url": "Link da fonte para o evento"}))
resumo.append(gold("fato_evento_observacao", "Gold: uma observação (data e ponto) de um evento", f"""
    SELECT g.geometria_id, g.evento_id, g.data_observacao AS data, g.latitude, g.longitude, g.tipo_geometria,
           g.magnitude_valor, g.magnitude_unidade, p.pais_ne_id
    FROM {S}.eonet_geometrias g LEFT JOIN {S}.eonet_geometria_pais p USING (geometria_id)""",
    {"geometria_id": "Chave da observação", "evento_id": "Evento", "data": "Dia da observação", "latitude": "Latitude", "longitude": "Longitude",
     "tipo_geometria": "Point ou Polygon", "magnitude_valor": "Magnitude informada pela fonte", "magnitude_unidade": "Unidade da magnitude (ex.: kts)",
     "pais_ne_id": "País da observação (nulo = sem país)"}, cluster="data"))

# COMMAND ----------

# DBTITLE 1,Fatos de clima e de indicadores
resumo.append(gold("fato_clima_ponto_dia", "Gold: clima diário do NASA POWER por ponto da grade de 0,5 grau", f"""
    SELECT lat_ponto, lon_ponto, data, temperatura_media_c, temperatura_max_c, temperatura_min_c, precipitacao_mm_dia, vento_10m_m_s, umidade_relativa_pct
    FROM {S}.power_clima_diario""",
    {"lat_ponto": "Latitude do ponto", "lon_ponto": "Longitude do ponto", "data": "Dia (LST)", "temperatura_media_c": "T2M (°C)",
     "temperatura_max_c": "T2M_MAX (°C)", "temperatura_min_c": "T2M_MIN (°C)", "precipitacao_mm_dia": "PRECTOTCORR (mm/dia)",
     "vento_10m_m_s": "WS10M (m/s)", "umidade_relativa_pct": "RH2M (%)"}, cluster="lat_ponto, lon_ponto, data"))
resumo.append(gold("fato_indicador_pais", "Gold: população e PIB per capita por país e ano (World Bank, sem agregados)", f"""
    SELECT i.pais_id AS wb_pais_id, i.ano,
           max(CASE WHEN i.indicador_id = 'SP.POP.TOTL' THEN i.valor END) AS populacao,
           max(CASE WHEN i.indicador_id = 'NY.GDP.PCAP.CD' THEN i.valor END) AS pib_per_capita_usd
    FROM {S}.wb_indicadores i JOIN {S}.wb_paises p USING (pais_id)
    WHERE NOT p.eh_agregado GROUP BY i.pais_id, i.ano""",
    {"wb_pais_id": "Código do país no World Bank", "ano": "Ano", "populacao": "SP.POP.TOTL (nulo: não publicado)",
     "pib_per_capita_usd": "NY.GDP.PCAP.CD em US$ correntes (nulo: não publicado)"}))

# COMMAND ----------

# DBTITLE 1,Agregados das perguntas de negócio
resumo.append(gold("agg_eventos_categoria_mes", "Gold (PN-01): eventos iniciados e fechados por categoria e mês", f"""
    WITH ini AS (SELECT categoria_id, date_format(data_inicio, 'yyyy-MM') AS ano_mes, count(*) AS eventos_iniciados FROM {G}.fato_evento GROUP BY ALL),
         fim AS (SELECT categoria_id, date_format(data_fechamento, 'yyyy-MM') AS ano_mes, count(*) AS eventos_fechados
                 FROM {G}.fato_evento WHERE data_fechamento IS NOT NULL GROUP BY ALL)
    SELECT categoria_id, ano_mes, coalesce(eventos_iniciados, 0) AS eventos_iniciados, coalesce(eventos_fechados, 0) AS eventos_fechados
    FROM ini FULL JOIN fim USING (categoria_id, ano_mes)""",
    {"categoria_id": "Categoria", "ano_mes": "Mês (AAAA-MM)", "eventos_iniciados": "Eventos com 1ª observação no mês",
     "eventos_fechados": "Eventos fechados no mês"}))
resumo.append(gold("agg_anomalia_clima_evento", "Gold (PN-03): clima nos dias do evento contra os 30 dias anteriores no mesmo ponto", f"""
    WITH ponto AS (
        SELECT g.evento_id, round(floor(g.latitude / 0.5 + 0.5) * 0.5, 4) AS lat_ponto, round(floor(g.longitude / 0.5 + 0.5) * 0.5, 4) AS lon_ponto,
               row_number() OVER (PARTITION BY g.evento_id ORDER BY g.data_hora_observacao, g.geometria_id) AS n
        FROM {S}.eonet_geometrias g),
    ev AS (
        SELECT e.evento_id, e.categoria_id, e.data_inicio, e.data_ultima_observacao, p.lat_ponto, p.lon_ponto
        FROM {G}.fato_evento e JOIN ponto p ON p.evento_id = e.evento_id AND p.n = 1
        JOIN {S}.power_pontos_alvo a ON a.lat_ponto = p.lat_ponto AND a.lon_ponto = p.lon_ponto),
    dias AS (
        SELECT ev.evento_id, ev.categoria_id, ev.lat_ponto, ev.lon_ponto,
               CASE WHEN c.data BETWEEN ev.data_inicio AND ev.data_ultima_observacao THEN 'evento' ELSE 'antes' END AS periodo,
               c.temperatura_max_c, c.precipitacao_mm_dia, c.vento_10m_m_s
        FROM ev JOIN {G}.fato_clima_ponto_dia c ON c.lat_ponto = ev.lat_ponto AND c.lon_ponto = ev.lon_ponto
         AND c.data BETWEEN date_sub(ev.data_inicio, 30) AND ev.data_ultima_observacao)
    SELECT evento_id, categoria_id, lat_ponto, lon_ponto,
           count_if(periodo = 'evento') AS dias_evento, count_if(periodo = 'antes') AS dias_antes,
           round(avg(CASE WHEN periodo = 'evento' THEN temperatura_max_c END), 2) AS temp_max_evento_c,
           round(avg(CASE WHEN periodo = 'antes' THEN temperatura_max_c END), 2) AS temp_max_antes_c,
           round(avg(CASE WHEN periodo = 'evento' THEN precipitacao_mm_dia END), 2) AS chuva_evento_mm_dia,
           round(avg(CASE WHEN periodo = 'antes' THEN precipitacao_mm_dia END), 2) AS chuva_antes_mm_dia,
           round(avg(CASE WHEN periodo = 'evento' THEN vento_10m_m_s END), 2) AS vento_evento_m_s,
           round(avg(CASE WHEN periodo = 'antes' THEN vento_10m_m_s END), 2) AS vento_antes_m_s
    FROM dias GROUP BY ALL HAVING dias_evento > 0 AND dias_antes > 0""",
    {"evento_id": "Evento", "categoria_id": "Categoria", "lat_ponto": "Ponto do clima (1ª observação na grade de 0,5 grau)", "lon_ponto": "Idem",
     "dias_evento": "Dias com clima entre a 1ª e a última observação", "dias_antes": "Dias com clima nos 30 dias antes do início",
     "temp_max_evento_c": "Média de T2M_MAX nos dias do evento", "temp_max_antes_c": "Média de T2M_MAX nos 30 dias antes",
     "chuva_evento_mm_dia": "Média de chuva nos dias do evento", "chuva_antes_mm_dia": "Média de chuva nos 30 dias antes",
     "vento_evento_m_s": "Média de vento nos dias do evento", "vento_antes_m_s": "Média de vento nos 30 dias antes"}))
resumo.append(gold("agg_eventos_pais_ano", "Gold (PN-04): eventos por país e ano, por milhão de habitantes", f"""
    WITH ev AS (SELECT pais_ne_id, year(data_inicio) AS ano, count(*) AS eventos FROM {G}.fato_evento WHERE pais_ne_id IS NOT NULL GROUP BY ALL),
    pop AS (
        SELECT ev.pais_ne_id, ev.ano, max_by(i.populacao, i.ano) AS populacao, max(i.ano) AS ano_populacao
        FROM ev JOIN {G}.dim_pais d USING (pais_ne_id)
        JOIN {G}.fato_indicador_pais i ON i.wb_pais_id = d.wb_pais_id AND i.ano <= ev.ano AND i.populacao IS NOT NULL
        GROUP BY ev.pais_ne_id, ev.ano)
    SELECT ev.pais_ne_id, d.nome_pt, d.faixa_renda, ev.ano, ev.eventos, pop.populacao, pop.ano_populacao,
           round(ev.eventos / (pop.populacao / 1e6), 3) AS eventos_por_milhao_hab
    FROM ev JOIN {G}.dim_pais d USING (pais_ne_id) LEFT JOIN pop USING (pais_ne_id, ano)""",
    {"pais_ne_id": "País (Natural Earth)", "nome_pt": "Nome do país", "faixa_renda": "Faixa de renda do World Bank", "ano": "Ano de início dos eventos",
     "eventos": "Eventos iniciados no ano com 1ª observação no país", "populacao": "População do World Bank no ano, ou do último ano anterior publicado (regra nossa)",
     "ano_populacao": "Ano da população usada", "eventos_por_milhao_hab": "eventos / (populacao / 1.000.000)"}))
display(spark.createDataFrame(resumo, "tabela string, linhas long"))  # resultado da execução
dbutils.jobs.taskValues.set(key="tabelas_gold", value=len(resumo))  # para o Job

# COMMAND ----------

# DBTITLE 1,PN-01: eventos iniciados por categoria e mês (desde 2025, período da carga)
display(spark.sql(f"""
    SELECT c.titulo AS categoria, a.ano_mes, a.eventos_iniciados, a.eventos_fechados
    FROM {G}.agg_eventos_categoria_mes a JOIN {G}.dim_categoria c USING (categoria_id)
    WHERE a.ano_mes >= '2025-01' ORDER BY a.ano_mes, categoria"""))

# COMMAND ----------

# DBTITLE 1,PN-02: duração por categoria (só eventos fechados) e os 10 mais longos
display(spark.sql(f"""
    SELECT c.titulo AS categoria, count(*) AS eventos_fechados, round(avg(duracao_dias), 1) AS duracao_media_dias,
           percentile_cont(0.5) WITHIN GROUP (ORDER BY duracao_dias) AS duracao_mediana_dias, max(duracao_dias) AS duracao_max_dias
    FROM {G}.fato_evento e JOIN {G}.dim_categoria c USING (categoria_id) WHERE NOT aberto GROUP BY ALL ORDER BY duracao_media_dias DESC"""))
display(spark.sql(f"SELECT titulo, categoria_id, data_inicio, data_fechamento, duracao_dias FROM {G}.fato_evento WHERE NOT aberto ORDER BY duracao_dias DESC LIMIT 10"))

# COMMAND ----------

# DBTITLE 1,PN-03: clima nos dias do evento contra os 30 dias anteriores (média por categoria)
display(spark.sql(f"""
    SELECT c.titulo AS categoria, count(*) AS eventos_com_clima,
           round(avg(temp_max_evento_c - temp_max_antes_c), 2) AS dif_temp_max_c,
           round(avg(chuva_evento_mm_dia - chuva_antes_mm_dia), 2) AS dif_chuva_mm_dia,
           round(avg(vento_evento_m_s - vento_antes_m_s), 2) AS dif_vento_m_s
    FROM {G}.agg_anomalia_clima_evento a JOIN {G}.dim_categoria c USING (categoria_id) GROUP BY ALL ORDER BY eventos_com_clima DESC"""))

# COMMAND ----------

# DBTITLE 1,PN-04: países com mais eventos por milhão de habitantes (2025 e 2026) e por faixa de renda
display(spark.sql(f"""
    SELECT nome_pt, faixa_renda, sum(eventos) AS eventos, round(sum(eventos) / (max(populacao) / 1e6), 3) AS eventos_por_milhao_hab
    FROM {G}.agg_eventos_pais_ano WHERE ano >= 2025 AND populacao IS NOT NULL GROUP BY ALL ORDER BY eventos_por_milhao_hab DESC LIMIT 15"""))
display(spark.sql(f"""
    SELECT coalesce(faixa_renda, 'Sem par no World Bank') AS faixa_renda, sum(eventos) AS eventos, count(DISTINCT pais_ne_id) AS paises
    FROM {G}.agg_eventos_pais_ano WHERE ano >= 2025 GROUP BY ALL ORDER BY eventos DESC"""))

# COMMAND ----------

# DBTITLE 1,PN-05: tempestades com maior magnitude e evolução da magnitude
display(spark.sql(f"""
    SELECT e.titulo, o.magnitude_unidade, max(o.magnitude_valor) AS magnitude_max, min(o.data) AS primeiro_dia, max(o.data) AS ultimo_dia, count(*) AS observacoes
    FROM {G}.fato_evento_observacao o JOIN {G}.fato_evento e USING (evento_id)
    WHERE e.categoria_id = 'severeStorms' AND o.magnitude_valor IS NOT NULL GROUP BY ALL ORDER BY magnitude_max DESC LIMIT 10"""))

# COMMAND ----------

# DBTITLE 1,PN-06: eventos abertos agora e há quantos dias
display(spark.sql(f"""
    SELECT c.titulo AS categoria, count(*) AS abertos, round(avg(duracao_dias), 0) AS dias_abertos_medio, max(duracao_dias) AS dias_abertos_max
    FROM {G}.fato_evento e JOIN {G}.dim_categoria c USING (categoria_id) WHERE aberto GROUP BY ALL ORDER BY abertos DESC"""))