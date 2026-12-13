# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 08a Criar ou atualizar o Genie Agent (rodar à mão)
# MAGIC **O que faz:** fixa a ação `criar_ou_atualizar` e executa o `08_painel_e_genie`.
# MAGIC **Por quê:** o widget guarda o último valor escolhido (OB-22, OB-34); fixar a ação aqui não depende do widget. Para só ver a definição, rode o `08_painel_e_genie` direto.
# MAGIC **Resultado esperado:** `Genie Agent criado` (ou `atualizado`) e o link do agente. O painel não é publicado aqui: quem publica é o bundle (`resources/painel_radar.yml`).

# COMMAND ----------

# DBTITLE 1,Ação desta execução
ACAO_ESCOLHIDA = "criar_ou_atualizar"  # lida pelo 08_painel_e_genie antes do widget

# COMMAND ----------

# MAGIC %run ./08_painel_e_genie