# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 01d Ingestão do POWER (rodar à mão)
# MAGIC **O que faz:** fixa a fonte `power` e executa o `01_ingestao_api`.
# MAGIC **Por quê:** o valor de um widget fica salvo; fixar a fonte aqui evita trocar o widget à mão (OB-22). O Job continua usando o 01 com o parâmetro `fonte`.
# MAGIC **Resultado esperado:** até 200 pontos de `silver.power_pontos_alvo` pedidos ao POWER, um arquivo por ponto na Landing.

# COMMAND ----------

# DBTITLE 1,Fonte desta execução
FONTE_ESCOLHIDA = "power"  # lida pelo 01_ingestao_api antes do widget
MAX_PONTOS_ESCOLHIDO = 200  # pontos por execução à mão (cerca de 10 minutos); o Job usa o widget max_pontos_power

# COMMAND ----------

# MAGIC %run ./01_ingestao_api