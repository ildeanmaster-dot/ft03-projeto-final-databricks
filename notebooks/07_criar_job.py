# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 07 Job: cria ou atualiza o Job multi-tarefa do projeto (LEGADO, não rodar)
# MAGIC **Legado desde 13/12/2026:** o Job agora é definido no bundle (`resources/job_radar.yml`, 20 tarefas) e publicado pela esteira (ADR-013). Rodar este notebook recriaria o Job fora do bundle. Fica no repositório como histórico da F6.
# MAGIC **O que faz:** monta a definição do Job (17 tarefas, uma por notebook, com dependências e parâmetros) e, quando o widget `acao` = `criar_ou_atualizar`, cria o Job ou atualiza o que já existe com o mesmo nome.
# MAGIC **Por quê:** o caminho dos notebooks é calculado a partir desta Git folder, então o repositório não guarda caminho pessoal; rodar de novo não duplica o Job (procura pelo nome e usa `reset`).
# MAGIC **Resultado esperado:** com `acao` = `mostrar`, a tabela de tarefas e o JSON, sem mudar nada; com `criar_ou_atualizar`, o `job_id` e o link relativo do Job. O agendamento nasce **pausado**.

# COMMAND ----------

# DBTITLE 1,Parâmetros (widgets)
dbutils.widgets.text("catalogo", "ft03_final")  # catálogo passado a todas as tarefas
dbutils.widgets.dropdown("acao", "mostrar", ["mostrar", "criar_ou_atualizar"])  # mostrar não muda nada no workspace
dbutils.widgets.text("max_pontos_power", "200")  # limite de pontos do POWER por execução do Job
CATALOGO = dbutils.widgets.get("catalogo").strip()  # lido uma vez
import re  # validação do nome do catálogo
assert re.fullmatch(r"[a-z][a-z0-9_]*", CATALOGO), f"Catálogo inválido: {CATALOGO!r}"  # BP-04: o widget vira nome no SQL; só minúsculas, números e _
ACAO = globals().get("ACAO_ESCOLHIDA") or dbutils.widgets.get("acao")  # o 07a fixa a ação antes do %run (OB-34); à mão, o widget
MAX_PONTOS = dbutils.widgets.get("max_pontos_power")  # idem (texto, como todo parâmetro de tarefa)
NOME_JOB = "ft03_radar_eventos_naturais"  # nome usado para achar o Job em uma nova execução
print(CATALOGO, ACAO, MAX_PONTOS)  # conferência

# COMMAND ----------

# DBTITLE 1,Pasta dos notebooks (calculada, sem caminho pessoal no repositório)
caminho = dbutils.notebook.entry_point.getDbutils().notebook().getContext().notebookPath().get()  # caminho deste notebook
PASTA = caminho.rsplit("/", 1)[0]  # pasta notebooks da Git folder
print(PASTA.endswith("/notebooks"))  # conferência: True

# COMMAND ----------

# DBTITLE 1,Tarefas: (chave, notebook, depende de, parâmetros extras)
TAREFAS = [
    ("setup", "00_setup", [], {}),
    ("ingestao_eonet", "01_ingestao_api", ["setup"], {"fonte": "eonet", "modo_carga": "incremental", "data_inicio": "", "data_fim": ""}),
    ("bronze_eonet", "02_bronze", ["ingestao_eonet"], {"fonte": "eonet"}),
    ("silver_eonet", "03_silver_eonet", ["bronze_eonet"], {"modo_carga": "incremental"}),
    ("ingestao_world_bank", "01_ingestao_api", ["setup"], {"fonte": "world_bank", "modo_carga": "incremental", "data_inicio": "", "data_fim": ""}),
    ("bronze_world_bank", "02_bronze", ["ingestao_world_bank"], {"fonte": "world_bank"}),
    ("silver_world_bank", "03_silver_world_bank", ["bronze_world_bank"], {}),
    ("silver_referencia", "03_silver_referencia", ["setup"], {}),
    ("silver_ordem_poligonos", "03_silver_ordem_poligonos", ["silver_eonet", "silver_referencia"], {}),
    ("silver_evento_pais", "03_silver_evento_pais", ["silver_ordem_poligonos"], {"modo_carga": "incremental"}),
    ("silver_pontos_power", "03_silver_pontos_power", ["silver_ordem_poligonos"], {}),
    ("ingestao_power", "01_ingestao_api", ["silver_pontos_power"], {"fonte": "power", "max_pontos_power": MAX_PONTOS}),
    ("bronze_power", "02_bronze", ["ingestao_power"], {"fonte": "power"}),
    ("silver_power", "03_silver_power", ["bronze_power"], {}),
    ("gold", "04_gold", ["silver_power", "silver_world_bank", "silver_evento_pais"], {}),
    ("manutencao_delta", "05_manutencao_delta", ["gold"], {"retencao_horas": "168"}),
    ("validacao", "06_validacao", ["manutencao_delta"], {}),
]
display(spark.createDataFrame([(k, n, ", ".join(d), str(p)) for k, n, d, p in TAREFAS], "tarefa string, notebook string, depende_de string, parametros string"))  # conferência

# COMMAND ----------

# DBTITLE 1,Definição do Job (serverless: nenhuma tarefa declara compute)
import json  # mostrar a definição
definicao = {
    "name": NOME_JOB,  # nome único no workspace
    "description": "Projeto final FT03: Radar de eventos naturais. Landing, Bronze, Silver, Gold, manutenção Delta e validação.",
    "tags": {"projeto": "ft03_final"},  # filtro na lista de Jobs
    "max_concurrent_runs": 1,  # duas execuções juntas brigariam pela watermark
    "timeout_seconds": 7200,  # o Job inteiro tem 2 horas
    "schedule": {"quartz_cron_expression": "0 0 6 * * ?", "timezone_id": "America/Sao_Paulo", "pause_status": "PAUSED"},  # diário 6h, pausado para não gastar cota
    "tasks": [
        {
            "task_key": chave,
            "depends_on": [{"task_key": d} for d in deps],
            "notebook_task": {"notebook_path": f"{PASTA}/{nb}", "source": "WORKSPACE", "base_parameters": {"catalogo": CATALOGO, **extra}},
            "timeout_seconds": 3600,  # uma tarefa travada não segura o Job
        }
        for chave, nb, deps, extra in TAREFAS
    ],
}
print(json.dumps(definicao, indent=2, ensure_ascii=False).replace(PASTA, "<pasta da Git folder>/notebooks"))  # conferência sem mostrar o caminho pessoal

# COMMAND ----------

# DBTITLE 1,Criar ou atualizar (só com acao = criar_ou_atualizar)
from databricks.sdk import WorkspaceClient  # autentica sozinho dentro do notebook
w = WorkspaceClient()  # cliente do workspace atual
if ACAO == "criar_ou_atualizar":
    definicao["email_notifications"] = {"on_failure": [w.current_user.me().user_name]}  # aviso de falha para quem criou; não fica no repositório
    existentes = [j.job_id for j in w.jobs.list(name=NOME_JOB)]  # procura pelo nome exato
    assert len(existentes) <= 1, f"há {len(existentes)} Jobs com o nome {NOME_JOB}; apague os repetidos na interface"
    if existentes:
        w.api_client.do("POST", "/api/2.2/jobs/reset", body={"job_id": existentes[0], "new_settings": definicao})  # substitui a definição inteira
        job_id = existentes[0]
        print("Job atualizado:", job_id)
    else:
        job_id = w.api_client.do("POST", "/api/2.2/jobs/create", body=definicao)["job_id"]  # cria
        print("Job criado:", job_id)
    print(f"Abra em Jobs & Pipelines > {NOME_JOB} (link: /jobs/{job_id})")
else:
    print("Nada foi criado. Para criar, mude o widget acao para criar_ou_atualizar e rode de novo.")