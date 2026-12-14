# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 03 Silver: ligação de cada observação de evento ao país
# MAGIC **O que faz:** para cada geometria nova de `silver.eonet_geometrias`, procura o polígono de país que contém o ponto (`st_contains`) e grava em `silver.eonet_geometria_pais`.
# MAGIC **Por quê:** o EONET não informa o país; o World Bank é por país. A ligação pelo polígono é a regra da ADR-012 (aceita em 10/12/2026).
# MAGIC **Resultado esperado:** uma linha por geometria. Ponto no mar ou fora de qualquer polígono fica com país nulo ("Sem país" na Gold); nunca vai para o país mais próximo.
# MAGIC
# MAGIC Com `modo_carga` = `reprocessar`, apaga e refaz todas as ligações (usar se os polígonos mudarem).
# COMMAND ----------

# DBTITLE 1,Parâmetros (widgets)
dbutils.widgets.text("catalogo", "ft03_final")  # catálogo do projeto
CATALOGO = dbutils.widgets.get("catalogo").strip()  # lido uma vez
import re  # validação do nome do catálogo
assert re.fullmatch(r"[a-z][a-z0-9_]*", CATALOGO), f"Catálogo inválido: {CATALOGO!r}"  # BP-04: o widget vira nome no SQL; só minúsculas, números e _
S, B = f"{CATALOGO}.silver", f"{CATALOGO}.bronze"  # prefixos
dbutils.widgets.dropdown("modo_carga", "incremental", ["incremental", "reprocessar"])  # reprocessar refaz tudo
MODO = dbutils.widgets.get("modo_carga")  # idem
print(CATALOGO, MODO)  # conferência

# COMMAND ----------

# DBTITLE 1,Importar o código do repositório (src/ft03)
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
from ft03.delta_util import criar_tabela, merge  # CREATE TABLE e MERGE padronizados
from pyspark.sql import functions as F  # funções do Spark

# COMMAND ----------

# DBTITLE 1,Criar a tabela (só na primeira vez), com comentário em cada coluna
criar_tabela(spark, f"{S}.eonet_geometria_pais", """geometria_id STRING NOT NULL COMMENT 'Geometria do evento (silver.eonet_geometrias)',
    evento_id STRING NOT NULL COMMENT 'Evento', pais_ne_id STRING COMMENT 'ADM0_A3 do polígono que contém o ponto (nulo: sem país)',
    iso_a3 STRING COMMENT 'ISO_A3 do país', wb_a3 STRING COMMENT 'Código do World Bank do país',
    paises_encontrados INT COMMENT 'Quantos polígonos contêm o ponto (mais de 1: fronteira; fica o menor pais_ne_id)',
    _atualizado_em TIMESTAMP COMMENT 'Quando a linha foi gravada'""",
    "Silver: país de cada observação de evento por st_contains com os polígonos do Natural Earth (ADR-012)")
if MODO == "reprocessar":
    spark.sql(f"DELETE FROM {S}.eonet_geometria_pais")  # refaz tudo na sequência

# COMMAND ----------

# DBTITLE 1,Ligar as geometrias novas ao país (st_contains) e gravar com MERGE
spark.sql(f"""
    CREATE OR REPLACE TEMP VIEW v_geometria_pais AS
    WITH novas AS (
        SELECT g.geometria_id, g.evento_id, st_point(g.longitude, g.latitude, 4326) AS ponto
        FROM {S}.eonet_geometrias g LEFT ANTI JOIN {S}.eonet_geometria_pais l USING (geometria_id)),
    poligonos AS (
        SELECT pais_ne_id, iso_a3, wb_a3, st_geomfromgeojson(geometria_geojson) AS geom FROM {S}.ref_paises_poligonos),
    casamentos AS (
        SELECT n.geometria_id, n.evento_id, p.pais_ne_id, p.iso_a3, p.wb_a3
        FROM novas n LEFT JOIN poligonos p ON st_contains(p.geom, n.ponto))
    SELECT geometria_id, evento_id, min(pais_ne_id) AS pais_ne_id, min_by(iso_a3, pais_ne_id) AS iso_a3, min_by(wb_a3, pais_ne_id) AS wb_a3,
           CAST(count(pais_ne_id) AS INT) AS paises_encontrados, current_timestamp() AS _atualizado_em
    FROM casamentos GROUP BY geometria_id, evento_id""")  # um ponto em dois polígonos (fronteira) fica com o menor id, de forma determinística
resumo = [merge(spark, f"{S}.eonet_geometria_pais", "v_geometria_pais", ["geometria_id"], atualizar=False)]
display(spark.createDataFrame(resumo, "tabela string, inseridas long, atualizadas long"))  # resultado da execução

# COMMAND ----------

# DBTITLE 1,Conferência (só leitura)
display(spark.sql(f"""
    SELECT count(*) AS geometrias, count(DISTINCT geometria_id) AS chaves, count(pais_ne_id) AS com_pais,
           count_if(pais_ne_id IS NULL) AS sem_pais, count_if(paises_encontrados > 1) AS em_fronteira
    FROM {S}.eonet_geometria_pais"""))  # geometrias = linhas de silver.eonet_geometrias
display(spark.sql(f"""
    SELECT coalesce(r.nome_pt, 'Sem país') AS pais, count(DISTINCT l.evento_id) AS eventos
    FROM {S}.eonet_geometria_pais l LEFT JOIN {S}.ref_paises_poligonos r USING (pais_ne_id)
    GROUP BY ALL ORDER BY eventos DESC LIMIT 15"""))  # países com mais eventos