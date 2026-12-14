# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 03 Silver da referência: polígonos de países (Natural Earth)
# MAGIC **O que faz:** lê `bronze.referencia_paises` e grava um país por linha em `silver.ref_paises_poligonos`, com a geometria em GeoJSON.
# MAGIC **Por quê:** é a base da ligação evento x país com `st_contains` (ADR-012, aceita em 10/12/2026).
# MAGIC **Resultado esperado:** 177 países; toda geometria abre com `st_geomfromgeojson` e é válida.
# COMMAND ----------

# DBTITLE 1,Parâmetros (widgets)
dbutils.widgets.text("catalogo", "ft03_final")  # catálogo do projeto
CATALOGO = dbutils.widgets.get("catalogo").strip()  # lido uma vez
import re  # validação do nome do catálogo
assert re.fullmatch(r"[a-z][a-z0-9_]*", CATALOGO), f"Catálogo inválido: {CATALOGO!r}"  # BP-04: o widget vira nome no SQL; só minúsculas, números e _
S, B = f"{CATALOGO}.silver", f"{CATALOGO}.bronze"  # prefixos
print(CATALOGO)  # conferência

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
from ft03 import silver_world_bank as wb  # regras testadas em tests/test_silver_world_bank.py
from ft03.delta_util import criar_tabela, merge  # CREATE TABLE e MERGE padronizados
from pyspark.sql import functions as F  # funções do Spark

# COMMAND ----------

# DBTITLE 1,Criar a tabela (só na primeira vez), com comentário em cada coluna
criar_tabela(spark, f"{S}.ref_paises_poligonos", """pais_ne_id STRING NOT NULL COMMENT 'ADM0_A3 do Natural Earth (chave)', iso_a3 STRING COMMENT 'ISO_A3 (-99 quando a fonte não tem código)',
    iso_a3_eh STRING COMMENT 'ISO_A3_EH', wb_a3 STRING COMMENT 'WB_A3: código do World Bank (-99 quando a fonte não tem)', nome STRING COMMENT 'NAME',
    nome_pt STRING COMMENT 'NAME_PT', continente STRING COMMENT 'CONTINENT', regiao_wb STRING COMMENT 'REGION_WB', faixa_renda_ne STRING COMMENT 'INCOME_GRP',
    populacao_estimada_ne DOUBLE COMMENT 'POP_EST (estimativa do Natural Earth, não usada nas medidas)', tipo_geometria STRING COMMENT 'Polygon ou MultiPolygon',
    geometria_geojson STRING COMMENT 'Geometria em GeoJSON para st_geomfromgeojson', _lote_id STRING COMMENT 'Lote da Bronze', _atualizado_em TIMESTAMP COMMENT 'Quando a linha foi gravada'""",
    "Silver: fronteiras de países do Natural Earth 1:110m, base da ligação evento x país (ADR-012)")

# COMMAND ----------

# DBTITLE 1,Transformar e gravar com MERGE (reexecutável)
wb.poligonos_paises(spark.table(f"{B}.referencia_paises")).withColumn("_atualizado_em", F.current_timestamp()).createOrReplaceTempView("v_poligonos")
resumo = [merge(spark, f"{S}.ref_paises_poligonos", "v_poligonos", ["pais_ne_id"], so_mais_novo=True)]
display(spark.createDataFrame(resumo, "tabela string, inseridas long, atualizadas long"))  # resultado da execução

# COMMAND ----------

# DBTITLE 1,Conferência (só leitura): contagem, geometria válida e casamento com o World Bank
display(spark.sql(f"""
    SELECT count(*) AS paises, count(DISTINCT pais_ne_id) AS chaves,
           count_if(st_isvalid(st_geomfromgeojson(geometria_geojson))) AS geometrias_validas,
           count_if(wb_a3 = '-99') AS sem_codigo_wb
    FROM {S}.ref_paises_poligonos"""))  # esperado: 177 países, todas válidas
display(spark.sql(f"""
    SELECT count(*) AS paises_ne, count(w.pais_id) AS casam_com_wb_paises
    FROM {S}.ref_paises_poligonos r LEFT JOIN {S}.wb_paises w ON w.pais_id = r.wb_a3 AND NOT w.eh_agregado"""))  # quantos ligam pelo WB_A3