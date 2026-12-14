# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 07a Criar ou atualizar o Job (LEGADO, não rodar)
# MAGIC **Legado desde 13/12/2026:** o Job é publicado pelo bundle (`resources/job_radar.yml`); ver `docs/05-operacao/cicd.md`.
# MAGIC **O que faz:** fixa a ação `criar_ou_atualizar` e executa o `07_criar_job`.
# MAGIC **Por quê:** o widget guarda o último valor escolhido e trocar o padrão no código não muda esse valor (OB-22, OB-34); fixar a ação aqui não depende do widget. Para só ver a definição, rode o `07_criar_job` direto.
# MAGIC **Resultado esperado:** a tabela das 16 tarefas e, no fim, `Job criado:` ou `Job atualizado:` com o número do Job.

# COMMAND ----------

# DBTITLE 1,Ação desta execução
ACAO_ESCOLHIDA = "criar_ou_atualizar"  # lida pelo 07_criar_job antes do widget

# COMMAND ----------

# MAGIC %run ./07_criar_job