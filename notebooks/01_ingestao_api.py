# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 01 Ingestão das APIs para a Landing
# MAGIC **O que faz:** chama a API da fonte escolhida no widget `fonte` e grava cada resposta, sem alterar nada, no volume `landing.raw`.
# MAGIC **Por quê:** a Landing é a trilha de auditoria; Bronze em diante reprocessa a partir dela sem chamar a API de novo (ADR-002, ADR-011).
# MAGIC **Resultado esperado:** arquivos JSON em `entidade/ano=AAAA/mes=MM/dia=DD/`, uma linha por chamada em `controle.execucoes` e uma por arquivo em `controle.arquivos`.
# MAGIC
# MAGIC | fonte | O que pede |
# MAGIC |---|---|
# MAGIC | `eonet` | categorias, fontes, eventos por janela de 31 dias (desde a watermark menos 7 dias) e eventos abertos |
# MAGIC | `world_bank` | países e indicadores (população, PIB per capita) no recorte de anos |
# MAGIC | `referencia` | polígonos de países do Natural Earth (uma vez; de novo só com `modo_carga=reprocessar`) |
# MAGIC | `power` | clima diário dos pontos dos eventos (depende da Silver do EONET, fase F3) |
# MAGIC
# MAGIC Para rodar à mão sem mexer em widget, abra `01a_ingestao_eonet`, `01b_ingestao_world_bank` ou `01c_ingestao_referencia` e clique em Run all. O valor de um widget fica salvo: mudar o padrão no código não troca o valor já escolhido (OB-22).

# COMMAND ----------

# DBTITLE 1,Parâmetros (widgets)
dbutils.widgets.text("catalogo", "ft03_final")  # catálogo do projeto
dbutils.widgets.dropdown("fonte", "eonet", ["eonet", "world_bank", "referencia", "power"])  # qual API chamar
dbutils.widgets.text("data_inicio", "")  # vazio: usa a watermark (ou a carga inicial)
dbutils.widgets.text("data_fim", "")  # vazio: hoje
dbutils.widgets.dropdown("modo_carga", "incremental", ["incremental", "reprocessar"])  # reprocessar exige data_inicio
dbutils.widgets.text("max_pontos_power", "50")  # limite de pontos pedidos ao POWER por execução
CATALOGO = dbutils.widgets.get("catalogo").strip()  # lido uma vez
import re  # validação do nome do catálogo
assert re.fullmatch(r"[a-z][a-z0-9_]*", CATALOGO), f"Catálogo inválido: {CATALOGO!r}"  # BP-04: o widget vira nome no SQL; só minúsculas, números e _
FONTE = globals().get("FONTE_ESCOLHIDA") or dbutils.widgets.get("fonte")  # os notebooks 01a, 01b e 01c fixam a fonte antes do %run; o Job usa o widget
MODO = dbutils.widgets.get("modo_carga")  # idem
print(CATALOGO, FONTE, MODO)  # conferência rápida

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
from ft03 import config, fontes  # endereços, parâmetros e chamadas
from ft03.http_client import ClienteHttp  # cliente com retry e backoff
from ft03.landing import gravar_json  # grava o JSON intacto
print(RAIZ_REPO if VERSAO_FT03 is None else f"wheel ft03 {VERSAO_FT03}")  # conferência: raiz da Git folder ou versão da wheel instalada

# COMMAND ----------

# DBTITLE 1,Lote, cliente HTTP e destino
import json  # parâmetros em texto para a auditoria
from datetime import date, datetime, timedelta, timezone  # datas da janela e do lote
from pathlib import Path  # caminho do volume
AGORA = datetime.now(timezone.utc)  # momento do lote, em UTC
LOTE_ID = f"{AGORA:%Y%m%dT%H%M%SZ}"  # identificador do lote
RAIZ_LANDING = Path(f"/Volumes/{CATALOGO}/landing/raw")  # volume criado no 00_setup
cli = ClienteHttp(intervalo_min_s=config.INTERVALO_MIN_S, user_agent=config.USER_AGENT)  # uma sessão para o lote todo
arquivos = []  # registro dos arquivos gravados
def gravar(entidade, sufixo, conteudo):  # grava na landing e guarda o registro
    arquivos.append({"fonte": FONTE, **gravar_json(RAIZ_LANDING, entidade, AGORA, sufixo, conteudo)})
print(LOTE_ID, RAIZ_LANDING)  # conferência

# COMMAND ----------

# DBTITLE 1,Janela de datas (watermark ou widgets)
def data_widget(nome):  # lê um widget de data; vazio vira None
    valor = dbutils.widgets.get(nome).strip()  # texto digitado
    return date.fromisoformat(valor) if valor else None  # AAAA-MM-DD
DATA_FIM = data_widget("data_fim") or AGORA.date()  # padrão: hoje
if MODO == "reprocessar":
    DATA_INICIO = data_widget("data_inicio")  # reprocessar usa só o que foi informado
    assert DATA_INICIO, "modo_carga=reprocessar exige data_inicio"  # evita reprocessar tudo sem querer
else:
    ultima = spark.sql(f"SELECT max(ultima_data) FROM {CATALOGO}.controle.watermark WHERE entidade = 'eonet_eventos'").first()[0]  # última carga com sucesso
    DATA_INICIO = (ultima - timedelta(days=config.SOBREPOSICAO_EONET_DIAS)) if ultima else (data_widget("data_inicio") or config.CARGA_INICIAL_EONET)  # sobreposição ou carga inicial
print("janela:", DATA_INICIO, "a", DATA_FIM)  # conferência

# COMMAND ----------

# DBTITLE 1,Fonte eonet: categorias, fontes, eventos por janela e abertos
def ingerir_eonet():
    gravar("eonet_categorias", "completo", fontes.eonet_categorias(cli))  # dimensão pequena, carga completa
    gravar("eonet_fontes", "completo", fontes.eonet_fontes(cli))  # dimensão pequena, carga completa
    for inicio, fim in fontes.janelas(DATA_INICIO, DATA_FIM, config.JANELA_EONET_DIAS):  # um mês por chamada
        gravar("eonet_eventos", f"{inicio:%Y%m%d}_{fim:%Y%m%d}", fontes.eonet_eventos(cli, inicio, fim))  # abertos e fechados da janela
    gravar("eonet_eventos", "abertos", fontes.eonet_abertos(cli))  # atualiza eventos que continuam abertos

# COMMAND ----------

# DBTITLE 1,Fonte world_bank: países e indicadores
def ingerir_world_bank():
    for n, pagina in enumerate(fontes.wb_paises(cli), start=1):  # todas as páginas de países
        gravar("wb_paises", f"p{n:04d}", pagina)  # uma página por arquivo, intacta
    ano_ini = DATA_INICIO.year if MODO == "reprocessar" else config.WB_ANO_INICIAL  # recorte de anos (regra nossa)
    for codigo, nome in config.WB_INDICADORES.items():  # população e PIB per capita
        for n, pagina in enumerate(fontes.wb_indicador(cli, codigo, ano_ini, DATA_FIM.year), start=1):  # paginação conferida pelo total
            gravar("wb_indicadores", f"{nome}_p{n:04d}", pagina)  # o código do indicador também vem dentro de cada linha

# COMMAND ----------

# DBTITLE 1,Fonte referencia: polígonos de países (Natural Earth)
def ingerir_referencia():
    pasta = RAIZ_LANDING / "referencia_paises"  # pasta da referência no volume
    if pasta.exists() and any(pasta.rglob("*.json")) and MODO != "reprocessar":
        print("Referência já existe; nada a baixar")  # carga única
        return
    gravar("referencia_paises", "natural_earth_110m", fontes.fronteiras_paises(cli))  # 177 países no 00e

# COMMAND ----------

# DBTITLE 1,Fonte power: pontos dos eventos que ainda não têm clima (depende da Silver, F3)
def ingerir_power():
    clima = f"{CATALOGO}.silver.power_clima_diario"  # o que já foi carregado
    alvo = f"{CATALOGO}.silver.power_pontos_alvo"  # recorte da PN-03 (D-14), montado pelo 03_silver_pontos_power
    if not spark.catalog.tableExists(alvo):
        print(f"{alvo} ainda não existe: rode o 03_silver_pontos_power antes")  # nada a fazer ainda
        return
    padrao = r"_(-?[0-9.]+)_(-?[0-9.]+)_([0-9]{8})_([0-9]{8})\.json$"  # <lat>_<lon>_<inicio>_<fim>.json, nome gravado por esta função
    ja_pedido = [f"""SELECT CAST(regexp_extract(arquivo, '{padrao}', 1) AS DOUBLE) AS lat_ponto, CAST(regexp_extract(arquivo, '{padrao}', 2) AS DOUBLE) AS lon_ponto,
                            to_date(regexp_extract(arquivo, '{padrao}', 4), 'yyyyMMdd') AS ultima
                     FROM {CATALOGO}.controle.arquivos WHERE entidade = 'power_clima_diario'"""]  # já está na Landing, mesmo sem Silver (OB-31)
    if spark.catalog.tableExists(clima):
        ja_pedido.append(f"SELECT lat_ponto, lon_ponto, max(data) AS ultima FROM {clima} GROUP BY ALL")  # já está na Silver
    junta = f"LEFT JOIN (SELECT lat_ponto, lon_ponto, max(ultima) AS ultima FROM ({' UNION ALL '.join(ja_pedido)}) GROUP BY ALL) c USING (lat_ponto, lon_ponto)"
    ultima = "c.ultima"  # último dia já pedido ou carregado do ponto
    limite = int(globals().get("MAX_PONTOS_ESCOLHIDO") or dbutils.widgets.get("max_pontos_power"))  # o 01d fixa o valor (OB-22); o Job usa o widget
    pontos = spark.sql(f"""
        SELECT a.lat_ponto, a.lon_ponto, coalesce(date_add({ultima}, 1), a.inicio) AS inicio, least(a.fim, current_date()) AS fim  -- continua de onde parou
        FROM {alvo} a {junta}
        WHERE coalesce(date_add({ultima}, 1), a.inicio) <= least(a.fim, current_date())
        ORDER BY a.fim DESC, a.lat_ponto, a.lon_ponto LIMIT {limite}""").collect()  # poucos pontos por execução, ordem determinística
    for r in pontos:  # um pedido por ponto
        gravar("power_clima_diario", f"{r.lat_ponto}_{r.lon_ponto}_{r.inicio:%Y%m%d}_{r.fim:%Y%m%d}",
               fontes.power_ponto(cli, r.lat_ponto, r.lon_ponto, r.inicio, r.fim))  # resposta intacta
    print(len(pontos), "pontos pedidos ao POWER")  # conferência

# COMMAND ----------

# DBTITLE 1,Executar a fonte e registrar a auditoria (mesmo se falhar)
from pyspark.sql import functions as F  # timestamp de registro
erro = None  # falha guardada para relançar depois de registrar
try:
    {"eonet": ingerir_eonet, "world_bank": ingerir_world_bank, "referencia": ingerir_referencia, "power": ingerir_power}[FONTE]()  # roda a fonte
except Exception as e:
    erro = e  # registra primeiro, falha depois
if cli.chamadas:
    linhas = [(LOTE_ID, FONTE, c["url"], json.dumps(c["params"], ensure_ascii=False, default=str), c["status"], c["tentativa"],
               float(c["segundos"]), int(c.get("bytes") or 0), c.get("erro")) for c in cli.chamadas]  # uma linha por chamada
    (spark.createDataFrame(linhas, "lote_id string, fonte string, url string, params string, status int, tentativa int, segundos double, bytes long, erro string")
          .withColumn("registrado_em", F.current_timestamp())
          .write.mode("append").saveAsTable(f"{CATALOGO}.controle.execucoes"))  # trilha de auditoria
if arquivos:
    (spark.createDataFrame([(LOTE_ID, a["fonte"], a["entidade"], a["arquivo"], a["bytes"], a["sha256"]) for a in arquivos],
                           "lote_id string, fonte string, entidade string, arquivo string, bytes long, sha256 string")
          .withColumn("registrado_em", F.current_timestamp())
          .write.mode("append").saveAsTable(f"{CATALOGO}.controle.arquivos"))  # arquivos gravados
if erro:
    raise erro  # a tarefa do Job aparece como falha
dbutils.jobs.taskValues.set(key="lote_id", value=LOTE_ID)  # a Bronze lê só este lote
dbutils.jobs.taskValues.set(key="arquivos", value=len(arquivos))  # quantos arquivos novos
print(f"Lote {LOTE_ID}: {len(cli.chamadas)} chamadas, {len(arquivos)} arquivos")  # resumo

# COMMAND ----------

# DBTITLE 1,Conferência (só leitura)
display(spark.sql(f"SELECT entidade, count(*) AS arquivos, sum(bytes) AS bytes FROM {CATALOGO}.controle.arquivos WHERE lote_id = :lote GROUP BY ALL ORDER BY entidade", args={"lote": LOTE_ID}))  # arquivos do lote
display(spark.sql(f"SELECT status, erro, count(*) AS chamadas, round(avg(segundos), 2) AS seg_medio FROM {CATALOGO}.controle.execucoes WHERE lote_id = :lote GROUP BY ALL", args={"lote": LOTE_ID}))  # saúde das chamadas