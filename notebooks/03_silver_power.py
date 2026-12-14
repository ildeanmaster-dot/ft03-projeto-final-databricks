# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 03 Silver do POWER: clima diário por ponto
# MAGIC **O que faz:** lê `bronze.power_clima_diario`, transforma em uma linha por ponto e dia e grava com `MERGE` em `silver.power_clima_diario`.
# MAGIC **Por quê:** a PN-03 compara o clima dos dias do evento com os 30 dias anteriores; a ingestão do POWER lê esta tabela para continuar de onde parou.
# MAGIC **Resultado esperado:** linhas = chaves (ponto e dia); `-999` da fonte vira nulo.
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
from ft03 import silver_power as sp  # regras testadas em tests/test_silver_power.py
from ft03.delta_util import criar_tabela, merge  # CREATE TABLE e MERGE padronizados
from pyspark.sql import functions as F  # funções do Spark

# COMMAND ----------

# DBTITLE 1,Criar a tabela (só na primeira vez), com comentário em cada coluna
criar_tabela(spark, f"{S}.power_clima_diario", """lat_ponto DOUBLE NOT NULL COMMENT 'Latitude pedida (grade de 0,5 grau, regra nossa)',
    lon_ponto DOUBLE NOT NULL COMMENT 'Longitude pedida (grade de 0,5 grau, regra nossa)', data DATE NOT NULL COMMENT 'Dia (LST, como a fonte entrega)',
    temperatura_media_c DOUBLE COMMENT 'T2M: temperatura a 2 m (°C)', temperatura_max_c DOUBLE COMMENT 'T2M_MAX (°C)', temperatura_min_c DOUBLE COMMENT 'T2M_MIN (°C)',
    precipitacao_mm_dia DOUBLE COMMENT 'PRECTOTCORR: precipitação corrigida (mm/dia)', vento_10m_m_s DOUBLE COMMENT 'WS10M: vento a 10 m (m/s)',
    umidade_relativa_pct DOUBLE COMMENT 'RH2M: umidade relativa a 2 m (%)', padrao_horario STRING COMMENT 'header.time_standard',
    _lote_id STRING COMMENT 'Lote da Bronze', _atualizado_em TIMESTAMP COMMENT 'Quando a linha foi gravada'""",
    "Silver: clima diário do NASA POWER nos pontos dos eventos (valor -999 da fonte vira nulo)", cluster="lat_ponto, lon_ponto, data")

# COMMAND ----------

# DBTITLE 1,Transformar e gravar com MERGE (reexecutável)
bronze = spark.table(f"{B}.power_clima_diario") if spark.catalog.tableExists(f"{B}.power_clima_diario") else None  # existe depois da 1ª ingestão
if bronze is None:
    dbutils.notebook.exit("bronze.power_clima_diario ainda não existe: rode 01d e 02_bronze antes")  # nada a fazer
alvo = spark.table(f"{S}.power_pontos_alvo").select("lat_ponto", "lon_ponto").distinct()  # recorte da D-14
(sp.clima_diario(bronze).join(alvo, ["lat_ponto", "lon_ponto"], "left_semi")  # só pontos do recorte: lotes antigos da Bronze têm pontos fora dele (OB-33)
   .withColumn("_atualizado_em", F.current_timestamp()).createOrReplaceTempView("v_clima"))
resumo = [merge(spark, f"{S}.power_clima_diario", "v_clima", ["lat_ponto", "lon_ponto", "data"], so_mais_novo=True)]
fora = spark.sql(f"""DELETE FROM {S}.power_clima_diario t WHERE NOT EXISTS (
    SELECT 1 FROM {S}.power_pontos_alvo a WHERE a.lat_ponto = t.lat_ponto AND a.lon_ponto = t.lon_ponto)""").first()[0]  # tira da Silver o que saiu do recorte (OB-33)
print("linhas apagadas fora do recorte:", fora)  # conferência
display(spark.createDataFrame(resumo, "tabela string, inseridas long, atualizadas long"))  # resultado da execução

# COMMAND ----------

# DBTITLE 1,Conferência (só leitura)
display(spark.sql(f"""
    SELECT count(*) AS linhas, count(DISTINCT lat_ponto, lon_ponto, data) AS chaves, count(DISTINCT lat_ponto, lon_ponto) AS pontos,
           min(data) AS primeiro_dia, max(data) AS ultimo_dia, count_if(temperatura_media_c IS NULL) AS t2m_ausente,
           count_if(precipitacao_mm_dia IS NULL) AS chuva_ausente
    FROM {S}.power_clima_diario"""))  # linhas = chaves