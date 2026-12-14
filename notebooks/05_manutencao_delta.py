# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 05 Manutenção Delta: OPTIMIZE, VACUUM e Time Travel
# MAGIC **O que faz:** compacta (e aplica o liquid clustering) com `OPTIMIZE`, apaga arquivos antigos sem uso com `VACUUM` e mostra o histórico de versões de uma tabela da Gold.
# MAGIC **Por quê:** cada `MERGE` e cada `CREATE OR REPLACE` gera arquivos novos; sem manutenção a leitura fica mais lenta e o armazenamento cresce (requisito 3.5).
# MAGIC **Resultado esperado:** uma linha por tabela com arquivos antes e depois; o histórico da `gold.fato_evento` com as versões e a contagem de linhas de uma versão anterior.
# MAGIC
# MAGIC `VACUUM` com retenção de 168 horas (7 dias, padrão do Delta) mantém o Time Travel dos últimos 7 dias. Valor menor é recusado aqui de propósito.

# COMMAND ----------

# DBTITLE 1,Parâmetros (widgets)
dbutils.widgets.text("catalogo", "ft03_final")  # catálogo do projeto
dbutils.widgets.text("retencao_horas", "168")  # VACUUM: horas de histórico mantidas
CATALOGO = dbutils.widgets.get("catalogo").strip()  # lido uma vez
import re  # validação do nome do catálogo
assert re.fullmatch(r"[a-z][a-z0-9_]*", CATALOGO), f"Catálogo inválido: {CATALOGO!r}"  # BP-04: o widget vira nome no SQL; só minúsculas, números e _
RETENCAO = int(dbutils.widgets.get("retencao_horas"))  # idem
assert RETENCAO >= 168, "retenção menor que 168 horas apagaria versões que o Time Travel ainda usa"  # proteção
print(CATALOGO, RETENCAO)  # conferência

# COMMAND ----------

# DBTITLE 1,OPTIMIZE e VACUUM em todas as tabelas de bronze, silver, gold e controle
def detalhe(tabela):  # arquivos e tamanho atuais
    d = spark.sql(f"DESCRIBE DETAIL {tabela}").first()
    return int(d["numFiles"] or 0), int(d["sizeInBytes"] or 0)

resumo = []  # uma linha por tabela
for schema in ["bronze", "silver", "gold", "controle"]:
    for t in spark.sql(f"SHOW TABLES IN {CATALOGO}.{schema}").where("NOT isTemporary").collect():
        nome = f"{CATALOGO}.{schema}.{t.tableName}"  # nome completo
        antes = detalhe(nome)  # antes da manutenção
        spark.sql(f"OPTIMIZE {nome}")  # compacta arquivos pequenos e aplica o clustering
        spark.sql(f"VACUUM {nome} RETAIN {RETENCAO} HOURS")  # remove arquivos sem uso há mais que a retenção
        depois = detalhe(nome)  # depois da manutenção
        resumo.append((schema, t.tableName, antes[0], depois[0], round(depois[1] / 1e6, 2)))
display(spark.createDataFrame(resumo, "schema string, tabela string, arquivos_antes long, arquivos_depois long, mb_depois double"))  # resultado

# COMMAND ----------

# DBTITLE 1,Time Travel: histórico de versões e leitura de uma versão anterior
T = f"{CATALOGO}.gold.fato_evento"  # tabela recriada a cada execução da Gold
display(spark.sql(f"DESCRIBE HISTORY {T}").select("version", "timestamp", "operation", "operationMetrics").limit(5))  # últimas versões
versoes = [r.version for r in spark.sql(f"DESCRIBE HISTORY {T}").select("version").collect()]  # todas as versões guardadas
if len(versoes) > 1:
    anterior = sorted(versoes)[-2]  # penúltima versão
    display(spark.sql(f"""
        SELECT 'atual' AS versao, count(*) AS linhas FROM {T}
        UNION ALL SELECT 'versão {anterior}', count(*) FROM {T} VERSION AS OF {anterior}"""))  # leitura de uma versão anterior
else:
    print("A tabela ainda tem uma versão só: rode o 04_gold de novo para ver o Time Travel")  # nada a comparar
# Para voltar uma tabela a uma versão anterior (não roda aqui):
# RESTORE TABLE ft03_final.gold.fato_evento TO VERSION AS OF <versão>