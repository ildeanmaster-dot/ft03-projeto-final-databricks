# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 03 Silver do World Bank: países e indicadores
# MAGIC **O que faz:** lê `bronze.wb_paises` e `bronze.wb_indicadores`, desaninha, tipa e grava com `MERGE` em `silver.wb_paises` e `silver.wb_indicadores`.
# MAGIC **Por quê:** a Gold precisa de população e PIB per capita por país e ano (PN-04), e de saber o que é país e o que é agregado regional (RQ-07).
# MAGIC **Resultado esperado:** uma linha por país ou agregado e uma por país x indicador x ano; rodar de novo não muda as contagens.
# MAGIC
# MAGIC | Tabela | Chave | Regra |
# MAGIC |---|---|---|
# MAGIC | `silver.wb_paises` | pais_id | `eh_agregado` = `region.value` igual a `Aggregates` (campo da fonte) |
# MAGIC | `silver.wb_indicadores` | pais_id, indicador_id, ano | valor nulo é mantido (a fonte não publicou o ano) |
# MAGIC | `silver.wb_indicadores_rejeitados` | | linha sem código ISO3 ou com ano fora do formato, com o motivo |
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

# DBTITLE 1,Criar as tabelas (só na primeira vez), com comentário em cada coluna
criar_tabela(spark, f"{S}.wb_paises", """pais_id STRING NOT NULL COMMENT 'id do /country (3 letras, ex.: BRA)', iso2 STRING COMMENT 'iso2Code',
    nome STRING COMMENT 'name (inglês)', regiao_id STRING COMMENT 'region.id', regiao STRING COMMENT 'region.value',
    renda_id STRING COMMENT 'incomeLevel.id', faixa_renda STRING COMMENT 'incomeLevel.value', tipo_emprestimo STRING COMMENT 'lendingType.value',
    capital STRING COMMENT 'capitalCity (vazio vira nulo)', latitude DOUBLE COMMENT 'latitude da capital (texto na fonte)',
    longitude DOUBLE COMMENT 'longitude da capital (texto na fonte)', eh_agregado BOOLEAN COMMENT 'region.value = Aggregates (RQ-07)',
    _lote_id STRING COMMENT 'Lote da Bronze', _atualizado_em TIMESTAMP COMMENT 'Quando a linha foi gravada'""",
    "Silver: países e agregados regionais do World Bank (/country)")
COLS_IND = """pais_id STRING COMMENT 'countryiso3code', pais_nome STRING COMMENT 'country.value', indicador_id STRING COMMENT 'indicator.id (ex.: SP.POP.TOTL)',
    indicador_nome STRING COMMENT 'indicator.value', ano INT COMMENT 'date (ano)', valor DOUBLE COMMENT 'value (nulo: não publicado)',
    unidade STRING COMMENT 'unit', status_observacao STRING COMMENT 'obs_status', casas_decimais INT COMMENT 'decimal',
    _lote_id STRING COMMENT 'Lote da Bronze', _atualizado_em TIMESTAMP COMMENT 'Quando a linha foi gravada'"""
criar_tabela(spark, f"{S}.wb_indicadores", COLS_IND.replace("pais_id STRING", "pais_id STRING NOT NULL").replace("indicador_id STRING", "indicador_id STRING NOT NULL").replace("ano INT", "ano INT NOT NULL"),
             "Silver: indicadores do World Bank por país e ano (população e PIB per capita)", cluster="indicador_id, ano")
criar_tabela(spark, f"{S}.wb_indicadores_rejeitados", COLS_IND.replace("_atualizado_em", "motivo STRING COMMENT 'Por que não entrou', _atualizado_em"),
             "Silver: linhas de indicador que falharam na regra de qualidade, com o motivo")

# COMMAND ----------

# DBTITLE 1,Transformar e gravar com MERGE (reexecutável)
agora = F.current_timestamp()  # carimbo da gravação
wb.paises(spark.table(f"{B}.wb_paises")).withColumn("_atualizado_em", agora).createOrReplaceTempView("v_paises")
validas, rejeitadas = wb.indicadores(spark.table(f"{B}.wb_indicadores"))  # qualidade: sem ISO3 ou sem ano vai para rejeitados
validas.withColumn("_atualizado_em", agora).createOrReplaceTempView("v_indicadores")
spark.sql(f"DELETE FROM {S}.wb_indicadores_rejeitados")  # rejeitados refletem só a última leitura completa da Bronze
rejeitadas.withColumn("_atualizado_em", agora).write.format("delta").mode("append").saveAsTable(f"{S}.wb_indicadores_rejeitados")
resumo = [merge(spark, f"{S}.wb_paises", "v_paises", ["pais_id"], so_mais_novo=True),
          merge(spark, f"{S}.wb_indicadores", "v_indicadores", ["pais_id", "indicador_id", "ano"], so_mais_novo=True)]
display(spark.createDataFrame(resumo, "tabela string, inseridas long, atualizadas long"))  # resultado da execução
dbutils.jobs.taskValues.set(key="indicadores", value=resumo[1][1] + resumo[1][2])  # para o Job

# COMMAND ----------

# DBTITLE 1,Conferência (só leitura)
display(spark.sql(f"""
    SELECT 'wb_paises' AS tabela, count(*) AS linhas, count(DISTINCT pais_id) AS chaves FROM {S}.wb_paises
    UNION ALL SELECT 'wb_indicadores', count(*), count(DISTINCT pais_id, indicador_id, ano) FROM {S}.wb_indicadores
    UNION ALL SELECT 'wb_indicadores_rejeitados', count(*), NULL FROM {S}.wb_indicadores_rejeitados"""))  # linhas = chaves
display(spark.sql(f"SELECT eh_agregado, regiao, count(*) AS linhas FROM {S}.wb_paises GROUP BY ALL ORDER BY eh_agregado, regiao"))  # RQ-07
display(spark.sql(f"""
    SELECT i.indicador_id, p.eh_agregado, count(*) AS linhas, count(i.valor) AS com_valor, min(i.ano) AS ano_min, max(i.ano) AS ano_max,
           count_if(p.pais_id IS NULL) AS sem_pais_no_country
    FROM {S}.wb_indicadores i LEFT JOIN {S}.wb_paises p USING (pais_id) GROUP BY ALL ORDER BY ALL"""))  # cobertura por indicador