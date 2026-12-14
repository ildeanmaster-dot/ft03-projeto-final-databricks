# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC # 03 Silver do EONET: eventos, geometrias, categorias, fontes e pontes
# MAGIC **O que faz:** lê a Bronze do EONET, desaninha eventos e geometrias, tipa datas e coordenadas e grava na Silver com `MERGE` (sem duplicar). No fim, atualiza a watermark de `eonet_eventos`.
# MAGIC **Por quê:** a Bronze guarda o JSON como chegou; a Gold e a ingestão do POWER precisam de uma linha por evento e uma por ponto e dia (ADR-011). As regras ficam em `src/ft03/silver_eonet.py`, com testes.
# MAGIC **Resultado esperado:** rodar duas vezes seguidas não muda as contagens; a segunda execução diz que não há lote novo.
# MAGIC
# MAGIC | Tabela | Chave | Linha |
# MAGIC |---|---|---|
# MAGIC | `silver.eonet_eventos` | evento_id | um evento, na versão do lote mais recente |
# MAGIC | `silver.eonet_geometrias` | geometria_id | uma observação do evento (data e ponto) |
# MAGIC | `silver.eonet_geometrias_rejeitadas` | geometria_id | observação sem data ou sem ponto válido, com o motivo |
# MAGIC | `silver.eonet_categorias` | categoria_id | uma categoria do `/categories` |
# MAGIC | `silver.eonet_fontes` | fonte_id | uma fonte do `/sources` |
# MAGIC | `silver.eonet_evento_categoria` | evento_id, categoria_id | ponte evento x categoria |
# MAGIC | `silver.eonet_evento_fonte` | evento_id, fonte_id | ponte evento x fonte, com o link |

# COMMAND ----------

# DBTITLE 1,Parâmetros (widgets)
dbutils.widgets.text("catalogo", "ft03_final")  # catálogo do projeto
dbutils.widgets.dropdown("modo_carga", "incremental", ["incremental", "reprocessar"])  # reprocessar relê todos os lotes da Bronze
CATALOGO = dbutils.widgets.get("catalogo").strip()  # lido uma vez
import re  # validação do nome do catálogo
assert re.fullmatch(r"[a-z][a-z0-9_]*", CATALOGO), f"Catálogo inválido: {CATALOGO!r}"  # BP-04: o widget vira nome no SQL; só minúsculas, números e _
MODO = dbutils.widgets.get("modo_carga")  # idem
S, B = f"{CATALOGO}.silver", f"{CATALOGO}.bronze"  # prefixos
print(CATALOGO, MODO)  # conferência

# COMMAND ----------

# DBTITLE 1,Importar as regras do repositório (src/ft03/silver_eonet.py)
import sys  # caminho de importação
CAMINHO_NB = dbutils.notebook.entry_point.getDbutils().notebook().getContext().notebookPath().get()  # este notebook na Git folder
RAIZ_REPO = "/Workspace" + CAMINHO_NB.rsplit("/notebooks/", 1)[0]  # raiz da Git folder
if RAIZ_REPO + "/src" not in sys.path:
    sys.path.insert(0, RAIZ_REPO + "/src")  # deixa o pacote ft03 importável
for _m in [m for m in sys.modules if m == "ft03" or m.startswith("ft03.")]:
    del sys.modules[_m]  # sempre lê a versão atual do src depois de um Pull (OB-30)
from ft03 import silver_eonet as se  # funções puras, testadas em tests/test_silver_eonet.py
from pyspark.sql import functions as F  # funções do Spark

# COMMAND ----------

# DBTITLE 1,Criar as tabelas da Silver (só na primeira vez), com comentário em cada coluna
DDL = {
    "eonet_eventos": """evento_id STRING NOT NULL COMMENT 'Id do evento no EONET (ex.: EONET_1234)',
        titulo STRING COMMENT 'title do evento', descricao STRING COMMENT 'description (muitas vezes vazio na fonte)',
        link STRING COMMENT 'Endereço do evento na API', status STRING COMMENT 'aberto quando closed é nulo; fechado caso contrário',
        fechado_em TIMESTAMP COMMENT 'closed do EONET (UTC)', data_inicio DATE COMMENT 'Primeira data de observação na Silver (cálculo)',
        data_ultima_observacao DATE COMMENT 'Última data de observação na Silver (cálculo)', qtd_geometrias INT COMMENT 'Observações válidas na Silver (cálculo)',
        _lote_id STRING COMMENT 'Lote da Bronze que deu a versão atual', _atualizado_em TIMESTAMP COMMENT 'Quando a linha foi gravada'""",
    "eonet_geometrias": """geometria_id STRING NOT NULL COMMENT 'sha256 de evento, data, tipo e coordenadas (chave do MERGE)',
        evento_id STRING NOT NULL COMMENT 'Evento da observação', data_observacao DATE COMMENT 'Dia da observação (UTC)',
        data_hora_observacao TIMESTAMP COMMENT 'date do EONET (UTC)', tipo_geometria STRING COMMENT 'Point ou Polygon (type do GeoJSON)',
        latitude DOUBLE COMMENT 'Point: coordinates[1]; Polygon: média dos vértices do anel externo (regra nossa)',
        longitude DOUBLE COMMENT 'Point: coordinates[0]; Polygon: média dos vértices do anel externo (regra nossa)',
        coordenadas_json STRING COMMENT 'coordinates como veio, em texto JSON', magnitude_valor DOUBLE COMMENT 'magnitudeValue (nulo quando a fonte não informa)',
        magnitude_unidade STRING COMMENT 'magnitudeUnit (ex.: kts, acres)', _lote_id STRING COMMENT 'Lote da Bronze', _atualizado_em TIMESTAMP COMMENT 'Quando a linha foi gravada'""",
    "eonet_categorias": """categoria_id STRING NOT NULL COMMENT 'id da categoria (ex.: wildfires)', titulo STRING COMMENT 'title',
        descricao STRING COMMENT 'description', link STRING COMMENT 'link', _lote_id STRING COMMENT 'Lote da Bronze', _atualizado_em TIMESTAMP COMMENT 'Quando a linha foi gravada'""",
    "eonet_fontes": """fonte_id STRING NOT NULL COMMENT 'id da fonte (ex.: GDACS)', titulo STRING COMMENT 'title', site STRING COMMENT 'source (página da fonte)',
        link STRING COMMENT 'link na API', _lote_id STRING COMMENT 'Lote da Bronze', _atualizado_em TIMESTAMP COMMENT 'Quando a linha foi gravada'""",
    "eonet_evento_categoria": """evento_id STRING NOT NULL COMMENT 'Evento', categoria_id STRING NOT NULL COMMENT 'Categoria', _atualizado_em TIMESTAMP COMMENT 'Quando a linha foi gravada'""",
    "eonet_evento_fonte": """evento_id STRING NOT NULL COMMENT 'Evento', fonte_id STRING NOT NULL COMMENT 'Fonte', url STRING COMMENT 'Link da fonte para este evento',
        _atualizado_em TIMESTAMP COMMENT 'Quando a linha foi gravada'""",
}
DDL["eonet_geometrias_rejeitadas"] = DDL["eonet_geometrias"].replace("_atualizado_em TIMESTAMP", "motivo STRING COMMENT 'Por que não entrou em eonet_geometrias', _atualizado_em TIMESTAMP")
COMENTARIOS = {
    "eonet_eventos": "Silver: um evento natural do NASA EONET por linha, na versão do lote mais recente",
    "eonet_geometrias": "Silver: uma observação (data e ponto) de um evento; base do POWER e da ligação com o país",
    "eonet_geometrias_rejeitadas": "Silver: observações que falharam na regra de qualidade, com o motivo",
    "eonet_categorias": "Silver: categorias do EONET (/categories)",
    "eonet_fontes": "Silver: fontes do EONET (/sources)",
    "eonet_evento_categoria": "Silver: ponte evento x categoria",
    "eonet_evento_fonte": "Silver: ponte evento x fonte",
}
AGRUPAR = {"eonet_eventos": "evento_id", "eonet_geometrias": "data_observacao, evento_id"}  # liquid clustering pelas colunas de filtro
for tabela, colunas in DDL.items():
    cluster = f"CLUSTER BY ({AGRUPAR[tabela]})" if tabela in AGRUPAR else ""  # só nas tabelas maiores
    spark.sql(f"CREATE TABLE IF NOT EXISTS {S}.{tabela} ({colunas}) USING DELTA {cluster} COMMENT '{COMENTARIOS[tabela]}'")  # não apaga o que existe
print("tabelas prontas")  # conferência

# COMMAND ----------

# DBTITLE 1,Lotes da Bronze ainda não aplicados na Silver
ultimo = spark.sql(f"SELECT max(_lote_id) FROM {S}.eonet_eventos").first()[0] if MODO == "incremental" else None  # último lote aplicado
bronze = spark.table(f"{B}.eonet_eventos")  # todos os arquivos de eventos
if ultimo:
    bronze = bronze.where(F.col("_lote_id") > ultimo)  # só lotes novos (o id do lote é texto ordenável)
LOTES = [r[0] for r in bronze.select("_lote_id").distinct().orderBy("_lote_id").collect()]  # para o resumo
print("último lote aplicado:", ultimo, "| lotes novos:", LOTES)  # conferência

# COMMAND ----------

# DBTITLE 1,Transformar (regras do src/ft03/silver_eonet.py)
agora = F.current_timestamp()  # carimbo da gravação
oc = se.ultimo_lote(se.ocorrencias(bronze))  # uma linha por evento e arquivo, só do lote mais recente de cada evento
validas, rejeitadas = se.separar_geometrias(se.geometrias(oc))  # qualidade: sem data ou sem ponto vai para rejeitadas
validas.withColumn("_atualizado_em", agora).createOrReplaceTempView("v_geometrias")  # origem dos MERGE
rejeitadas.withColumn("_atualizado_em", agora).createOrReplaceTempView("v_rejeitadas")
se.eventos(oc).createOrReplaceTempView("v_eventos_base")  # sem as datas: elas saem da Silver depois do MERGE das geometrias
se.ponte_categorias(oc).withColumn("_atualizado_em", agora).createOrReplaceTempView("v_ponte_cat")
se.ponte_fontes(oc).withColumn("_atualizado_em", agora).createOrReplaceTempView("v_ponte_fonte")
se.categorias(spark.table(f"{B}.eonet_categorias")).withColumn("_atualizado_em", agora).createOrReplaceTempView("v_categorias")  # dimensão: último lote
se.fontes(spark.table(f"{B}.eonet_fontes")).withColumn("_atualizado_em", agora).createOrReplaceTempView("v_fontes")

# COMMAND ----------

# DBTITLE 1,MERGE nas tabelas da Silver (reexecutável: não duplica)
def merge(tabela, origem, chave, atualizar=True):  # um MERGE por tabela
    cond = " AND ".join(f"t.{c} = s.{c}" for c in chave)  # condição pela chave
    quando = "WHEN MATCHED THEN UPDATE SET * " if atualizar else ""  # pontes: só inserem
    m = spark.sql(f"MERGE INTO {S}.{tabela} t USING {origem} s ON {cond} {quando}WHEN NOT MATCHED THEN INSERT *").first()  # métricas do MERGE
    return (tabela, int(m["num_inserted_rows"]), int(m["num_updated_rows"]))  # inseridas e atualizadas

resumo = [merge("eonet_categorias", "v_categorias", ["categoria_id"]),
          merge("eonet_fontes", "v_fontes", ["fonte_id"]),
          merge("eonet_geometrias", "v_geometrias", ["geometria_id"]),
          merge("eonet_geometrias_rejeitadas", "v_rejeitadas", ["geometria_id"])]
spark.sql(f"""
    CREATE OR REPLACE TEMP VIEW v_eventos AS
    SELECT e.evento_id, e.titulo, e.descricao, e.link, e.status, e.fechado_em,
           g.data_inicio, g.data_ultima_observacao, CAST(coalesce(g.qtd, 0) AS INT) AS qtd_geometrias,
           e._lote_id, current_timestamp() AS _atualizado_em
    FROM v_eventos_base e
    LEFT JOIN (SELECT evento_id, min(data_observacao) AS data_inicio, max(data_observacao) AS data_ultima_observacao, count(*) AS qtd
               FROM {S}.eonet_geometrias GROUP BY evento_id) g USING (evento_id)""")  # datas calculadas sobre todas as geometrias guardadas
spark.sql(f"""
    MERGE INTO {S}.eonet_eventos t USING v_eventos s ON t.evento_id = s.evento_id
    WHEN MATCHED AND s._lote_id >= t._lote_id THEN UPDATE SET *
    WHEN NOT MATCHED THEN INSERT *""")  # lote mais antigo nunca sobrescreve um mais novo
resumo.append(("eonet_eventos", spark.table("v_eventos").count(), None))  # linhas de origem
resumo += [merge("eonet_evento_categoria", "v_ponte_cat", ["evento_id", "categoria_id"], atualizar=False),
           merge("eonet_evento_fonte", "v_ponte_fonte", ["evento_id", "fonte_id"], atualizar=False)]
display(spark.createDataFrame(resumo, "tabela string, inseridas long, atualizadas long"))  # eventos: total da origem na coluna inseridas

# COMMAND ----------

# DBTITLE 1,Watermark de eonet_eventos (só depois de a Silver gravar)
spark.sql(f"""
    MERGE INTO {CATALOGO}.controle.watermark t
    USING (SELECT 'eonet_eventos' AS entidade, least(max(data_observacao), current_date()) AS ultima_data, current_timestamp() AS atualizado_em
           FROM {S}.eonet_geometrias HAVING max(data_observacao) IS NOT NULL) s
    ON t.entidade = s.entidade
    WHEN MATCHED THEN UPDATE SET *
    WHEN NOT MATCHED THEN INSERT *""")  # regra nossa: a watermark é o último dia observado; a ingestão volta 7 dias a partir dele
display(spark.sql(f"SELECT * FROM {CATALOGO}.controle.watermark"))  # conferência
dbutils.jobs.taskValues.set(key="lotes_aplicados", value=len(LOTES))  # para o Job

# COMMAND ----------

# DBTITLE 1,Conferência (só leitura)
display(spark.sql(f"""
    SELECT 'eventos' AS tabela, count(*) AS linhas, count(DISTINCT evento_id) AS chaves FROM {S}.eonet_eventos
    UNION ALL SELECT 'geometrias', count(*), count(DISTINCT geometria_id) FROM {S}.eonet_geometrias
    UNION ALL SELECT 'geometrias_rejeitadas', count(*), count(DISTINCT geometria_id) FROM {S}.eonet_geometrias_rejeitadas
    UNION ALL SELECT 'categorias', count(*), count(DISTINCT categoria_id) FROM {S}.eonet_categorias
    UNION ALL SELECT 'fontes', count(*), count(DISTINCT fonte_id) FROM {S}.eonet_fontes
    UNION ALL SELECT 'evento_categoria', count(*), count(DISTINCT evento_id) FROM {S}.eonet_evento_categoria
    UNION ALL SELECT 'evento_fonte', count(*), count(DISTINCT evento_id) FROM {S}.eonet_evento_fonte"""))  # linhas = chaves: sem duplicata
display(spark.sql(f"""
    SELECT c.titulo AS categoria, count(DISTINCT e.evento_id) AS eventos, sum(CASE WHEN e.status = 'aberto' THEN 1 ELSE 0 END) AS abertos,
           min(e.data_inicio) AS primeiro_dia, max(e.data_ultima_observacao) AS ultimo_dia
    FROM {S}.eonet_eventos e JOIN {S}.eonet_evento_categoria p USING (evento_id) JOIN {S}.eonet_categorias c USING (categoria_id)
    GROUP BY c.titulo ORDER BY eventos DESC"""))  # visão rápida por categoria
display(spark.sql(f"SELECT tipo_geometria, count(*) AS linhas FROM {S}.eonet_geometrias GROUP BY ALL"))  # Point x Polygon
display(spark.sql(f"SELECT motivo, count(*) AS linhas FROM {S}.eonet_geometrias_rejeitadas GROUP BY ALL"))  # deve vir vazio ou pequeno