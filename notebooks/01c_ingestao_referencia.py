# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 01c Ingestão: fronteiras de países (Natural Earth)
# MAGIC **O que faz:** roda o `01_ingestao_api` com a fonte `referencia` já escolhida.
# MAGIC **Por quê:** o valor do widget `fonte` fica salvo no notebook e não muda quando o código muda (OB-22); aqui a fonte vem fixa, sem depender da barra de widgets.
# MAGIC **Resultado esperado:** a primeira linha impressa é `ft03_final referencia incremental` e, no fim, as tabelas de conferência do lote.

# COMMAND ----------

# DBTITLE 1,Fonte desta execução
FONTE_ESCOLHIDA = "referencia"  # lida pelo 01_ingestao_api no lugar do widget

# COMMAND ----------

# DBTITLE 1,Rodar a ingestão (o %run executa o 01 aqui dentro, vendo a variável acima)
# MAGIC %run ./01_ingestao_api