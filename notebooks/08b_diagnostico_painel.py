# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 08b Diagnóstico do painel: qual widget o Databricks não aceita (ferramenta de apoio, fora do Job)
# MAGIC **O que faz:** lê `dashboards/radar_eventos_naturais.lvdash.json` desta Git folder e cria, numa pasta de teste da sua área (fora da Git folder), um painel temporário para o arquivo inteiro e um para cada widget. Mostra quais o Databricks recusa e apaga os temporários (lixeira).
# MAGIC **Por quê:** a publicação deu `failed to parse serialized dashboard` sem dizer o widget (OB-41); testar um por um aponta o formato errado.
# MAGIC **Resultado esperado:** a lista `RECUSADOS` com o nome de cada widget recusado e o erro; vazia se todos passarem.

# COMMAND ----------

# DBTITLE 1,Ler o arquivo do painel
import json  # o painel é um texto JSON
from databricks.sdk import WorkspaceClient  # autentica sozinho dentro do notebook
from databricks.sdk.service.dashboards import Dashboard  # objeto aceito por lakeview.create
w = WorkspaceClient()  # cliente do workspace atual
caminho = dbutils.notebook.entry_point.getDbutils().notebook().getContext().notebookPath().get()  # caminho deste notebook
RAIZ = caminho.rsplit("/notebooks/", 1)[0]  # raiz da Git folder
PAINEL_ID = w.workspace.get_status(f"{RAIZ}/dashboards/radar_eventos_naturais.lvdash.json").resource_id  # id do painel da Git folder
PAINEL = json.loads(w.lakeview.get(PAINEL_ID).serialized_dashboard)  # rascunho como o Databricks guarda (o arquivo lido pelo sistema de arquivos não é JSON puro, OB-41)
print(len(PAINEL["datasets"]), "datasets;", sum(len(p["layout"]) for p in PAINEL["pages"]), "widgets")  # conferência

# COMMAND ----------

# DBTITLE 1,Pasta de teste fora da Git folder
PASTA = f"/Users/{w.current_user.me().user_name}/ft03_teste_painel"  # na sua área; não aparece no Git
w.workspace.mkdirs(PASTA)  # cria se não existir
print("pasta de teste criada")  # o caminho tem o seu e-mail: não é impresso

# COMMAND ----------

# DBTITLE 1,Testar o arquivo inteiro e cada widget
def testar(nome, conteudo):
    """Cria um painel temporário e devolve o erro (ou None); apaga o painel criado."""
    try:
        d = w.lakeview.create(Dashboard(display_name=f"teste_{nome}"[:200], parent_path=PASTA, serialized_dashboard=json.dumps(conteudo)))
        w.lakeview.trash(d.dashboard_id)  # vai para a lixeira
        return None
    except Exception as erro:  # recusado
        return str(erro)[:300]

print("arquivo inteiro:", testar("inteiro", PAINEL) or "aceito")  # primeiro o todo
RECUSADOS = []  # (página, widget, erro)
for pagina in PAINEL["pages"]:
    for item in pagina["layout"]:
        unico = dict(PAINEL); unico.pop("uiSettings", None)  # só datasets + uma página com um widget
        unico["pages"] = [dict(pagina, layout=[item])]
        erro = testar(item["widget"]["name"], unico)
        if erro: RECUSADOS.append((pagina["displayName"], item["widget"]["name"], erro))
so_tema = dict(PAINEL, pages=[dict(PAINEL["pages"][0], layout=[])])  # tema e Genie sem widgets
erro_tema = testar("tema", so_tema)
if erro_tema: RECUSADOS.append(("uiSettings", "tema e Genie", erro_tema))
for r in RECUSADOS: print(r)  # resultado
print(len(RECUSADOS), "recusados")