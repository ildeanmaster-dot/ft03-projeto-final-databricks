# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 06 Validação: regras de qualidade (RQ-01 a RQ-08) e reconciliação entre camadas
# MAGIC **O que faz:** confere as regras de `docs/04-dados/qualidade.md`, grava o resultado em `controle.validacoes` e falha a tarefa se alguma regra crítica quebrar.
# MAGIC **Por quê:** a última tarefa do Job prova que o que chegou na Gold está completo e coerente com a Silver; sem ela um erro passaria em silêncio.
# MAGIC **Resultado esperado:** todas as regras com status `ok` ou `aviso`; nenhuma `falha`.

# COMMAND ----------

# DBTITLE 1,Parâmetros (widgets)
dbutils.widgets.text("catalogo", "ft03_final")  # catálogo do projeto
CATALOGO = dbutils.widgets.get("catalogo").strip()  # lido uma vez
import re  # validação do nome do catálogo
assert re.fullmatch(r"[a-z][a-z0-9_]*", CATALOGO), f"Catálogo inválido: {CATALOGO!r}"  # BP-04: o widget vira nome no SQL; só minúsculas, números e _
S, G = f"{CATALOGO}.silver", f"{CATALOGO}.gold"  # prefixos
print(CATALOGO)  # conferência

# COMMAND ----------

# DBTITLE 1,Regras: cada consulta devolve o número de violações
# (id, descrição, consulta que conta violações, critica: True falha a tarefa)
REGRAS = [
    ("RQ-01", "chave sem nulo: evento, geometria, categoria, país do World Bank", f"""
        SELECT (SELECT count_if(evento_id IS NULL) FROM {S}.eonet_eventos) + (SELECT count_if(geometria_id IS NULL) FROM {S}.eonet_geometrias)
             + (SELECT count_if(categoria_id IS NULL) FROM {S}.eonet_categorias) + (SELECT count_if(pais_id IS NULL) FROM {S}.wb_paises)""", True),
    ("RQ-02", "chave única depois do MERGE (eventos, geometrias, clima, indicadores)", f"""
        SELECT (SELECT count(*) - count(DISTINCT evento_id) FROM {S}.eonet_eventos)
             + (SELECT count(*) - count(DISTINCT geometria_id) FROM {S}.eonet_geometrias)
             + (SELECT count(*) - count(DISTINCT lat_ponto, lon_ponto, data) FROM {S}.power_clima_diario)
             + (SELECT count(*) - count(DISTINCT pais_id, indicador_id, ano) FROM {S}.wb_indicadores)""", True),
    ("RQ-03", "latitude e longitude no intervalo em eonet_geometrias (fora do intervalo vai para rejeitadas)", f"""
        SELECT count(*) FROM {S}.eonet_geometrias WHERE NOT (latitude BETWEEN -90 AND 90 AND longitude BETWEEN -180 AND 180)""", True),
    ("RQ-04", "fechamento antes da primeira observação (marca e conta)", f"""
        SELECT count(*) FROM {S}.eonet_eventos WHERE fechado_em IS NOT NULL AND to_date(fechado_em) < data_inicio""", False),
    ("RQ-05", "valor -999 do POWER convertido em nulo", f"""
        SELECT count(*) FROM {S}.power_clima_diario
        WHERE -999 IN (temperatura_media_c, temperatura_max_c, temperatura_min_c, precipitacao_mm_dia, vento_10m_m_s, umidade_relativa_pct)""", True),
    ("RQ-06", "ponte aponta para categoria existente em dim_categoria", f"""
        SELECT count(*) FROM {G}.ponte_evento_categoria p LEFT ANTI JOIN {G}.dim_categoria c USING (categoria_id)""", True),
    ("RQ-07", "agregados regionais fora de fato_indicador_pais", f"""
        SELECT count(*) FROM {G}.fato_indicador_pais f JOIN {S}.wb_paises p ON p.pais_id = f.wb_pais_id WHERE p.eh_agregado""", True),
    ("RQ-08", "chamadas HTTP com status de erro no último lote de cada fonte; inclui tentativas que depois deram certo (a soma do World Bank é conferida na ingestão)", f"""
        SELECT count(*) FROM {CATALOGO}.controle.execucoes e
        JOIN (SELECT fonte, max(lote_id) AS lote_id FROM {CATALOGO}.controle.execucoes GROUP BY fonte) u USING (fonte, lote_id)
        WHERE e.status IS NULL OR e.status >= 400""", False),
    ("REC-01", "reconciliação: eventos na Gold = eventos na Silver", f"""
        SELECT abs((SELECT count(*) FROM {G}.fato_evento) - (SELECT count(*) FROM {S}.eonet_eventos))""", True),
    ("REC-02", "reconciliação: observações na Gold = geometrias na Silver", f"""
        SELECT abs((SELECT count(*) FROM {G}.fato_evento_observacao) - (SELECT count(*) FROM {S}.eonet_geometrias))""", True),
    ("REC-03", "toda geometria tem linha na ligação com país (ADR-012)", f"""
        SELECT count(*) FROM {S}.eonet_geometrias g LEFT ANTI JOIN {S}.eonet_geometria_pais p USING (geometria_id)""", True),
    ("INFO-01", "geometrias rejeitadas na Silver (informativo)", f"SELECT count(*) FROM {S}.eonet_geometrias_rejeitadas", False),
    ("INFO-02", "polígonos com latitude e longitude trocadas na fonte e corrigidos pela regra D-15 (informativo)", f"SELECT count_if(ordem = 'trocada') FROM {S}.eonet_poligonos_ordem", False),
]

# COMMAND ----------

# DBTITLE 1,Executar as regras e gravar em controle.validacoes
from pyspark.sql import functions as F  # timestamp
resultado = []  # uma linha por regra
for rid, descricao, consulta, critica in REGRAS:
    violacoes = int(spark.sql(consulta).first()[0] or 0)  # 0 = regra respeitada
    status = "ok" if violacoes == 0 else ("falha" if critica else "aviso")  # crítica quebra a tarefa
    resultado.append((rid, descricao, violacoes, critica, status))
df = (spark.createDataFrame(resultado, "regra string, descricao string, violacoes long, critica boolean, status string")
           .withColumn("executado_em", F.current_timestamp()))
spark.sql(f"""CREATE TABLE IF NOT EXISTS {CATALOGO}.controle.validacoes (regra STRING COMMENT 'Id da regra', descricao STRING COMMENT 'O que a regra confere',
    violacoes BIGINT COMMENT 'Linhas que quebram a regra', critica BOOLEAN COMMENT 'Verdadeiro: quebra falha a tarefa', status STRING COMMENT 'ok, aviso ou falha',
    executado_em TIMESTAMP COMMENT 'Quando a validação rodou') COMMENT 'Histórico das validações de qualidade (notebook 06)'""")
df.write.mode("append").saveAsTable(f"{CATALOGO}.controle.validacoes")  # histórico para auditoria
display(df)  # resultado da execução
falhas = [r[0] for r in resultado if r[4] == "falha"]  # regras críticas quebradas
dbutils.jobs.taskValues.set(key="falhas", value=len(falhas))  # para o Job
assert not falhas, f"Regras críticas com falha: {falhas}"  # falha a tarefa do Job