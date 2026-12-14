# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 09 Funções da Gold para agentes (MCP)
# MAGIC **O que faz:** cria 3 funções SQL no schema `gold`, com comentário na função e em cada parâmetro.
# MAGIC **Por quê:** o servidor MCP gerenciado de funções do Unity Catalog (`/api/2.0/mcp/functions/<catalogo>/gold`) transforma cada função em uma ferramenta para agentes (Claude Code, Genie Code, AI Playground). O comentário vira a descrição da ferramenta, e o acesso segue as permissões do Unity Catalog.
# MAGIC **Resultado esperado:** `fn_eventos_pais`, `fn_eventos_abertos` e `fn_clima_evento` em `gold`, cada uma testada no fim do notebook.

# COMMAND ----------

# DBTITLE 1,Parâmetros (widgets)
dbutils.widgets.text("catalogo", "ft03_final")  # catálogo do projeto
CATALOGO = dbutils.widgets.get("catalogo").strip()  # lido uma vez
import re  # validação do nome do catálogo
assert re.fullmatch(r"[a-z][a-z0-9_]*", CATALOGO), f"Catálogo inválido: {CATALOGO!r}"  # BP-04: o widget vira nome no SQL; só minúsculas, números e _
G = f"{CATALOGO}.gold"  # prefixo
print(CATALOGO)  # conferência

# COMMAND ----------

# DBTITLE 1,fn_eventos_pais: eventos de um país por ano, por milhão de habitantes
spark.sql(f"""
CREATE OR REPLACE FUNCTION {G}.fn_eventos_pais(
    p_pais STRING COMMENT 'Parte do nome do país em português ou inglês, ex.: Brasil, Australia',
    p_ano INT DEFAULT NULL COMMENT 'Ano de início dos eventos; nulo traz todos os anos')
RETURNS TABLE (pais STRING, ano INT, eventos BIGINT, populacao DOUBLE, eventos_por_milhao_hab DOUBLE)
COMMENT 'Radar de eventos naturais: quantidade de eventos (NASA EONET) iniciados por ano em um país, com a população do World Bank e a taxa por milhão de habitantes. O país é o da 1ª observação do evento.'
RETURN
    SELECT a.nome_pt, a.ano, a.eventos, a.populacao, a.eventos_por_milhao_hab
    FROM {G}.agg_eventos_pais_ano a JOIN {G}.dim_pais d USING (pais_ne_id)
    WHERE (d.nome_pt ILIKE '%' || p_pais || '%' OR d.nome ILIKE '%' || p_pais || '%')
      AND (p_ano IS NULL OR a.ano = p_ano)
    ORDER BY a.ano DESC, a.nome_pt
""")

# COMMAND ----------

# DBTITLE 1,fn_eventos_abertos: eventos ainda abertos, por categoria
spark.sql(f"""
CREATE OR REPLACE FUNCTION {G}.fn_eventos_abertos(
    p_categoria STRING DEFAULT NULL COMMENT 'Parte do nome da categoria em inglês, ex.: Wildfires, Severe Storms, Volcanoes; nulo traz todas',
    p_limite INT DEFAULT 20 COMMENT 'Máximo de linhas, do evento mais longo para o mais curto')
RETURNS TABLE (evento_id STRING, titulo STRING, categoria STRING, pais STRING, data_inicio DATE, duracao_dias INT)
COMMENT 'Radar de eventos naturais: eventos do NASA EONET que ainda estão abertos, com categoria, país da 1ª observação e dias desde o início.'
RETURN
    SELECT evento_id, titulo, categoria, pais, data_inicio, duracao_dias FROM (
        SELECT e.evento_id, e.titulo, c.titulo AS categoria, d.nome_pt AS pais, e.data_inicio, e.duracao_dias,
               row_number() OVER (ORDER BY e.duracao_dias DESC, e.evento_id) AS n
        FROM {G}.fato_evento e
        JOIN {G}.dim_categoria c USING (categoria_id)
        LEFT JOIN {G}.dim_pais d USING (pais_ne_id)
        WHERE e.aberto AND (p_categoria IS NULL OR c.titulo ILIKE '%' || p_categoria || '%'))
    WHERE n <= p_limite  -- LIMIT não aceita parâmetro em função SQL
    ORDER BY duracao_dias DESC
""")

# COMMAND ----------

# DBTITLE 1,fn_clima_evento: clima durante um evento contra os 30 dias anteriores
spark.sql(f"""
CREATE OR REPLACE FUNCTION {G}.fn_clima_evento(
    p_evento_id STRING COMMENT 'Id do evento no EONET, ex.: EONET_12345 (use fn_eventos_abertos para achar ids)')
RETURNS TABLE (evento_id STRING, titulo STRING, dias_evento BIGINT, dias_antes BIGINT, temp_max_evento_c DOUBLE, temp_max_antes_c DOUBLE,
               chuva_evento_mm_dia DOUBLE, chuva_antes_mm_dia DOUBLE, vento_evento_m_s DOUBLE, vento_antes_m_s DOUBLE)
COMMENT 'Radar de eventos naturais: clima do NASA POWER no ponto do evento, média dos dias do evento contra a média dos 30 dias anteriores, com quantos dias entraram em cada média. Só existe para os eventos da amostra com clima carregado.'
RETURN
    SELECT a.evento_id, e.titulo, a.dias_evento, a.dias_antes, a.temp_max_evento_c, a.temp_max_antes_c,
           a.chuva_evento_mm_dia, a.chuva_antes_mm_dia, a.vento_evento_m_s, a.vento_antes_m_s
    FROM {G}.agg_anomalia_clima_evento a JOIN {G}.fato_evento e USING (evento_id)
    WHERE a.evento_id = p_evento_id
""")

# COMMAND ----------

# DBTITLE 1,Teste das 3 funções
display(spark.sql(f"SELECT * FROM {G}.fn_eventos_pais('Austr', 2026)"))
display(spark.sql(f"SELECT * FROM {G}.fn_eventos_abertos('Volcan', 5)"))
exemplo = spark.sql(f"SELECT evento_id FROM {G}.agg_anomalia_clima_evento LIMIT 1").first()  # um evento com clima
if exemplo:
    display(spark.sql(f"SELECT * FROM {G}.fn_clima_evento(:evento)", args={"evento": exemplo.evento_id}))  # valor vindo do dado vai por marcador (MLH-12)
display(spark.sql(f"SELECT routine_name, comment FROM {CATALOGO}.information_schema.routines WHERE routine_schema = 'gold' ORDER BY routine_name"))  # SHOW FUNCTIONS IN outro catálogo falha (CROSS_CATALOG_SCHEMA_REFERENCE)