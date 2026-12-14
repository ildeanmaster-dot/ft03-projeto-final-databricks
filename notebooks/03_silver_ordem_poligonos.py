# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 03 Silver: ordem latitude/longitude dos polígonos (D-15, OB-36)
# MAGIC **O que faz:** para cada Polygon do EONET, testa as duas ordens das coordenadas (como veio e trocada) contra os países citados no título (`Flood in <país> <id>`), usando `st_intersects` com os polígonos do Natural Earth. Fica a ordem que cai no país do título; sem confirmação, a geometria vai para `eonet_geometrias_rejeitadas`.
# MAGIC **Por quê:** em 12/12/2026 vimos polígonos de enchente com [latitude, longitude], o contrário do GeoJSON: 46 tinham sido rejeitados por latitude acima de 90 e outros caíam no país errado (ex.: Latvia em Omã). O título e as fronteiras são dados das próprias fontes; nada é suposto.
# MAGIC **Resultado esperado:** `silver.eonet_poligonos_ordem` com a decisão de cada polígono; `eonet_geometrias` com o ponto corrigido; as linhas de país dessas geometrias apagadas para o `03_silver_evento_pais` refazer. Rodar de novo dá o mesmo resultado.

# COMMAND ----------

# DBTITLE 1,Parâmetros (widgets)
dbutils.widgets.text("catalogo", "ft03_final")  # catálogo do projeto
CATALOGO = dbutils.widgets.get("catalogo").strip()  # lido uma vez
import re  # validação do nome do catálogo
assert re.fullmatch(r"[a-z][a-z0-9_]*", CATALOGO), f"Catálogo inválido: {CATALOGO!r}"  # BP-04: o widget vira nome no SQL; só minúsculas, números e _
S, B = f"{CATALOGO}.silver", f"{CATALOGO}.bronze"  # prefixos
MOTIVO = "ordem lat/lon não confirmada pelo título"  # motivo gravado nas rejeitadas
print(CATALOGO)  # conferência

# COMMAND ----------

# DBTITLE 1,Importar as regras do repositório (src/ft03/silver_eonet.py)
import sys  # caminho de importação
import importlib.metadata as _md  # para saber se o pacote ft03 veio instalado
try:
    VERSAO_FT03 = _md.version("ft03")  # no Job, o pacote vem da wheel do ambiente do Job (MLH-11)
except _md.PackageNotFoundError:
    VERSAO_FT03 = None  # rodando à mão na Git folder: o pacote vem do src/, como antes
if VERSAO_FT03 is None:
    CAMINHO_NB = dbutils.notebook.entry_point.getDbutils().notebook().getContext().notebookPath().get()  # este notebook na Git folder
    RAIZ_REPO = "/Workspace" + CAMINHO_NB.rsplit("/notebooks/", 1)[0]  # raiz da Git folder
    if RAIZ_REPO + "/src" not in sys.path:
        sys.path.insert(0, RAIZ_REPO + "/src")  # deixa o pacote ft03 importável
    for _m in [m for m in sys.modules if m == "ft03" or m.startswith("ft03.")]:
        del sys.modules[_m]  # sempre lê a versão atual do src depois de um Pull (OB-30)
print("ft03:", f"wheel {VERSAO_FT03}" if VERSAO_FT03 else "src da Git folder")  # mostra de onde veio o código
from ft03 import silver_eonet as se  # regras testadas em tests/test_silver_eonet.py
from pyspark.sql import functions as F  # funções do Spark

# COMMAND ----------

# DBTITLE 1,Criar a tabela de decisão (só na primeira vez), com comentário em cada coluna
spark.sql(f"""CREATE TABLE IF NOT EXISTS {S}.eonet_poligonos_ordem (
    geometria_id STRING NOT NULL COMMENT 'Geometria Polygon do evento', evento_id STRING NOT NULL COMMENT 'Evento',
    titulo STRING COMMENT 'title do evento', paises_titulo STRING COMMENT 'País(es) citados no título (Flood in <país> <id>)',
    paises_ne STRING COMMENT 'pais_ne_id dos países do título encontrados no Natural Earth (vírgula)',
    casa_ordem_fonte BOOLEAN COMMENT 'Polígono na ordem da fonte toca um país do título (st_intersects)',
    casa_ordem_trocada BOOLEAN COMMENT 'Polígono com os pares trocados toca um país do título (st_intersects)',
    ordem STRING COMMENT 'fonte | trocada | nao_confirmada | sem_titulo (regra D-15)',
    latitude DOUBLE COMMENT 'Ponto final do polígono (média dos vértices na ordem escolhida)',
    longitude DOUBLE COMMENT 'Ponto final do polígono (média dos vértices na ordem escolhida)',
    _atualizado_em TIMESTAMP COMMENT 'Quando a linha foi gravada')
  USING DELTA COMMENT 'Silver: decisão da ordem latitude/longitude de cada polígono do EONET (D-15)'""")
print("tabela pronta")  # conferência

# COMMAND ----------

# DBTITLE 1,Polígonos (aceitos e rejeitados) com as duas ordens calculadas
COLS = "geometria_id, evento_id, data_observacao, data_hora_observacao, tipo_geometria, latitude, longitude, coordenadas_json, magnitude_valor, magnitude_unidade, _lote_id"
spark.sql(f"""
    CREATE OR REPLACE TEMP VIEW v_base AS
    SELECT {COLS}, CAST(NULL AS STRING) AS motivo FROM {S}.eonet_geometrias WHERE tipo_geometria = 'Polygon'
    UNION ALL
    SELECT {COLS}, motivo FROM {S}.eonet_geometrias_rejeitadas r
    WHERE tipo_geometria = 'Polygon' AND NOT EXISTS (SELECT 1 FROM {S}.eonet_geometrias g WHERE g.geometria_id = r.geometria_id)""")  # uma linha por polígono
anel = F.col("anel")  # anel externo como veio
m0, m1 = se.medias_anel(anel)  # média do 1º e do 2º número
(spark.table("v_base").join(spark.table(f"{S}.eonet_eventos").select("evento_id", "titulo"), "evento_id", "left")
    .withColumn("anel", se.anel_externo(F.col("coordenadas_json")))
    .select("geometria_id", "evento_id", "titulo", "motivo",
            se.paises_do_titulo(F.col("titulo")).alias("paises_titulo"),
            m0.alias("m0"), m1.alias("m1"),
            se.anel_no_intervalo(anel, 0, 1).alias("fonte_ok"), se.anel_no_intervalo(anel, 1, 0).alias("trocada_ok"),
            se.poligono_geojson(anel, False).alias("geo_fonte"), se.poligono_geojson(anel, True).alias("geo_trocada"))
    .createOrReplaceTempView("v_pol"))
display(spark.sql("SELECT count(*) AS poligonos, count(paises_titulo) AS com_pais_no_titulo, count_if(NOT fonte_ok) AS fora_do_intervalo_na_fonte FROM v_pol"))  # conferência

# COMMAND ----------

# DBTITLE 1,Nomes dos países no Natural Earth (NAME, NAME_LONG, ADMIN, NAME_EN, BRK_NAME, GEOUNIT, FORMAL_EN)
ultimo = spark.sql(f"SELECT max(_lote_id) FROM {B}.referencia_paises").first()[0]  # carga completa: vale o último lote
NOMES = ["NAME", "NAME_LONG", "ADMIN", "NAME_EN", "BRK_NAME", "GEOUNIT", "FORMAL_EN"]  # variações de nome em inglês da própria fonte
(spark.table(f"{B}.referencia_paises").where(F.col("_lote_id") == ultimo)
    .select(F.explode("features").alias("f"))
    .select(F.col("f.properties.ADM0_A3").alias("pais_ne_id"),
            F.explode(F.array_distinct(F.array(*[F.col(f"f.properties.{n}") for n in NOMES]))).alias("nome"))
    .where("nome IS NOT NULL").createOrReplaceTempView("v_nomes"))
print(spark.table("v_nomes").select("pais_ne_id").distinct().count(), "países com nome")  # conferência: 177

# COMMAND ----------

# DBTITLE 1,Decidir a ordem (st_intersects só com os países citados no título)
(spark.table("v_pol").alias("p").join(spark.table("v_nomes").alias("n"), se.titulo_cita_pais(F.col("p.paises_titulo"), F.col("n.nome")))
    .select("p.geometria_id", "n.pais_ne_id").distinct().createOrReplaceTempView("v_candidatos"))
spark.sql(f"""
    CREATE OR REPLACE TEMP VIEW v_testes AS
    SELECT c.geometria_id, c.pais_ne_id,
           CASE WHEN p.fonte_ok THEN st_intersects(st_geomfromgeojson(r.geometria_geojson), st_geomfromgeojson(p.geo_fonte)) ELSE false END AS casa_fonte,
           CASE WHEN p.trocada_ok THEN st_intersects(st_geomfromgeojson(r.geometria_geojson), st_geomfromgeojson(p.geo_trocada)) ELSE false END AS casa_trocada
    FROM v_candidatos c JOIN v_pol p USING (geometria_id) JOIN {S}.ref_paises_poligonos r USING (pais_ne_id)""")
agg = spark.sql("""SELECT geometria_id, concat_ws(',', sort_array(collect_set(pais_ne_id))) AS paises_ne,
                          bool_or(casa_fonte) AS casa_ordem_fonte, bool_or(casa_trocada) AS casa_ordem_trocada
                   FROM v_testes GROUP BY geometria_id""")
ordem = se.decidir_ordem(F.col("paises_titulo").isNotNull(), F.coalesce("casa_ordem_fonte", F.lit(False)), F.coalesce("casa_ordem_trocada", F.lit(False)))
(spark.table("v_pol").join(agg, "geometria_id", "left").withColumn("ordem", ordem)
    .select("geometria_id", "evento_id", "titulo", "paises_titulo", "paises_ne", "casa_ordem_fonte", "casa_ordem_trocada", "ordem",
            F.when(F.col("ordem") == "trocada", F.col("m0")).otherwise(F.col("m1")).alias("latitude"),
            F.when(F.col("ordem") == "trocada", F.col("m1")).otherwise(F.col("m0")).alias("longitude"),
            F.current_timestamp().alias("_atualizado_em"))
    .createOrReplaceTempView("v_ordem"))
spark.sql(f"INSERT OVERWRITE {S}.eonet_poligonos_ordem SELECT * FROM v_ordem")  # decisão refeita inteira a cada execução (poucas centenas de linhas)
display(spark.sql(f"SELECT ordem, count(*) AS poligonos FROM {S}.eonet_poligonos_ordem GROUP BY ordem ORDER BY ordem"))  # conferência

# COMMAND ----------

# DBTITLE 1,Aplicar em eonet_geometrias e eonet_geometrias_rejeitadas
spark.sql(f"""
    CREATE OR REPLACE TEMP VIEW v_aceitas AS
    SELECT b.geometria_id, b.evento_id, b.data_observacao, b.data_hora_observacao, b.tipo_geometria, o.latitude, o.longitude,
           b.coordenadas_json, b.magnitude_valor, b.magnitude_unidade, b._lote_id, current_timestamp() AS _atualizado_em
    FROM {S}.eonet_poligonos_ordem o JOIN v_base b USING (geometria_id)
    WHERE (o.ordem IN ('fonte', 'trocada') OR (o.ordem = 'sem_titulo' AND b.motivo IS NULL))
      AND (b.motivo IS NULL OR b.motivo IN ('coordenada fora do intervalo', '{MOTIVO}'))""")  # outros motivos (ex.: data ausente) continuam rejeitados
spark.sql(f"""
    CREATE OR REPLACE TEMP VIEW v_nao_confirmadas AS
    SELECT b.geometria_id, b.evento_id, b.data_observacao, b.data_hora_observacao, b.tipo_geometria, b.latitude, b.longitude,
           b.coordenadas_json, b.magnitude_valor, b.magnitude_unidade, b._lote_id, '{MOTIVO}' AS motivo, current_timestamp() AS _atualizado_em
    FROM {S}.eonet_poligonos_ordem o JOIN v_base b USING (geometria_id)
    WHERE o.ordem = 'nao_confirmada' AND (b.motivo IS NULL OR b.motivo IN ('coordenada fora do intervalo', '{MOTIVO}'))""")
r1 = spark.sql(f"""MERGE INTO {S}.eonet_geometrias t USING v_aceitas s ON t.geometria_id = s.geometria_id
    WHEN MATCHED AND (t.latitude <> s.latitude OR t.longitude <> s.longitude) THEN UPDATE SET t.latitude = s.latitude, t.longitude = s.longitude, t._atualizado_em = s._atualizado_em
    WHEN NOT MATCHED THEN INSERT *""").first()  # corrige o ponto ou traz de volta das rejeitadas
r2 = spark.sql(f"""MERGE INTO {S}.eonet_geometrias_rejeitadas t USING v_aceitas s ON t.geometria_id = s.geometria_id
    WHEN MATCHED THEN DELETE""").first()  # MERGE com DELETE: o Delta não aceita subconsulta no DELETE
r3 = spark.sql(f"""MERGE INTO {S}.eonet_geometrias_rejeitadas t USING v_nao_confirmadas s ON t.geometria_id = s.geometria_id
    WHEN MATCHED AND t.motivo <> s.motivo THEN UPDATE SET t.motivo = s.motivo, t._atualizado_em = s._atualizado_em
    WHEN NOT MATCHED THEN INSERT *""").first()
r4 = spark.sql(f"""MERGE INTO {S}.eonet_geometrias t USING v_nao_confirmadas s ON t.geometria_id = s.geometria_id
    WHEN MATCHED THEN DELETE""").first()
display(spark.createDataFrame([
    ("geometrias: ponto corrigido", int(r1["num_updated_rows"])), ("geometrias: trazidas das rejeitadas", int(r1["num_inserted_rows"])),
    ("rejeitadas: apagadas", int(r2["num_deleted_rows"])), ("rejeitadas: ordem não confirmada", int(r3["num_inserted_rows"]) + int(r3["num_updated_rows"])),
    ("geometrias: saíram por ordem não confirmada", int(r4["num_deleted_rows"]))], "acao string, linhas long"))  # resultado da execução

# COMMAND ----------

# DBTITLE 1,Refazer país e datas dos eventos afetados
if spark.catalog.tableExists(f"{S}.eonet_geometria_pais"):
    spark.sql(f"""MERGE INTO {S}.eonet_geometria_pais t
        USING (SELECT geometria_id FROM {S}.eonet_poligonos_ordem
               UNION SELECT l.geometria_id FROM {S}.eonet_geometria_pais l LEFT ANTI JOIN {S}.eonet_geometrias g USING (geometria_id)) s
        ON t.geometria_id = s.geometria_id WHEN MATCHED THEN DELETE""")  # o 03_silver_evento_pais refaz essas linhas
spark.sql(f"""
    MERGE INTO {S}.eonet_eventos t
    USING (SELECT e.evento_id, min(g.data_observacao) AS data_inicio, max(g.data_observacao) AS data_ultima_observacao,
                  CAST(count(g.geometria_id) AS INT) AS qtd_geometrias
           FROM (SELECT DISTINCT evento_id FROM {S}.eonet_poligonos_ordem) e LEFT JOIN {S}.eonet_geometrias g USING (evento_id)
           GROUP BY e.evento_id) s
    ON t.evento_id = s.evento_id
    WHEN MATCHED THEN UPDATE SET t.data_inicio = s.data_inicio, t.data_ultima_observacao = s.data_ultima_observacao,
                                 t.qtd_geometrias = s.qtd_geometrias, t._atualizado_em = current_timestamp()""")  # mesmas regras do 03_silver_eonet
print("ok")  # conferência

# COMMAND ----------

# DBTITLE 1,Conferência (só leitura)
display(spark.sql(f"""
    SELECT ordem, count(*) AS poligonos, count_if(casa_ordem_fonte AND casa_ordem_trocada) AS casam_nas_duas,
           concat_ws(' | ', slice(collect_list(concat(titulo, ' -> ', coalesce(paises_ne, '?'))), 1, 8)) AS amostra
    FROM {S}.eonet_poligonos_ordem GROUP BY ordem ORDER BY ordem"""))  # fonte e trocada devem somar quase todos
display(spark.sql(f"""
    SELECT (SELECT count(*) FROM {S}.eonet_geometrias) AS geometrias, (SELECT count(*) FROM {S}.eonet_geometrias_rejeitadas) AS rejeitadas,
           (SELECT count(*) FROM {S}.eonet_geometrias g JOIN {S}.eonet_geometrias_rejeitadas r USING (geometria_id)) AS nas_duas_tabelas"""))  # nas_duas_tabelas = 0