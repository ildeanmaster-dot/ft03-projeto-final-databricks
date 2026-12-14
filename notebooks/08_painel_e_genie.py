# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 08 Painel AI/BI e Genie Agent (RF-18, opcional)
# MAGIC **O que faz:** cria ou atualiza o Genie Agent do projeto (tabelas da Gold, instruções em português, perguntas de exemplo). O painel é publicado pelo bundle (`resources/painel_radar.yml`, um por ambiente); a publicação pela Git folder só acontece com `publicar_painel` = `sim` (uso manual, fora da esteira).
# MAGIC **Por quê:** o Git guarda o painel, mas não guarda o warehouse, a publicação nem o agente (docs.databricks.com, dashboards/automate/git-support); este notebook refaz essas partes sem cliques e sem caminho pessoal no repositório. Rodar de novo atualiza o mesmo agente (procura pelo título).
# MAGIC **Resultado esperado:** com `acao` = `mostrar`, o warehouse, o painel e a definição do agente, sem mudar nada; com `criar_ou_atualizar`, os links do agente e do painel publicado. Depois, ligar o agente ao painel em Settings > General > Link existing Genie Agent (passo na interface, docs.databricks.com, dashboards/genie-spaces).

# COMMAND ----------

# DBTITLE 1,Parâmetros (widgets)
dbutils.widgets.text("catalogo", "ft03_final")  # catálogo das tabelas do agente
dbutils.widgets.dropdown("acao", "mostrar", ["mostrar", "criar_ou_atualizar"])  # mostrar não muda nada no workspace
dbutils.widgets.dropdown("publicar_painel", "nao", ["nao", "sim"])  # o painel é publicado pelo bundle; sim só para uso manual
PUBLICAR_PAINEL = dbutils.widgets.get("publicar_painel") == "sim"  # padrão: não publica
CATALOGO = dbutils.widgets.get("catalogo").strip()  # lido uma vez
import re  # validação do nome do catálogo
assert re.fullmatch(r"[a-z][a-z0-9_]*", CATALOGO), f"Catálogo inválido: {CATALOGO!r}"  # BP-04: o widget vira nome no SQL; só minúsculas, números e _
ACAO = globals().get("ACAO_ESCOLHIDA") or dbutils.widgets.get("acao")  # o 08a fixa a ação antes do %run (OB-34); à mão, o widget
TITULO_GENIE = "Radar de eventos naturais: pergunte aos dados"  # título usado para achar o agente em uma nova execução
print(CATALOGO, ACAO)  # conferência

# COMMAND ----------

# DBTITLE 1,Warehouse e painel desta Git folder
from databricks.sdk import WorkspaceClient  # autentica sozinho dentro do notebook
w = WorkspaceClient()  # cliente do workspace atual
armazens = list(w.warehouses.list())  # na Free Edition há um warehouse (Serverless Starter)
assert armazens, "nenhum SQL warehouse no workspace"
WAREHOUSE_ID = armazens[0].id  # primeiro da lista
print("warehouse:", armazens[0].name)  # conferência
caminho = dbutils.notebook.entry_point.getDbutils().notebook().getContext().notebookPath().get()  # caminho deste notebook
RAIZ = caminho.rsplit("/notebooks/", 1)[0]  # raiz da Git folder
PAINEL = None  # id do painel
for nome in ("radar_eventos_naturais.lvdash.json", "radar_eventos_naturais"):  # a Git folder pode listar com ou sem a extensão
    try:
        PAINEL = w.workspace.get_status(f"{RAIZ}/dashboards/{nome}").resource_id
        break
    except Exception as erro:  # nome não encontrado: tenta o próximo
        ultimo_erro = erro
if PUBLICAR_PAINEL:
    assert PAINEL, f"painel não encontrado em dashboards/ (faça o Pull da Git folder): {ultimo_erro}"
print("painel encontrado:", PAINEL)  # conferência

# COMMAND ----------

# DBTITLE 1,Definição do Genie Agent (ids de 32 caracteres hexadecimais, listas ordenadas)
import json  # o agente recebe a definição como texto JSON
TABELAS = sorted(f"{CATALOGO}.{t}" for t in [
    "gold.agg_anomalia_clima_evento", "gold.agg_eventos_categoria_mes", "gold.agg_eventos_pais_ano", "gold.dim_calendario",
    "gold.dim_categoria", "gold.dim_pais", "gold.fato_clima_ponto_dia", "gold.fato_evento", "gold.fato_evento_observacao",
    "gold.fato_indicador_pais", "gold.ponte_evento_categoria", "controle.validacoes"])  # ordem por identificador (regra da API)
INSTRUCOES = """Responda sempre em português do Brasil, de forma curta, e mostre a consulta SQL usada.
Os dados vêm do catálogo ft03_final: eventos naturais do NASA EONET desde 01/01/2025, clima diário do NASA POWER (só para os pontos do recorte do projeto) e população e PIB per capita do World Bank.
Um evento é uma linha de gold.fato_evento. aberto = true significa que o EONET ainda não fechou o evento. duracao_dias é o fechamento (ou hoje, se aberto) menos o início.
As categorias ficam em gold.dim_categoria, com nomes em inglês como na fonte; mostre o campo titulo.
O país de um evento é o da primeira observação (pais_ne_id ligado a gold.dim_pais). Evento sem pais_ne_id aparece como "sem país".
Eventos por milhão de habitantes vêm de gold.agg_eventos_pais_ano. Países sem par no World Bank não têm população.
Diferenças de clima vêm de gold.agg_anomalia_clima_evento: média dos dias do evento menos a média dos 30 dias anteriores, no mesmo ponto.
Qualidade: use a última execução em controle.validacoes (maior executado_em); falha crítica é critica = true com status diferente de ok.
Totais e contagens sempre com uma consulta de agregação (count, sum) na tabela inteira. Nunca conte as linhas de um resultado listado: o resultado mostrado é limitado a 5.000 linhas. Exemplo: total de eventos abertos = SELECT count(*) FROM ft03_final.gold.fato_evento WHERE aberto.
Não acrescente informação que não esteja nas tabelas (geografia, causas, notícias). Se a pergunta não puder ser respondida com estas tabelas, diga isso."""
PERGUNTAS = [
    "Quantos eventos foram iniciados por categoria em cada mês de 2026?",
    "Quais eventos estão abertos há mais tempo?",
    "Qual categoria fica mais tempo aberta, em média?",
    "Quais países tiveram mais eventos por milhão de habitantes em 2025?",
    "Nos incêndios, a temperatura máxima nos dias do evento foi maior que nos 30 dias anteriores?",
    "Quais tempestades tiveram a maior magnitude?",
    "A última validação de qualidade teve alguma falha crítica?",
]
espaco = {
    "version": 2,
    "config": {"sample_questions": [{"id": f"{i + 1:032x}", "question": [p]} for i, p in enumerate(PERGUNTAS)]},  # ids crescentes já ordenados
    "data_sources": {"tables": [{"identifier": t} for t in TABELAS]},
    "instructions": {"text_instructions": [{"id": f"{1:032x}", "content": [INSTRUCOES]}]},
}
print(json.dumps(espaco, indent=2, ensure_ascii=False))  # conferência

# COMMAND ----------

# DBTITLE 1,Criar ou atualizar o agente e publicar o painel (só com acao = criar_ou_atualizar)
host = w.config.host.rstrip("/")  # endereço do workspace, para os links
if ACAO == "criar_ou_atualizar":
    corpo = {"warehouse_id": WAREHOUSE_ID, "serialized_space": json.dumps(espaco, ensure_ascii=False), "title": TITULO_GENIE,
             "description": "Perguntas em português sobre a Gold do projeto FT03 Radar de eventos naturais."}
    existentes = [s["space_id"] for s in w.api_client.do("GET", "/api/2.0/genie/spaces").get("spaces", []) if s.get("title") == TITULO_GENIE]  # procura pelo título
    assert len(existentes) <= 1, f"há {len(existentes)} agentes com o título {TITULO_GENIE}; apague os repetidos na interface"
    if existentes:
        GENIE_ID = existentes[0]
        w.api_client.do("PATCH", f"/api/2.0/genie/spaces/{GENIE_ID}", body=corpo)  # substitui a definição
        print("Genie Agent atualizado")
    else:
        GENIE_ID = w.api_client.do("POST", "/api/2.0/genie/spaces", body=corpo)["space_id"]  # cria na pasta padrão do usuário
        print("Genie Agent criado")
    if PUBLICAR_PAINEL:  # padrão: quem publica o painel é o bundle
        w.lakeview.publish(PAINEL, warehouse_id=WAREHOUSE_ID, embed_credentials=True)  # publica com a credencial de quem publica (Share data permission)
        print("Painel publicado")
    print("Link do agente (colar em Settings > General > Link existing Genie Agent):", f"{host}/genie/rooms/{GENIE_ID}")
    if PUBLICAR_PAINEL:
        print("Painel publicado:", f"{host}/dashboardsv3/{PAINEL}/published")
else:
    print("Nada foi criado. Para criar, rode o 08a_painel_e_genie_executar.")